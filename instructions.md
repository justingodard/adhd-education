# Instructions (for Claude)

Working rules for maintaining `adhd-education-guide.md`. Not for public consumption — this is internal to how the guide gets built and updated.

## Ground rules

- **No identifying details, ever.** No names, no relationship labels (spouse, wife, daughter, etc.), no locations, no dates of birth, no clinic names. Write everything as general adult ADHD education, not as commentary on a specific person. If a source document contains identifying details, extract the substance and discard the specifics.
- **Zero prior knowledge assumed.** The reader is starting from scratch. New concepts get defined in plain language before or as they're used. Acronyms go in the Glossary.
- **Optimize for scanning, not reading cover to cover.** Bold key terms, keep paragraphs short, use bullets for lists of symptoms/strategies/resources. The "Start Here" section at the top should stay a genuinely fast read — if it grows past ~7-8 bullets, move detail down into the numbered sections instead.
- **Synthesize, don't just append links.** Every new source gets read, digested, and merged into the relevant existing section (rewriting/expanding that section as needed) rather than tacked on as a new bullet with a URL. The Input Log is the only place raw source references live.
- **Cite what's fact-based.** Claims about prevalence, mechanisms, or treatment should be attributable to the source material or established clinical guidance (e.g., CADDRA, DSM-5-TR), not asserted generically.

## When a new source comes in (article, book, link, etc.)

1. Read/extract the actual content.
2. Identify which existing section(s) it belongs in — Basics, Day-to-Day Patterns, Treatment Landscape, Executive Function Strategies, Talking About It Constructively, or Reading List. Add a new section only if the material doesn't fit anywhere existing.
3. Merge the new material into that section in place. If it contradicts or updates something already there, resolve it (don't just append a conflicting bullet).
4. **Every source gets logged in the Input Log**, no exceptions going forward: date, source type/title (with link if it has one), one-line takeaway, which section(s) it went into. The log is newest-first — insert the new row at the top of the table, not the bottom.
5. If the source is a book/article/link worth revisiting directly, add it to the Reading List section too.
6. **Any URL mentioned anywhere in the guide gets hyperlinked** — `[link text](https://example.com)`, never a bare/plaintext URL.
7. Regenerate `index.html` by running `python3 build.py` from the repo root — it converts `adhd-education-guide.md` into a styled static HTML file. `index.html` is the intended reading surface; the markdown file stays the source of truth. Never hand-edit `index.html` directly.
8. **Don't imply something is discussed in the guide when it's only named in a list.** If a source mentions a term/tool/instrument that isn't actually woven into the numbered sections' prose, it's a definition, not discussion — it belongs in the Glossary (plainly labeled as coming from source material), not in a "referenced in this guide" list under Reading List. Reading List is for things worth going to read/watch/listen to directly (books, sites, podcasts); it's not a catch-all for terminology.

## Callouts

`build.py` supports a `:::important ... :::` block (also `:::note` and `:::tip`) that renders as an Apple Notes-style highlight — tinted background, matching tinted text — instead of a plain paragraph. Reserve this for the small number of points that are genuinely worth remembering on their own, not general emphasis (bold/italic already cover that). As a rule of thumb: a handful of callouts total across the whole guide, concentrated on the passages most directly grounded in the clinical assessment source material (currently: the cognitive-testing nuance in Section 1, and RSD/burnout in Section 3). When a new source adds something of that same weight, it's fair game for a callout — but default to *not* adding one unless the point clears that bar.

## Structure to preserve

Keep the guide's current shape unless there's a good reason to change it:

1. Start Here (5-minute version)
2. Glossary
3. Numbered content sections (basics → day-to-day → treatment → strategies → conversation → resources)
4. Input Log (always last)

## Tone

Direct, factual, no false reassurance, no clinical jargon left unexplained. Treat symptoms as regulation issues with a neurological basis, not character flaws — but don't editorialize beyond what the source material supports.

## Git / GitHub

`/resources` is local-only and must never be pushed to GitHub — it's covered by `.gitignore` (`/resources/`). When pushing this repo, don't add, commit, or otherwise stage anything inside `/resources`, even if asked to "push everything."
