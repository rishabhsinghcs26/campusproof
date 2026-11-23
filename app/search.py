"""Home search: match colleges by name or place, and spot text that looks like a claim."""
import re

# A number with LPA / lakh / crore / %, or a ₹ sign followed by a number.
CLAIM_NUMBER = re.compile(r"₹\s*\d|\d+(\.\d+)?\s*(lpa|lakh|lac|cr|crore|%)", re.IGNORECASE)
# Words that usually mean someone is quoting a placement or salary claim.
CLAIM_WORDS = ("highest", "average", "median", "package", "placement", "placed", "salary", "ctc", "recruiter")


def looks_like_claim(text):
    """True for text like 'highest package 50 LPA' (spec §10, S1)."""
    lowered = text.lower()
    return bool(CLAIM_NUMBER.search(text)) or any(word in lowered for word in CLAIM_WORDS)


def match_colleges(query, colleges, limit=5):
    """Colleges whose name, city or state contain every word the user typed."""
    words = query.lower().split()
    if not words:
        return []
    matches = []
    for college in colleges:
        searchable = f"{college['name']} {college['city']} {college['state']}".lower()
        if all(word in searchable for word in words):
            matches.append(college)
    return matches[:limit]
