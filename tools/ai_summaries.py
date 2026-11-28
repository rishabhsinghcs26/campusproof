"""Write the AI summary for every college (Gemini, grounded, cached).

Usage:  .venv\\Scripts\\python.exe tools\\ai_summaries.py
Run it after tools\\import_survey.py and tools\\ai_label.py. A summary is kept
only if every number in it already appears in our data; pages read the cache.
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import ai, explain, v2data  # noqa: E402


def main():
    if not ai.available():
        print("GEMINI_API_KEY is not set in .env: no summaries written.")
        return 1
    for college in v2data.load()["colleges"]:
        if explain.cached_summary(college["slug"]):
            print(f"  {college['name']}: already up to date")
            continue
        _item, status = explain.make_summary(college["slug"])
        print(f"  {college['name']}: {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
