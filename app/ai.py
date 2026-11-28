"""Gemini helpers. AI only labels text and writes summaries from our data.

It never sets a score and never counts anything: counts are done in Python.
Every answer is cached in data/survey/ai_cache.json, so the demo works offline
once things have been run once, and the same question is never paid for twice.
If the key is missing or Gemini fails, every function returns None and the
site falls back to plain rules.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

from app import config  # noqa: F401  (loads .env)

# gemini-2.5-flash was retired for new keys (404), so we pin a current model.
# Set GEMINI_MODEL in .env to switch without touching code.
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def available():
    return bool(os.getenv("GEMINI_API_KEY"))


def generate(prompt, system="", want_json=False, timeout=40):
    """Send one prompt to Gemini; return the text answer, or None on any problem."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2}}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    if want_json:
        body["generationConfig"]["responseMimeType"] = "application/json"
    request = urllib.request.Request(
        URL.format(model=MODEL), data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": key},   # key in a header, never in the URL
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except urllib.error.HTTPError as error:
        # Show Google's reason (never the key), so a failure is easy to fix.
        try:
            reason = json.loads(error.read().decode("utf-8"))["error"]["message"]
        except (ValueError, KeyError):
            reason = error.reason
        print(f"Gemini error {error.code} ({MODEL}): {str(reason)[:200]}", file=sys.stderr)
        return None
    except (urllib.error.URLError, KeyError, IndexError, TimeoutError, json.JSONDecodeError, OSError) as error:
        print(f"Gemini unavailable ({MODEL}): {type(error).__name__}", file=sys.stderr)
        return None


def parse_json(text):
    if not text:
        return None
    text = re.sub(r"^```(json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


# ---------- Review labels: detail + topic + stance + issue ---------------------
LABEL_SYSTEM = """You label short student reviews of Indian colleges. Use only the text given.
For each review return: id; detail (0 = vague, no specific experience; 1 = some detail;
2 = specific experience with facts); topic (one of: {topics}); stance (good, mixed or bad);
issue (2-4 plain lowercase words naming the main point, e.g. "exam fees unclear",
"hostel food quality", "strict attendance"); confusing (true if the student says something
was unclear, not explained or confusing); reason (under 8 words, why that detail rating).
A negative review is not vague because it is negative. Return a JSON list only."""


def label_reviews(reviews, topics):
    """reviews: [{"id", "text"}] (about 20 at a time). Returns {id: labels} or None."""
    prompt = "Reviews:\n" + json.dumps(reviews, ensure_ascii=False)
    answer = parse_json(generate(prompt, LABEL_SYSTEM.format(topics=", ".join(topics)), want_json=True))
    if not isinstance(answer, list):
        return None
    labels = {}
    for item in answer:
        if not isinstance(item, dict) or "id" not in item:
            continue
        detail = item.get("detail")
        labels[str(item["id"])] = {
            "detail": detail if detail in (0, 1, 2) else 1,
            "topic": str(item.get("topic", ""))[:40],
            "stance": item.get("stance") if item.get("stance") in ("good", "mixed", "bad") else "mixed",
            "issue": str(item.get("issue", "")).lower()[:60],
            "confusing": bool(item.get("confusing")),
            "reason": str(item.get("reason", ""))[:80],
        }
    return labels


# ---------- Grounded text: summary and Ask -----------------------------------------
NUMBER = re.compile(r"\d+(?:\.\d+)?")


def numbers_are_grounded(answer, source_text):
    """Every number in the answer must already appear in the data we sent."""
    allowed = set(NUMBER.findall(source_text))
    return all(n in allowed for n in NUMBER.findall(answer))
