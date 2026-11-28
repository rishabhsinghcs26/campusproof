# CampusProof AI: Version 2 Build Brief

Read this whole file before writing any code. It replaces the build plan in
CAMPUSPROOF_BUILD_SPEC.md where the two disagree. Keep everything from the old
spec that this file does not change (stack, design tokens, privacy rules).

---

## 0. Instructions for Claude Code (read first)

**Time limit: about 60 minutes.** Work in the priority order of section 9 and
commit + push after each step, so whatever is finished is demo-ready.

1. Read this file, CLAUDE.md, PROGRESS.md and DECISIONS.md. Record in
   DECISIONS.md: "Version 2 adopted on 28 Nov: 4-pillar CampusProof Score,
   tiers by points, survey reviews shown, Find my fit, AI summary, Ask
   CampusProof chat."
2. Reuse what already exists (FastAPI, Jinja2, MySQL, tokens.css, ai.py,
   claim checking). Don't rebuild working parts.
3. Before coding, tell me in 5 lines what already exists and what you'll add.
   Then build without waiting, unless something needs my decision.
4. **Ask me** only for decisions that change what users see. Give 2-3 options
   with your recommendation. If I don't answer within your next step, take
   the recommended option and log it under "Decided while Rishabh was busy".
5. **Never invent data.** If a value is missing, show "Not added yet" and list
   it for me. Anything made up for a demo must carry a visible "Sample" tag.
6. Keep code simple; I must explain it to judges. No React, no build tools.
7. If something fails twice the same way, stop retrying, note it, move on.
8. After each step: run it, commit, push, update PROGRESS.md, and give me a
   3-line summary.

---

## 1. What CampusProof is (the vision)

**One line:** CampusProof shows whether a college's story adds up, by scoring
it on official data, real students, verified alumni and accreditation, with
every number traceable to its source.

**Taglines:** "Don't trust the brochure. Trust the evidence."

**The problem:** Colleges advertise "95% placement" and "₹1.6 crore highest
package". Review portals earn from colleges, show star ratings that can be
bought, and never check claims. Students and parents spend lakhs (often loans)
on unchecked promises.

**What makes us different (say this to judges):**
- We check claims against the college's own government filings (NIRF, NAAC).
- We score on four separate pillars, shown separately, never one black box.
- Students choose what matters to them; the ranking changes with their needs.
- Every number shows its source and year. AI only summarises our data; it
  never invents numbers or decides scores.

**What it is NOT:** not a marks/rank predictor, not a star-rating review site,
not a chatbot-first product.

---

## 2. What we've done so far (history, short)

- Nov 26: spec, design system (M0) and setup on GitHub (private repo).
- Nov 27: event started; Google Form built (no sign-in, optional name, consent);
  collected 50+ genuine responses per college; judges' Evaluation 1 asked about
  novelty, feasibility, fake reviews, "college will lie" and data sources.
- Nov 27 night: Evaluation 2 asked how data is collected and **what algorithm**
  turns data into results. This version answers that with a clear, explainable
  algorithm (section 4).

---

## 3. Data: what we have and how it's loaded

### 3.1 Student survey (our Google Form) – REAL, show it
- File: `data/survey/responses.csv` (Rishabh puts it there). Must be
  git-ignored. Never commit it.
- First, print the CSV's column headers and map them to our fields. The form
  had: optional name, college (typed), year, course, consent, placements match,
  internship questions (seniors), admission promise + "did it come true",
  yearly cost vs told, extra costs, a grid of 10 topics (Good/Mixed/Bad/Don't
  know), and "one thing every new student should know".
- **Drop the name column completely** on import. It never reaches the
  database, the site or GitHub.
- Keep only rows where consent is ticked.
- College names are typed, so normalise them ("GLA", "gla univ", "G.L.A." →
  GLA University). Print the distinct names with counts and ask me to confirm
  the mapping. Unmatched names go to a "needs review" list, never guessed.
- The file may be CSV or Excel (.xlsx); read either (pandas/openpyxl).
- Note: our own form was filled in a short campaign, so a "burst" of responses
  is expected. Run burst detection only for public-platform reviews, not for
  our form.

### 3.1a Review quality and flagging (we flag and explain, we never silently delete)
Rules decide the flags; Gemini only helps rate detail. Every flag has a short,
neutral reason that is shown on the site.

| Flag | How it's detected | Effect |
| --- | --- | --- |
| Test / junk | Text like "test", "asdf", random letters, under 15 characters with no grid answers | Excluded |
| Duplicate | difflib similarity ≥ 0.85 with an earlier response | Excluded (first copy kept) |
| Straight-lining | All 10 grid rows given the same answer (all Bad or all Good) AND the text answers are vague or empty | Excluded from scores |
| Low detail | Gemini rates detail 0 (vague, no specific experience) | Counted at half weight |
| Team test | Response IDs listed in `data/survey/review_overrides.json` (e.g. our own trial entries) | Excluded |

- Gemini detail rating: send review texts in batches of about 20 and get back
  JSON `{id, detail: 0|1|2, reason}` (0 = vague, 1 = some detail,
  2 = specific experience with facts). Cache it. If Gemini is unavailable,
  use a fallback: detail = 0 if text is under 40 characters, else 1.
- On the college page, flagged responses sit in a collapsed
  "Filtered out (N) – why?" section, each with its reason chip
  ("Too short", "Duplicate", "Same answer for every question").
  This shows judges our filtering is transparent.
- Never flag a review just because it's negative. A detailed negative review
  counts fully.

### 3.1b Student insights (themes) – AI labels, Python counts
- Gemini tags each review text (batched, cached) with: one of the 10 topics,
  stance (good/mixed/bad), and a short "issue label" in 2-4 words
  (e.g. "exam fees unclear", "hostel food quality", "strict attendance").
- Python (not AI) groups similar issue labels (lowercase, simple synonym
  merge) and counts them. Counts are always computed in code, never by Gemini.
- Per college, compute:
  - **Most common problem:** the bad/mixed issue label with the highest count
  - **Biggest strength:** the good issue label with the highest count
  - **What confuses students most:** issues tagged as unclear/confusing
    (fees, exams, rules) with the highest count
  - **Most unique issue:** an issue mentioned by only one student but with
    detail = 2 (specific), shown as "one student reported"
  - Each with its count ("18 of 52 students") and one short example quote
    (no names).

### 3.2 College profiles – official data
- File: `data/colleges.json`, one object per college. Create it with every
  college found in the survey. Fill what you can only from data we give you;
  leave the rest `null` and give me a list of missing fields so a teammate
  (Akshat) fills them while you build.

```json
{
  "slug": "gla-university",
  "name": "GLA University",
  "city": "Mathura",
  "aliases": ["gla", "gla university", "g.l.a", "gla mathura", "gla greater noida"],
  "official": {
    "nirf_engineering_band": "151-200",   "nirf_year": 2025,
    "naac_grade": null,                   "nba_accredited": null,
    "btech_median_salary_lpa": null,      "median_year": null,
    "graduating_min_time": null,          "placed": null,
    "annual_tuition_btech_inr": null,
    "disclosure": {
      "nirf_data_public": null, "median_disclosed": null,
      "fee_structure_public": null, "naac_report_public": null,
      "data_within_2_years": null
    }
  },
  "claims": [
    {"text": "exact words", "url": "", "captured": "2026-11-27",
     "metric": "placement_rate|highest_package|median_package|average_package|nirf_rank|other",
     "value": null, "year": null, "verdict": null}
  ],
  "alumni": [
    {"grad_year": 2025, "branch": "CSE", "role": "", "company": "",
     "package_lpa": null, "verified_via": "LinkedIn (manual)",
     "verified_on": "2026-11-28", "consent_to_quote": false, "quote": null}
  ],
  "sources": {"btech_median_salary_lpa": {"label": "NIRF 2025 data", "url": "", "page": null}}
}
```

- Every official value should have an entry in `sources` (label, URL, page).
  On the site, each number links to its source.
- Alumni records: entered by hand by our team after checking public LinkedIn
  profiles or contacting alumni. **No names are stored or shown.** No scraping.

### 3.3 Storage
- Load both files into MySQL with `tools/import_v2.py` (tables: `college_v2`,
  `reviews`, `alumni_records`; keep existing tables). Hand-written SQL with
  parameters (%s).
- If the MySQL import blocks you for more than 10 minutes, load the files into
  memory at startup instead, and log that decision.

---

## 4. The algorithm (explainable, judge-ready)

All weights and thresholds live in one file, `app/scoring_config.py`, and are
shown on the Method page. Every step is plain Python; AI never sets a score.

### Step 1 – Clean
Consent filter → drop names → normalise college names → apply the flags in
section 3.1a (test/junk, duplicate, straight-lining, low detail, team test) →
excluded rows are kept aside and shown in "Filtered out – why?".

### Step 2 – Score each of the 4 pillars (each 0–100)

**Pillar 1: Official data & claims (default 25%)**
- Claim accuracy (70%): each checked claim scores Matches = 100,
  Partly matches = 60, No official record = 40, Contradicts = 0. Average them.
  Matching rules (unchanged): same metric, same year, same denominator;
  within ±5% = Matches, 5–15% = Partly, >15% = Contradicts; different year or
  average-vs-median = "Not directly comparable" (counts as No official record).
- Disclosure (30%): share of the 5 `disclosure` items that are true.
  Not disclosing lowers points, so hiding data never helps a college.

**Pillar 2: Student reviews (default 25%)**
- Per response: topic grid Good = 100, Mixed = 50, Bad = 0 ("Don't know"
  ignored); "Did the promise come true?" Yes = 100, Partly = 50, No = 0.
  Response score = average of its answered items.
- College score = **Bayesian average**, so a college with 8 reviews can't beat
  one with 80 by luck: `score = (n × mean + m × C) / (n + m)` with m = 10 and
  C = the average across all colleges.
- Also compute per-topic Good/Mixed/Bad counts (for charts and filters).

**Pillar 3: Alumni proof (default 25%)** – our LinkedIn idea, done safely
- Based on alumni records our team verified by hand (public LinkedIn profiles
  or direct contact with high-package alumni, with consent).
- Score = share of the college's headline claims (highest/average package,
  top recruiters) backed by at least one verified alumni record, averaged with
  the share of verified alumni whose role matches their degree.
- Fewer than 3 records = "Not enough data" (pillar treated as missing).

**Pillar 4: Infrastructure & accreditation (default 25%)**
- NAAC grade (40%): A++ 100, A+ 90, A 80, B++ 70, B+ 60, B 50, C 40, none 0.
- NIRF Engineering (20%): Top 100 = 100, 101–150 = 80, 151–200 = 65,
  participates but unranked = 40, not participating = 0.
- NBA accreditation (20%): yes = 100, no = 0.
- Student infrastructure rating (20%): survey grid rows "Labs &
  infrastructure", "Hostel", "Campus life", scored as in Pillar 2.
- If a field is `null`, drop it and re-weight the rest of this pillar.

### Step 3 – Combine into the CampusProof Score (0–100)
- `Score = Σ (weight × pillar)` over available pillars; if a pillar is missing,
  re-weight the others so they sum to 100%.
- **Tier is decided by points only** (same checks for every college):
  Tier 1 ≥ 80 · Tier 2 65–79 · Tier 3 50–64 · Tier 4 < 50.
- **Confidence is shown separately**, never mixed into the tier:
  High = all 4 pillars + 30 or more reviews; Medium = 3 pillars or 10+ reviews;
  Low = otherwise. Show "Based on N reviews, M of 4 pillars".

### Step 4 – Personalise ("Find my fit")
- Student sets importance sliders (0–5) for: Placements & claims (P1),
  Student experience (P2), Alumni proof (P3), Infrastructure (P4),
  Affordability.
- Inputs: max yearly fee (₹) and expected package (LPA).
- Affordability = 100 if fee ≤ budget, falling linearly to 0 at 1.5 × budget.
- Package fit = 100 if official median ≥ expected, else 100 × median / expected
  (no official median → "Not enough data", excluded).
- **Fit score** = weighted sum with the student's own weights (normalised).
  This is a weighted multi-criteria decision model; it answers "why 25%?":
  equal weights are only the default; the student decides.
- Show the top matches with a one-line reason each ("Within budget, strong
  student reviews on placements").

### Step 5 – Explain (AI, grounded)
- **AI summary** per college (Gemini): input = the computed scores, counts,
  official figures and up to 40 review texts. Output = 4 short bullets:
  strengths, concerns, who it suits, data caveats. Rules: use only the given
  data; every number must already exist in the input (reject the answer
  otherwise); cache it in `ai_cache`; label it "AI summary of N reviews and
  official data".
- **Ask CampusProof** chat (Gemini): send the student's question plus a
  compact JSON of all colleges' scores, pillars, fees, medians, review counts
  and top themes. System rules: answer only from this data, say "That's not in
  our data yet" otherwise, never invent numbers, keep answers to 3-5 lines,
  name which data each answer uses, and suggest "Find my fit" when the student
  describes preferences. If the Gemini key is missing or offline, show a calm
  "Ask is offline right now" message.

### How to explain this to judges (put this on the Method page too)
"We clean the data, score four independent pillars with fixed rules, use a
Bayesian average so small samples don't mislead, combine them with a weighted
multi-criteria model the student can re-weight, assign tiers by points, and
show confidence separately. AI only summarises the computed data and answers
questions grounded in it."

---

## 5. The website (pages and features)

**Home (search first)**
- Big centred search bar with instant suggestions as you type (match name and
  aliases). Click a suggestion → college page.
- Below it, three quiet entry points: "Find my fit", "Check a claim",
  "Ask CampusProof".
- Under that: a clean row of college cards (name, city, Score, Tier chip,
  confidence, review count).

**College page**
1. Header: name, city, CampusProof Score with Tier chip, confidence line.
2. **AI summary** card (4 bullets) right under the header.
3. **Charts:**
   - donut/ring for the overall score;
   - horizontal bars for the 4 pillar scores;
   - pie/donut "Did admission promises come true?" (Yes/Partly/No);
   - stacked bars per topic (Good/Mixed/Bad) from the survey grid;
   - pie "Where internships came from" (through college / on own / not yet),
     seniors only.
4. Official data tiles (median salary, placement rate, fee, NAAC, NIRF), each
   with year and a source link; missing values say "Not added yet".
5. Claims checked: each claim with its verdict and both numbers + sources.
6. **What students say (insights, section 3.1b):** four clean cards –
   Most common problem · Biggest strength · What confuses students most ·
   Most unique issue – each with its count and one short quote.
7. **Student reviews (genuine, from our survey):** text answers ("one thing
   every new student should know", promise vs reality, extra costs) with year
   and course chips. No names. Filter chips by topic if time allows. Show
   "N reviews from our survey". Below them, the collapsed
   "Filtered out (N) – why?" section with reason chips.

**Insights dashboard (one page across all colleges)**
- Top issues across all colleges (horizontal bar chart of issue counts).
- A simple grid: colleges as columns, top 5 issues as rows, counts in cells
  (light colour intensity, not a raw table look).
- "Most students were confused about…" headline computed from the counts.
- Total reviews used vs filtered, per college.

**Keep official data light:** show only what matters (NAAC grade, NIRF band,
yearly fee, median package, each with source). If not available, "Not added
yet". Don't build complex official-data screens.

**Find my fit**: sliders + budget + expected package → ranked matches with
reasons and fit score.

**Check a claim**: reuse the existing checker if it works; paste a claim →
verdict with sources.

**Ask CampusProof**: simple chat panel or page; grounded as in Step 5.

**Method page**: the algorithm in plain words with the weights and thresholds
from `scoring_config.py`, plus data sources and privacy rules.

**Charts library:** Chart.js saved locally in `app/static/vendor/` (download
once) so the demo works offline. Use our token colours, no default rainbow.

---

## 6. Design taste (Rishabh's taste – follow strictly)

**Feel:** premium, calm, spacious, Apple-like. Clean and sleek. Search first.
It must NOT look AI-generated.

**Use:** the existing `tokens.css` palette (ink #12263F, teal accent #0E7C7B,
canvas #F6F8FA, white surfaces, verdict colours), Inter, 16px radius cards,
generous whitespace, tabular numbers, max width ~1120px, one clear action per
screen, subtle motion only.

**Avoid (these make it look "AI made" or cheap):**
- purple/blue gradients, glowing effects, glassmorphism, neon
- sparkle ✨ icons, robot icons, "AI-powered" badges everywhere, emoji
- generic hero copy ("Revolutionising education with AI")
- clutter, long dropdowns, tables that look like raw SQL output
- explanation paragraphs on pages (keep text short; details on Method page)
- yellow warning banners, a 2014 look, a slide-deck feel
- default Chart.js rainbow colours

**Words:** neutral always. Never "fake", "lie", "fraud" about a real college.
Never "100% accurate" or "verified" for our own score.

**How I like to work:** ask before visible decisions with 2-3 options and a
recommendation; decide small things yourself and log them; short summaries;
simple code I can explain.

---

## 7. Privacy and safety rules (unchanged)

- No names, usernames or emails stored or shown. Survey names dropped on import.
- Secrets only in `.env`; survey CSV and `.env` git-ignored.
- SQL with parameters only; Jinja autoescape on; input length limits.
- Only official sources and APIs; no scraping (LinkedIn checks are manual).
- Sample data always visibly tagged "Sample".

---

## 8. Scaling plan (for the pitch and README)

1. **Now:** featured NCR colleges, B.Tech, our survey + official data.
2. **Next:** automatic NIRF PDF parsing (same template for every college);
   NAAC/AQAR placement data for cross-checks; YouTube/Reddit reviews via
   official APIs with burst and duplicate detection.
3. **Then:** verified-student reviews via college email (email discarded after
   checking); an alumni ambassador network that verifies headline packages
   with consent; a right-of-reply portal for colleges.
4. **Later:** more programs (MBA, pharmacy, law), more regions, an API for
   school counsellors.
- **Money:** free for students; never paid by colleges for scores; funding
  from grants/CSR and a counsellor/edtech API.

---

## 9. Build order for the next 60 minutes

| # | Step | Target time |
| - | ---- | ----------- |
| 1 | Survey import (CSV or Excel; consent, drop names, normalise) + flagging (3.1a) + `colleges.json` with missing-field list | 10 min |
| 2 | `scoring_config.py` + scoring engine (4 pillars, Bayesian average, score, tier, confidence) + tests for the formulas | 10 min |
| 3 | Home search with suggestions + college cards | 7 min |
| 4 | College page: header, charts, light official tiles, genuine reviews, "Filtered out – why?" | 10 min |
| 5 | Gemini tagging + student insights cards (3.1b) + Insights dashboard page | 10 min |
| 6 | Find my fit (sliders → ranked matches) | 6 min |
| 7 | AI summary + Ask CampusProof chat (grounded, cached) | 5 min |
| 8 | Method page + final check that every page loads | rest |

Commit and push after every step. If time runs out, stop at a working step.
