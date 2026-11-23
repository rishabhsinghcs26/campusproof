# Demo script: 4 minutes (spec §12)

Two people: the **Speaker** talks and faces the judges; the **Driver** clicks and never talks over the speaker.
Words in quotes are said out loud. **[Brackets]** are filled in from real data after M1. Never fill them with guesses.

| Part | Time | Running total |
|---|---|---|
| 1. Problem | 0:30 | 0:30 |
| 2. Search | 0:20 | 0:50 |
| 3. Claim vs Evidence | 1:00 | 1:50 |
| 4. Student Voice | 0:40 | 2:30 |
| 5. Help me decide | 0:50 | 3:20 |
| 6. Close | 0:20 | 3:40 |
| Buffer | 0:20 | **4:00** |

---

## 1. Problem (30 s)
**Screen:** Home page, search bar empty.

**Speaker:**
"Every year, lakhs of students pick a college from a billboard that says 'Highest package 60 LPA'.
That number describes one student. It doesn't say what a *typical* student earns, how many were placed, or out of how many.
The real evidence is scattered across PDFs and websites, and online reviews can be paid or just angry.
So we built CampusProof. **Don't trust the brochure. Trust the evidence.**"

## 2. Search (20 s)
**Driver:** clicks the search bar and slowly types **[featured college]**, then opens it from the suggestions.
*(If F8 floating photos are built, they drift in while typing. Pause half a second to let them land.)*

**Speaker:**
"One search box. Type a college, or paste any claim you've seen.
Every number we show has a year and a source."

## 3. Claim vs Evidence (60 s)
**Screen:** College page, first claim card ("Highest package ₹[X] LPA").

**Speaker (point left to right across the three columns):**
"Here's the college's own claim: highest package **₹[X] LPA**.
In the middle is the official data from the college's NIRF submission: the **median** salary is **₹[Y] LPA**, and **[A] of [B]** graduates were placed, for **[year]**.
On the right, students mentioned placements **[n]** times.
NIRF doesn't report a highest package, so we can't check that number. We say **'Unverified'** and show what *is* known, instead of guessing."

**Driver:** scrolls to the second claim card (placement-rate claim, e.g. "[95]% placement").

**Speaker:**
"Second claim: **[95]% placement**. The claim doesn't say *out of whom*.
Out of all graduates, the official figure is **[A] of [B]**: that's **[C]%**.
So the verdict is **'Partly supported'**: it depends on the denominator. We don't call anyone a liar. We show both numbers and the source."

**Driver:** clicks the confidence tag to open its reasons.

**Speaker:** "Confidence isn't a percentage. It's a level with reasons: official source, same year, denominator present."

## 4. Student Voice (40 s)
**Driver:** scrolls to Student Voice and opens **Attendance**.

**Speaker:**
"Student Voice works by topic, not stars. **[14] of [19]** mentions say attendance is strict, and **[8]** of them are detailed: a rule, a number, a facility.
Here are two short quotes with their year and a link to the original. No usernames are stored, ever."

**Driver:** points at the topic showing "Not enough data".

**Speaker:**
"And here, hostel has only **[3]** mentions. Below five, we say **'Not enough data'**. Saying 'we don't know' is part of being honest."

## 5. Help me decide (50 s)
**Driver:** clicks **Help me decide** in the top bar, then taps through, one tap per screen:
1. **B.Tech**
2. Budget **[₹1–2 L]**
3. Location **Anywhere**
4. What matters most: **Placements** and **Attendance flexibility**
5. Dealbreakers: skip

**Speaker (while the Driver taps):**
"Five taps. No marks, no rank predictor: we only use what the student actually cares about."

**Screen:** result with two options.

**Speaker:**
"Exactly two options, a strongest fit and one to also consider. Every reason links to its evidence: **[College A]** has the higher official median; **[College B]**'s students report more lenient attendance. No match percentage, no fake score."

**Driver:** clicks **Compare these two** and holds for 2 seconds.

## 6. Close (20 s)
**Driver:** clicks **Sources & Method** in the footer.

**Speaker:**
"Every source is listed here: official data, the college's own pages, and student voices collected through official APIs and our consent form. Anything made up for this demo is marked 'Sample'.
**Evidence first. Explain uncertainty. Empower choice.** Thank you."

---

## If a judge wants to try it
**Driver** opens **Check a claim**, hands over the keyboard, and says: "Type any claim you've seen, for example 'highest package 40 LPA at [college]'."
If the AI can't read the claim, the app asks with simple buttons. That's expected, not a failure.

## Words we never use
"fake", "lie", "scam", "fraud", "false". Say instead: **"differs from official data"**, **"not found in official data"**, **"depends on the denominator"**.

## Before going on stage (checklist)
- [ ] Database reset to the clean demo data (`tools/reset_demo.py`, built in M1).
- [ ] Server running; Home page open in a **fresh browser window**, other tabs closed.
- [ ] Browser zoom set so the claim card fits on the projector (try 110–125%).
- [ ] **Wi-Fi off once:** run the whole demo offline to prove it doesn't need the internet (fonts, photos and AI answers are stored locally).
- [ ] Backup **screen recording** of a full run on the desktop and on a phone.
- [ ] Every **[bracket]** above replaced with the real number shown on screen, checked against the NIRF PDF.
- [ ] Run the full demo twice with a timer. If over 4:00, shorten part 5's speech first.

## If something goes wrong
- **A page is slow:** keep talking, e.g. "Every number here is stored with its source and year, so nothing is fetched live." Never apologise for long.
- **The app crashes:** switch to the backup recording and keep the same script.
- **A judge disputes a number:** open the Sources list and the PDF link: "Here's the page it comes from."
