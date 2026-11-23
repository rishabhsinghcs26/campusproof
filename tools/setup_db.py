"""Create the CampusProof database and load the schema and all seed data, in one command.

Usage (from the project folder):
    .venv\\Scripts\\python.exe tools\\setup_db.py           # first-time setup
    .venv\\Scripts\\python.exe tools\\setup_db.py --reset   # delete everything and rebuild

What it does:
    1. Reads the MySQL settings from .env (the password is never printed).
    2. Creates the database (utf8mb4, so ₹ and Hindi text work).
    3. Runs sql/schema.sql, then every sql/seed_*.sql file in name order.
    4. Prints how many rows each table now has.
"""
import argparse
import re
import sys
from pathlib import Path

# Let this script import the `app` package from the project folder.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import mysql.connector  # noqa: E402

from app import config, db  # noqa: E402

SQL_DIR = PROJECT_ROOT / "sql"


def split_sql_statements(sql_text):
    """Split a .sql file into single statements at each ';' that is not inside quotes.

    We do this ourselves so the behaviour is easy to read and never depends on
    connector versions. Anything after '--' (outside quotes) is a comment and is skipped.
    """
    statements, current, in_quote = [], [], False
    for line in sql_text.splitlines():
        for position, char in enumerate(line):
            if not in_quote and line.startswith("--", position):
                break                        # rest of this line is a comment
            if char == "'":
                in_quote = not in_quote      # '' inside a string toggles twice: still inside
            if char == ";" and not in_quote:
                statement = "".join(current).strip()
                if statement:
                    statements.append(statement)
                current = []
            else:
                current.append(char)
        current.append("\n")
    leftover = "".join(current).strip()
    if leftover:
        statements.append(leftover)
    return statements


def run_sql_file(cursor, path):
    statements = split_sql_statements(path.read_text(encoding="utf-8"))
    for statement in statements:
        cursor.execute(statement)
    print(f"  ran {path.name} ({len(statements)} statements)")


def main():
    parser = argparse.ArgumentParser(description="Create and fill the CampusProof database.")
    parser.add_argument("--reset", action="store_true",
                        help="drop the database first (deletes all data in it)")
    args = parser.parse_args()

    # A database name cannot be passed as a query parameter, so we only allow
    # letters, digits and underscores before putting it into the SQL text.
    if not re.fullmatch(r"[A-Za-z0-9_]+", config.DB_NAME):
        sys.exit("DB_NAME in .env may only contain letters, digits and underscores.")
    if not config.DB_PASSWORD:
        print("Note: DB_PASSWORD in .env is empty. Fill it in if your MySQL user has a password.")

    print(f"Connecting to MySQL at {config.DB_HOST}:{config.DB_PORT} as '{config.DB_USER}'...")
    try:
        connection = db.connect(use_database=False)
    except mysql.connector.Error as error:
        sys.exit(f"Could not connect to MySQL: {error.msg}\n"
                 "Check that MySQL is running and that DB_USER / DB_PASSWORD in .env are right.")

    cursor = connection.cursor()
    name = config.DB_NAME

    if args.reset:
        cursor.execute(f"DROP DATABASE IF EXISTS `{name}`")
        print(f"Dropped database '{name}'.")
    else:
        cursor.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = %s", (name,))
        (existing_tables,) = cursor.fetchone()
        if existing_tables:
            print(f"Database '{name}' already has {existing_tables} tables. Nothing changed.")
            print("To rebuild it from scratch (deletes its data), run:  tools\\setup_db.py --reset")
            connection.close()
            return

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{name}` "
                   "CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci")
    cursor.execute(f"USE `{name}`")
    print(f"Using database '{name}'.")

    run_sql_file(cursor, SQL_DIR / "schema.sql")
    for seed_file in sorted(SQL_DIR.glob("seed_*.sql")):
        run_sql_file(cursor, seed_file)
    connection.commit()

    print("\nRows per table:")
    cursor.execute("SELECT table_name FROM information_schema.tables "
                   "WHERE table_schema = %s ORDER BY table_name", (name,))
    for (table,) in cursor.fetchall():
        cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
        print(f"  {table:<16} {cursor.fetchone()[0]}")

    connection.close()
    print("\nDone. The database is ready.")


if __name__ == "__main__":
    main()
