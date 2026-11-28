"""Step 5 of the algorithm: explain the computed data in words (AI, grounded).

The AI only sees numbers we already computed. Answers whose numbers are not in
that input are rejected. Everything is cached in data/survey/ai_cache.json.
"""
import hashlib
import json

from app import ai, insights, scoring_config as cfg, v2data


def _key(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:16]


# ---------- AI summary per college --------------------------------------------------
SUMMARY_SYSTEM = """You write a short, neutral summary of one college for students, using ONLY the JSON given.
Return JSON: {"strengths": "...", "concerns": "...", "suits": "...", "caveats": "..."}.
Each value is one sentence under 25 words. Never invent numbers: use only numbers that appear in the input.
Never use the words fake, lie, fraud, verified or guaranteed. Calm, plain words. No emoji."""


def summary_input(college, result, kept):
    reviews = [r["all_text"][:300] for r in kept if r["all_text"]][:40]
    return {
        "college": college["name"], "score": result["score"], "tier": result["tier"],
        "confidence": result["confidence"], "pillars": result["pillars"], "review_count": result["review_count"],
        "topics_good_mixed_bad": result["topics"], "official": college.get("official", {}),
        "claim_verdicts": result["claim_verdicts"], "reviews": reviews,
    }


def cached_summary(slug):
    """Summary from the cache only (the page never waits for Gemini)."""
    data = v2data.load()
    college, result = data["by_slug"][slug], data["results"][slug]
    payload = summary_input(college, result, data["kept"].get(slug, []))
    item = v2data.ai_cache().get("summaries", {}).get(slug)
    if not item or item.get("key") != _key(payload):
        return None
    return item


def make_summary(slug):
    """Ask Gemini for the 4 bullets; keep them only if every number is grounded."""
    data = v2data.load()
    college, result = data["by_slug"][slug], data["results"][slug]
    payload = summary_input(college, result, data["kept"].get(slug, []))
    source = json.dumps(payload, ensure_ascii=False)
    answer = ai.parse_json(ai.generate(source, SUMMARY_SYSTEM, want_json=True))
    if not isinstance(answer, dict):
        return None, "no answer"
    labels = [("Strengths", "strengths"), ("Concerns", "concerns"), ("Who it suits", "suits"), ("Data caveats", "caveats")]
    bullets = [(label, str(answer.get(key, "")).strip()) for label, key in labels if answer.get(key)]
    if not all(ai.numbers_are_grounded(text, source) for _l, text in bullets):
        return None, "rejected: a number was not in our data"
    item = {"key": _key(payload), "n": result["review_count"], "bullets": bullets}
    cache = v2data.ai_cache()
    cache.setdefault("summaries", {})[slug] = item
    v2data.save_ai_cache(cache)
    return item, "ok"


# ---------- Ask CampusProof ------------------------------------------------------------
ASK_SYSTEM = """You are Ask CampusProof. Answer the student's question using ONLY the JSON data given.
Rules: if the answer is not in the data, say exactly "That's not in our data yet."
Never invent numbers; use only numbers from the data. Keep answers to 3-5 short lines.
End with one line "Based on: ..." naming which fields you used (e.g. scores, fees, review counts, top themes).
If the student describes their preferences or budget, suggest trying "Find my fit".
Neutral words only: never fake, lie, fraud, verified or guaranteed. No emoji, no markdown headings."""


def ask_context():
    data = v2data.load()
    rows = []
    for college in data["colleges"]:
        slug, result = college["slug"], data["results"][college["slug"]]
        o = college.get("official", {})
        themes = [c for c in insights.college_cards(data["kept"].get(slug, []), data["tags"], data["detail"]) if c.get("label")]
        rows.append({
            "college": college["name"], "city": college.get("city"), "score": result["score"], "tier": result["tier"],
            "confidence": result["confidence"],
            "pillars": {cfg.PILLARS[k]["name"]: v for k, v in result["pillars"].items()},
            "reviews_used": result["review_count"], "reviews_filtered": len(data["filtered"].get(slug, [])),
            "yearly_tuition_inr": o.get("annual_tuition_btech_inr"), "median_package_lpa": o.get("btech_median_salary_lpa"),
            "naac": o.get("naac_grade"), "nirf_band": o.get("nirf_engineering_band"),
            "top_themes": {c["title"]: c["label"] for c in themes},
        })
    return rows


def ask(question):
    """Return (answer text, status). status: ok | cached | offline | rejected."""
    question = " ".join(question.split())[:300]
    context = ask_context()
    source = json.dumps(context, ensure_ascii=False)
    key = _key(question.lower(), context)
    cache = v2data.ai_cache()
    if key in cache.get("ask", {}):
        return cache["ask"][key], "cached"
    if not ai.available():
        return None, "offline"
    answer = ai.generate(f"Data:\n{source}\n\nQuestion: {question}", ASK_SYSTEM)
    if not answer:
        return None, "offline"
    if not ai.numbers_are_grounded(answer, source + " " + question):
        return "That's not in our data yet.", "rejected"
    cache.setdefault("ask", {})[key] = answer.strip()
    v2data.save_ai_cache(cache)
    return answer.strip(), "ok"
