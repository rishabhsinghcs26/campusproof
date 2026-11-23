"""All settings and thresholds in one place, so they are easy to explain and change.

Secrets (passwords, API keys) are read from the .env file, never written here.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

# --- Database (values come from .env) ---------------------------------------
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "campusproof")

# --- Honesty thresholds (spec §6.6) -----------------------------------------
MIN_MENTIONS = 5          # fewer relevant mentions than this -> "Not enough data"
OLDER_THAN_YEARS = 4      # items older than this get an "Older" tag
QUOTE_MAX_WORDS = 25      # quotes are trimmed to about this many words

# --- Verdict tolerances (spec §6.2), used from milestone M3 ------------------
SUPPORTED_TOLERANCE = 0.05   # within ±5%  -> values match
PARTLY_TOLERANCE = 0.15      # 5–15% apart -> "close, but not the same"

# --- Student Voice topics (spec §6.5) ---------------------------------------
# "positive" / "negative" are the words shown next to the stance bar.
# For attendance, a positive stance means "lenient" and a negative one "strict".
TOPICS = {
    "PLACEMENTS":          {"name": "Placements",            "positive": "positive", "negative": "negative"},
    "ACADEMICS_FACULTY":   {"name": "Academics & faculty",   "positive": "positive", "negative": "negative"},
    "ATTENDANCE":          {"name": "Attendance",            "positive": "lenient",  "negative": "strict"},
    "HOSTEL":              {"name": "Hostel",                "positive": "positive", "negative": "negative"},
    "MESS_FOOD":           {"name": "Mess & food",           "positive": "positive", "negative": "negative"},
    "FEES_HIDDEN_COSTS":   {"name": "Fees & hidden costs",   "positive": "positive", "negative": "negative"},
    "CAMPUS_LIFE":         {"name": "Campus life",           "positive": "positive", "negative": "negative"},
    "INFRASTRUCTURE_LABS": {"name": "Infrastructure & labs", "positive": "positive", "negative": "negative"},
    "LOCATION_COMMUTE":    {"name": "Location & commute",    "positive": "positive", "negative": "negative"},
    "ADMINISTRATION":      {"name": "Administration",        "positive": "positive", "negative": "negative"},
}

# --- Verdicts (spec §6.2) ----------------------------------------------------
VERDICT_LABELS = {
    "SUPPORTED": "Supported",
    "PARTLY_SUPPORTED": "Partly supported",
    "CONFLICTING": "Conflicting",
    "UNVERIFIED": "Unverified",
}
CONFIDENCE_LABELS = {"HIGH": "High confidence", "MEDIUM": "Medium confidence", "LOW": "Low confidence"}

# --- Data origins (spec §5.2) ------------------------------------------------
# The Sources & Method page groups them into four kinds.
ORIGIN_KIND = {
    "OFFICIAL": "Official",
    "INSTITUTION": "Institution",
    "REDDIT_API": "Students",
    "YOUTUBE_API": "Students",
    "SURVEY": "Students",
    "COMMONS": "Photo",
    "USER": "You",
    "SAMPLE": "Sample",
}
