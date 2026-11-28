"""Version 2 data: loads data/colleges.json and the cleaned survey, then scores them.

Files are read into memory and re-read automatically when they change on disk,
so re-running tools/import_survey.py updates the site without a restart.
(MySQL holds the same data via tools/import_v2.py; the site reads the files so
the demo still works if MySQL is down. See DECISIONS.md.)
"""
import json
import os
from pathlib import Path

from app import scoring, scoring_config as cfg

PROJECT_ROOT = Path(__file__).resolve().parent.parent
COLLEGES_FILE = PROJECT_ROOT / "data" / "colleges.json"
# CAMPUSPROOF_SURVEY lets the tests point at a made-up file instead of the real survey.
SURVEY_FILE = Path(os.getenv("CAMPUSPROOF_SURVEY", PROJECT_ROOT / "data" / "survey" / "clean.json"))
AI_CACHE_FILE = SURVEY_FILE.parent / "ai_cache.json"

_cache = {"stamp": None, "data": None}


def _read_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _stamp():
    return tuple(p.stat().st_mtime if p.exists() else 0 for p in (COLLEGES_FILE, SURVEY_FILE, AI_CACHE_FILE))


def ai_cache():
    return _read_json(AI_CACHE_FILE, {})


def save_ai_cache(cache):
    AI_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    AI_CACHE_FILE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


def detail_ratings(cache):
    """{response id: 0|1|2}. Gemini's rating when cached, else the simple length rule."""
    return {rid: item["detail"] for rid, item in cache.get("detail", {}).items()}


def fallback_detail(response):
    return 0 if len(response["all_text"]) < cfg.VAGUE_TEXT_CHARS else 1


def load():
    """Everything the pages need, computed once per change of the data files."""
    stamp = _stamp()
    if _cache["stamp"] == stamp:
        return _cache["data"]

    colleges = _read_json(COLLEGES_FILE, [])
    survey = _read_json(SURVEY_FILE, {"responses": [], "needs_review": {}})
    cache = ai_cache()
    detail = {r["id"]: fallback_detail(r) for r in survey["responses"]}
    detail.update(detail_ratings(cache))

    kept, filtered = {}, {}
    for response in survey["responses"]:
        target = filtered if response["excluded_reason"] else kept
        target.setdefault(response["college"], []).append(response)

    results = scoring.score_all(colleges, kept, detail)
    data = {
        "colleges": colleges,
        "by_slug": {c["slug"]: c for c in colleges},
        "results": results,
        "kept": kept,
        "filtered": filtered,
        "detail": detail,
        "tags": cache.get("tags", {}),
        "has_survey": SURVEY_FILE.exists(),
    }
    _cache.update(stamp=stamp, data=data)
    return data


# ---------- Small helpers used by the routes -------------------------------------
SENIOR_WORDS = ("3rd", "4th", "third", "fourth", "final", "graduat", "alum", "pass")


def is_senior(response):
    return any(word in response.get("year", "").lower() for word in SENIOR_WORDS)


def promise_counts(responses):
    counts = {"yes": 0, "partly": 0, "no": 0}
    for r in responses:
        if r.get("promise_true") in counts:
            counts[r["promise_true"]] += 1
    return counts


def cost_counts(responses):
    """'Is your real yearly cost close to the fee you were told?' -> Same / A bit more / Much more."""
    counts = {"same": 0, "a_bit_more": 0, "much_more": 0}
    for r in responses:
        answer = (r.get("cost_vs_told") or "").lower()
        if answer.startswith("same") or answer.startswith("less"):
            counts["same"] += 1
        elif answer.startswith("a bit"):
            counts["a_bit_more"] += 1
        elif answer.startswith("much"):
            counts["much_more"] += 1
    return counts


def internship_counts(responses):
    counts = {"through_college": 0, "on_own": 0, "not_yet": 0}
    for r in responses:
        if is_senior(r) and r.get("internship") in counts:
            counts[r["internship"]] += 1
    return counts


def review_cards(responses, detail):
    """Text answers shown as reviews, most detailed first. No names ever exist in the data."""
    cards = []
    for r in responses:
        parts = [("Should know", r.get("know")), ("Promise vs reality", r.get("promise_text")),
                 ("Extra costs", r.get("extra_costs"))]
        parts = [(label, text) for label, text in parts if text and len(text.strip()) > 2]
        if parts:
            cards.append({"id": r["id"], "year": r.get("year"), "course": r.get("course"),
                          "parts": parts, "detail": detail.get(r["id"], 1)})
    return sorted(cards, key=lambda c: -c["detail"])


def card_summary(college, result):
    """What a college card on Home shows."""
    return {
        "slug": college["slug"], "name": college["name"], "city": college.get("city") or "",
        "score": result["score"], "tier": result["tier"], "confidence": result["confidence"],
        "review_count": result["review_count"], "pillars_available": result["pillars_available"],
    }
