# CampusProof AI — Build Specification v1.0

**Team ERROR 404 · GLA University**
Rishit Monga · Rishabh Singh · Ashu Gupta · Akshat Vishnoi
**Event:** HIMOVATION 2026 · Solve-a-Thon (SRHU, Dehradun) · 27–28 November 2026 · 24-hour offline round
**Theme:** Open theme · AI for SDGs · SDG 4 Quality Education · SDG 8 Decent Work · SDG 10 Reduced Inequalities

> Status: M0 (setup + design preview) in progress. See `PROGRESS.md`.
> This file is the single source of truth for building the prototype with Claude Code.
> If a decision changes, update this file first, then the code.
>
> **v1.1 (24 Nov 2026):** decisions R1–R6 and P1–P5 from `DECISIONS.md` applied to §5.2, §7, §9.2, §9.5 and §10.

---

## 0. Instructions for Claude Code (read first)

1. Read this whole file before writing any code. Then summarise the product in under 10 lines and list anything unclear or contradictory.
2. **Design first.** Build the design system (Section 9) and one static preview of the Home and College pages with sample data. **Stop and wait for approval** before building features. Every later screen must reuse the same CSS tokens and components.
3. **Ask Rishabh before** any decision that changes what users see, changes how a verdict or ranking is decided, or adds/removes a feature. Offer 2–3 short options with a recommendation.
4. **Decide yourself** on internal details (file names, helpers, library versions) and log them in `DECISIONS.md`.
5. Keep code simple and readable. Rishabh knows Python and MySQL at a basic level and must explain the code to judges. Hand-written SQL with `mysql-connector-python`, no ORM. Plain HTML templates (Jinja2), plain CSS, small vanilla JavaScript. No React, no build tools.
6. After each milestone: run it, commit to git, update `PROGRESS.md` (done / verified by running / untested), and stop for a 5-line summary.
7. Create `CLAUDE.md` telling future sessions to read this file, `PROGRESS.md` and `DECISIONS.md` first.
8. Secrets (API keys, DB password) live only in `.env`, never printed or committed.
9. Never invent numbers, claims, reviews, sources or photos and present them as real. Anything made up for the demo is stored with `data_origin = 'SAMPLE'` and shown with a "Sample" tag.

---

## 1. Vision

### One line
**CampusProof AI shows, for any college claim, what the college says, what official data shows, and what students actually report — each with a source and a date.**

### Taglines (use on Home / pitch)
- "Don't trust the brochure. Trust the evidence."
- "Evidence first. Explain uncertainty. Empower choice."

### The problem
Choosing a college is a high-stakes decision made on scattered, uneven evidence:
- **Headline claims dominate.** A "highest package ₹60 LPA" says nothing about the typical outcome, how many were placed, or how many were eligible.
- **Evidence lives everywhere.** Placement reports, fee pages, rankings data and student experiences sit on different sites and in different years.
- **Comparisons are unfair.** Different metrics, cohorts, denominators and years get compared as if they were the same.
- **Reviews are unreliable.** Portal reviews can be paid, forced or blindly angry; genuine detailed experiences get buried.

### What CampusProof is
A **claim-level evidence layer**. It checks individual claims against official data, shows the denominator and year behind every number, summarises what students say by topic with honest counts, and helps a student weigh two colleges against their own priorities.

### What CampusProof is NOT
- Not another review site or star-rating site.
- Not a "tell us your marks, we'll tell you your college" predictor. (Deliberately excluded.)
- Not a judge of whether a college is "good" or "bad". It never accuses; it shows evidence and admits uncertainty.
- Not a ChatGPT wrapper. AI parses and summarises; **rules and stored evidence decide every verdict and number**.

### Why not just ask ChatGPT?
A chatbot gives a fluent paragraph with no denominator, no year and no source, and may invent figures. CampusProof shows the official figure, the placed-out-of-graduating count, the year and a link, and says "Unverified" instead of guessing.

### Core differentiator (the sentence judges must remember)
**Claim-level provenance + year- and denominator-aware comparison + transparent, preference-based trade-offs.**

---

## 2. Product principles (enforced in code)

| # | Principle | How the code enforces it |
|---|---|---|
| P1 | Every figure has a source and a year | `metrics`, `claims`, `voice_items`, `photos` all require `source_id` and a year/date. UI always renders them. |
| P2 | Counts, not invented scores | No 0–10 ratings, no "match %" anywhere. Show "14 of 19 mentions say strict". |
| P3 | Four verdicts only | `SUPPORTED`, `PARTLY_SUPPORTED`, `CONFLICTING`, `UNVERIFIED`. |
| P4 | Confidence is a level with reasons | `HIGH` / `MEDIUM` / `LOW` plus a list of reasons. Never a percentage. |
| P5 | Rules decide, AI assists | AI may parse a claim, tag a comment, write a plain summary from given fields. It never sets a verdict, a ranking or a number. |
| P6 | Salary and placement numbers come only from official/institution sources | Student-reported figures appear only in "Students say", labelled as student-reported. |
| P7 | "Not enough data" is a valid answer | Below the threshold (Section 6.6) a topic shows "Not enough data" instead of a summary. |
| P8 | Never accuse | Wording: "figure not found in official data", "differs from official data". Never "false", "fake", "lie", "scam". |
| P9 | Permitted sources only | Only sources in the Source Registry (Section 5) with status `PERMITTED` are collected. Others are link-only. |
| P10 | Privacy by default | No usernames, handles, phone numbers or emails are stored. Quotes are short and link to the original. |
| P11 | Recency matters | Every item shows its year. Items older than 4 years are marked "Older". |
| P12 | Sample data is always labelled | `data_origin = 'SAMPLE'` renders a "Sample" tag. Footer states the demo includes sample data. |
| P13 | Honesty about NIRF | NIRF figures are labelled "Institution's NIRF submission" (self-reported to NIRF), not "audited". |

---

## 3. Users and journeys

One clean interface. **No role switcher, no admin screens in the demo.** Data loading is done by scripts.

**Primary user: a student (or parent) choosing a college.**

1. **Look up a college** → Home search → College page → read Claim vs Evidence, Placement Reality, Student Voice, Photos.
2. **Check a claim** → type or paste "highest package 50 LPA at X" → verdict card with evidence.
3. **Decide between options** → "Help me decide" → 4–5 tap-to-choose questions → exactly **two** recommended options side by side with sourced reasons.
4. **Compare two colleges directly** → pick any two → side-by-side with differences highlighted and a plain-language summary tied to evidence.

**Secondary audience: judges.** A single "Sources & Method" page explains where every type of data comes from.

---

## 4. Features and priority

### MUST (the demo fails without these)
- **F1 Home (search-first).** Headline, one large search bar, a few featured college cards, two entry points: "Check a claim", "Help me decide".
- **F2 College page.**
  - Header: name, city, type (private/government), programs in database, annual tuition range with year and source, "Data as of".
  - **Claim vs Evidence** (the centrepiece): claim cards in three columns — *College says* · *Official data* · *Students say* — with verdict chip and confidence.
  - **Placement Reality**: median salary, placed / graduating, higher studies, for up to 3 years, per program where available; visible denominators; missing values shown as "Not reported".
  - **Student Voice**: fixed topics, each with mention count, stance bar, 2 short quotes with source and year, "Not enough data" when below threshold.
  - **Sources**: every source used on the page, with type, date and link.
- **F3 Check a claim (ClaimCheck).** Free-text claim → structured claim (AI parse, user confirms if unsure) → rule-based verdict → evidence card with "why".
- **F4 Help me decide.** Chip questions → two options + reasons + "why others weren't shown".

### SHOULD
- **F5 Compare two.** Side-by-side columns; differences highlighted; AI summary bound to the shown fields only.
- **F6 Photos by source.** A photo strip on the college page; each photo labelled with its source and year; pop-up/stagger animation on load.
- **F7 Trust signals panel.** Small collapsed panel under Student Voice: near-duplicates grouped, posting bursts, generic extreme posts down-weighted. Signals, never verdicts.

### COULD (only after MUST and SHOULD work)
- **F8 Floating photos on Home.** As the user types and a college matches, its permitted photos drift in around the search bar; when the query changes they drift out and new ones drift in. Clicking a photo opens that college's photo section.
- **F9 Ask CampusProof.** On the college page: a question box that answers only from stored evidence, cites it, and says "I don't have evidence for that" otherwise.
- **F10 Live fetch.** A button that pulls fresh posts for a college through the official APIs during the demo (only if quotas and network allow).
- **F11 Google Maps panel.** Live Places API reviews/photos with required attribution, never stored.

### WON'T (deliberately excluded)
- Marks/rank-based college predictor.
- 0–10 aspect scores, match percentages, a single "truth score".
- Scraping Quora, Shiksha, Careers360, Collegedunia, or any site without permission. Reddit's unauthenticated `.json` endpoints. Jina/Firecrawl-style extraction of review portals.
- Photos from general image search.
- Logins, payments, notifications, admin dashboards, college-side accounts.
- A chatbot as the main interface.

---

## 5. Data sources

### 5.1 Source Registry (seeded into the `sources` table)

| Source | Type | Status | How used |
|---|---|---|---|
| NIRF institutional data submissions (PDF per institution, per year) | OFFICIAL_SUBMISSION | PERMITTED (public) | Entered by hand or parsed from PDF: graduating in minimum time, placed, median salary of placed graduates, higher studies — per program and year. Link + year on every figure. |
| College's own placement report / fee page | INSTITUTION_PUBLISHED | PERMITTED (public page, short facts with link) | Fees, published highest package if stated, claims. |
| College ads / website headline claims | CLAIM_SOURCE | PERMITTED (short quote + link + capture date) | Claims to be checked. |
| Reddit (official Data API via PRAW, OAuth) | STUDENT_VOICE | PERMITTED within API terms | Posts/comments mentioning the college in relevant subreddits. |
| YouTube Data API (commentThreads on campus-tour / review videos) | STUDENT_VOICE | PERMITTED within API terms | Comments; video thumbnails as photos (linked). |
| Team Google Form (consent checkbox) | SURVEY | PERMITTED (consent) | First-hand reviews and optional photos from students. |
| Wikimedia Commons | PHOTO | PERMITTED with licence + credit | Campus photos. |
| Google Places API | STUDENT_VOICE / PHOTO | PERMITTED live only, attribution, no storage | COULD feature only. |
| Quora, Shiksha, Careers360, Collegedunia | DISCUSSION | LINK_ONLY | "More discussions" links (search URLs). Nothing copied. |
| AISHE | OFFICIAL_CONTEXT | PERMITTED | Later; not needed for the demo. |

### 5.2 Data origin labels (every row)
`OFFICIAL` · `INSTITUTION` · `REDDIT_API` · `YOUTUBE_API` · `SURVEY` · `SAMPLE` · `COMMONS` (licensed Wikimedia Commons photo) · `USER` (a claim typed by the person using the app)

On the Sources & Method page these are grouped into four kinds: **Official** · **Institution** · **Students** (Reddit, YouTube, Survey) · **Sample**. Photo credits name their licence.

**Program labels:** NIRF reports placements for "UG 4-year" as one block. Use each college's Engineering-category submission and label figures "B.Tech (all branches) · UG 4-year".

### 5.3 Demo data strategy (hybrid)
- **Real:** NIRF numbers for the featured colleges (entered by hand from the PDFs, with links). Real headline claims captured from official pages/ads (short, with link and capture date).
- **Real if collection is allowed before/at the event:** Reddit and YouTube comments collected through the official APIs; Google Form responses.
- **Sample (labelled):** anything else needed to make a flow complete (for example a sparse college's student voice). Always `data_origin = 'SAMPLE'` with a visible tag.
- **Retention:** store `collected_at`; `tools/purge.py` deletes API-collected text after the event (YouTube policy requires refresh/deletion within 30 days; Reddit recommends deleting stored content promptly).

### 5.4 Colleges
- **Database:** 8–10 colleges whose NIRF submissions are available.
- **Featured in the demo:** 3 (to be confirmed by the team; GLA University is a natural candidate).
- **SRHU (host):** may exist in the database but is **not featured** in the scripted demo.
- Programs: start with **B.Tech (UG 4-year)**, optionally MBA. Same program across colleges so comparisons are fair.

---

## 6. Logic

### 6.1 Claim parsing (AI-assisted)
Input: free text, e.g. "GLA highest package 50 LPA 2025" or a captured claim.
The AI returns JSON only:
```json
{
  "college_hint": "GLA University",
  "metric": "HIGHEST_SALARY | MEDIAN_SALARY | AVERAGE_SALARY | PLACEMENT_RATE | STUDENTS_PLACED | RECRUITERS_COUNT | FEES | OTHER",
  "value": 5000000,
  "unit": "INR_PER_YEAR | PERCENT | COUNT",
  "year_hint": "2024-25 | null",
  "program_hint": "B.Tech | null",
  "denominator_stated": "placed/registered | placed/eligible | none",
  "parse_confidence": "high | low"
}
```
If `parse_confidence` is low or the metric is `OTHER`, the UI asks the user to confirm the metric and college with chips. The parsed claim is stored before checking.

### 6.2 Verdict rules (deterministic Python)
Evidence = official/institution metrics for the same college. Comparison checks metric, program, year and denominator.

| Situation | Verdict |
|---|---|
| Same metric, program and year; value within ±5% | SUPPORTED |
| Same metric; value within ±5% but different year or program | PARTLY_SUPPORTED ("matches, but for 2022–23") |
| Same metric, program, year; value differs by 5–15% | PARTLY_SUPPORTED ("close, but not the same") |
| Same metric, program, year; value differs by more than 15% | CONFLICTING ("differs from official data") |
| Placement-rate claim with no stated denominator, and official placed ÷ graduating is lower | PARTLY_SUPPORTED ("depends on the denominator: official placed ÷ graduating is X%") |
| Claim metric not reported officially (e.g. HIGHEST_SALARY when only the median is reported) | UNVERIFIED, with context ("Official data reports the median, not the highest: ₹X, Y of Z placed, 2023–24") |
| No comparable official evidence at all | UNVERIFIED |
| Highest package stated in the institution's own published report | PARTLY_SUPPORTED at most ("stated by the institution; describes one student; median is ₹X") |

Thresholds live in `config.py` so they are easy to explain and change.

### 6.3 Confidence rules
- **HIGH:** official submission, same year and program, denominator present.
- **MEDIUM:** official but different year or program, or institution-published only.
- **LOW:** only student-reported evidence, single source, or data older than 4 years.
Reasons are stored as a list and always shown ("Official source", "Same year", "Denominator present").

### 6.4 Plain-language summaries (AI-assisted, bounded)
The AI receives only the verdict fields and evidence rows and writes 1–2 sentences. It must not add numbers that are not in the input. Validate: every number in the output must appear in the input; otherwise fall back to a template sentence. Cache every summary.

### 6.5 Student Voice pipeline
1. **Collect** (scripts): Reddit API search per college in relevant subreddits; YouTube comments on 3–5 chosen review/campus videos per college; Google Form CSV import.
2. **Clean:** drop usernames and handles; strip phone numbers, emails, @mentions; keep `posted_at`, `url`, `platform`; drop empty or non-text items.
3. **Deduplicate:** normalise text; group near-identical items (simple similarity); keep one, record group size.
4. **Tag (AI, JSON, batched per college):**
```json
{
  "relevant": true,
  "topics": ["ATTENDANCE", "MESS_FOOD"],
  "stance": {"ATTENDANCE": "NEGATIVE", "MESS_FOOD": "MIXED"},
  "specificity": 0,
  "has_numbers": true,
  "key_detail": "75% biometric attendance enforced",
  "is_spam_or_abuse": false
}
```
   `specificity`: 0 = generic ("worst college ever"), 1 = some detail, 2 = concrete (rule, number, named facility).
   Many comments are in Hinglish or mixed scripts; the prompt must handle them, and simple keyword or TextBlob-style sentiment must not be used.
5. **Store** in `voice_items` with origin, date, link, tags.
6. **Aggregate** per college × topic: total mentions, counts by stance, count of detailed (specificity 2) mentions, year range, top 2 quotes (most specific, most recent, different stances when possible).

Fixed topics: `PLACEMENTS`, `ACADEMICS_FACULTY`, `ATTENDANCE`, `HOSTEL`, `MESS_FOOD`, `FEES_HIDDEN_COSTS`, `CAMPUS_LIFE`, `INFRASTRUCTURE_LABS`, `LOCATION_COMMUTE`, `ADMINISTRATION`.

### 6.6 Thresholds and honesty
- Fewer than **5** relevant mentions for a topic → "Not enough data (n mentions)".
- Items older than **4 years** → "Older" tag; aggregation shows the year range.
- Quotes: maximum about 25 words, ellipsis if trimmed, always linked.

### 6.7 Trust signals (never verdicts)
- **Near-duplicates:** "6 near-identical posts grouped as 1."
- **Bursts:** many posts about one college on the same day → "Unusual burst on 12 Mar 2025."
- **Generic extremes:** specificity 0 with strong stance → counted, but not used as quotes and marked "less detailed".
- Display text: "Signals for review, not proof of manipulation."

### 6.8 Help me decide (no percentages)
Questions (one per screen, chips):
1. Program (B.Tech / MBA / …)
2. Annual tuition budget band (chips, e.g. under ₹1L, ₹1–2L, ₹2–3L, above ₹3L)
3. Location (states/cities present in the database, or "Anywhere")
4. What matters most — pick up to 3: Placements · Attendance flexibility · Hostel & food · Faculty & academics · Campus life · Lower fees
5. Dealbreakers (optional): Strict attendance · Poor hostel · Hidden costs

Logic:
- **Hard filters:** program offered; tuition within budget (unknown tuition → listed under "Couldn't check fees"); location.
- **Priority ranking:** each priority maps to evidence (Placements → official median and placed ÷ graduating; Attendance flexibility → share of lenient mentions if enough data; Hostel & food → positive share; Faculty → positive share; Campus life → positive share; Lower fees → official tuition). For each priority, colleges are ordered; ranks are summed; missing evidence is neutral and shown as "no evidence".
- **Output:** exactly **two** options ("Strongest fit" and "Also consider") with 2–4 reasons each, every reason linked to its evidence; a collapsed "Why the others weren't shown" list.

### 6.9 Compare two
Side-by-side columns for the same program: tuition, median salary, placed ÷ graduating (3 years), claim verdicts, topic stances with counts, data freshness. Cells where the colleges differ meaningfully are highlighted. AI summary (bounded as in 6.4): "If placements matter most, A has the higher official median (₹X vs ₹Y, 2023–24). If attendance flexibility matters, B's students report it more lenient (9 of 12 vs 3 of 15)."

---

## 7. Data model (MySQL 8)

```
colleges(id, slug, name, city, state, type, website_url, is_featured, is_host, data_as_of)
programs(id, college_id, name, level, duration_years)
sources(id, name, type, status, url, captured_at, notes, data_origin)
metrics(id, college_id, program_id, metric, value, unit, academic_year,
        numerator, denominator, denominator_label, source_id, data_origin, notes)
fees(id, college_id, program_id, annual_tuition, other_fees_note, academic_year, source_id, data_origin)
claims(id, college_id, program_id, raw_text, metric, value, unit, year_hint,
       denominator_stated, origin, source_id, captured_at, data_origin)
claim_checks(id, claim_id, verdict, confidence, reasons_json, evidence_metric_ids_json,
             summary_text, rule_version, created_at)
voice_items(id, college_id, platform, url, excerpt, posted_at, collected_at,
            topics_json, stance_json, specificity, has_numbers, key_detail,
            dup_group_id, is_spam_or_abuse, data_origin)
topic_summaries(id, college_id, topic, mentions, positive, negative, mixed,
                detailed, year_min, year_max, quote_ids_json, enough_data, refreshed_at)
signals(id, college_id, kind, description, item_ids_json, created_at)
photos(id, college_id, url_or_path, platform, credit, licence_note, source_url,
       category, year, data_origin, is_live_only)
ai_cache(id, kind, input_hash, output_json, model, created_at)
decide_sessions(id, answers_json, result_json, created_at)
```
No usernames are stored anywhere.

v1.1 additions (see `DECISIONS.md` I6–I9):
- `colleges.data_origin`, so a sample college can never pass as real.
- `sources.college_id` (NULL for Source Registry rows) and `sources.is_registry`. `data_origin` may be NULL only on registry rows, which describe a kind of source rather than a piece of data.
- `voice_items.platform` and `photos.platform` include `SAMPLE`; sample items never name a real platform.
- `claim_checks.confidence` is NULL when the verdict is `UNVERIFIED`.

---

## 8. Architecture and stack

| Layer | Choice |
|---|---|
| Backend | Python 3.11+, FastAPI |
| Pages | Jinja2 templates, one shared CSS file with design tokens, small vanilla JS |
| Database | MySQL 8 via `mysql-connector-python`, hand-written SQL |
| AI | Gemini API (check Google's current docs for the SDK package and a free-tier Flash model); JSON output; every call cached in `ai_cache` |
| Reddit | PRAW with OAuth credentials from `.env` |
| YouTube | Google API client, `commentThreads.list`, API key from `.env` |
| Charts | Plain HTML/CSS or inline SVG bars (no chart library, works offline) |
| Fonts | Inter, bundled locally (fallback: system-ui) |

```
campusproof/
  CAMPUSPROOF_BUILD_SPEC.md   CLAUDE.md   PROGRESS.md   DECISIONS.md   .env.example
  app/
    main.py          routes
    db.py            MySQL helpers
    config.py        thresholds, topic list, budget bands
    claims.py        parse + verdict rules
    voice.py         aggregation, thresholds, signals
    decide.py        filters + ranking
    compare.py
    ai.py            Gemini calls, JSON validation, cache, number check
    templates/       base.html + pages + components
    static/css/tokens.css  static/css/app.css  static/js/  static/fonts/  static/photos/
  sql/schema.sql  sql/seed_colleges.sql  sql/seed_sources.sql
  data/official/*.json   (NIRF numbers per college, with source links)
  tools/collect_reddit.py  collect_youtube.py  import_form.py
        analyze_voice.py  build_summaries.py  purge.py  reset_demo.py
  docs/
```

---

## 9. Design system

### 9.1 Feeling
Calm, credible, spacious, premium. Think of a well-made banking or government-data product, not a coupon site. Few words, strong typography, generous white space, one accent colour. Nothing explains itself in paragraphs; the evidence speaks.

### 9.2 Colour tokens (`static/css/tokens.css`)
```css
:root {
  /* Brand */
  --ink:        #12263F;  /* navy: headings, header, official data — trust, authority */
  --accent:     #0E7C7B;  /* teal: buttons, links, focus, student voice — clarity, verified */
  --accent-soft:#E6F3F3;

  /* Surfaces */
  --canvas:     #F6F8FA;  /* page background */
  --surface:    #FFFFFF;  /* cards */
  --border:     #E3E8EE;
  --text:       #1A2433;
  --muted:      #5E6B7A;

  /* Verdicts (used only for verdict chips, stance bars, highlights) */
  --supported:      #1E8E5A;  --supported-bg:   #E8F5EE;
  --partly:         #C98A0B;  --partly-bg:      #FFF6E0;
  --conflicting:    #C2453D;  --conflicting-bg: #FBEAE8;
  --unverified:     #8792A2;  --unverified-bg:  #EEF1F4;

  /* Shape and depth */
  --radius-card: 16px;  --radius-chip: 999px;  --radius-input: 14px;
  --shadow-card: 0 1px 2px rgba(18,38,63,.06), 0 8px 24px rgba(18,38,63,.06);

  /* Spacing scale (8px base) */
  --s1:4px; --s2:8px; --s3:12px; --s4:16px; --s5:24px; --s6:32px; --s7:48px; --s8:64px; --s9:96px;
}
```
v1.1 additions (the palette above is unchanged):
```css
  /* Darker label text for verdict chips: passes WCAG AA (4.5:1) on each -bg */
  --supported-text:   #17704A;
  --partly-text:      #8A5A00;
  --conflicting-text: #A8352E;
  --unverified-text:  #556170;
  --accent-strong:    #0B6665;  /* teal text on --accent-soft, hover states */

  /* Student Voice stance bars: calm, never alarming */
  --stance-positive: #0E7C7B;  /* teal */
  --stance-mixed:    #C5CED8;  /* light grey */
  --stance-negative: #3D4F66;  /* dark slate */
```

Rules:
- Red appears **only** for CONFLICTING. Grey means "we don't know", not "bad".
- Verdict colours are used as-is for dots, bars and borders. Chip label text uses the `-text` shades.
- Stance bars use the stance tokens, never the verdict colours, and always carry a text label ("14 strict · 3 mixed · 2 lenient").
- In the Claim vs Evidence card: *College says* column in neutral ink, *Official data* in navy, *Students say* in teal.
- Text contrast must pass WCAG AA on white and canvas.

### 9.3 Typography
- Inter (bundled). Body **18px** (readable on a projector), line-height 1.55.
- H1 48/56 bold · H2 32/40 semibold · H3 22/30 semibold · Small 15/22 · Label 13/18 uppercase letter-spaced, muted.
- Numbers use `font-variant-numeric: tabular-nums`. Big figures (₹ values, counts) 36–44px semibold.

### 9.4 Layout
- Max content width 1120px, centred; generous side padding.
- Sections separated by 64–96px of space, not lines.
- Cards: white, 16px radius, soft shadow, 24–32px padding.
- One primary action per screen.
- Works at laptop and phone widths (judges may scan a page on a phone).

### 9.5 Components
- **Top bar:** logo left; right side only "Check a claim" and "Help me decide". No menus, no role switcher.
- **Search bar:** large (64px tall), rounded, subtle shadow, placeholder "Search a college or paste a claim…", instant suggestions dropdown (college cards with city and type).
- **College card:** name, city, type, 1–2 key figures (official median, tuition) with year, small photo if available.
- **Verdict chip:** pill with icon + label (Supported / Partly supported / Conflicting / Unverified) in verdict colours.
- **Confidence tag:** "High confidence" etc. with a tooltip/expand listing reasons. Shown **only** on Supported, Partly supported and Conflicting. An Unverified card shows its reason instead ("Official data reports the median, not the highest").
- **Claim card (centrepiece):** claim text on top; three columns: College says · Official data · Students say; verdict chip + confidence; one-line "why"; source links with years at the bottom.
- **Metric tile:** big number, label, "placed 412 of 780 (2023–24)", source link.
- **Topic row:** topic name · mention count · stance bar (positive/mixed/negative segments) · "detailed: n" · year range · expand to 2 quote cards.
- **Quote card:** short excerpt, platform icon, year, "View original" link, "Older" tag if applicable. No usernames. A sample quote says "Sample quote", never a real platform name.
- **Photo tile:** rounded image, small caption "From a Reddit post · 2025" or "Wikimedia Commons · CC BY-SA · credit".
- **Chips:** large tap targets for Help me decide; selected state in accent.
- **Tags:** "Sample", "Older", "Not reported", "Not enough data" — small, muted, never alarming. A label shared by every item in a section ("Sample", a common source) appears **once in the section header**. An item gets its own label only where it differs from the rest. Every tile still shows its year.
- **Empty states:** one calm sentence + what would fill it.
- **Footer:** "Demo includes sample data where marked" · Sources & Method link · one disclaimer line: "CampusProof shows evidence, not verdicts on institutions. Confidence reflects source quality, recency and completeness, not a guarantee of truth."

### 9.6 Motion
- Subtle: 150–250ms ease-out fades and lifts on hover.
- Photo pop-in: tiles scale 0.92→1 and fade in with ~80ms stagger.
- Floating photos (F8): tiles drift in from the edges and settle around the search bar; on query change they drift out; respect `prefers-reduced-motion` (fade only).
- No bouncing, spinning or confetti.

---

## 10. Screens

### S1 Home
```
┌────────────────────────────────────────────────────────────────┐
│ CampusProof                         Check a claim  Help me decide│
├────────────────────────────────────────────────────────────────┤
│                                                                │
│        Don't trust the brochure. Trust the evidence.           │
│   Claims, official data and student voices — side by side.     │
│                                                                │
│    ┌──────────────────────────────────────────────────────┐    │
│    │ 🔍  Search a college or paste a claim…               │    │
│    └──────────────────────────────────────────────────────┘    │
│        (F8: photos drift in around the search bar)             │
│                                                                │
│   Featured colleges                                            │
│   ┌───────────┐ ┌───────────┐ ┌───────────┐                    │
│   │ College A │ │ College B │ │ College C │                    │
│   │ Median ₹X │ │ Median ₹Y │ │ Median ₹Z │                    │
│   │ 2023–24   │ │ 2023–24   │ │ 2023–24   │                    │
│   └───────────┘ └───────────┘ └───────────┘                    │
├────────────────────────────────────────────────────────────────┤
│ Demo includes sample data where marked · Sources & Method      │
└────────────────────────────────────────────────────────────────┘
```
If the search text looks like a claim (contains a number with LPA/%/₹ or words like "highest", "placement"), pressing Enter opens Check a claim pre-filled.
v1.1: "Check a claim" and "Help me decide" appear **only in the top bar**. The hero holds just the headline, the subline and the search bar.

### S2 College page
```
College A · City, State · Private · B.Tech     Last checked 24 Nov 2026
Tuition ₹1.9L/yr (2025–26, fee page)               [ Compare with… ]

CLAIM VS EVIDENCE
┌──────────────────────────────────────────────────────────────┐
│ "Highest package ₹50 LPA"                                     │
│ College says      │ Official data          │ Students say     │
│ ₹50 LPA highest   │ Median ₹6.2 LPA        │ 11 mentions of   │
│ (website, 2025)   │ 412 of 780 placed      │ placements       │
│                   │ B.Tech 2023–24 · NIRF  │ 6 neg · 2 mixed  │
│ ● UNVERIFIED                                                  │
│ Official data reports the median, not the highest.           │
└──────────────────────────────────────────────────────────────┘
(v1.1: Unverified shows its reason, not a confidence level. "Students say" shows counts, not a free-text judgement.)
(2–3 claim cards; "Check another claim" link)

PLACEMENT REALITY
[Median salary tiles ×3 years] [Placed of graduating bars ×3 years]
[Higher studies count] · every tile: year + NIRF link

STUDENT VOICE                       Based on n mentions, 2022–2026
Attendance    ███████░░░  14 of 19 strict · detailed 8      ▸
Mess & food   ████░░░░░░  mixed · 12 mentions               ▸
Hostel        Not enough data (3 mentions)
… (expand shows 2 quote cards each)
▸ Signals for review (collapsed)

PHOTOS            (staggered pop-in; captions show source + year)

SOURCES           (list: type · name · year · link)
More discussions: Quora · Shiksha · Careers360 (open externally)
```

### S3 Check a claim
```
Check a claim
┌───────────────────────────────────────────────┐
│ e.g. "College A highest package 50 LPA"       │
└───────────────────────────────────────────────┘
We read this as:  [College A ▾] [Highest salary ▾] [₹50 LPA] [2024–25 ▾]
                                           [ Check ]
→ Result: the same Claim card as on the college page, full width.
```

### S4 Help me decide
```
Step 2 of 5   ● ● ○ ○ ○
What's your yearly tuition budget?
[ Under ₹1L ] [ ₹1–2L ] [ ₹2–3L ] [ Above ₹3L ] [ Not sure ]
                                   [ Back ]  [ Next ]
```
Result:
```
Your two strongest options
┌──────── Strongest fit ────────┐ ┌──────── Also consider ────────┐
│ College A                     │ │ College C                     │
│ ✓ Within budget (₹1.9L, 25–26)│ │ ✓ Within budget (₹1.6L)       │
│ ✓ Higher official median      │ │ ✓ Attendance reported lenient │
│ ! Attendance reported strict  │ │ ! Lower placed share          │
│ [ View evidence ]             │ │ [ View evidence ]             │
└───────────────────────────────┘ └───────────────────────────────┘
[ Compare these two ]      ▸ Why the others weren't shown
```

### S5 Compare two
Two columns, same rows, differences highlighted with `--accent-soft`; bounded AI summary at the top; every value with year and source.

### S6 Sources & Method
One page: the four data origins, what each is used for, what is link-only, how verdicts and confidence are decided (the tables from Section 6), privacy and retention. Written plainly, short.

---

## 11. Build order (24-hour plan)

If pre-building is allowed, do M0–M3 before the event. If not, follow the hours below on site.

| Milestone | Hours | Done when |
|---|---|---|
| M0 Setup + design preview | 0–2 | Tokens + components + static Home and College page with sample data. **Stop for approval.** |
| M1 Schema + official seed | 2–4 | Tables exist; featured colleges' NIRF figures and fees loaded with sources; `reset_demo.py` works. |
| M2 Home + College page (official data) | 4–8 | Search works; college page shows header, Placement Reality, Sources from real data. |
| M3 ClaimCheck | 8–11 | Parse → confirm → verdict → card; captured claims render on college pages; rules unit-tested. |
| M4 Student Voice | 11–15 | Collectors (or imported data) → tagging → summaries → topic rows with counts, quotes, thresholds, signals. |
| M5 Help me decide + Compare | 15–18 | Chips → two options with reasons; compare page with bounded summary. |
| M6 Photos | 18–20 | Photo strip with sources and pop-in; F8 floating photos only if time remains. |
| M7 Freeze + rehearse | 20–24 | Reset to clean demo data; full demo run twice; backup screen recording; judge Q&A practice. **No new features.** |

Fallbacks: if the AI API fails, claim parsing falls back to the chip form and summaries to templates. If collection fails, pre-collected or labelled sample voice data is used.

---

## 12. Demo script (about 4 minutes)

1. **Problem (30s):** the ₹60 LPA billboard vs the typical outcome; reviews you can't trust.
2. **Search (20s):** type a featured college; (photos drift in).
3. **Claim vs Evidence (60s):** the highest-package card → UNVERIFIED with context; a placement-rate claim → PARTLY_SUPPORTED because of the denominator.
4. **Student Voice (40s):** attendance topic with counts and two dated quotes; one topic showing "Not enough data" — "we say when we don't know".
5. **Help me decide (50s):** five taps → two options with sourced reasons → Compare.
6. **Close (20s):** Sources & Method; "Evidence first. Explain uncertainty. Empower choice."

Let a judge type any claim into Check a claim if time allows.

---

## 13. Likely judge questions (prepare answers)

1. Where does your data come from, and are you allowed to use it? → Source Registry; official APIs; link-only for the rest.
2. Isn't NIRF data self-reported? → Yes; labelled as the institution's submission; confidence reflects that.
3. How do you detect fake reviews? → We don't claim to; we show signals and weight detailed, recent, deduplicated mentions.
4. Why not ChatGPT? → Section 1.
5. What does the AI actually do? → Parses claims, tags comments, writes bounded summaries; rules decide verdicts.
6. What if a college has little data? → "Not enough data", never a guess.
7. Could this defame a college? → Neutral wording, sources on everything, no accusations.
8. How does it scale? → Add sources to the registry; NIRF covers thousands of institutions; collectors run per college.
9. Is this real data? → Official numbers are real; marked items are sample.
10. Privacy? → No usernames stored, short linked quotes, deletion after the event.

---

## 14. Open items (team to decide)

1. Event rule: can code and data be prepared before the event?
2. Exact nature of the 7-day Reddit access (Reddit developer access vs a third-party service).
3. The 3 featured colleges and the 8–10 in the database.
4. Team roles (suggested: Rishabh — backend, DB, integration; one member — NIRF data entry and claims capture; one member — Reddit/YouTube collection and Google Form; one member — pitch, slides, demo script and Q&A).
5. Link to the floating-photos inspiration project (F8 is specified independently above).
6. Demo duration and format at the venue.
