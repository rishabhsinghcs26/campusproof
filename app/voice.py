"""Student Voice rules (spec §6.5–6.6): thresholds, headlines and 'Older' tags.

These are plain rules, not AI. The same input always gives the same output,
so every number on the page can be explained.
"""
from datetime import date

from app import config


def has_enough_data(mentions):
    """Below MIN_MENTIONS we show "Not enough data" instead of a summary."""
    return mentions >= config.MIN_MENTIONS


def is_older(year, today=None):
    """True if the item is more than OLDER_THAN_YEARS old (it gets an "Older" tag)."""
    today = today or date.today()
    return year is not None and today.year - year > config.OLDER_THAN_YEARS


def trim_quote(text, max_words=None):
    """Keep quotes short (about 25 words); add an ellipsis if we cut it."""
    max_words = max_words or config.QUOTE_MAX_WORDS
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]) + "…"


def stance_words(topic):
    """The words shown for a topic's stances, e.g. attendance: lenient / strict."""
    info = config.TOPICS[topic]
    return {"positive": info["positive"], "mixed": "mixed", "negative": info["negative"]}


def headline(row):
    """'14 of 19 strict' when one clear stance holds at least half of all mentions.

    Returns None when views are split (or mostly "mixed"); the page then says
    "Mixed views". We never invent a score: these are plain counts.
    """
    words = stance_words(row["topic"])
    counts = {"positive": row["positive"], "negative": row["negative"], "mixed": row["mixed"]}
    top_stance = max(counts, key=counts.get)
    top_count = counts[top_stance]
    if top_stance == "mixed" or top_count * 2 < row["mentions"]:
        return None
    return {"count": top_count, "total": row["mentions"], "word": words[top_stance]}


def prepare_topic(row, today=None):
    """Add everything the topic_row template needs to one topic's counts."""
    quotes = []
    for quote in row.get("quotes", []):
        quotes.append({
            **quote,
            "excerpt": trim_quote(quote["excerpt"]),
            "is_older": is_older(quote.get("year"), today),
            "stance_word": stance_words(row["topic"])[quote["stance"]],
        })
    return {
        **row,
        "name": config.TOPICS[row["topic"]]["name"],
        "words": stance_words(row["topic"]),
        "enough_data": has_enough_data(row["mentions"]),
        "headline": headline(row) if has_enough_data(row["mentions"]) else None,
        "quotes": quotes,
    }


def totals(topics):
    """Section summary: total mentions and the year range across all topics."""
    years = [y for t in topics for y in (t.get("year_min"), t.get("year_max")) if y]
    return {
        "mentions": sum(t["mentions"] for t in topics),
        "year_min": min(years) if years else None,
        "year_max": max(years) if years else None,
    }
