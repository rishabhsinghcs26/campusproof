# Student review form (Google Forms): exact questions

Copy this into a new Google Form **today**, so answers can come in before 27 Nov. Text in quotes is the exact wording to paste.

Why this form matters: each topic needs **at least 5 answers per college**, or the app honestly shows "Not enough data". Ask friends at each featured college and share the link in student WhatsApp groups.

---

## Form settings (do these first)
In **Settings**:
- **Collect email addresses → Do not collect.** We never store emails (spec P10).
- **Limit to 1 response → OFF.** Turning it on forces Google sign-in, which ties answers to an account.
- **Allow response editing → OFF.**
- **Do not add any "File upload" question.** It also forces sign-in. So this form collects **no photos**; see "About photos" below.

In **Responses → Link to Sheets**: create a Google Sheet. We export it as CSV for `tools/import_form.py` (milestone M4).

---

## Title
"CampusProof: what is your college really like? (5 minutes)"

## Description
"We're a student team building CampusProof, a tool that checks college claims against official data and real student experience. Your answers are anonymous: we don't collect your name, email or phone number. Please answer only about the college you study at or graduated from. Hindi or Hinglish is fine."

---

## Section 1: About you (no personal details)

**Q1. "Which college do you study at, or did you graduate from?"**
Dropdown · Required.
Options: the colleges in our database, written exactly as on the site (fill in once the team picks the 8–10), plus "Other".

**Q2. "Which program?"**
Multiple choice · Required.
- "B.Tech"
- "MBA"
- "Other"

**Q3. "Which best describes you?"**
Multiple choice · Required.
- "1st year student"
- "2nd year student"
- "3rd year student"
- "4th year student"
- "Graduated in 2025 or 2026"
- "Graduated in 2024 or earlier"

---

## Section 2: Your experience

**Q4. "In practice, how strict is attendance?"**
Multiple choice · Required.
- "Lenient"
- "Mixed: depends on the teacher or subject"
- "Strict"
- "Don't know"

**Q5. "How would you describe each of these?"**
Multiple-choice grid · *Require a response in each row* OFF, so students can skip rows.
Rows:
- "Placements"
- "Academics & faculty"
- "Hostel"
- "Mess & food"
- "Fees & hidden costs (good = no surprise charges)"
- "Campus life"
- "Infrastructure & labs"
- "Location & commute"
- "Administration"

Columns:
- "Good"
- "Mixed"
- "Poor"
- "Don't know / didn't use it"

**Q6. "One specific thing a new student should know"**
Paragraph · Optional.
Help text: "A rule, a number or a facility, e.g. '75% attendance with biometric', 'hostel Wi-Fi drops after 11 pm', 'mess menu changes weekly'. Please don't write anyone's name, phone number or email."
Response validation: Length → Maximum character count → **300**.

**Q7. "Placements in your batch, in your own words"**
Paragraph · Optional.
Help text: "For example: which kinds of companies came, and what most offers looked like. Skip if you're not sure."
Response validation: Length → Maximum character count → **300**.

---

## Section 3: Consent (both required)

**Q8. Checkbox · Required.**
"I am a current student or graduate of the college I selected, and these are my own experiences."

**Q9. Checkbox · Required (the consent line).**
"I agree that CampusProof may show a short quote (up to 25 words) from my answers on its website, together with my college, program and the year of my answer, but never my name. I understand this is a student hackathon prototype (Solve-a-Thon 2026), and that my answers will be deleted by 31 December 2026. I can ask for my answer to be removed earlier by writing to [team contact]."

> Replace **[team contact]** with a team email address before publishing.

## Confirmation message
"Thank you! Your answer helps students choose with evidence, not brochures."

---

## How answers map into CampusProof (for the M4 import)

| Form answer | Stored as (`voice_items`) |
|---|---|
| Q1 college | `college_id` |
| Response timestamp | `posted_at` (its year is shown on quotes) |
| Q4 attendance | topic `ATTENDANCE`, stance: Lenient → positive, Mixed → mixed, Strict → negative |
| Q5 rows | one topic each; Good → positive, Mixed → mixed, Poor → negative; "Don't know" is not counted |
| Q6, Q7 text | `excerpt` (names, phone numbers, emails and @mentions removed; useful numbers like "75%" kept; shown as at most 25 words) |
| every row | `platform = 'FORM'`, `data_origin = 'SURVEY'`, `url = NULL` (a survey answer has no public link) |

Because students choose their stance themselves (Q4, Q5), **no AI is needed to count form answers**. AI is only used to pick the topic and the level of detail of the free text in Q6/Q7.

## Rules for the team (honesty)
- **Never fill in the form yourselves** about a college you don't attend, and never ask anyone to write a positive or negative review.
- **No rewards** for answers. Rewards bias what people write.
- Team members at GLA may answer about GLA, as any student would. Each person answers once.
- If an answer looks copied or fake, keep it in the sheet but tell Rishabh; the app's trust signals will flag near-duplicates.

## About photos
The spec allows optional photos from this form. But Google Forms' file-upload question makes every respondent sign in, which links answers to their Google account. **Recommended: no photos in this form.** If we want student photos later, we'll use a separate photo-only form with its own consent line, so the review form stays anonymous.
