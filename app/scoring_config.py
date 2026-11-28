"""Every weight and threshold of the CampusProof Score, in one file.

The Method page reads this file and shows these exact numbers, so what we
explain to judges is always what the code really does. Change a number here
and both the scores and the Method page change together.
"""

# --- The 4 pillars and their default weights (must add up to 1.0) -----------
PILLARS = {
    "official": {"name": "Official data & claims", "weight": 0.25},
    "students": {"name": "Student reviews", "weight": 0.25},
    "alumni": {"name": "Alumni proof", "weight": 0.25},
    "infra": {"name": "Infrastructure & accreditation", "weight": 0.25},
}

# --- Pillar 1: official data & claims ----------------------------------------
P1_CLAIM_SHARE = 0.70          # claim accuracy part
P1_DISCLOSURE_SHARE = 0.30     # disclosure part
CLAIM_VERDICT_POINTS = {
    "matches": 100,
    "partly_matches": 60,
    "no_official_record": 40,   # also used for "Not directly comparable"
    "not_comparable": 40,
    "contradicts": 0,
}
CLAIM_MATCH_TOLERANCE = 0.05    # within ±5%  -> Matches
CLAIM_PARTLY_TOLERANCE = 0.15   # 5–15% apart -> Partly matches; more -> Contradicts
DISCLOSURE_ITEMS = {
    "nirf_data_public": "NIRF data is public",
    "median_disclosed": "Median salary disclosed",
    "fee_structure_public": "Fee structure is public",
    "naac_report_public": "NAAC report is public",
    "data_within_2_years": "Data is from the last 2 years",
}

# --- Pillar 2: student reviews -----------------------------------------------
ANSWER_POINTS = {"good": 100, "mixed": 50, "bad": 0}      # "Don't know" is ignored
PROMISE_POINTS = {"yes": 100, "partly": 50, "no": 0}
BAYES_M = 10                    # prior strength: acts like 10 "average" reviews
LOW_DETAIL_WEIGHT = 0.5         # a vague review counts half

# --- Pillar 3: alumni proof ----------------------------------------------------
ALUMNI_MIN_RECORDS = 3          # fewer -> "Not enough data"

# --- Pillar 4: infrastructure & accreditation ---------------------------------
P4_PARTS = {"naac": 0.40, "nirf": 0.20, "nba": 0.20, "student_infra": 0.20}
NAAC_POINTS = {"A++": 100, "A+": 90, "A": 80, "B++": 70, "B+": 60, "B": 50, "C": 40, "none": 0}
NIRF_POINTS = {"top_100": 100, "101-150": 80, "151-200": 65, "unranked": 40, "not_participating": 0}
STUDENT_INFRA_TOPICS = ["infrastructure", "hostel", "campus_life"]

# --- Tiers (by points only) and confidence (shown separately) -----------------
TIERS = [(80, "Tier 1"), (65, "Tier 2"), (50, "Tier 3"), (0, "Tier 4")]
CONFIDENCE_HIGH_REVIEWS = 30    # High = all 4 pillars + this many reviews
CONFIDENCE_MEDIUM_REVIEWS = 10  # Medium = 3 pillars or this many reviews
CONFIDENCE_MEDIUM_PILLARS = 3

# --- Find my fit -------------------------------------------------------------
FIT_FACTORS = {
    "official": "Placements & claims",
    "students": "Student experience",
    "alumni": "Alumni proof",
    "infra": "Infrastructure",
    "afford": "Affordability",
}
AFFORD_ZERO_AT = 1.5            # affordability falls to 0 at 1.5 × budget

# --- Survey topics (the 10 rows of the form's grid) ---------------------------
# key: (label shown on the site, words that identify the row in the form header)
TOPICS = {
    "placements": ("Placements", ["placement"]),
    "academics": ("Academics & faculty", ["academic", "faculty", "teach"]),
    "attendance": ("Attendance", ["attendance"]),
    "hostel": ("Hostel", ["hostel"]),
    "food": ("Mess & food", ["mess", "food"]),
    "fees": ("Fees & hidden costs", ["fee", "cost"]),
    "campus_life": ("Campus life", ["campus life", "clubs", "events", "culture"]),
    "infrastructure": ("Labs & infrastructure", ["lab", "infra"]),
    "location": ("Location & commute", ["location", "commute", "transport"]),
    "administration": ("Administration", ["admin", "management", "office"]),
    "internships": ("Internships", ["internship"]),
    "safety": ("Safety", ["safety", "security"]),
}

# --- Review flags (section 3.1a): we flag and explain, never silently delete ---
JUNK_MIN_CHARS = 15             # shorter than this with no grid answers = junk
DUPLICATE_SIMILARITY = 0.85     # difflib ratio at or above this = duplicate
DUPLICATE_MIN_CHARS = 20        # texts shorter than this are never compared
VAGUE_TEXT_CHARS = 40           # fallback: text shorter than this = low detail
FLAG_REASONS = {
    "junk": "Test entry",
    "too_short": "Too short",
    "duplicate": "Duplicate",
    "straight_line": "Same answer for every question",
    "team_test": "Team test entry",
    "low_detail": "Low detail (half weight)",
}
