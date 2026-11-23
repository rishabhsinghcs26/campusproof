"""Turn raw stored values into the text people read.

The database stores plain numbers (rupees per year, counts) and years like '2023-24'.
Every conversion to "₹6.2 LPA", "2023–24" or "24 Nov 2026" happens here and
nowhere else, so a formatting rule only ever needs changing in one place.
"""
from datetime import date


def _short_number(value):
    """6.20 -> '6.2', 1.65 -> '1.65', 0.98 -> '0.98', 50.0 -> '50'.

    Keeps up to two decimals so a figure is never rounded into a different
    number (₹98,000 must not become "₹1 L"). Trailing zeros are dropped.
    """
    return f"{value:.2f}".rstrip("0").rstrip(".")


def lpa(rupees_per_year):
    """620000 -> '₹6.2 LPA' (lakh per annum, how Indian salaries are quoted)."""
    if rupees_per_year is None:
        return "—"
    #   is a non-breaking space, so "₹6.2 LPA" never splits across two lines.
    return f"₹{_short_number(float(rupees_per_year) / 100_000)} LPA"


def lakh(rupees):
    """190000 -> '₹1.9 L'."""
    if rupees is None:
        return "—"
    return f"₹{_short_number(float(rupees) / 100_000)} L"


def academic_year(text):
    """'2023-24' -> '2023–24' (typographic en dash)."""
    return text.replace("-", "–") if text else ""


def percent(part, whole):
    """412, 780 -> '53%'. Returns '—' if the denominator is missing or zero."""
    if not part or not whole:
        return "—"
    return f"{round(100 * part / whole)}%"


def share(part, whole):
    """412, 780 -> 52.8 (a number for bar widths, not for display)."""
    if not part or not whole:
        return 0
    return round(100 * part / whole, 1)


def long_date(iso_text):
    """'2026-11-24' -> '24 Nov 2026'."""
    if not iso_text:
        return ""
    day = date.fromisoformat(str(iso_text))
    return f"{day.day} {day.strftime('%b %Y')}"


def year_range(first, last):
    """2021, 2025 -> '2021–2025'; 2024, 2024 -> '2024'."""
    if not first:
        return ""
    if not last or first == last:
        return str(first)
    return f"{first}–{last}"


def shared_origin(items):
    """The data_origin that every item shares (e.g. 'SAMPLE'), or '' if they differ.

    Used for decision R6: when all items in a section share an origin, the section
    shows one tag; when they differ, each item shows its own.
    """
    origins = {item.get("data_origin") for item in items}
    return origins.pop() if len(origins) == 1 else ""


def register_filters(jinja_env):
    """Make the helpers above usable in templates, e.g. {{ value | lpa }}."""
    jinja_env.filters.update({
        "lpa": lpa,
        "lakh": lakh,
        "ay": academic_year,
        "long_date": long_date,
    })
    jinja_env.globals.update({
        "percent": percent,
        "share": share,
        "year_range": year_range,
        "shared_origin": shared_origin,
    })
