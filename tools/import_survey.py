r"""Import our Google Form export into data/survey/clean.json (git-ignored).

Usage (from the project folder):
    .venv\Scripts\python.exe tools\import_survey.py                 # finds the file in data\survey\
    .venv\Scripts\python.exe tools\import_survey.py path\to\file.xlsx

It prints: how each column was understood, the college names found (with
counts), names that need review, and how many responses were flagged and why.
Names and emails are never read into the output.

Optional files in data\survey\ (also git-ignored):
    review_overrides.json  {"ids": ["R3"], "timestamps": ["2026/11/27 10:02:11"]}   our own trial entries
    column_map.json        {"exact header text": "field"}                            fix a wrongly guessed column
"""
import json
import sys
from collections import Counter
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import scoring_config as cfg, survey  # noqa: E402

SURVEY_DIR = PROJECT_ROOT / "data" / "survey"


def find_survey_file():
    for pattern in ("responses.csv", "responses.xlsx", "*.xlsx", "*.csv"):
        for path in sorted(SURVEY_DIR.glob(pattern)):
            if path.name not in ("clean.json",):
                return path
    return None


def load_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else find_survey_file()
    if not path or not path.exists():
        print(f"No survey file found. Put it in {SURVEY_DIR} (CSV or .xlsx).")
        return 1
    colleges = load_json(PROJECT_ROOT / "data" / "colleges.json", [])
    headers, rows = survey.read_rows(path)
    result = survey.build_responses(
        headers, rows, colleges,
        column_overrides=load_json(SURVEY_DIR / "column_map.json", {}),
        team_test=load_json(SURVEY_DIR / "review_overrides.json", {}),
    )

    print(f"File: {path.name} · {result['total_rows']} rows")
    print("\nColumns (header -> field):")
    for header, field in result["columns"].items():
        shown = "DROPPED (never stored)" if field in ("name", "email") else field
        print(f"  {header[:70]!r:74} -> {shown}")

    print(f"\nSkipped (no consent): {result['skipped_no_consent']}")
    names = Counter(r["college"] for r in result["responses"])
    print("\nColleges matched:")
    for slug, count in names.most_common():
        print(f"  {slug:30} {count}")
    if result["needs_review"]:
        print("\nNEEDS REVIEW (typed names that match no college; not imported):")
        for raw, count in sorted(result["needs_review"].items(), key=lambda kv: -kv[1]):
            print(f"  {raw!r:40} {count}")

    reasons = Counter(r["excluded_reason"] for r in result["responses"] if r["excluded_reason"])
    print(f"\nFlagged and kept aside: {sum(reasons.values())}")
    for reason, count in reasons.items():
        print(f"  {cfg.FLAG_REASONS[reason]:35} {count}")

    out = SURVEY_DIR / "clean.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nWrote {out.relative_to(PROJECT_ROOT)} ({len(result['responses'])} responses)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
