---
name: linting-skills
description: Audits a SKILL.md and its bundled files against Anthropic's published Agent Skills best practices - frontmatter validity, description quality, conciseness, degrees-of-freedom matching, progressive disclosure, naming, and common anti-patterns - then reports prioritized, actionable findings by severity. Use when the user asks to lint, review, audit, grade, or improve a skill or a SKILL.md file, asks whether a skill will trigger correctly, or wants feedback before sharing a skill.
compatibility: Requires python3 (standard library only, nothing to install) to run the bundled mechanical checks.
license: MIT
---

# Linting skills

A skill is read closely once, by its author, then almost never again until it
misfires. This audits one against the practices Anthropic has documented for
writing Agent Skills: a vague description means the skill never triggers; a
verbose body spends context budget every single time it does.

Two passes, because the rules split cleanly into **mechanical** (checkable
without judgment) and **qualitative** (needs an actual read). Run both - the
script catches things a careful read still misses (character limits,
reserved words, a second hop in a reference chain), and it can't catch
whether a description is merely vague rather than invalid.

## 1. Find the target

Accept one or more paths to a skill directory (containing `SKILL.md`), or a
bare `SKILL.md` path - resolve to its containing directory. If none was
given, ask, or use a skill directory already under discussion. If given a
plugin directory with several `skills/*/`, lint each one and report
separately; findings for one skill shouldn't bury another's.

## 2. Run the mechanical checks

```bash
python3 <this-skill-dir>/scripts/check_skill.py <target-skill-dir>
```

This checks frontmatter validity (`name` pattern/length/reserved words/folder
match, `description` presence/length/pronouns), `SKILL.md` body line count,
reference-link nesting depth, missing tables of contents on long reference
files, Windows-style path separators, and generic filenames. Read its full
output - it explains *why* each check failed, not just that it did.

## 3. Read for judgment

The script can't tell whether a description is vague, whether a paragraph
explains something Claude already knows, or whether a fragile operation was
left to prose instead of a script. Read `SKILL.md` and every bundled file in
full, then work through [references/checklist.md](references/checklist.md)
- it has the full rubric with the reasoning and examples behind each item.

Weight these the heaviest, since they're the ones most often missed by a
quick skim:
- **The description.** Highest leverage in the whole skill - it's the only
  thing read before Claude decides whether to open the rest. Third person,
  specific triggers named, not just a capability summary.
- **Degrees of freedom.** A judgment call pinned to a rigid script, or a
  fragile multi-step operation left to prose, are both findings - in
  opposite directions.
- **Anything the script flagged as "possibly nested."** Confirm it with an
  actual read: count the hops from `SKILL.md` to where the real content
  lives.

## 4. Report

```markdown
## Skill lint: <skill name>

| Check | Result |
|---|---|
| Frontmatter | Valid / N issues |
| Mechanical checks | X FAIL, Y WARN |
| Qualitative review | N findings |

### CRITICAL
Breaks discovery or validation outright: missing/malformed required
frontmatter, an empty or oversized description, a reserved word in `name`.

### WARNING
Works, but measurably hurts triggering or performance: a vague description,
a body over 500 lines, nested references, a long reference file with no
table of contents, inconsistent terminology, a script that defers an error
instead of handling it, an unjustified constant.

### SUGGESTION
Polish: naming convention, too many options offered with no stated default,
a missing workflow checklist, time-sensitive language that will rot.

**Assessment:** <ready to share / N critical issues to fix first>
```

Every finding needs where (`file:line` when possible) and the specific
rewrite - not "make this more concise," but the shorter version itself. List
anything you couldn't check (you can't prove a description triggers
correctly without running real tasks against it - say so, don't imply the
lint proves that).

## 5. Offer to fix

If anything is CRITICAL or WARNING, ask whether to apply the fixes directly.
Only change what's in the report - this is a lint pass, not an invitation to
restructure further. Re-run the script afterward to confirm the mechanical
findings actually cleared.
