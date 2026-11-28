"""Read our Google Form export and turn it into clean, privacy-safe responses.

Steps (V2 section 3.1 and 3.1a):
  1. Read the CSV or Excel file.
  2. Match each column header to one of our fields (printed so Rishabh can check).
     The NAME column is never read into memory as a field: it is dropped.
  3. Keep only rows where consent is ticked.
  4. Normalise typed college names using the aliases in data/colleges.json.
     Unknown names go to a "needs review" list and are never guessed.
  5. Flag test/junk, duplicates, straight-lining and team test entries.
     Flagged rows are kept aside with a reason, never silently deleted.
"""
import csv
import difflib
import re
from pathlib import Path

from app import scoring_config as cfg

# Which form header belongs to which field. A header matches when it contains
# every word in one of the listed groups (all lowercase). First match wins.
FIELD_RULES = [
    ("timestamp", [["timestamp"]]),
    ("email", [["email"]]),
    ("consent", [["consent"], ["i agree"], ["agree"]]),
    ("college", [["college"], ["university"], ["institute"]]),
    ("promise_true", [["promise", "true"], ["promise", "kept"], ["did it come"], ["turn out true"]]),
    ("promise_text", [["promise"], ["told", "admission"]]),
    ("placements_match", [["placement", "match"], ["placement", "claim"], ["placement", "advertis"]]),
    ("opportunities", [["opportunit"]]),
    ("internship_source", [["internship", "so far"], ["done an internship"], ["internship", "where"], ["internship", "how"], ["internship", "got"], ["internship", "through"]]),
    ("internship_other", [["internship"]]),
    ("extra_costs", [["extra"], ["hidden"]]),
    ("cost_vs_told", [["cost"], ["fee"]]),
    ("know", [["should know"], ["one thing"], ["new student"]]),
    ("course", [["course"], ["program"], ["branch"], ["degree"]]),
    ("year", [["year"], ["describes you"], ["semester"]]),
    ("name", [["name"]]),
]
# Free-text fields that are shown as reviews and checked for junk/duplicates.
TEXT_FIELDS = ["know", "promise_text", "extra_costs"]
# Multiple-choice answers kept as they are (not review text).
CHOICE_FIELDS = ["placements_match", "cost_vs_told"]

GRID_HEADER = re.compile(r"\[(.+?)\]\s*$")
# Clearly a test entry, wherever it appears.
TEST_WORDS = re.compile(r"^\W*(test(ing)?|asdf\w*|qwer\w*|lorem.*)\W*$", re.I)
# Just means "nothing to add": junk only if the whole response is empty otherwise.
EMPTY_WORDS = re.compile(r"^\W*(abc|xyz|hello|hi|na|n/?a|none|nil|nothing|no|\.+|-+)\W*$", re.I)


# ---------- 1. Reading the file ------------------------------------------------
def read_rows(path):
    """Return (headers, rows) from a .csv or .xlsx file. Rows are lists of strings."""
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        sheet = load_workbook(path, read_only=True, data_only=True).active
        table = [["" if cell is None else str(cell).strip() for cell in row] for row in sheet.iter_rows(values_only=True)]
    else:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            table = [[cell.strip() for cell in row] for row in csv.reader(handle)]
    table = [row for row in table if any(row)]
    return table[0], table[1:]


# ---------- 2. Matching headers to fields --------------------------------------
def topic_for(label):
    """'Labs & infrastructure' -> 'infrastructure' (None if no topic matches)."""
    lowered = label.lower()
    for key, (_name, words) in cfg.TOPICS.items():
        if any(word in lowered for word in words):
            return key
    return None


def map_columns(headers, overrides=None):
    """Return {column index: field}. Grid columns become 'grid:<topic>'."""
    overrides = overrides or {}
    mapping, used = {}, set()
    for index, header in enumerate(headers):
        if header in overrides:
            mapping[index] = overrides[header]
            continue
        grid = GRID_HEADER.search(header)
        if grid:
            topic = topic_for(grid.group(1))
            mapping[index] = f"grid:{topic}" if topic else f"grid_unknown:{grid.group(1)}"
            continue
        lowered = header.lower()
        for field, groups in FIELD_RULES:
            if field in used and field not in ("name", "email"):
                continue
            if any(all(word in lowered for word in group) for group in groups):
                mapping[index] = field
                used.add(field)
                break
        else:
            mapping[index] = "unmapped"
    return mapping


# ---------- 3–4. Consent and college names --------------------------------------
def consent_given(value):
    lowered = value.lower()
    return bool(lowered) and not lowered.startswith(("no", "don", "i do not")) and lowered not in ("false", "0")


def simplify(name):
    """'G.L.A. Univ,' -> 'gla univ' (lowercase, no punctuation, single spaces)."""
    return " ".join(re.sub(r"[^a-z0-9 ]", "", name.lower().replace("-", " ")).split())


def match_college(raw_name, colleges):
    """Slug of the college whose name or alias equals the simplified typed name, else None."""
    wanted = simplify(raw_name)
    if not wanted:
        return None
    for college in colleges:
        names = [college["name"], *college.get("aliases", [])]
        if wanted in {simplify(name) for name in names}:
            return college["slug"]
    return None


# ---------- Answer normalising ---------------------------------------------------
def grid_answer(value):
    lowered = value.lower()
    if lowered.startswith("good"):
        return "good"
    if lowered.startswith("mixed"):
        return "mixed"
    if lowered.startswith(("bad", "poor")):
        return "bad"
    return None      # "Don't know", blank, anything else: ignored


def yes_partly_no(value):
    lowered = value.lower()
    if lowered.startswith(("partly", "partial", "somewhat", "some")):
        return "partly"
    if lowered.startswith("yes"):
        return "yes"
    if lowered.startswith("no") and not lowered.startswith(("not sure", "not applicable")):
        return "no"
    return None


def internship_bucket(value):
    lowered = value.lower()
    if not lowered:
        return None
    if "college" in lowered or "tnp" in lowered or "placement cell" in lowered or "university" in lowered:
        return "through_college"
    if "own" in lowered or "myself" in lowered or "linkedin" in lowered or "internshala" in lowered or "self" in lowered:
        return "on_own"
    if "not yet" in lowered or lowered.startswith("no"):
        return "not_yet"
    return None


# ---------- 5. Flags ------------------------------------------------------------
def looks_like_junk(text):
    """'test', 'asdf', 'hjkhjk' and similar keyboard mashes."""
    if not text:
        return False
    if TEST_WORDS.match(text) or EMPTY_WORDS.match(text):
        return True
    letters = re.sub(r"[^a-z]", "", text.lower())
    vowels = sum(letters.count(v) for v in "aeiou")
    return len(letters) >= 6 and " " not in text.strip() and vowels / len(letters) < 0.15


def flag_responses(responses, team_test_ids=()):
    """Set response['flags'] (list) and response['excluded_reason'] (or None), in form order."""
    kept_texts = []      # texts of earlier, non-excluded responses (for duplicates)
    for response in responses:
        text = response["all_text"]
        grid_values = [v for v in response["grid"].values() if v]
        flags, reason = [], None

        if response["id"] in team_test_ids:
            reason = "team_test"
        elif TEST_WORDS.match(response["know"] or "") or (looks_like_junk(text) and not grid_values):
            reason = "junk"
        elif len(text) < cfg.JUNK_MIN_CHARS and not grid_values:
            reason = "too_short"
        elif len(text) >= cfg.DUPLICATE_MIN_CHARS and any(
            difflib.SequenceMatcher(None, text.lower(), earlier).ratio() >= cfg.DUPLICATE_SIMILARITY
            for earlier in kept_texts
        ):
            reason = "duplicate"
        elif (len(grid_values) >= 10 and len(set(grid_values)) == 1 and grid_values[0] in ("good", "bad")
              and len(text) < cfg.VAGUE_TEXT_CHARS):
            reason = "straight_line"

        if reason:
            flags.append(reason)
        elif len(text) >= cfg.DUPLICATE_MIN_CHARS:
            kept_texts.append(text.lower())
        response["flags"] = flags
        response["excluded_reason"] = reason
    return responses


# ---------- The whole import ------------------------------------------------------
def build_responses(headers, rows, colleges, column_overrides=None, team_test=None):
    """Return a dict with the clean responses, the column map and the review lists.

    team_test: {"ids": ["R3"], "timestamps": ["11/27/2026 10:02:11"]} from review_overrides.json.
    """
    team_test = team_test or {}
    mapping = map_columns(headers, column_overrides)
    responses, needs_review, skipped_no_consent = [], {}, 0
    test_ids = set(team_test.get("ids", []))
    test_stamps = set(team_test.get("timestamps", []))

    for row_number, row in enumerate(rows, start=2):        # row 1 is the header row
        values = {}
        grid = {}
        for index, field in mapping.items():
            if field in ("name", "email", "unmapped") or field.startswith("grid_unknown"):
                continue                                     # names and emails are never kept
            cell = row[index] if index < len(row) else ""
            if field.startswith("grid:"):
                grid[field[5:]] = grid_answer(cell)
            else:
                values[field] = cell

        response_id = f"R{row_number}"
        if values.get("timestamp") in test_stamps:
            test_ids.add(response_id)
        if "consent" in values and not consent_given(values["consent"]):
            skipped_no_consent += 1
            continue

        raw_college = values.get("college", "")
        slug = match_college(raw_college, colleges)
        if not slug:
            key = raw_college.strip() or "(blank)"
            needs_review[key] = needs_review.get(key, 0) + 1
            continue

        texts = {field: values.get(field, "") for field in TEXT_FIELDS + CHOICE_FIELDS}
        responses.append({
            "id": response_id,
            "college": slug,
            "year": values.get("year", ""),
            "course": values.get("course", ""),
            "grid": grid,
            "promise_true": yes_partly_no(values.get("promise_true", "")),
            "internship": internship_bucket(values.get("internship_source", "")),
            **texts,
            "all_text": " ".join(texts[f] for f in TEXT_FIELDS if texts[f]).strip(),
        })

    flag_responses(responses, test_ids)
    return {
        "columns": {headers[i]: field for i, field in mapping.items()},
        "responses": responses,
        "needs_review": needs_review,
        "skipped_no_consent": skipped_no_consent,
        "total_rows": len(rows),
    }
