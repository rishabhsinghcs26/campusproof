# Progress

Legend: ✅ done and **verified by running it** · 🟡 done but **untested** · ⏳ not started

## Version 2 (28 Nov 2026)

| Step | Status | How it was checked |
|---|---|---|
| 0. Health check | ✅ | Repo connected in `C:\campusproof`, identity set for this repo, `.gitignore` covers `.env` and `data/survey/` (`git check-ignore`), push dry-run OK, tag `pre-v2` pushed, venv (Python 3.15) installed, app starts (`/`, `/college/northfield`, `/method` return 200). **`.env` missing** (needs MySQL password + Gemini key), **no survey file yet**. |
| 1. Survey import + flags + `colleges.json` | ✅ | `tools/import_survey.py` reads CSV or .xlsx, drops name/email, keeps consented rows, normalises college names via aliases (unknown → needs review), flags junk / too short / duplicate / straight-lining / team test. 3 tests pass on made-up rows. **Run on the real survey:** 52 rows, all consented, all matched to 6 colleges (B10), 3 flagged (2 same answer for every question, 1 duplicate). Column map checked by hand; "Did it turn out true?" and the internship question were fixed. |
| 2. Scoring engine | ✅ | `app/scoring_config.py` (all weights) + `app/scoring.py`: 4 pillars, claim rules (±5% / 15%, year + median-vs-average check), disclosure share, Bayesian average (m = 10), half weight for low detail, missing parts re-weighted, tiers by points, confidence apart, fit score. 7 formula tests pass (10 total). |
| 3. Home search + college cards | ✅ | Search with suggestions over name, city and aliases (`/api/search`), 3 quiet entry points, college cards with score, tier chip, confidence, review count. Checked in the browser with a made-up survey file (kept outside the repo). |
| 4. College page | ✅ | Header with score ring, tier, confidence line; pillar bars, promise donut, internship donut (seniors), topic stacks; 5 official tiles ("Not added yet" when missing, source + year when present); claims with verdicts; reviews with year/course chips; "Filtered out (N) – why?". `/college/nope` → 404. |
| 5. Gemini labels + insights | 🟡 | `app/ai.py` (Gemini REST, key sent in a header, all answers cached), `tools/ai_label.py` (batches of 20, stops after 2 failures), `app/insights.py` (Python groups labels with a synonym merge and counts). College page: 4 insight cards with "N of M students" + short quote. `/insights`: top issues bars, used vs filtered, top-5 heat grid, "Most students were confused about…". Checked in the browser with made-up labels. **Real Gemini call untested (no key yet).** Without labels, cards fall back to grid counts. |
| 6. Find my fit | ✅ | `/fit`: 5 sliders (0–5) + max fee + expected package → ranked matches, fit score, one-line reason, "Not enough data" list. Works without JavaScript (GET form). Checked in the browser. |
| 7. AI summary + Ask | 🟡 | `app/explain.py`: summary input = computed scores, counts, official figures, up to 40 reviews; answer rejected if any number is not in the input; cached and keyed to the data (re-made when data changes). `tools/ai_summaries.py` writes them; the page never waits for Gemini. `/ask?q=`: grounded system rules, cached per question, calm "Ask is offline right now" without a key (checked). **Real Gemini answers untested (no key yet).** |
| 8. Method page + final check | ✅ | `/method` reads every weight, threshold, tier range and flag rule from `app/scoring_config.py`. Every route checked: `/`, `/api/search`, `/search` (college → page, claim → `/check`), `/college/gla-university`, `/college/nope` (404), `/insights`, `/fit`, `/ask`, `/check`, `/method`. 10 tests pass. No banned words in V2 pages. |
| MySQL import | 🟡 | `tools/import_v2.py` creates `college_v2`, `reviews`, `alumni_records` (parameterised SQL) and reloads them. **Not run: no `.env` with the MySQL password yet.** |

| Live data run (28 Nov) | ✅ | `gemini-2.5-flash` was retired (404), so the model is now `gemini-3.5-flash` (set `GEMINI_MODEL` in `.env` to change it). 45 reviews labelled, 6 AI summaries passed the number check, Ask answers from our data. MySQL database created (`setup_db.py`) and loaded: 6 colleges, 52 reviews, 3 flagged. Insight cards and the dashboard now count by Gemini's topic, because its issue wording varied too much to count exact labels. |
| Check a claim | ✅ | `/check`: paste a claim, choose the college → rules read the metric, value and year (no AI) and compare with official data. Shows "No official record" until official data is added. 12 tests pass. |

| Last additions | ✅ | NAAC A+ for GLA and Bennett with sources; cost-vs-told donut; student placement evidence in Check a claim; summaries regenerated; MySQL reloaded. All pages 200, 12 tests pass. |

**Still open:** official data (except NAAC for GLA and Bennett), claims and alumni records in `data/colleges.json` (Akshat). Rishabh's own trial row is not excluded yet (needs its row number). Setup on a second laptop is untested.

### To go live with real data (Rishabh, in this order)
1. Copy `.env.example` to `.env`; type the MySQL password and `GEMINI_API_KEY` yourself.
2. Put the form export in `data\survey\` (CSV or .xlsx). Add your own trial row to `data\survey
eview_overrides.json` as `{"ids": ["R<row number>"]}` or `{"timestamps": ["<exact timestamp>"]}`.
3. Run `tools\import_survey.py`: check the column map and the "NEEDS REVIEW" names; add missing colleges/aliases to `data\colleges.json`, then run it again.
4. Run `toolsi_label.py`, then `toolsi_summaries.py`, then `tools\import_v2.py`.
5. Akshat fills `null` fields in `data/colleges.json` (NAAC, NBA, median + year, placed / graduated, tuition, disclosure, claims, alumni) with a `sources` entry for each.

## Rishabh: read this first (summary written while you were away, 24 Nov 2026)

**M0 is done and pushed** to the private repo github.com/rishabhsinghcs26/campusproof. Nothing beyond M0 was built. M1 waits for your approval and the event's pre-building rule.

**Status: all requested work is finished, committed and pushed. I stopped here.** Waiting for you on:
1. Approval of M0 and V1–V10.
2. A1–A12.
3. The pre-building rule.
4. The 3 featured colleges.

### What was built
- **Project setup:** Python 3.12 venv, pinned `requirements.txt`, `.env` (ignored by git), `CLAUDE.md`, `DECISIONS.md`, this file, and `README.md` with "Set up on a new laptop".
- **Database:** the full schema (13 tables) and the Source Registry (13 rows). `tools\setup_db.py` creates and fills the database in one command; `--reset` rebuilds it.
- **Design system:** `app/static/css/tokens.css` (exact spec palette), `app.css`, and reusable Jinja components in `app/templates/components/`.
- **Design preview** with fictional colleges, all tagged Sample:
  - Home: headline, search with live suggestions, featured cards.
  - College page: claim card, Placement Reality, Student Voice, photo mosaic with pop-in, Sources.
- **For teammates:** the NIRF data-entry template, `data/official/_template.json`.
- **Written while you were away:**
  - NIRF entry guide: `data/official/README.md`.
  - Google Form questions: `docs/google_form.md`.
  - Demo script: `docs/demo_script.md`.
  - Judge Q&A: `docs/judge_qa.md`.

  See the table at the end of this summary.

### How to open the preview
From `D:\CampusProof` in PowerShell:
```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Then open http://127.0.0.1:8000. The full sample college is at http://127.0.0.1:8000/college/northfield; a college with empty states is at `/college/kestrel`.

### Screenshots
`docs/screenshots/`: `home-laptop.png`, `college-laptop.png`, `home-phone.png`, `college-phone.png`. To re-take them while the server runs:
```powershell
powershell -ExecutionPolicy Bypass -File tools\take_screenshots.ps1
```

### What failed along the way (all worked around; nothing is broken now)
1. **The first `git push` from my shell failed:** it couldn't show the GitHub sign-in. It worked when run in your Terminal panel, where you signed in. Later pushes work.
2. **Headless Edge screenshots:**
   - It won't go narrower than ~500px, so phone shots render in a 375px frame and are cropped.
   - It doesn't play CSS animations, so shots use the "reduced motion" setting (see V4).
3. **PowerShell broke a commit message containing quotes.** Commit messages are now written to a file first.
4. **Cosmetic:** the title of commit `e97a66d` starts with an invisible stray character (see A3).
5. **Not yet tested on your second laptop.** Follow the README section there.

### Every decision made on your behalf (details and reasons in `DECISIONS.md`)
**Visible: please confirm or change**
- **V1:** Student Voice preview shows 3 topic rows (Placements, Attendance, Hostel), so it matches the claim card's "11 mentions of placements".
- **V2:** Figures keep up to 2 decimals (₹1.65 L, ₹0.98 L), never rounded into a different number.
- **V3:** On phones under 420px, the top-bar links sit on a second row under the logo.
- **V4:** With "reduce motion" on (or Windows animations off), photos appear instantly with no pop-in.
- **V5:** "Featured colleges" on Home is a smaller (22px) heading.
- **V6:** Each photo caption carries its own credit ("Library · Sample photo").
- **V7:** The College page includes a Sources section.
- **V8:** No "Compare with…" button until M5.
- **V9:** "Check a claim", "Help me decide" and "Sources & Method" open one-line "coming in M3/M5" pages.
- **V10:** The footer shows "Team ERROR 404 · GLA University · Solve-a-Thon 2026".

**Decided while you were away**
- **A1:** M0 approval is *not* assumed; V1–V10 wait for you.
- **A2:** No component sheet for the unseen verdict chips.
- **A3:** The stray character in a commit title was left alone (no force-push).
- **A4:** `data/official/README.md` is the main NIRF guide; `docs/nirf-data-entry.md` now just points to it.
- **A5:** The sample-college example lives inside the README, never as a loadable `.json`.
- **A6:** Per-semester fees are entered as 2 × semester, with a note.
- **A7:** No photo upload in the Google Form; it would force sign-in.
- **A8:** The consent line promises deletion by 31 Dec 2026.
- **A9:** Students choose their stance themselves in the form (no AI for counts).
- **A10:** Free-text answers are limited to 300 characters and are optional.
- **A11:** The demo script uses [placeholders] for real numbers, and splits the work between a Speaker and a Driver.
- **A12:** Judge Q&A adds 4 likely follow-ups; the sustainability answer is for the team to agree.

**Approved with the Phase 1 plan:** P1 darker chip-text shades (AA contrast) · P2 "Last checked" wording · P3 "B.Tech (all branches) · UG 4-year" label · P4 "Students say" shows counts · P5 schema written in M0.

**Internal (technical, no visible effect)**
- I1–I5: root folder, pinned packages, bundled font, no venv activation, templates fed by plain dicts.
- I6–I12: database details (source registry flag, extra origin labels, sample-safe colleges, stored units, SQL splitter, safe re-run).
- I13–I17: Home figure derived from page data, non-breaking ₹ spaces, animation properties, safe search text, screenshot script.

### Extra docs written while you were away
| Doc | Status | Notes |
|---|---|---|
| `data/official/README.md`: NIRF entry guide for teammates + worked example (fictional Northfield) | ✅ | Example checked by script: valid JSON, same fields as `_template.json`, same figures as the preview. Reading a real NIRF PDF automatically was blocked by nirfindia.org (403), so column names follow published descriptions and the guide says "names may vary slightly" |
| `docs/google_form.md`: student review form questions + consent | ✅ | 9 questions in 3 sections, settings that keep it anonymous, exact consent line, and how answers map into `voice_items`. **Before publishing:** fill in the college list (Q1) and the [team contact] in the consent line |
| `docs/demo_script.md`: 4-minute demo (spec §12) | ✅ | Six parts timed to 3:40 plus a 20 s buffer, with Speaker and Driver roles, exact lines, a judge hands-on moment, words to avoid, a pre-stage checklist and fallbacks. Real figures are **[placeholders]** until M1 data exists |
| `docs/judge_qa.md`: answers to spec §13 in simple words | ✅ | All 10 questions, each with a one-line answer plus a short spoken version, and notes on when an answer becomes true (M1, M3–M4). Adds 4 likely follow-ups (SDGs, why B.Tech, disputes, sustainability; the last is marked for the team to agree) |

## M0: Setup + design preview (24 Nov 2026)

| Item | Status | How it was checked |
|---|---|---|
| Spec v1.1 updated with Phase 1 decisions | ✅ | §5.2, §7, §9.2, §9.5, §10 edited before any code |
| Git repo (`main`), `.gitignore`, `.env.example`, `.env` ignored | ✅ | `git check-ignore .env` prints `.env` |
| Python 3.12 venv + pinned `requirements.txt` | ✅ | Fresh clone of the repo → new venv → `pip install -r requirements.txt` → app started on port 8010 → all route checks passed |
| `CLAUDE.md`, `DECISIONS.md`, `PROGRESS.md`, `README.md` (incl. "Set up on a new laptop") | ✅ | Written |
| `sql/schema.sql` (13 tables) + `sql/seed_sources.sql` (13 registry rows) | ✅ | Statement splitter tested: 13 CREATE TABLE, 1 INSERT. Loaded into MySQL: see the next row |
| `tools/setup_db.py` (one command: create DB, load schema + seeds, `--reset`) | ✅ | Ran on MySQL 8.0.46: 13 tables, 13 registry rows. A second run refuses to touch existing data. `--reset` rebuilds. The CHECK constraint rejects a non-registry source with no `data_origin`. |
| NIRF data-entry template + guide (`data/official/_template.json`, `docs/nirf-data-entry.md`) | ✅ | Written, ready for a teammate |
| Design tokens (`tokens.css`) with the exact spec palette + AA text shades + stance colours | ✅ | Rendered in browser |
| Components as Jinja macros (claim card, verdict chip, tags, metric tile, stance bar, topic row, quote card, photo tile, college card, search bar, section head) | ✅ | Rendered in browser |
| Verdict chips **Supported / Partly supported / Conflicting** and the **confidence tag** | 🟡 | Written and styled, but **never shown on screen**: the preview's only claim is Unverified. First seen in M3 (or on a component sheet if wanted) |
| Home (S1): headline, search with instant suggestions, featured cards with pop-in | ✅ | Typed "north" → 2 suggestions; typed a claim → "Check this claim" → `/check` with the text filled in; arrow keys + Enter work |
| College (S2): header, Claim vs Evidence card, Placement Reality, Student Voice (3 rows, one "Not enough data"), photo mosaic with pop-in, Sources, footer | ✅ | Rendered; Attendance row expands to legend + 2 dated quotes ("Older" tag on 2021) |
| Laptop (1280px) and phone (375px) layouts | ✅ | No sideways scrolling on any page at 375px (measured); screenshots in `docs/screenshots/` |
| Browser console | ✅ | No errors |
| Every route + honesty markers | ✅ | Scripted check: `/`, `/college/northfield`, `/college/kestrel`, `/college/nope` (404), `/search` redirects (college, claim, no match, empty), `/check`, `/decide`, `/method`, `/api/search`. Typed HTML is escaped. Page contains "Older", "Not enough data", "Not reported", "Unverified", "Sample quote", "Last checked", exact ₹0.98 L |
| Fictional names are not real colleges | ✅ | Web search found no institution named Northfield Institute of Technology, Kestrel University, Riverbend Government Engineering College, Northgate College of Engineering or Eastbrook Institute of Technology |
| Private GitHub repo + push | ✅ | Pushed `main` to github.com/rishabhsinghcs26/campusproof; the repo URL returns 404 without sign-in (private) |
| Setup tested on a second laptop | ⏳ | Follow README "Set up on a new laptop" on the second laptop |

**Preview URLs** (server running): `/` · `/college/northfield` (full page) · `/college/kestrel` (empty states: no claims or voice yet) · `/check` · `/decide` · `/method` (placeholders for later milestones)

**Not built (by design):** real data, ClaimCheck logic, Help me decide, Compare, Sources & Method page, F8 floating photos.

## M1–M7
⏳ Waiting for M0 approval and the event rule on pre-building.
