# Skill review checklist

Each item names what to look for, why it matters, and the fix. The mechanical
script catches a few of these automatically (noted inline); the rest need an
actual read.

## Contents
- Description quality
- Conciseness
- Degrees of freedom
- Progressive disclosure & structure
- Naming
- Workflows & feedback loops
- Content hygiene
- Scripts & code
- Testing signals

## Description quality

The description is the only thing Claude sees before deciding whether to open
the skill at all - get this wrong and nothing else here matters.

- **Third person, not first/second.** "Processes Excel files" not "I can help
  you with Excel files." (script flags pronouns)
- **States both what and when.** Not just a capability summary - name the
  triggers: file types, user phrasing, task shapes. `"Extract text and tables
  from PDF files, fill forms, merge documents. Use when working with PDF
  files or when the user mentions PDFs, forms, or document extraction."` beats
  `"Helps with documents."`
- **Specific keywords, not a paraphrase.** If a user would say "lint my
  SKILL.md," that phrase (or a close one) should appear in the description,
  not just a description of linting in the abstract.
- **Err toward over-triggering, not under.** Skills get skipped more often
  than they get wrongly invoked. If in doubt, list one more scenario where it
  applies.

## Conciseness

Assume Claude already knows what Claude already knows. Every paragraph has to
earn its place against conversation history it's now competing with.

- For each paragraph, ask: does this explain something Claude doesn't already
  know, or is it restating general knowledge (what a PDF is, what a library
  is) to pad an explanation?
- Prefer one worked code example over a paragraph of prose describing the
  same thing.
- A verbose skill isn't more thorough - it's more likely to get its real
  content skipped once Claude's attention is spent on preamble.

## Degrees of freedom

Match specificity to how fragile the operation is - not to how much the
author knows about it.

- **High freedom** (prose, heuristics): multiple valid approaches, judgment
  depends on context. Flag as a finding if a judgment-call task was instead
  pinned to one rigid procedure with no room to adapt.
- **Low freedom** (exact script, no parameters): operations that are fragile,
  must run in an exact sequence, or where inconsistency is costly (migrations,
  destructive batch edits). Flag as a finding if a fragile operation was left
  to prose ("run something like...") instead of a deterministic script.
- **Medium freedom** (parameterized template): a preferred pattern with
  acceptable variation.
- Ask: if a step failed in a surprising way, would rigid instructions have
  prevented it, or would they have just gotten in the way of the right call?

## Progressive disclosure & structure

- `SKILL.md` body should stay well under ~500 lines. (script checks line
  count)
- Every reference file should link directly from `SKILL.md` - one hop, not
  chained (`SKILL.md → advanced.md → details.md`). Claude sometimes previews
  a referenced file with a partial read; a second hop risks being skipped
  entirely. (script flags links-from-links)
- Reference files over ~100 lines need a table of contents in their first few
  lines, so a partial read still shows the full scope. (script checks for a
  "Contents" heading)
- Bundled scripts, data, and large references cost nothing until read or run
  - there's no penalty for being thorough in a file Claude only opens when
  it's actually relevant. The budget pressure is entirely on `SKILL.md`
  itself and anything always-loaded.

## Naming

- Prefer gerund form for the skill name: `processing-pdfs`, not `pdf` or
  `helper`. (script checks char set, length, reserved words, and that `name`
  matches the folder name; it doesn't judge gerund form)
- Bundled filenames should name their content: `form_validation_rules.md`,
  not `notes.md` or `doc1.md`. (script flags a short list of generic stems)
- Keep terminology consistent throughout - one term per concept ("API
  endpoint," not a mix of "endpoint/URL/route/path"). This one needs a read;
  grep for near-synonyms if the skill is long.

## Workflows & feedback loops

- Multi-step tasks should read as a numbered sequence, not a loose bag of
  advice. For long or error-prone sequences, provide a literal checklist text
  the agent copies into its response and checks off.
- Quality-critical tasks should close a loop: run a validator (script or a
  checklist against a spec/style guide) → fix → re-validate, rather than
  "do the thing" with no way to catch a wrong result before it ships.
- A skill offering more than ~2-3 alternative approaches to the same step
  without a stated default is a finding ("use pdfplumber, or PyMuPDF, or
  pdf2image, or...") - give one default with a named escape hatch for the
  exception case.

## Content hygiene

- **No time-sensitive instructions** ("before August 2025, use the old API").
  Deprecated info belongs in a clearly labeled old-patterns section, not
  mixed into current guidance where it'll quietly go stale.
- **Examples should be concrete, not abstract** - an actual input/output
  pair, not a description of the shape one would take.
- **Windows-style backslash paths** anywhere in instructions. (script checks)

## Scripts & code

Only applies if the skill bundles executable scripts.

- **Scripts should handle their own errors**, not let an exception surface
  for Claude to interpret. A script that just does `open(path).read()` and
  crashes on a missing file is deferring a decision the script's author
  should have made.
- **No unjustified constants.** A timeout, retry count, or threshold needs a
  one-line comment saying why that value - if the author can't justify it,
  Claude can't reason about when to deviate from it.
- **State whether a script should be run or read.** "Run `analyze_form.py`
  to extract fields" and "see `analyze_form.py` for the algorithm" lead to
  very different behavior; don't leave this ambiguous.
- **Required packages should be listed explicitly**, with the install
  command, rather than assumed to be present.
- **Validation scripts should fail with specific, actionable messages** -
  "Field 'signature_date' not found. Available fields: customer_name,
  order_total, signature_date_signed" beats a bare stack trace.

## Testing signals

Not mechanically checkable - ask the author, or infer from context:

- Was this skill tried against representative real tasks before being
  written up, or does it read like documentation for a problem that was never
  actually observed failing?
- Has it been tested with more than one model tier, if it's meant to be
  model-agnostic? Instructions tuned for Opus can under-specify for Haiku, and
  instructions padded for Haiku can over-explain for Opus.
- If this is a revision: what specific observed failure motivated the
  change, and does the new text directly address it (vs. a speculative
  tightening that might overfit one bad run)?
