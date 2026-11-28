# Decisions log

## 28 Nov 2026: Version 2
- **Rishabh:** Version 2 adopted on 28 Nov: 4-pillar CampusProof Score, tiers by points, survey reviews shown, Find my fit, AI summary, Ask CampusProof chat. `CAMPUSPROOF_V2.md` overrides `CAMPUSPROOF_BUILD_SPEC.md` where they differ.

### Decided while Rishabh was busy
| # | Question | What I chose | Why |
|---|---|---|---|
| B1 | This laptop had only `CAMPUSPROOF_V2.md` in `C:\campusproof` (no git, no code). | Connected the folder to the GitHub repo (init + fetch + checkout `main`) instead of cloning elsewhere. | Keeps the V2 file where it was and works in the folder you named. |
| B2 | The V2 brief says to reuse `ai.py` and the claim checker. | They were never built (only M0 exists). Gemini calls are new in `app/ai.py`; "Check a claim" stays a placeholder unless time is left. | Building them now would push the scoring and college pages past the 60 minutes. |
| B3 | Python 3.12 is not installed here; 3.15 is. | venv uses Python 3.15; every pinned package installed fine. Excel is read with `openpyxl` (no pandas). | pandas adds a heavy dependency; the CSV module plus openpyxl is enough and easier to explain. |
| B4 | Where does the site read V2 data from? | From `data/colleges.json` and `data/survey/clean.json`, loaded into memory and re-read when they change. MySQL import (`tools/import_v2.py`) comes once `.env` has the password. | There is no `.env` on this laptop yet, so MySQL is blocked; the spec allows the in-memory fallback. |
| B5 | Charts: Chart.js or plain SVG/CSS? | **Plain SVG + CSS** (score ring, donuts, pillar bars, stacked topic bars), only our token colours. | No download, works offline, nothing to load, and every chart is ~10 lines you can explain. Looks the same to users. |
| B6 | The M0 fictional preview colleges (Northfield etc.) on Home. | **Removed from Home and search.** Only colleges in `data/colleges.json` show. `sample_data.py` stays in the repo, unused. | V2 shows real survey data; mixing in fictional colleges would confuse judges. |
| B7 | Expected package in Find my fit (spec lists it as an input, not a slider). | Folded into the "Placements & claims" factor: average of Pillar 1 and package fit. | Keeps 5 sliders as in the spec, and the student's package wish still changes the ranking. |
| B8 | Ask: POST form or GET link? | **GET** (`/ask?q=...`), 300-character limit. | POST needs an extra package (python-multipart); answers are cached, so GET is safe, and a question can be shared as a link in the demo. |
| B9 | Should the college page call Gemini while loading? | **No.** It shows only a cached summary; `tools/ai_summaries.py` makes them ahead of time. | A slow or offline API never slows the demo. |
| B10 | **Confirmed by Rishabh (28 Nov):** how to group the typed college names (52 rows, 27 spellings). | **6 colleges:** GLA University (all GLA spellings, incl. "GLA Greater Noida"), **GNIOT Group of Institutions** (GNIOT, GNIOT Institute of Professional Studies, Greater Noida Institute of Technology: merged), Bennett University, Avinash College of Commerce (incl. "Avanish", "Avinash clg", "Avinash LB Nagar"), Amity University, PSIT College of Higher Education. Cities left empty unless the form or spec gave one. | Students used the GNIOT names interchangeably; split, each part would have 1–5 reviews. GLA Greater Noida was already a GLA alias in the spec. Easy to split later in `data/colleges.json`. |
| B11 | Amity (2 reviews) scored 81, Tier 1, because the students' infrastructure rating in Pillar 4 was a plain average. | The **same Bayesian average (m = 10)** now applies to that rating too. Amity → 68. | Section 4's rule "8 reviews can't beat 80 by luck" must hold for every student-based number, not just Pillar 2. |
| B12 | A student who wrote "NA" in one optional box was excluded as junk. | Only real test text ("test", "asdf", "qwer", "lorem") excludes on its own; "NA"/"none" excludes only when nothing else was answered. Multiple-choice answers ("Same", "Yes") no longer count as review text. | Matches 3.1a ("…with no grid answers") and stops honest short answers from being thrown away. |
| B13 | The survey first appeared in a root `Survey/` folder that git did not ignore. | Added `Survey/` and `*.xlsx` to `.gitignore` before anything else. Nothing from it was committed (checked). It now lives in `data/survey/`. | Survey files must never reach GitHub. |
| B14 | Which official data to add in the last minutes? | **NAAC A+ for GLA** (source: gla.ac.in/about-us) and **Bennett** (source: Wikipedia, citing the NAAC certificate). **Amity left empty**: the A+ source is for the Noida campus and our survey does not say which campus. | Only values with a source link; a wrong campus would be invented data. |
| B15 | New survey evidence on screen. | College page: "Real yearly cost vs what students were told" donut. Check a claim: shows what that college's students said about placements and whether admission promises came true. | Uses answers we already collected; the placement-match question had only 2 answers, so it is not shown. |

Newest first. "Rishabh" = decided by Rishabh. "Internal" = small technical choice made while building, explained so it can be defended to judges.

## Decided while Rishabh was away (from 24 Nov 2026, evening)
Rishabh asked me to pick my recommended option for any question while he is offline and log it here. **Each of these is waiting for him to confirm or change.**

| # | Question | What I chose | Why |
|---|---|---|---|
| A1 | Approve M0 and choices V1–V10? | **Not assumed.** V1–V10 stay as built, and M1 is not started. | Approving my own work for you would defeat the review. Nothing in M1 depends on V1–V10, so leaving them open blocks nothing. |
| A2 | Build a small sheet showing the Supported / Partly / Conflicting chips and the confidence tag? | **No.** | You said no new features while away. You'll first see them on real claim cards in M3. |
| A3 | Fix the invisible stray character at the start of commit `e97a66d`'s title? | **Leave it.** | Fixing it means rewriting pushed history (force-push) for a cosmetic issue. Future commit messages are written to a file first, which avoids it. |
| A4 | Two NIRF guides now existed. Which is the main one? | **`data/official/README.md`.** `docs/nirf-data-entry.md` became a 4-line pointer to it (edited, not deleted). | Two full guides would drift apart; teammates find the guide next to the files they edit. |
| A5 | Where does the filled example for the sample college go? | **Inside the README as a code block**, marked FICTIONAL. Not as a `.json` file in `data/official/`. | A `.json` file there could one day be loaded as real official data by the M1 loader. |
| A6 | What if a college's fee page shows only a per-semester fee? | Enter **2 × the semester fee** and write "Calculated from per-semester fee of ₹X" in `other_fees_note`. | Keeps tuition comparable per year, and the calculation is stated openly. |
| A7 | Should the Google Form collect photos (spec §5.1 allows it)? | **No photo upload in the review form.** | Google Forms' upload question forces sign-in, which links answers to a Google account and breaks anonymity (P10). A separate photo-only form can come later if wanted. |
| A8 | What deletion promise goes in the consent line? | **"Deleted by 31 December 2026"**, plus a [team contact] placeholder for early removal. | Matches the spec's post-event deletion for collected text. A clear date is easy to keep and to explain to judges. |
| A9 | How does the form capture stance? | Students pick it themselves: attendance Lenient / Mixed / Strict, and a grid of Good / Mixed / Poor for the other 9 topics. These map to positive / mixed / negative. | Counts come straight from students' own choices, with no AI guessing. AI only tags the optional free text. |
| A10 | How long can free-text answers be? | **300 characters**, both optional (one specific detail; placements in your own words). | Keeps the form at about 5 minutes; quotes are cut to about 25 words anyway. Salary mentions stay student-reported (P6). |
| A11 | How should the demo script handle real numbers that don't exist yet? | **[Bracket] placeholders**, filled in from the screen after M1 and checked against the PDF. Two roles: Speaker and Driver. | A script with made-up figures could be read out as if real. Separate roles keep the talk smooth while clicking. |
| A12 | Judge Q&A: answer only the 10 spec questions, or add follow-ups? | Added **4 short follow-ups** (SDGs, why B.Tech, disputes, sustainability). The sustainability answer is marked "team to agree". | Judges at an SDG-themed event often ask these. A business-model answer is the team's call, so it is only a safe placeholder. |

## 24 Nov 2026: Milestone M0

### Decided by Rishabh (Phase 1 questions)
| # | Decision | Why |
|---|---|---|
| R1 | The design preview uses **fictional colleges** (e.g. "Northfield Institute of Technology"), tagged Sample. | A screenshot of a real college with invented numbers could travel without its tag. |
| R2 | Preview photos are **neutral illustrated tiles** captioned "Sample photo". Real photos come in M6. | We never invent photos of a real place. |
| R3 | "Check a claim" and "Help me decide" sit **only in the top bar**. | The home hero keeps one main action: the search bar. |
| R4 | Stance bars use **calm colours**: teal = positive, light grey = mixed, dark slate = negative, always with a text label. | Red stays reserved for CONFLICTING (spec §9.2). Student opinions should never look alarming. |
| R5 | **Unverified cards show the reason only, with no confidence level.** Confidence appears only on Supported, Partly supported and Conflicting. | Confidence means "how strong is the evidence behind this verdict". When there is no comparable evidence it has no meaning. |
| R6 | **Shared labels appear once per section**; an item gets its own label only where it differs. Every tile keeps its year. | Avoids repeating the same label on every row while every figure still shows its year and source. |
| R7 | Pre-building rule unknown. M0 is built now; Rishabh confirms the event rule before M1. | |

### Approved with the Phase 1 plan
| # | Decision | Why |
|---|---|---|
| P1 | Verdict colours stay exactly as in the spec for dots, bars and borders. **Chip label text uses a darker shade of each** (`--supported-text` etc.). | The spec colours used as small text measure 2.8:1 to 4.3:1. WCAG AA needs 4.5:1, which the spec itself requires (§9.2). |
| P2 | College header says **"Last checked 24 Nov 2026"** instead of "Data as of". | Each figure keeps its own year (e.g. 2023–24). "Data as of Nov 2026" next to it looks like a contradiction. |
| P3 | NIRF figures are labelled **"B.Tech (all branches) · UG 4-year"**, taken from the Engineering-category submission. | NIRF reports UG 4-year as one block, not by branch. University-category PDFs can include other 4-year programs. |
| P4 | "Students say" on a claim card shows **counts** (e.g. "11 mentions · 6 negative"), not a free-text judgement. | Counts can be checked; an AI phrase like "mostly mass recruiters" cannot. |
| P5 | The full §7 schema and the §5.1 Source Registry are written in M0. | The one-command setup script needs real SQL to load. NIRF numbers still come in M1. |

### Made while building M0: visible, Rishabh to confirm or veto
| # | Decision | Why |
|---|---|---|
| V1 | Student Voice in the preview shows **three** topic rows (Placements, Attendance, Hostel), not two. | The claim card says "11 mentions of placements". Without a Placements row the same page would contradict itself. Attendance is the spec's demo example; Hostel shows "Not enough data". |
| V2 | Official figures keep up to **two decimals** (₹1.65 L, ₹0.98 L) and are never rounded to one. | The first build showed ₹98,000 as "₹1 L". An evidence product must not change a number by formatting it. |
| V3 | On phones narrower than 420px, "Check a claim · Help me decide" sit on a **second row** under the wordmark. | At 375px they did not fit and the whole page scrolled sideways. A second row keeps the brand and both links with no menu. |
| V4 | People who set "reduce motion" on their device see photo tiles **instantly** (no scale, no fade). | Calmer than the spec's "fade only"; also lets headless screenshots capture finished tiles. |
| V5 | On Home, "Featured colleges" is a 22px heading, not 32px. | The headline and search bar should lead. |
| V6 | Each photo tile's caption carries its own credit ("Library · Sample photo"); the Photos section has no separate tag. | Real photos each need their own credit and licence (e.g. Wikimedia), so credit is always per photo. |
| V7 | The College page includes a short **Sources** section, though the M0 list did not name it. | Spec F2 makes Sources a MUST, and S2 shows it. |
| V8 | No "Compare with…" button in the college header yet. | Compare is M5; a button that leads nowhere would look broken. |
| V9 | "Check a claim", "Help me decide" and "Sources & Method" open a calm one-line placeholder ("Built in milestone M3"). | Links that work but say what's coming, instead of dead links. |
| V10 | The footer has a third line: "Team ERROR 404 · GLA University · Solve-a-Thon 2026". | Credits the team. Easy to remove if the event wants anonymous entries. |

### Pending (decide at the milestone)
- M3: precedence for highest-package claims, and the rule for a different-year claim whose value differs by more than 5% (see plan §2A items 1–2).
- M5: what "Help me decide" shows when fewer than two colleges pass the filters.

### Internal
| # | Decision | Why |
|---|---|---|
| I1 | The project root is `D:\CampusProof` itself; there is no nested `campusproof/` folder. | Shorter paths; same layout as spec §8. |
| I2 | `requirements.txt` pins only the five packages we import, at exact versions. | Easy to read and explain; same versions on every laptop. |
| I3 | Inter is bundled as one variable font file (`inter-latin-wght-normal.woff2`, 48 KB, from Fontsource via jsDelivr, SIL OFL licence in `app/static/fonts/OFL.txt`). | Works offline at the venue; one file covers every weight. |
| I4 | Commands call `.venv\Scripts\python.exe` directly instead of "activating" the venv. | Windows blocks activation scripts by default; this always works. |
| I5 | The M0 preview reads `data/sample/preview.json`. Templates receive plain dicts, so in M2 only the data source changes (JSON → MySQL), not the templates. | Design work is reused, not thrown away. |
| I6 | `sources` gets `college_id` (NULL for registry rows) and `is_registry`. `data_origin` may be NULL **only** on registry rows; a CHECK constraint enforces this. | A registry row ("NIRF submissions") describes a *kind* of source. A document row ("GLA NIRF 2025 PDF") is the actual page a number came from. |
| I7 | `data_origin` gains `COMMONS` (licensed Wikimedia photo) and `USER` (claim typed by the person using the app). | The six spec labels had no honest label for either. |
| I8 | `colleges` gets `data_origin` too. | A sample college must never pass as a real one. |
| I9 | `voice_items.platform` and `photos.platform` include `SAMPLE`. | Sample quotes must never say "Reddit" or "YouTube"; that would invent a source. |
| I10 | Money is stored in rupees per year (DECIMAL). It is shown as "₹6.2 LPA" or "₹1.9 L" only in templates. Academic years are stored as text `2023-24` and shown as `2023–24`. | One unit in the database means no conversion mistakes; formatting stays in one place (`app/formatting.py`). |
| I11 | `tools/setup_db.py` splits SQL files into statements itself instead of using the connector's multi-statement mode. | The splitter is ~20 readable lines and works the same on every connector version. |
| I12 | `setup_db.py` without `--reset` refuses to touch a database that already has tables. | Running it twice by accident must never duplicate or wipe data. |
| I13 | The Home card's median is computed from the college's Placement Reality data (latest reported year), never stored separately. | The card and the college page can never disagree. |
| I14 | Money is formatted with a non-breaking space ("₹6.2 LPA"). | A figure never splits across two lines on a phone. |
| I15 | Pop-in uses the CSS `scale` and `opacity` properties, not `transform`. Hover lift uses `translate`. | The two effects don't fight each other. |
| I16 | Search suggestions are built with `textContent`, never `innerHTML`. | Whatever someone types can't inject HTML into the page. |
| I17 | `tools/take_screenshots.ps1` saves laptop and phone PNGs with headless Edge into `docs/screenshots/`. | Repeatable screenshots for review and for the pitch deck. |
