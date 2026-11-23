# Judge Q&A: answers to say out loud (spec §13)

How to use this:
- Start with the **one-line answer** (in bold), then add the short explanation if the judge wants more.
- Each answer takes 20–30 seconds. Don't read it; know the idea and say it in your own words.
- Never claim something that isn't on screen. Notes in *italics* say when an answer becomes true.

---

### 1. "Where does your data come from, and are you allowed to use it?"
**"Three kinds of sources, all public or collected with permission, and every one is listed on our Sources & Method page."**

"One: official numbers from each college's NIRF data submission. Those are public PDFs.
Two: the college's own website and fee page. We keep only a short quote, a link and the date we saw it.
Three: student voices, collected only through the official Reddit and YouTube APIs within their terms, and our own Google Form, where students tick a consent box.
Sites like Quora or Shiksha we only *link* to. We copy nothing from them."

*If Reddit or YouTube collection didn't happen before the event, drop that part and say "our consent form".*

### 2. "Isn't NIRF data self-reported?"
**"Yes, and we say so on every number."**

"Each official figure is labelled 'Institution's NIRF submission', not 'audited'. It's still the best public data we have: the college submitted it under its own name, it uses the same format for every college, and it gives the denominator, like placed out of graduating. That's also why our confidence is a level with reasons, not a guarantee."

### 3. "How do you detect fake reviews?"
**"Honestly, we don't claim to. Nobody can prove a review is fake."**

"What we do instead:
- Near-identical posts are grouped and counted once.
- A sudden burst of posts on one day is flagged.
- Very generic posts like 'worst college ever' count less, and are never used as quotes.
- Detailed mentions, with a rule, a number or a facility, are counted separately.

These are shown as *signals for review*, never as proof."

### 4. "Why not just ask ChatGPT?"
**"A chatbot gives a fluent paragraph with no year, no denominator and no source, and it can invent numbers."**

"CampusProof shows the official figure, how many were placed out of how many, the year and a link. When it can't check something, it says 'Unverified' instead of guessing. You can click through to the exact source of every number."

### 5. "What does the AI actually do?"
**"Three small jobs. Plain rules decide every verdict and every number."**

"One: it turns a claim someone types, like 'highest package 50 LPA', into fields: college, metric, value, year. If it isn't sure, the app asks the user with buttons.
Two: it tags student comments by topic, including Hinglish.
Three: it writes a one- or two-sentence summary from numbers we give it. We check that every number in that summary exists in our data; if not, we use a fixed sentence instead.
The verdict, the ranking and every figure come from simple Python rules we can show you."

*Exact AI behaviour is built in M3–M4. Before then, describe it as "designed to".*

### 6. "What if a college has little data?"
**"Then we say so. 'Not enough data' is a valid answer."**

"If a topic has fewer than five student mentions, we show 'Not enough data' with the count. If official data doesn't report something, we show 'Not reported' or 'Unverified'. We never fill a gap with a guess. You can see this on screen: hostel shows 'Not enough data'."

### 7. "Could this defame a college?"
**"We designed against that: we show evidence, we never accuse."**

"We never use words like 'fake' or 'lie'. We say 'differs from official data' or 'not found in official data'. Every claim card puts the college's own words next to the college's own NIRF numbers, with links to both. We don't say a college is good or bad. Students decide."

### 8. "How does it scale?"
**"NIRF publishes data in the same format for thousands of institutions, so adding a college is mainly data entry, and the rules stay the same."**

"Today we enter NIRF numbers by hand and double-check them. Next, the PDF can be read automatically. Student-voice collectors run per college, and a new kind of source is just one more row in our Source Registry."

### 9. "Is this real data?"
**"The official numbers are real. Anything made up for the demo is tagged 'Sample' on screen."**

"Each official number was entered by hand from the college's NIRF PDF, with the page number, and checked by a second team member. Where we needed made-up data to complete a flow, it's stored as sample and you can see the 'Sample' tag."

*Say this only once real NIRF data is loaded (milestone M1). Today's design preview is entirely sample, with fictional colleges.*

### 10. "What about privacy?"
**"We store no names, usernames, emails or phone numbers."**

"Quotes are short, about 25 words, with the year and a link to the original. Our form doesn't collect emails at all. Collected posts are deleted after the event; YouTube's rules require deletion within 30 days anyway, and form answers are deleted by 31 December."

---

## Likely follow-ups

**"Which SDGs does this address?"**
"SDG 4, quality education: better decisions about where to study. SDG 8, decent work: honest placement outcomes instead of headline packages. SDG 10, reduced inequalities: a student without family contacts or a paid counsellor gets the same evidence as everyone else."

**"Why only B.Tech?"**
"So comparisons are fair: the same program, the same NIRF table, across colleges. MBA is the next program."

**"What if a college says your number is wrong?"**
"We show where it came from: their own NIRF submission, with the page. If they publish a newer figure, we add it with its year. We never edit a number without a source."

**"How would this sustain itself?"**
*(Team to agree on this answer before the event.)* A safe version: "For students it stays free. Whatever we do later, one rule stays: a college can never pay to change what's shown."
