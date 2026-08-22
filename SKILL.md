---
name: style-distill
description: Distil a writer's own drafts into an executable style rule library. Use when someone asks to analyse their writing style, extract their title/structure/word-choice preferences, rebuild a style guide, or turn "here are things I wrote" into "here is how to write the next one". Works on Chinese and English corpora. Runs author verification, quantified measurement, fourteen-dimension distillation, and a transfer test, producing condition-action-form rules plus a style fingerprint card. Not for editing a specific draft, and not for imitating someone else's voice.
---

# style-distill

Turn "things I have written" into "how to write the next one".

## What problem this solves

Most style guides describe. They say things like *the tone is measured*, *the structure is complete*, *imagery is used well*. That reads as true and is useless at the keyboard: it cannot tell you how long a title should be, and it cannot decide whether a sentence you just wrote is yours or not.

This skill produces **rules** instead. Every rule carries a condition, an action, a verifiable form (with numbers wherever possible), an evidence grade, a boundary, and a counter-example. A rule that cannot survive being applied to a different subject is deleted rather than shipped.

```text
own drafts -> author verification -> quantified measurement -> 14-dimension distillation
           -> transfer test -> rule library + fingerprint card -> style guide
```

## Configuration

Set these once for the project you are working in. Everything below refers to them by name.

```yaml
corpus_dir:   # where the author's own drafts live
output_dir:   # where distilled style guides are written
revisions_dir: # optional: submitted-vs-final comparison records, if any exist
```

## Three hard constraints

### 1. Verify authorship first; unverified material never enters the statistics

Before any sample is analysed, settle who wrote it. Record it as one of exactly three values: `self`, `<named person>`, `unverified`.

- Only `self` samples feed word-frequency counts, syntax counts, and rule derivation.
- Anything else is demoted to a "reference" section: usable for structural inspiration, **never** for deriving personal preference.
- Evidence order: **negative signals first** (another person's name in the filename or version chain; the author saying it is not theirs) — one of these settles it immediately. Then **hard evidence**: document metadata (`last_modified_by`), an explicit statement from the author, an existing verified `author` field, or a signed origin in a version chain. Two independent hard signals must agree before writing `self`. **Directory location, absence of another name, and "it reads like them" are not evidence.**
- **The default value is `unverified`, not `self`.** Failing safe means missing a sample, not poisoning the rule set.

> [!warning] This constraint exists because of a real failure
> In one deployment, 7 of 30 samples in a style guide turned out to have been written by someone else. They had been accepted because they sat in a folder named after the author and because they "read like" their work. One rule derived from that contaminated set was *use the second person "you" more often* — the author's own drafts contained the word **zero** times across five pieces. The guide had been confidently teaching the inverse of the truth, and nothing in the process would ever have caught it.

### 2. Prefer authorship purity over publication status

A published piece often contains other people's edits. If a draft went out at 61 sentences and came back with 55 of them changed, the published version records the **editor's** style, not the author's.

| Material | Whose voice | Use for |
|---|---|---|
| **Author's own version** (original submission, pre-review draft, hand-edited version) | the author | the only source of personal style rules |
| **Final / published version**, if edited by others | the editor | negative profile (D14) and pre-submission checklist only |
| **Revision record** (submitted vs final, line by line) | the difference | what editors reliably change; reverse-engineer checks |

Evidence strength: `own version + revision record` > `own version` > `published and unedited` > `early draft` > ~~`published after heavy rewriting`~~ (excluded).

Anything rewritten by more than half never enters the statistics. The sample ledger keeps "own version" and "final version" in separate rows.

### 3. Grade evidence by sample count; never promote by hand

| Grade | Condition | How to write it |
|---|---|---|
| **Firm rule** | appears independently in ≥3 own samples | stated in the guide body as a default |
| **Tendency** | appears in 2 | stated, labelled "tendency, two samples agree" |
| **Provisional** | appears in 1 | labelled `provisional — needs corroboration`; a hint, not a default |
| **Not a rule** | appears in 1 and is clearly driven by that piece's subject | ledger note only |

When a genre has fewer than three own samples, say so plainly: *N own samples; the highest grade available here is X.* Never pad the count with external examples or other people's work.

## The transfer test: three questions

Run these on every rule the moment it is written. **Any failure sends it back; nothing ships untested.**

**1. Substitution.** Swap the sample's subject for a different subject in the same genre. Does the rule still hold?
- Holds → it is style. Keep.
- Fails → it is content, not style. Delete.
- *Example:* "opens by describing the May breeze across the courtyard" collapses in December. The real rule is "open with one concrete sensory detail that fixes the reader in a specific time and place, then turn to the subject" — that survives any season.

**2. Executability.** Can it be rewritten as *when writing X, do Y, until it has form Z*?
- Yes → keep.
- No → too abstract. Rewrite it, or demote it to an observation.
- *Example:* "the prose has rhythm" is not executable. "Keep paragraphs to three sentences or fewer and close each one with a clause of eight words or less" is.

**3. Counter-example.** Actively hunt for one own sample that breaks the rule.
- Found → demote to tendency and state the exception condition.
- Not found, and ≥3 samples → promote to firm rule.
- **You must actually look.** Writing "none found" requires naming which samples you searched.

## Workflow

### Step 0 — Build the sample ledger

Put this at the top of the guide. Nothing else may begin until it exists.

```markdown
| ID | Sample | Author | Material type (purity) | Verification basis | Use |
|----|--------|--------|------------------------|--------------------|-----|
| A1 | ...    | self   | original submission, unedited | metadata + explicit confirmation | rule source |
| X1 | ...    | J. Doe | published                     | author confirmed              | reference only |
```

### Step 1 — Measure before concluding

Any claim about frequent words, sentence length, or fondness for a device must rest on counts:

```bash
python3 scripts/style_stats.py <corpus_dir> --top 20
python3 scripts/style_stats.py <corpus_dir> --compare   # find which metrics are stable
```

Metrics that stay close across samples are style. Metrics that swing are driven by subject. `--compare` makes the difference visible in one screen.

**The script gives you raw material, not conclusions.** First and last sentences may still contain platform boilerplate — check them against the source. Proper nouns and subject words in the frequency list are not style; strip them before interpreting.

### Step 2 — Distil all fourteen dimensions

Work the checklist below. Do not skip dimensions; where one genuinely does not apply (no layout dimension for a spoken script), write "not applicable" and say why.

### Step 3 — Run the transfer test on every rule

### Step 4 — Write the fingerprint card

### Step 5 — Organise the rule library by dimension

### Step 6 — Build the negative profile (D14)

### Step 7 — Ship: guide into `output_dir`, plus a self-check report

## The fourteen dimensions

Each dimension has the same four parts: **Measure** (what to count) → **Abstract** (how a sample becomes a pattern) → **Rule shape** → **Transfer check** (the mistake this dimension invites).

### Layer 1 — Surface form (countable)

**D1 Title**
- *Measure:* every own title verbatim; length; separators; whether halves are balanced; presence of numbers, names, questions, exclamations; verb position; subtitle presence.
- *Abstract:* extract the **grammatical skeleton**, not the meaning. Keywords date; grammatical slots do not. Ask "what slot does this word occupy" rather than "which words recur".
- *Rule shape:* `For <genre> titles, use <skeleton>; first half does <function>, second does <function>; total length N-M; separator X; never Y.`
- *Transfer check:* the classic error is recording vocabulary as if it were structure.

**D2 Sub-heading system**
- *Measure:* each sub-heading verbatim, length, level; whether they are isomorphic to one another; count relative to total length; numbering, emoji, ordinals; echo of the main title.
- *Abstract:* the unit of analysis is the **set**, not the individual heading. Three headings that are all four-word noun phrases in escalating order form a pattern; one of them does not.
- *Rule shape:* `Use N-M sub-headings of X words each, all <syntactic type>, in a <parallel/escalating> relationship; the first carries <function>, the last <function>.`
- *Transfer check:* distinguish real sub-headings from bolded transition sentences; they follow different rules.

**D3 Syntax and rhythm**
- *Measure:* median, mean, p90, max sentence length; short/mid/long distribution and ratio; paragraph count and length; punctuation frequencies.
- *Abstract:* look for **proportions**, and for **where** each length occurs — long sentences in exposition, short ones at paragraph close or on a turn.
- *Rule shape:* `Carry exposition in N-M unit sentences; close each paragraph with one of ≤X units; keep the short:long ratio near A:B.`
- *Transfer check:* sentence length is strongly genre-bound. Compare only within a genre; never average across genres.

**D4 Vocabulary and collocation**
- *Measure:* top words and collocations; then sort by hand into value words, action words, image words, register markers. Count intensifiers and connectives separately.
- *Abstract:* single words are not rules. **Fill-in-the-blank templates** are: "already loading" generalises to "<game or system verb> + progressive aspect", which transfers to new subjects.
- *Rule shape:* `In <slot>, prefer <word class>, template "<blank-able collocation>"; express degree with X not Y; avoid class Z.`
- *Transfer check:* frequency lists are full of proper nouns and subject words. Those record *what you wrote about*, not *how you write*. Strip them first.

**D5 Rhetoric**
- *Measure:* anaphora groups and balanced-clause counts from the script; then metaphor, personification, rhetorical question, allusion, numeric framing by hand. Record each **tenor-vehicle pair** and whether the image runs through the whole piece.
- *Abstract:* separate one-off figures from a **governing image system** — one image established at the open, sustained mid-piece, closed at the end. The rule describes how to build that system.
- *Rule shape:* `Establish one <type> governing image in the opening; give each section one facet of it; close on it. Cap anaphora at N groups of M, used at <position>.`
- *Transfer check:* "uses parallelism" is not a rule — nearly all formal prose does. The personal signature is *where*, *how many in a group*, and *how long each limb is*.

**D6 Layout and visual language**
- *Measure:* bold count and density; **what kind of thing** gets bolded; section breaks; emoji; image-text relationship; lists and tables; sign-off format.
- *Abstract:* bold density separates registers sharply. What gets bolded says more than how much.
- *Rule shape:* `Keep bold at N per 1k units; bold only <object type>; never bold <object type>; emoji only at <position>.`
- *Transfer check:* applies to formatted publishing only. Mark "not applicable" for scripts, speeches, and plain documents.

### Layer 2 — Structural skeleton

**D7 Opening**
- *Measure:* full first paragraph and first sentence; opening type (scene, data, question, quotation, background, conclusion-first, conflict); paragraph length; which sentence states the thesis; distance from open to thesis.
- *Abstract:* record the **distribution of opening types** and the **thesis delay** (thesis at sentence 2 means direct; at sentence 5 means built-up).
- *Rule shape:* `Open with <type>; first paragraph N-M units; state the thesis at sentence X, in the form "<pattern>".`
- *Transfer check:* openings are the easiest thing to copy verbatim. Abstract them to slots or they will not transfer.

**D8 Overall development path**
- *Measure:* the sequence of blocks, each summarised by its **function**; block count; share of total length; relation between blocks; whether the ending loops back.
- *Abstract:* draw a **function skeleton** with content words removed. Intersect skeletons across samples for the stable core; the difference is the optional modules.
- *Rule shape:* `Proceed as <skeleton>; <block> takes N% of length; <block> optional; connect blocks by <relation>.`
- *Transfer check:* if a content word survives in the skeleton, the abstraction is not finished.

**D9 Paragraph function sequence**
- *Measure:* in two or three representative blocks, label every sentence by function (claim, fact, data, quotation, detail, transition, elevation); check for a fixed order; sentences per paragraph; transition devices.
- *Abstract:* find the **reusable writing unit** — a recurring three-move sequence is worth more than any observation about the whole piece.
- *Rule shape:* `In <block>, organise each paragraph as <function sequence>; paragraph length N-M; transition by <device>.`
- *Transfer check:* this is the dimension that most directly drives drafting, and the one most often skipped. "Clear structure" is not an answer.

**D10 Ending**
- *Measure:* full final paragraph and sentence; closing type (call to action, elevation, loop-back, open end, next step, aphorism); length; whether it names the title; future tense.
- *Abstract:* find the **elevation ceiling** — from a concrete event, how far up does this writer actually go? Where they stop is highly personal.
- *Rule shape:* `Close by <action> then <action>; stop elevating at <level>; final sentence <N> units, echoing <title or governing image>.`
- *Transfer check:* strip platform sign-offs and recommendation blocks first; those are layout, not ending.

### Layer 3 — Stance and meaning

**D11 Point of view and register**
- *Measure:* pronoun use and counts; how the reader is addressed; formality on a 1-5 scale; self-deprecation, slang, memes; attribution verbs for quoted people; active/passive balance.
- *Abstract:* give a **register value** and mark **where breaking it is allowed** — much of a personal voice lives in the one colloquial sentence inside an otherwise formal piece.
- *Rule shape:* `Set register at N/5; carry the body in <pronoun>; drop to M/5 only at <position>; attribute <role> with <verb>.`
- *Transfer check:* register is a strong function of genre. A three-point gap between two genres by the same writer is normal; never average it.

**D12 Evidence organisation**
- *Measure:* which evidence types appear and in what proportion; how numbers are presented; how quotations are handled; whether evidence precedes or follows the claim.
- *Abstract:* find the **evidence chain pattern** — claim-first or detail-first — and the claim-to-evidence ratio.
- *Rule shape:* `Follow each claim with N pieces of evidence, preferring <type>; render figures as <format>; place evidence <before/after> the claim.`
- *Transfer check:* this dimension governs **how evidence is arranged**, never what is true. Facts stay with your source of record.

**D13 Elevation path**
- *Measure:* count the moves from concrete to abstract; note each move's start and end level; the transition phrasing; the share of length spent elevating.
- *Abstract:* build the **elevation ladder** — individual act → role → team → organisation → industry → era. Record where this writer starts, where they stop, and how many rungs they take at once.
- *Rule shape:* `Elevate from <level> to <level>, never more than N rungs at once; once per section plus once at the close; M times total.`
- *Transfer check:* this is what separates "sounds like me" from "sounds like a language model". Models elevate in every paragraph and go straight to the top rung. Quantifying stride and count is the fix.

### Layer 4 — Negative space

**D14 Prohibitions and negative profile**
- *Measure:* three sources — (a) words and constructions **deleted** between submission and final version; (b) common devices that **never** appear in the author's own samples; (c) things the author has explicitly rejected.
- *Abstract:* turn "was deleted" into "do not write", and always name a **replacement**. Saying only what to avoid is not actionable.
- *Rule shape:* `Do not write <X>, because <evidence>; to express that, use <Y> instead.`
- *Transfer check:* a deletion may have been a factual problem, not a stylistic one. Only stylistic choices belong here. Where the editor is unidentified, attribute to "the final version", never to a named person.

## Rule format

Number and write every rule this way:

```markdown
**R-<guide>-<dimension>-<n> | <short name>**
- Condition: when writing <genre> <position>
- Action: <verb-first instruction; never end on an adjective>
- Form: <verifiable shape, with numbers wherever possible>
- Evidence: A2, A3, A5 (3 samples) | Grade: **firm rule**
- Boundary: <where it does not apply>
- Counter-example: <the exception found, or "searched A1-A5, none found">
```

Requirements:

1. **Action must be an instruction starting with a verb.** No "should be measured", no "keep it consistent".
2. **Form should carry a number** — length, count, ratio, density. If nothing quantifies, give one positive example to compare against.
3. **Evidence names ledger IDs and states the count.** The count sets the grade; hand-promotion is forbidden.
4. **Boundary and counter-example are never blank.** "Searched A1-An, none found" is acceptable; a blank is not.
5. IDs let a drafting agent cite rules and let later revisions locate what to amend.

## Fingerprint card

One screen, placed after the ledger. If a corpus splits into sub-genres, give the card one column per sub-genre — averaging across a real split destroys the information.

```markdown
| Metric | Value | Note |
|---|---|---|
| Length | median N | range A-B |
| Title | N-M units, <skeleton> | separator X |
| Sub-headings | N-M of X units, <syntax> | or "none" |
| Sentence length | median N, p90 M | |
| Short:long | A:B | |
| Bold density | N per 1k | bolds: <object type> |
| Punctuation | ? N · ! M · : K | per 1k |
| Opening | <type> (N of M samples) | thesis at sentence X |
| Ending | <type> (N of M samples) | elevation stops at <level> |
| Governing image | <image> | sustained throughout? |
| Frequent value words | word xN (top 8) | proper nouns stripped |
| Collocation templates | "<blank-able>" | 3-5 |
| Register | N/5 | breaks at <position> |
| Elevation | <level> to <level>, N times | |
```

## Guide file structure

```markdown
# <genre> style guide

## Scope                 <- which genre, and any sub-genre split
## Sample ledger         <- Step 0; the only admissible source of rules
## Fingerprint card      <- Step 4; the quantitative anchor
## Rule library          <- D1 through D14
## Latest samples        <- incremental: new own drafts and revision findings
## Reference material    <- external examples and demoted non-self samples
## Ready-to-use prompt   <- generated from the rule library, not written separately
```

The prompt section must be **assembled from the firm rules' action lines**. When a rule changes, the prompt changes with it; never maintain two versions of the same instruction.

## Watch for sub-genres

A corpus filed under one label often contains two. Look for **step changes** rather than gradients in the fingerprint metrics — a median sentence length of 44/45/46 in three samples and 24/24 in two, with nothing in between, is a split, not a spread.

When a split is found:

- Give each sub-genre its own fingerprint column and its own rules.
- State the discriminating metric explicitly, so the writer can tell which one they are in.
- Write a guard into the guide: *if the measured value lands between the two clusters, the sub-genre was not chosen properly.*

Averaging across a split produces a guide that is wrong for both halves.

## Self-check before shipping

- [ ] Every sample has an author; `unverified` ones excluded from statistics
- [ ] Non-self samples demoted to the reference section, author noted
- [ ] `style_stats.py` was run; every number in the fingerprint card is traceable
- [ ] All fourteen dimensions addressed; skipped ones justified
- [ ] Every rule has all seven parts
- [ ] No action line ends on an adjective; forms carry numbers
- [ ] Every rule passed the transfer test; subject-bound ones deleted
- [ ] Grades match sample counts; nothing hand-promoted
- [ ] Single observations labelled provisional
- [ ] Unidentified editors attributed to "the final version", not to a person
- [ ] The ready-to-use prompt matches the rule library
- [ ] Report states: samples processed vs expected, files written, samples excluded and why

## When the measurement script cannot run

Some agents can read files but not execute them. The workflow still holds; only Step 1 changes.

**Never fabricate numbers.** A fingerprint card with invented figures is worse than no card —
it looks authoritative and cannot be checked. If measurements are unavailable, say so in the
guide and cap what you claim.

Two ways to proceed:

1. **Ask the user to run it.** The script needs only Python 3.8+ and no packages:
   `python3 scripts/style_stats.py <corpus_dir> --top 20`. Have them paste the output back.
   This is the preferred route — the numbers stay real.
2. **Count by hand, and mark the card as estimated.** Sentence counts, title lengths,
   sub-heading inventories, bold counts, and punctuation tallies are all countable by reading.
   Word-frequency and collocation tables are not reliably countable by hand: omit them rather
   than guess, and note the omission.

With hand counts, evidence grades still apply, but every quantitative form line must be marked
`(estimated)`. Rules that depend on a metric you could not obtain stay at `provisional`
regardless of sample count.

## What this skill is not

- **Not a style-transfer tool.** It does not rewrite text into someone's voice; it produces rules a writer or a drafting agent then applies deliberately.
- **Not an authorship detector.** It refuses to infer authorship from style — that refusal is the point of constraint 1.
- **Not for imitating other people.** Applied to someone else's work it will produce a description of that person's habits, which is exactly what the ledger is designed to keep out of a personal guide.
- **Not a single-item operation.** Grading needs three or more samples, so this runs as a batch when a corpus has accumulated, not on each new piece.

## Limitations

The dimension set and the thresholds (≥3 samples for a firm rule, the short/long sentence bands) were validated on one author's corpus of roughly twenty pieces, predominantly Chinese. They are a starting point, not a calibrated instrument. Expect to adjust the bands for other languages, much longer forms, or corpora with a different genre mix — and say so in the guide when you do.
