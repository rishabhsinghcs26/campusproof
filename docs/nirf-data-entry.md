# Entering NIRF data (one page)

Every official number on CampusProof comes from a college's own NIRF data submission. A judge can open the PDF and check any number, so it must match the PDF exactly.

## Steps
1. Open **nirfindia.org**, choose the ranking year, then the **Engineering** category.
2. Find the college and open its **data submission PDF** (the institution's own data, not the ranking page).
3. Copy `data/official/_template.json` to `data/official/<college-slug>.json`, e.g. `gla-university.json`.
4. Find the **placement and higher studies** table for **UG 4-year programs**. Exact column names vary a little by year. For each graduating year, copy:
   - students graduating in minimum stipulated time → `graduating_in_min_time`
   - students placed → `placed`
   - median salary of placed graduates (in rupees per year) → `median_salary_inr`
   - students selected for higher studies → `higher_studies`
   - the PDF page number → `pdf_page`
5. Fill `nirf_source.pdf_url` with the PDF link, and `captured_at` with today's date.
6. Fees: take the annual tuition from the college's **own** fee page and fill `fees`, including its link and academic year.
7. Put your name in `entered_by`. A **different** teammate re-checks every number against the PDF and puts their name in `checked_by`.

## Rules
- A value missing from the PDF is `null`. The app then shows "Not reported". **Never estimate, round or fill gaps.**
- Write numbers without commas or ₹: `620000`, not `₹6,20,000` or `6.2 LPA`.
- Write years as `2023-24`.
- Use the **Engineering** submission so "UG 4-year" means B.Tech. In the University category it can include other 4-year programs.
- One file per college. Don't mix numbers from two different PDFs in one file.
