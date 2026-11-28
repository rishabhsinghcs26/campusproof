# CampusProof AI

**For any college claim: what the college says, what official data shows, and what students actually report, each with a source and a year.**

Team ERROR 404 · GLA University · HIMOVATION 2026 Solve-a-Thon (SRHU, 27–28 Nov 2026)

> Status: milestone **M0** (setup + design preview). The pages show **fictional sample colleges**, every one tagged "Sample". Real NIRF data arrives in M1/M2. See `PROGRESS.md`.

| Home | College page |
|---|---|
| ![Home](docs/screenshots/home-laptop.png) | ![College page](docs/screenshots/college-laptop.png) |

## Set up on a new laptop (Windows)

**1. Install these once** (skip any you already have):
- **Python 3.12** from python.org. During setup, tick **"Add python.exe to PATH"**.
- **MySQL Server 8.0** from dev.mysql.com, using *MySQL Installer → Server only*. Write down the **root password** you choose.
- **Git** from git-scm.com.

**2. Get the code.** In PowerShell (the repository is private, so Git opens a browser to sign in to GitHub):
```powershell
git clone <repository-url> D:\CampusProof
```
```powershell
cd D:\CampusProof
```

**3. Create the Python environment and install packages:**
```powershell
py -3.12 -m venv .venv
```
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**4. Add your MySQL password.** Copy the template, then open it and type your MySQL root password after `DB_PASSWORD=`:
```powershell
Copy-Item .env.example .env
```
```powershell
notepad .env
```
`.env` is ignored by git, so the password never leaves the laptop.

**5. Create the database and load all seed data (one command):**
```powershell
.venv\Scripts\python.exe tools\setup_db.py
```
To wipe and rebuild it later, add `--reset`.

**6. Run the app**, then open http://127.0.0.1:8000:
```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

> Why `.venv\Scripts\python.exe` instead of "activating" the environment? Windows blocks activation scripts by default. Calling the venv's Python directly always works.

## How it is built
- **FastAPI** routes (`app/main.py`) gather plain data and hand it to **Jinja2** templates (`app/templates/`).
- **MySQL 8** with hand-written SQL through `mysql-connector-python` (`app/db.py`, `sql/schema.sql`). No ORM.
- **Plain CSS** with design tokens (`app/static/css/tokens.css`) and **small vanilla JavaScript** (`app/static/js/`). No build tools.
- Rules, not AI, decide every verdict and number. AI only parses claims, tags comments and writes bounded summaries (from M3).

## Project map
```
app/                 web app: routes, settings, rules, templates, CSS, JS, fonts
  templates/components/   reusable pieces: claim card, verdict chip, topic row, tags…
sql/                 schema.sql + seed_*.sql (loaded by tools/setup_db.py)
data/official/       NIRF numbers per college (template + entry guide in docs/)
data/sample/         fictional sample data for the design preview
tools/               setup_db.py, take_screenshots.ps1 (collectors come later)
docs/                NIRF data-entry guide, screenshots
```

## Read first
`CAMPUSPROOF_BUILD_SPEC.md` (source of truth) · `PROGRESS.md` · `DECISIONS.md` · `CLAUDE.md`

Inter font © The Inter Project Authors, SIL Open Font License 1.1 (`app/static/fonts/OFL.txt`).


## Version 2: load the survey and run the AI steps
From `C:\campusproof` in PowerShell, in this order:
```powershell
.venv\Scripts\python.exe tools\import_survey.py     # survey file in data\survey\ (CSV or .xlsx, never committed)
.venv\Scripts\python.exe toolsi_label.py          # Gemini labels (needs GEMINI_API_KEY in .env)
.venv\Scripts\python.exe toolsi_summaries.py      # AI summaries, cached
.venv\Scripts\python.exe tools\setup_db.py          # first time only: creates the MySQL database
.venv\Scripts\python.exe tools\import_v2.py         # loads colleges + reviews into MySQL
.venv\Scripts\python.exe -m pytest -q tests          # formula tests
```
The Gemini model is `gemini-3.5-flash`; set `GEMINI_MODEL` in `.env` to change it.
