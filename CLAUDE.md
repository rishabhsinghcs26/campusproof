# CLAUDE.md: read this first

Before doing anything in this project, read these three files in order:
0. `CAMPUSPROOF_V2.md`: the Version 2 plan. It overrides the build spec where they differ.
1. `CAMPUSPROOF_BUILD_SPEC.md`: the original spec. If a decision changes, update it first, then the code.
2. `PROGRESS.md`: what is done, what was verified by running it, and what is untested.
3. `DECISIONS.md`: every decision so far, with the reason.

## Who you are working with
Rishabh (first-year B.Tech CSE, GLA University) knows Python and MySQL at a basic level. He must explain every line to hackathon judges. So:
- Keep code simple, readable and well named. Add short comments that say *why*.
- Explain choices in plain words.
- Ask him before anything that changes what users see, how a verdict or ranking is decided, or which features exist. Offer 2–3 options with a recommendation.
- Decide small internal details yourself and log them in `DECISIONS.md`.

## Hard rules
- Stack: FastAPI + Jinja2 templates + plain CSS + small vanilla JS. MySQL 8 via `mysql-connector-python` with hand-written SQL. No ORM, no React, no build tools.
- Never invent numbers, claims, quotes, sources or photos and present them as real. Made-up items use `data_origin = 'SAMPLE'` and show a "Sample" tag.
- Secrets live only in `.env`. Never print, log or commit it.
- Every figure shows its year and source. When unknown, say "Not reported", "Not enough data" or "Unverified".
- Shared labels ("Sample", a common source) appear once per section. An item gets its own label only where it differs.
- Every screen reuses `app/static/css/tokens.css` and the macros in `app/templates/components/`. Add no new colours outside tokens.css.
- One milestone at a time. After each: run it, commit, update `PROGRESS.md`, then stop for Rishabh's approval.

## Commands (Windows, from `C:\campusproof`)
```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt   # install packages
.venv\Scripts\python.exe tools\setup_db.py                     # create DB + load schema and seeds
.venv\Scripts\python.exe tools\setup_db.py --reset             # drop and rebuild the DB
.venv\Scripts\python.exe -m uvicorn app.main:app --reload      # run at http://127.0.0.1:8000
```
