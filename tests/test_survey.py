"""Tests for the survey import (all rows here are made up for the test)."""
from app import survey

COLLEGES = [{"slug": "northfield", "name": "Northfield Institute", "aliases": ["nit north", "northfield"]}]
GRID = ["Placements", "Academics & faculty", "Attendance", "Hostel", "Mess & food",
        "Fees & hidden costs", "Campus life", "Labs & infrastructure", "Location & commute", "Administration"]
HEADERS = (["Timestamp", "Your name (optional)", "Which college do you study at?", "Which year are you in?",
            "Course", "I consent to my answers being used"]
           + [f"How would you rate these? [{row}]" for row in GRID]
           + ["Did the admission promise come true?", "One thing every new student should know"])


def row(name="Asha", college="Northfield", consent="Yes", grid=None, promise="Yes", know="Labs are open till 8 pm and the TnP cell is active."):
    grid = grid or ["Good", "Mixed", "Bad", "Good", "Mixed", "Good", "Good", "Mixed", "Bad", "Mixed"]
    return ["2026/11/27 10:00:00", name, college, "2nd year", "B.Tech CSE", consent, *grid, promise, know]


def run(rows, **kw):
    return survey.build_responses(HEADERS, rows, COLLEGES, **kw)


def test_names_are_dropped_and_columns_mapped():
    result = run([row()])
    assert "name" in result["columns"].values()
    response = result["responses"][0]
    assert "Asha" not in str(response)
    assert response["grid"]["placements"] == "good" and response["grid"]["infrastructure"] == "mixed"
    assert response["promise_true"] == "yes"


def test_consent_and_unknown_colleges():
    result = run([row(consent="No"), row(college="Unknown College"), row(college="N.I.T. North")])
    assert result["skipped_no_consent"] == 1
    assert result["needs_review"] == {"Unknown College": 1}
    assert result["responses"][0]["college"] == "northfield"


def test_flags():
    result = run([
        row(),                                             # R2 kept
        row(know="Labs are open till 8 pm and the TnP cell is active!"),   # R3 duplicate
        row(know="test"),                                  # R4 junk
        row(grid=["Bad"] * 10, know="bad"),                # R5 straight-lining
        row(grid=["Bad"] * 10, know="Hostel water supply stops after 10 pm and the warden ignores complaints."),  # R6 detailed negative: kept
        row(know="Sports ground is big but the gym closes early on weekends."),  # R7 team test
    ], team_test={"ids": ["R7"]})
    reasons = {r["id"]: r["excluded_reason"] for r in result["responses"]}
    assert reasons == {"R2": None, "R3": "duplicate", "R4": "junk", "R5": "straight_line", "R6": None, "R7": "team_test"}


def test_na_with_grid_answers_is_kept():
    # "NA" in one optional box is not junk when the student answered the grid.
    result = run([row(know="NA")])
    assert result["responses"][0]["excluded_reason"] is None
