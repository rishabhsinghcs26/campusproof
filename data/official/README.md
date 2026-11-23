# Entering NIRF figures: step-by-step guide for teammates

Every official number on CampusProof comes from **one place only: the college's own NIRF data submission PDF**. Judges may open the PDF and check any number we show, so each figure must match the PDF exactly.

Time needed: about **20 minutes per college**, plus 10 minutes for the second person's check.

---

## What you need
- A laptop browser. Open the NIRF PDF yourself; automated tools are often blocked by the site.
- A copy of [`_template.json`](_template.json) from this folder.
- A plain-text editor (VS Code or Notepad).

## The golden rules
1. **Copy, never calculate or guess.** If the PDF doesn't show a value, write `null`. The app then shows "Not reported".
2. **Numbers only:** `620000`, not `₹6,20,000`, `6.2 LPA` or `6.2 lakh`.
3. **Years as `2023-24`:** a hyphen, four digits, then two digits.
4. **One PDF per file.** Never mix numbers from two PDFs or two ranking years.
5. **No other websites.** Shiksha, Careers360, Collegedunia and similar sites are *not* sources. Only the NIRF PDF, and for fees the college's own fee page.

---

## Step 1: Find the college's NIRF PDF
1. Go to **nirfindia.org**, open **Rankings → 2025**, then the **Engineering** category.
   - Use **Engineering**, not University or Overall. In Engineering, the "UG 4-year" block means B.Tech. In the University PDF it can also include other 4-year courses.
2. Find the college in the list and open its **data PDF**, the institution's own submitted data. The first page says it is data submitted by the institution for India Rankings 2025.
3. Copy the PDF's web address (URL) from the browser's address bar. You'll need it in Step 3.
4. Can't find an Engineering PDF for this college? **Stop and tell Rishabh in the team chat.** Don't use another category or website instead.

## Step 2: Create the college's file
1. Copy `data/official/_template.json`.
2. Rename the copy to the college's **slug**: lowercase, words joined by hyphens, e.g. `gla-university.json`.
3. Keep the `_template.json` file itself unchanged. Files starting with `_` are never loaded as data.

## Step 3: Fill in the college and the source
In the `"college"` block:

| Field | What to write |
|---|---|
| `slug` | Same as the file name without `.json`, e.g. `gla-university` |
| `name` | Full official name as written in the PDF |
| `city`, `state` | From the PDF or the college's own website |
| `type` | `PRIVATE` or `GOVERNMENT` |
| `website_url` | The college's official website |

In the `"nirf_source"` block:

| Field | What to write |
|---|---|
| `name` | `Institution's NIRF submission, 2025, Engineering category` |
| `pdf_url` | The PDF address you copied in Step 1 |
| `ranking_year` | `2025` |
| `category` | `Engineering` |
| `captured_at` | Today's date, e.g. `2026-11-25` |

## Step 4: Fill in the placement numbers
In the PDF, find the **placement and higher studies** section for **UG 4-year programs**. Column names can differ slightly between PDFs. Look for these:

| Column in the PDF (approximately) | Field in the file |
|---|---|
| Academic year (of graduation) | `graduating_year` |
| No. of students graduating in minimum stipulated time | `graduating_in_min_time` |
| No. of students placed | `placed` |
| Median salary of placed graduates (amount in Rs.) | `median_salary_inr` |
| No. of students selected for higher studies | `higher_studies` |
| *(the page you found it on)* | `pdf_page` |

Things to watch:
- **Two tables.** There may be a first table about *intake / admitted* students and a second about *graduating / placed*. We need the **graduating / placed** numbers.
- **Years.** The PDF shows the last few graduating years. Write exactly the years the PDF lists. The template has three rows; if the PDF shows a different year, change `graduating_year` to match.
- **Salary written in words.** If the salary cell also spells the amount out in words in brackets, copy only the digits.
- **Blank or missing cells** → `null`. A value of zero written in the PDF → `0`.

## Step 5: Fill in the fees (from the college's own website)
1. Open the college's **official fee page** for B.Tech, not a portal.
2. In the `"fees"` block:

| Field | What to write |
|---|---|
| `annual_tuition_inr` | Tuition for one year, digits only |
| `academic_year` | The year the fee page is for, e.g. `2025-26` |
| `source_name` | `College fee page` |
| `source_url` | The fee page's address |
| `captured_at` | Today's date |
| `other_fees_note` | Short note on extra fees (hostel, exam, etc.) exactly as the page states them |

If the page gives only a **per-semester** fee, write `2 ×` that amount in `annual_tuition_inr` and add to `other_fees_note`: `Calculated from per-semester fee of ₹X`. If you can't find an official fee page, write `null`.

## Step 6: Check your own file
- [ ] Every number appears in the PDF on the page you wrote in `pdf_page`.
- [ ] `placed` is never bigger than `graduating_in_min_time`.
- [ ] There are no commas, ₹ signs or "LPA" inside numbers.
- [ ] Missing values are `null` (no quotes), not `0`, `""` or `"NA"`.
- [ ] `entered_by` has your name.
- [ ] The file is valid JSON. Paste it into any JSON checker, or open it in VS Code, which underlines errors in red.

## Step 7: Second-person check (required)
A **different** teammate opens the same PDF and checks every number against it, then writes their name in `checked_by`. A file with an empty `checked_by` is not used in the demo.

## Step 8: Hand it over
Commit the file to `data/official/` in the repo, or send it to Rishabh. From milestone M1, a script loads every `data/official/*.json` file whose name does not start with `_` into the database, with `data_origin = 'OFFICIAL'`.

---

## Worked example (FICTIONAL: the sample college from the design preview)

> ⚠️ **Northfield Institute of Technology is made up.** These numbers are the same sample figures used in the design preview. They show *how to fill the file*. **Never copy them into a real college's file.**

Here the PDF had no higher-studies figure for 2021–22, so that value is `null` and the app shows "Not reported". Fictional colleges have no real PDF or website, so those addresses are empty.

```json
{
  "_read_me": "FICTIONAL EXAMPLE for the guide. Not real data.",

  "college": {
    "slug": "northfield",
    "name": "Northfield Institute of Technology",
    "city": "Lucknow",
    "state": "Uttar Pradesh",
    "type": "PRIVATE",
    "website_url": ""
  },

  "nirf_source": {
    "name": "Institution's NIRF submission, 2025, Engineering category",
    "pdf_url": "",
    "ranking_year": 2025,
    "category": "Engineering",
    "captured_at": "2026-11-24"
  },

  "program": {
    "name": "B.Tech",
    "nirf_table_label": "UG [4 Years Program(s)]"
  },

  "placements": [
    {
      "graduating_year": "2021-22",
      "graduating_in_min_time": 742,
      "placed": 356,
      "median_salary_inr": 540000,
      "higher_studies": null,
      "pdf_page": 3
    },
    {
      "graduating_year": "2022-23",
      "graduating_in_min_time": 765,
      "placed": 389,
      "median_salary_inr": 580000,
      "higher_studies": 29,
      "pdf_page": 3
    },
    {
      "graduating_year": "2023-24",
      "graduating_in_min_time": 780,
      "placed": 412,
      "median_salary_inr": 620000,
      "higher_studies": 38,
      "pdf_page": 3
    }
  ],

  "fees": {
    "annual_tuition_inr": 190000,
    "academic_year": "2025-26",
    "source_name": "College fee page",
    "source_url": "",
    "captured_at": "2026-11-24",
    "other_fees_note": "Hostel and mess charged separately"
  },

  "entered_by": "Teammate A",
  "checked_by": "Teammate B"
}
```

How this example appears in the app (see `/college/northfield` in the preview):
- **Placement Reality, 2023–24 tile:** "₹6.2 LPA · median of 412 placed".
- **Placed of graduating, 2023–24 bar:** "412 of 780 · 53%". The app calculates the percentage from these two numbers.
- **Higher studies, 2021–22:** "Not reported", because the value is `null`.

## Common mistakes
| Mistake | Fix |
|---|---|
| Using the University or Overall PDF | Use the Engineering PDF |
| `"median_salary_inr": "6.2 LPA"` | `620000` |
| `"higher_studies": 0` when the cell was blank | `null` |
| Copying numbers from Shiksha or Careers360 | Only from the NIRF PDF |
| Rounding (`620000` written as `600000`) | Copy exactly |
| Year written as `2023-2024` or `2023–24` (long dash) | `2023-24` |
