"""Student insights (V2 section 3.1b): AI gives each review a short issue label,
Python groups the labels and does all the counting.
"""
import re
from collections import Counter

from app import scoring_config as cfg

# Simple synonym merge so "mess food" and "hostel food quality" land together.
SYNONYMS = {
    "mess": "food", "canteen": "food", "faculty": "teachers", "professors": "teachers",
    "fees": "fee", "charges": "fee", "costs": "fee", "cost": "fee", "exams": "exam",
    "placements": "placement", "labs": "lab", "rooms": "room", "classes": "class",
    "not clear": "unclear", "not explained": "unclear", "confusing": "unclear",
}
STOP = {"the", "a", "an", "of", "and", "is", "are", "very", "too", "in", "for", "to", "on"}
CONFUSION_WORDS = ("unclear", "confus", "not explained", "hidden", "unknown", "no clarity")


def normalise_label(label):
    text = re.sub(r"[^a-z ]", " ", (label or "").lower())
    for phrase, replacement in SYNONYMS.items():
        if " " in phrase:
            text = text.replace(phrase, replacement)
    words = [SYNONYMS.get(w, w) for w in text.split() if w not in STOP]
    return " ".join(words)


def short_quote(text, max_words=25):
    words = (text or "").split()
    return " ".join(words[:max_words]) + ("…" if len(words) > max_words else "")


def labelled(responses, tags):
    """[(response, tag with normalised 'key')] for responses Gemini has labelled."""
    out = []
    for r in responses:
        tag = tags.get(r["id"])
        if tag and tag.get("issue"):
            out.append((r, {**tag, "key": normalise_label(tag["issue"])}))
    return out


def matching_quote(response, issue):
    """The student's answer (of their text answers) that shares the most words with the issue."""
    issue_words = set(normalise_label(issue).split())
    answers = [t for t in (response.get("know"), response.get("promise_text"), response.get("extra_costs")) if t and len(t) > 3]
    if not answers:
        return None
    best_answer = max(answers, key=lambda t: (len(issue_words & set(normalise_label(t).split())), len(t)))
    return short_quote(best_answer)


def best(items, wanted):
    """Most common TOPIC among items passing `wanted` (Gemini's issue wording varies too much
    to count exact labels), with its count, the clearest issue label and a matching quote."""
    counts = Counter(tag["topic"] for _r, tag in items if wanted(tag) and tag.get("topic"))
    if not counts:
        return None
    topic, count = counts.most_common(1)[0]
    examples = [(r, tag) for r, tag in items if tag.get("topic") == topic and wanted(tag)]
    response, tag = max(examples, key=lambda e: (e[1].get("detail", 1), len(e[0]["all_text"])))
    return {"label": topic, "issue": tag["issue"], "count": count, "quote": matching_quote(response, tag["issue"])}


def college_cards(responses, tags, detail):
    """The four cards: most common problem, biggest strength, what confuses most, most unique issue."""
    total = len(responses)
    items = labelled(responses, tags)

    def card(title, found, singular=False):
        if not found:
            return {"title": title, "label": None}
        count_text = "one student reported" if singular else f"{found['count']} of {total} students"
        return {"title": title, "label": found["label"], "issue": found.get("issue"),
                "count_text": count_text, "quote": found["quote"]}

    if items:
        problem = best(items, lambda t: t["stance"] in ("bad", "mixed"))
        strength = best(items, lambda t: t["stance"] == "good")
        confusing = best(items, lambda t: t.get("confusing") or any(w in t["key"] for w in CONFUSION_WORDS))
        counts = Counter(t["key"] for _r, t in items)
        unique = [(r, t) for r, t in items if counts[t["key"]] == 1 and detail.get(r["id"]) == 2]
        unique_found = None
        if unique:
            r, t = unique[0]
            unique_found = {"label": t["issue"], "count": 1, "quote": matching_quote(r, t["issue"])}
        return [card("Most common problem", problem), card("Biggest strength", strength),
                card("What confuses students most", confusing), card("Most unique issue", unique_found, singular=True)]

    # No AI labels yet: use the survey grid, counted in Python.
    grid = Counter()
    good = Counter()
    for r in responses:
        for topic, answer in r["grid"].items():
            if answer == "bad":
                grid[topic] += 1
            elif answer == "good":
                good[topic] += 1
    cards = []
    for title, counter, word in (("Most common problem", grid, "bad"), ("Biggest strength", good, "good")):
        if counter:
            topic, count = counter.most_common(1)[0]
            cards.append({"title": title, "label": cfg.TOPICS[topic][0] if topic in cfg.TOPICS else topic,
                          "count_text": f"{count} of {total} students rated it {word}", "quote": None})
        else:
            cards.append({"title": title, "label": None})
    cards += [{"title": "What confuses students most", "label": None}, {"title": "Most unique issue", "label": None}]
    return cards


def dashboard(colleges, kept, filtered, tags):
    """Numbers for the Insights page, across all colleges."""
    issue_counts, per_college, confusion = Counter(), {}, Counter()
    for college in colleges:
        slug = college["slug"]
        items = labelled(kept.get(slug, []), tags)
        # Count by topic: Gemini words each issue differently, but its topic is one of a fixed list.
        counter = Counter(t["topic"] for _r, t in items if t["stance"] in ("bad", "mixed") and t.get("topic"))
        per_college[slug] = counter
        issue_counts.update(counter)
        confusion.update(t["topic"] for _r, t in items
                         if t.get("topic") and (t.get("confusing") or any(w in t["key"] for w in CONFUSION_WORDS)))
    top = issue_counts.most_common(8)
    top5 = [key for key, _n in top[:5]]
    peak = max([per_college[c["slug"]][k] for c in colleges for k in top5] or [1]) or 1
    grid = [{"issue": key, "cells": [{"count": per_college[c["slug"]][key],
                                      "level": round(per_college[c["slug"]][key] / peak, 2)} for c in colleges]}
            for key in top5]
    used = [{"name": c["name"], "used": len(kept.get(c["slug"], [])), "filtered": len(filtered.get(c["slug"], []))}
            for c in colleges]
    return {
        "top": top, "top_max": top[0][1] if top else 1, "grid": grid, "used": used,
        "confused": confusion.most_common(1)[0] if confusion else None,
        "has_labels": bool(issue_counts),
    }
