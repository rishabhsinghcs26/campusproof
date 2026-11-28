r"""Ask Gemini to label every kept survey review (detail 0-2, topic, stance, issue).

Usage:  .venv\Scripts\python.exe tools\ai_label.py
Runs in batches of 20 and caches answers in data\survey\ai_cache.json, so a
second run only sends reviews that are new. Without GEMINI_API_KEY it stops
and the site keeps using the simple rules (detail by length, insights from the grid).
"""
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import ai, scoring_config as cfg, v2data  # noqa: E402

BATCH = 20


def main():
    if not ai.available():
        print("GEMINI_API_KEY is not set in .env: nothing sent. The site uses the simple rules.")
        return 1
    survey = v2data._read_json(v2data.SURVEY_FILE, {"responses": []})
    cache = v2data.ai_cache()
    cache.setdefault("detail", {})
    cache.setdefault("tags", {})
    todo = [r for r in survey["responses"] if not r["excluded_reason"] and r["all_text"] and r["id"] not in cache["tags"]]
    print(f"{len(todo)} reviews to label")
    topics = [name for name, _words in cfg.TOPICS.values()]
    failures = 0
    for start in range(0, len(todo), BATCH):
        batch = [{"id": r["id"], "text": r["all_text"][:600]} for r in todo[start:start + BATCH]]
        labels = ai.label_reviews(batch, topics)
        if not labels:
            failures += 1
            print(f"  batch {start // BATCH + 1}: no answer")
            if failures >= 2:
                print("Gemini failed twice: stopping. Simple rules stay in use for the rest.")
                break
            continue
        for rid, label in labels.items():
            cache["detail"][rid] = {"detail": label["detail"], "reason": label["reason"]}
            cache["tags"][rid] = label
        v2data.save_ai_cache(cache)
        print(f"  batch {start // BATCH + 1}: {len(labels)} labelled")
    return 0


if __name__ == "__main__":
    sys.exit(main())
