"""M0 design preview only: reads the FICTIONAL sample colleges from data/sample/preview.json.

Every item in that file is made up and has data_origin 'SAMPLE', so the pages
show a "Sample" tag. In milestone M2 these functions are replaced by MySQL
queries that return the same shapes, so the templates do not change.
"""
import json

from app import config

SAMPLE_FILE = config.PROJECT_ROOT / "data" / "sample" / "preview.json"


def _load():
    # Read the file on every request: it is tiny, and edits show up without a restart.
    return json.loads(SAMPLE_FILE.read_text(encoding="utf-8"))


def _add_key_median(college):
    """The Home card's headline figure is the latest reported median from Placement
    Reality, so the card and the college page can never disagree."""
    years = (college.get("placements") or {}).get("years", [])
    reported = [year for year in years if year.get("median_salary")]
    if reported:
        latest = reported[-1]
        college["key_median"] = {"value": latest["median_salary"], "academic_year": latest["academic_year"]}
    else:
        college["key_median"] = None
    return college


def all_colleges():
    return [_add_key_median(college) for college in _load()["colleges"]]


def featured_colleges():
    return [college for college in all_colleges() if college.get("is_featured")]


def get_college(slug):
    """The college with this URL slug, or None."""
    for college in all_colleges():
        if college["slug"] == slug:
            return college
    return None


def last_checked():
    return _load()["last_checked"]
