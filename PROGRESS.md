# Progress

Legend: ✅ done and **verified by running it** · 🟡 done but **untested** · ⏳ not started

## M0: Setup + design preview (24 Nov 2026)

| Item | Status | How it was checked |
|---|---|---|
| Spec v1.1 updated with Phase 1 decisions | ✅ | §5.2, §7, §9.2, §9.5, §10 edited before any code |
| Git repo (`main`), `.gitignore`, `.env.example`, `.env` ignored | ✅ | `git check-ignore .env` prints `.env` |
| Python 3.12 venv + pinned `requirements.txt` | ✅ | Installed; server runs from it |
| `CLAUDE.md`, `DECISIONS.md`, `PROGRESS.md`, `README.md` (incl. "Set up on a new laptop") | ✅ | Written |
| `sql/schema.sql` (13 tables) + `sql/seed_sources.sql` (13 registry rows) | ✅ | Statement splitter tested: 13 CREATE TABLE, 1 INSERT. Loaded into MySQL: see the next row |
| `tools/setup_db.py` (one command: create DB, load schema + seeds, `--reset`) | ✅ | Ran on MySQL 8.0.46: 13 tables, 13 registry rows. A second run refuses to touch existing data. `--reset` rebuilds. The CHECK constraint rejects a non-registry source with no `data_origin`. |
| NIRF data-entry template + guide (`data/official/_template.json`, `docs/nirf-data-entry.md`) | ✅ | Written, ready for a teammate |
| Design tokens (`tokens.css`) with the exact spec palette + AA text shades + stance colours | ✅ | Rendered in browser |
| Components as Jinja macros (claim card, verdict chip, confidence, tags, metric tile, stance bar, topic row, quote card, photo tile, college card, search bar, section head) | ✅ | Rendered in browser |
| Home (S1): headline, search with instant suggestions, featured cards with pop-in | ✅ | Typed "north" → 2 suggestions; typed a claim → "Check this claim" → `/check` with the text filled in; arrow keys + Enter work |
| College (S2): header, Claim vs Evidence card, Placement Reality, Student Voice (3 rows, one "Not enough data"), photo mosaic with pop-in, Sources, footer | ✅ | Rendered; Attendance row expands to legend + 2 dated quotes ("Older" tag on 2021) |
| Laptop (1280px) and phone (375px) layouts | ✅ | No sideways scrolling on any page at 375px (measured); screenshots in `docs/screenshots/` |
| Browser console | ✅ | No errors |
| Private GitHub repo + push | ✅ | Pushed `main` to github.com/rishabhsinghcs26/campusproof; the repo URL returns 404 without sign-in (private) |
| Setup tested on a second laptop | ⏳ | Follow README "Set up on a new laptop" on the second laptop |

**Preview URLs** (server running): `/` · `/college/northfield` (full page) · `/college/kestrel` (empty states: no claims or voice yet) · `/check` · `/decide` · `/method` (placeholders for later milestones)

**Not built (by design):** real data, ClaimCheck logic, Help me decide, Compare, Sources & Method page, F8 floating photos.

## M1–M7
⏳ Waiting for M0 approval and the event rule on pre-building.
