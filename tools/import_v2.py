"""Load data/colleges.json and the cleaned survey into MySQL (V2 section 3.3).

Usage:  .venv\\Scripts\\python.exe tools\\import_v2.py
Creates (if missing) the tables college_v2, reviews and alumni_records, empties
them and reloads them. Existing M0 tables are not touched. SQL is hand-written
and every value is passed as a parameter (%s), never pasted into the SQL.
No names or emails exist in the data, so none can reach the database.
"""
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app import db, v2data  # noqa: E402

TABLES = [
    """CREATE TABLE IF NOT EXISTS college_v2 (
        slug VARCHAR(80) PRIMARY KEY,
        name VARCHAR(200) NOT NULL,
        city VARCHAR(120),
        official_json JSON,
        claims_json JSON,
        sources_json JSON
    ) CHARACTER SET utf8mb4""",
    """CREATE TABLE IF NOT EXISTS reviews (
        response_id VARCHAR(20) PRIMARY KEY,
        college_slug VARCHAR(80) NOT NULL,
        study_year VARCHAR(60),
        course VARCHAR(120),
        grid_json JSON,
        promise_true VARCHAR(10),
        internship VARCHAR(20),
        know_text TEXT,
        promise_text TEXT,
        extra_costs TEXT,
        excluded_reason VARCHAR(30),
        FOREIGN KEY (college_slug) REFERENCES college_v2(slug)
    ) CHARACTER SET utf8mb4""",
    """CREATE TABLE IF NOT EXISTS alumni_records (
        id INT AUTO_INCREMENT PRIMARY KEY,
        college_slug VARCHAR(80) NOT NULL,
        grad_year INT, branch VARCHAR(60), role VARCHAR(120), company VARCHAR(120),
        package_lpa DECIMAL(6,2), verified_via VARCHAR(120), verified_on DATE,
        FOREIGN KEY (college_slug) REFERENCES college_v2(slug)
    ) CHARACTER SET utf8mb4""",
]


def main():
    colleges = v2data._read_json(v2data.COLLEGES_FILE, [])
    survey = v2data._read_json(v2data.SURVEY_FILE, {"responses": []})
    connection = db.connect()
    try:
        cursor = connection.cursor()
        for statement in TABLES:
            cursor.execute(statement)
        for table in ("alumni_records", "reviews", "college_v2"):     # children first
            cursor.execute(f"DELETE FROM {table}")
        for c in colleges:
            cursor.execute(
                "INSERT INTO college_v2 (slug, name, city, official_json, claims_json, sources_json) VALUES (%s, %s, %s, %s, %s, %s)",
                (c["slug"], c["name"], c.get("city"), json.dumps(c.get("official", {})),
                 json.dumps(c.get("claims", [])), json.dumps(c.get("sources", {}))),
            )
            for a in c.get("alumni", []):
                cursor.execute(
                    "INSERT INTO alumni_records (college_slug, grad_year, branch, role, company, package_lpa, verified_via, verified_on) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                    (c["slug"], a.get("grad_year"), a.get("branch"), a.get("role"), a.get("company"),
                     a.get("package_lpa"), a.get("verified_via"), a.get("verified_on")),
                )
        for r in survey["responses"]:
            cursor.execute(
                "INSERT INTO reviews (response_id, college_slug, study_year, course, grid_json, promise_true, internship, "
                "know_text, promise_text, extra_costs, excluded_reason) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                (r["id"], r["college"], r.get("year"), r.get("course"), json.dumps(r["grid"]), r.get("promise_true"),
                 r.get("internship"), r.get("know"), r.get("promise_text"), r.get("extra_costs"), r.get("excluded_reason")),
            )
        connection.commit()
        print(f"Loaded {len(colleges)} colleges, {len(survey['responses'])} survey responses into MySQL.")
    finally:
        connection.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
