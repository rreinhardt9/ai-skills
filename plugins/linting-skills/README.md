# linting-skills

Audits a Claude Agent Skill against Anthropic's published skill-authoring
best practices, and reports prioritized, actionable findings.

A skill is read closely once, by its author, then almost never again until
it misfires: a vague description means it never triggers, a verbose body
spends context budget every time it does, a reference nested two hops deep
might get skipped entirely. These are the kind of findings that are easy to
miss on a confident re-read of your own writing.

The skill runs two passes:

- **Mechanical** - a bundled script checks what's actually checkable without
  judgment: frontmatter validity (`name` pattern, length, reserved words,
  folder match; `description` presence, length, first/second-person
  pronouns), `SKILL.md` body line count, reference-link nesting depth,
  missing tables of contents on long reference files, and Windows-style
  path separators.
- **Qualitative** - a read against a rubric covering description quality,
  conciseness, degrees-of-freedom matching, workflow structure, and common
  anti-patterns (time-sensitive instructions, unjustified constants in
  scripts, too many options with no stated default).

```
find target(s) ──> mechanical checks (script) ──> qualitative read (rubric)
                                                              │
                                                     report by severity
                                                              │
                                        [you approve] ──> apply fixes
```

## Skills

| Skill | When to use it | What it does |
|---|---|---|
| `linting-skills` | Reviewing, auditing, or improving a skill or `SKILL.md` before sharing it | Runs the mechanical checker, reads the skill against the full rubric in `references/checklist.md`, and reports CRITICAL/WARNING/SUGGESTION findings with specific rewrites, not just "be more concise." |

```bash
gh skill install rreinhardt9/ai-skills linting-skills --agent claude-code --scope user
```

See the [main README](../../README.md#installation) for the other install
paths.

## Requirements

- `python3` for the mechanical checker. Standard library only - nothing to
  install.

There's no setup or configuration.

## Usage

```
/linting-skills review plugins/pdf-processing/skills/pdf-processing
   ... agent runs the script, reads the skill, reports findings by severity ...
   ... you approve the fixes you want applied ...
```

You can also just ask ("lint this SKILL.md," "is this skill ready to
share?", "why might this skill not be triggering?") and the agent picks the
skill. Point it at a single skill directory, a bare `SKILL.md` path, or a
plugin directory containing several skills - it lints each one and reports
separately. When installed as a Claude Code plugin, the slash command is
namespaced: `/linting-skills:linting-skills`.

## Layout

```
skills/
  linting-skills/
    SKILL.md                    the two-pass workflow and report format
    references/
      checklist.md               the full qualitative rubric, with reasoning and examples
    scripts/
      check_skill.py             frontmatter, line count, path separators, reference nesting
```

## Gotchas

- **The mechanical checks aren't the whole review.** A skill can pass every
  check in the script and still have a vague description or a verbosely
  written body - those need the qualitative pass, not just a clean exit
  code.
- **Sibling reference files that link to each other both count as nesting**,
  even when the "real" nesting is shallow in practice (two files in the same
  `references/` folder that cross-reference). It's a legitimate finding per
  the "one level deep from `SKILL.md`" rule, but use judgment about whether
  it's worth restructuring versus leaving as-is.
- **The script can't verify a description actually triggers correctly.**
  That requires running real tasks against the skill. Report findings as
  what they are - plausible risks based on the written text, not a
  guarantee of behavior.
