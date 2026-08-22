# Worked example

A complete pass over the four synthetic samples in `corpus/`, using the real output of
`style_stats.py`. Every number below was produced by running the script, not written by hand.

The corpus is deliberately small and synthetic. A real distillation wants more material —
but four samples is enough to show what each step produces and where the grades land.

```bash
python3 ../scripts/style_stats.py corpus --compare
python3 ../scripts/style_stats.py corpus --top 8
```

---

## Step 0 — Sample ledger

| ID | Sample | Author | Material type (purity) | Verification basis | Use |
|----|--------|--------|------------------------|--------------------|-----|
| A1 | `01-the-alert-nobody-read.md` | self | original, unedited | `author: self` in frontmatter, corpus owner confirmed | rule source |
| A2 | `02-two-weeks-of-estimates.md` | self | original, unedited | same | rule source |
| A3 | `03-the-runbook-that-aged.md` | self | original, unedited | same | rule source |
| A4 | `04-hiring-for-the-second-year.md` | self | original, unedited | same | rule source |

Four `self` samples. Firm rules are therefore available (≥3), and any pattern found in
only one or two samples stays at tendency or provisional.

---

## Step 1 — Measurements

```
file                                   lang    len  para  sent  median  short:long  bold/1k   ?/1k
01-the-alert-nobody-read.md              en    222     6    20     8.0        11:4      0.0    4.5
02-two-weeks-of-estimates.md             en    211     6    20     9.0         9:3      0.0    0.0
03-the-runbook-that-aged.md              en    215     6    19       9         9:3      0.0    0.0
04-hiring-for-the-second-year.md         en    223     6    19       9         8:1      0.0    0.0
```

Read this for **stability**, not for absolute values. Length (211–223), paragraph count
(6 in every sample), sentence count (19–20) and median sentence length (8–9) barely move.
Those are style. The question-mark rate is the one metric that swings, and it swings because
a single sample happens to contain one question — not a pattern.

Also visible: **bold density is 0.0 across the board**, which is a finding in its own right.

---

## Step 2 — Distillation (selected dimensions)

Only four dimensions are shown here; a real pass covers all fourteen.

### D1 Title

Measured titles:

| Sample | Title | Words |
|---|---|---|
| A1 | The alert nobody read, and the outage it predicted | 9 |
| A2 | Two weeks of estimates, and what they cost us | 9 |
| A3 | The runbook that aged, and the incident that found it | 10 |
| A4 | Hiring for the second year, not the first month | 9 |

The skeleton, with the meaning removed: **a concrete noun phrase, a comma, then a second
clause that reframes it** — as consequence (A1, A3), as cost (A2), or as contrast (A4).
No colons, no questions, no subtitles, no numbers except as plain words.

**R-EX-D1-1 | Comma-pivot title**
- Condition: when writing the title of an internal analysis piece
- Action: name the concrete object in the first clause, then pivot on a comma to a second clause that reframes it as consequence, cost, or contrast
- Form: 9–10 words total; comma as the only punctuation; no colon, question mark, subtitle, or digit
- Evidence: A1, A2, A3, A4 (4 samples) | Grade: **firm rule**
- Boundary: not tested on titles for external publication
- Counter-example: searched A1–A4, none found

### D3 Syntax and rhythm

Median 8–9 words; short (≤8) always outnumbers long (>20) by roughly 3:1;
p90 between 18 and 24; every sample runs exactly 6 paragraphs.

**R-EX-D3-1 | Short-dominant with a long spine**
- Condition: when drafting body paragraphs
- Action: keep most sentences short, and allow one long sentence per paragraph to carry the reasoning
- Form: median 8–9 words; short:long ratio near 3:1; p90 18–24; do not exceed 6 paragraphs
- Evidence: A1, A2, A3, A4 (4 samples) | Grade: **firm rule**
- Boundary: the 6-paragraph ceiling reflects the memo length of this corpus; longer forms untested
- Counter-example: searched A1–A4, none found

### D5 Rhetoric

The script found the same anaphora group in **all four** samples:

```
"we could..." x3   We could have raised the threshold.
"we could..." x3   We could have asked for padding.
"we could..." x3   We could have scheduled quarterly reviews.
"we could..." x3   We could have added a take-home.
```

Always exactly three limbs, always immediately before the paragraph that says what was
actually done. This is not "uses parallelism" — it is a specific device in a specific slot
doing a specific job: enumerating rejected alternatives so the chosen one lands as a choice.

**R-EX-D5-1 | Triple rejected-alternative anaphora**
- Condition: immediately before stating what was actually done
- Action: list exactly three rejected alternatives as a "We could have ..." triplet, then open the next paragraph with the action taken
- Form: exactly 3 limbs, one sentence each, ≤10 words each; appears once per piece
- Evidence: A1, A2, A3, A4 (4 samples) | Grade: **firm rule**
- Boundary: one occurrence per piece — a second dilutes it
- Counter-example: searched A1–A4, none found

### D10 Ending

| Sample | Final sentence | Words |
|---|---|---|
| A1 | Six alerts get read. | 4 |
| A2 | The work got smaller. | 4 |
| A3 | It is also true. | 4 |
| A4 | It asks about a different year. | 6 |

**R-EX-D10-1 | Four-word landing**
- Condition: when closing the piece
- Action: end on a bare declarative that reports the result, reusing a noun from the title where possible
- Form: 4–6 words; no elevation beyond the concrete outcome; no future tense; no exclamation
- Evidence: A1, A2, A3, A4 (4 samples) | Grade: **firm rule**
- Boundary: applies to analysis pieces, not announcements
- Counter-example: searched A1–A4, none found

---

## Step 3 — Transfer test, worked

Take a candidate rule that **fails**, to show what rejection looks like.

> Candidate: *open by naming a specific clock time (04:12).*

1. **Substitution** — swap the subject from an outage to a hiring loop. A1 has a clock time;
   A2 opens with "A quarter ago", A4 with no time at all. The rule collapses. **Fails.**
2. It never reaches question 2.

**Deleted.** What survives abstraction is weaker but true: *open on a concrete situation
already in progress, not on a thesis* — which holds for all four (a 04:12 alert, a quarter of
recorded estimates, a runbook written in March, an interview loop that was never designed).

This is the whole point of the test. "Name a clock time" would have been a firm-looking rule
derived from one vivid sample, and it would have made every future opening sound wrong.

---

## Step 4 — Fingerprint card

| Metric | Value | Note |
|---|---|---|
| Length | median 219 words | range 211–223 |
| Title | 9–10 words, comma-pivot | no colon, no digits |
| Sub-headings | none | corpus uses unbroken prose |
| Sentence length | median 8–9, p90 18–24 | |
| Short:long | ~3:1 | short ≤8, long >20 |
| Paragraphs | 6, always | 3–4 sentences each |
| Bold density | 0.0 per 1k | emphasis carried by sentence length |
| Punctuation | ? 0–1 · ! 0 · ; 1–2 | semicolons are the joining device |
| Opening | situation in progress (4 of 4) | thesis at sentence 3–4 |
| Ending | 4–6 word declarative (4 of 4) | no elevation past the concrete result |
| Signature device | "We could have ..." triplet (4 of 4) | once per piece, before the action taken |
| Register | 3/5 | plain, no slang, no self-deprecation |
| Elevation | incident → practice; stops there | never reaches industry or era |

---

## What a small corpus cannot give you

Four samples of one length in one genre. So:

- Nothing is known about how this writer handles a 3,000-word piece or a piece with sub-headings.
- The 6-paragraph ceiling is almost certainly an artefact of the sample length, not a preference.
  The guide says so rather than promoting it silently.
- No revision records exist, so **D14 has no deletion evidence** — the negative profile can only
  record what never appears (no exclamation marks, no bold, no second person), not what an
  editor removes.

Stating these gaps is part of the deliverable. A guide that hides its own thin spots will be
trusted in places it has not earned.
