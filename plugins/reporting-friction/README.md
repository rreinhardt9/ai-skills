# reporting-friction

Logs friction an agent hits while using another skill or tool — ambiguous
instructions, a missing step, a false assumption, a missing tool, a
conflict with the user's conventions, needless verbosity, buried
information, or a forced workaround — so it can be reviewed later and the
skill improved, instead of silently worked around and forgotten.

This is a proof of concept: no dashboard, no dedup, just a flat file per
skill that accumulates reports until a human reviews them.

```
friction noticed ──> gather fields ──> report_friction.sh ──> ~/.local/share/skill-friction/<skill>.md + INDEX.md
```

## Skills

| Skill | When to use it | What it does |
|---|---|---|
| `reporting-friction` | Immediately after noticing friction in another skill or tool during the current task | Validates the report's `category` and `cost` against a fixed vocabulary, appends a dated entry to that skill's log file (reopening it if a prior review had marked it resolved), and upserts an index of every skill with an open report |

```bash
gh skill install rreinhardt9/ai-skills reporting-friction --agent claude-code --scope user
```

See the [main README](../../README.md#installation) for the other install
paths.

## Requirements

- `bash` on `PATH` — no interpreter or package beyond what's already there
  on any machine that can run Claude Code.

There's no other setup or configuration.

## Usage

This skill isn't invoked with a slash command — it's self-triggered: the
agent calls it on its own judgment whenever it notices friction while using
some other skill, the same way it would decide to call any tool. There's
nothing to type to make it fire, and nothing it asks the user.

Check `~/.local/share/skill-friction/INDEX.md` for which skills currently
have open reports, and `~/.local/share/skill-friction/<skill>.md` for the
full entries on any one of them.

## Layout

```
skills/
  reporting-friction/
    SKILL.md               field vocabulary and the one line that invokes the script
    scripts/
      report_friction.sh   owns the file format and validation; the skill never edits the log files directly
```

## Category taxonomy

Where the `category` vocabulary came from, for whoever revisits this list
later.

**What carried over from existing taxonomies:**
- `ambiguous-instruction`, `missing-step`, `contradicts-context` map to
  three of the four most-studied requirements-engineering defect types:
  ambiguity, incompleteness, and inconsistency.
- `too-verbose` covers the fourth of those four, redundancy/superfluous
  content — a gap in the original seven categories.
- `buried-info` comes from Uddin & Robillard's API-documentation taxonomy
  ("How API Documentation Fails," IEEE Software, 2015), which names
  fragmentation and tangling — information that exists but is scattered
  across pages or hops — as a problem distinct from the content being wrong.

**What's specific to agent skills:**
- `tool-gap`, `too-rigid`, and `unclear-trigger` don't appear in the
  general requirements or API-documentation literature — they're specific
  to instructions meant to be read and acted on by an LLM agent rather than
  a person. `unclear-trigger` matches the "description quality" weighting
  in this repo's own `linting-skills` checklist: the description is the
  only thing read before the agent decides whether to open the skill at all.
- Published LLM-agent failure taxonomies (MAST, ToolFailBench) looked like
  the closest match going in, but turned out not to be a source: they
  classify runtime execution failures (wrong tool called, hallucinated
  tool, ignored a result), not defects in the instructions themselves.
  Worth revisiting if this skill ever needs to classify agent *behavior*
  rather than skill *content*.

**`other`:** two existing agent-friction-logging projects —
`aurorascharff/agent-friction-skill` and trystan2k's friction-log skill —
turned up as direct prior art. Neither classifies by defect type the way
this skill does; both use a severity scale plus a remediation-target axis
(docs / code / open question) instead. But both include an explicit
catch-all, which is where `other` came from: a closed category list with
no escape hatch would silently drop exactly the friction most worth seeing,
since that's the kind nobody anticipated.

**Full sources:**
- [Classification of defect types in requirements specifications: Literature review, proposal and assessment](https://www.researchgate.net/publication/261269780_Classification_of_defect_types_in_requirements_specifications_Literature_review_proposal_and_assessment) — the ambiguity/incompleteness/inconsistency/redundancy defect taxonomy
- [A Survey of Software Requirements Specification Ambiguity](https://www.researchgate.net/publication/341093993_A_SURVEY_OF_SOFTWARE_REQUIREMENTS_SPECIFICATION_AMBIGUITY) — ambiguity sub-types
- Uddin & Robillard, "How API Documentation Fails," IEEE Software, 2015 — ten API-documentation problems including fragmentation/tangling; reached via [docfriction](https://github.com/cyruspastelero/docfriction)'s adaptation of it
- [Why Do Multi-Agent LLM Systems Fail? (MAST)](https://arxiv.org/pdf/2503.13657) — reviewed, not a direct source
- [ToolFailBench: Diagnosing Tool-Use Failures in LLM Agents](https://arxiv.org/pdf/2607.04686) — reviewed, not a direct source
- [aurorascharff/agent-friction-skill](https://github.com/aurorascharff/agent-friction-skill) and [trystan2k's friction-log skill](https://skills.lc/trystan2k/favoritable/trystan2k-favoritable-agents-skills-friction-log-skill-md) — prior art for the `other` catch-all and for validating the category/severity two-axis split

## Gotchas

- **Resolution is manual.** The script only ever sets `status: open`
  (including reopening a file a human had marked `resolved`); nothing
  flips a file to `resolved` automatically. That's a deliberate review
  step, not an oversight.
- **The category and cost lists are duplicated** between `SKILL.md` and
  `scripts/report_friction.sh`. They're cross-referenced with a comment in
  both, but nothing enforces them matching — update both if you change
  either.
