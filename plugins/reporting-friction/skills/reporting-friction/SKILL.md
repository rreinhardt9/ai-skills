---
description: Use immediately after noticing friction while using any OTHER skill or tool during the current task — its instructions were ambiguous or missing a step, it assumed something about the project that wasn't true, it asked for a tool or permission that wasn't available, it conflicted with the user's own conventions, it was repetitive or longer than needed, needed information was buried or hard to find, or it forced a workaround to get unblocked. Logs the friction for later review so the skill can be improved; does not ask the user anything and does not interrupt the current task. Do not use for routine clarifying questions, expected permission prompts, or friction caused by the task itself rather than the skill's design.
license: MIT
name: reporting-friction
---

# Report friction

A proof-of-concept log of friction encountered while using skills, so it can
be reviewed later instead of silently worked around and forgotten.

Call this at most once per distinct friction event. If nothing was confusing,
missing, or worth a workaround, don't call it — don't go looking for
friction to report; only log what you actually tripped on.

## Fields

(The `category` and `cost` vocab below is kept in sync with
`scripts/report_friction.sh` — update both if you change either list.)

- **skill** — name of the skill (or tool) the friction was about, not
  `reporting-friction` itself.
- **category** — one of: `ambiguous-instruction`, `missing-step`,
  `wrong-assumption`, `tool-gap`, `contradicts-context`, `too-rigid`,
  `unclear-trigger`, `too-verbose` (repetitive or longer than needed, costing
  context without adding value), `buried-info` (the information existed but
  took too many hops or wasn't surfaced where needed), or `other` (doesn't
  fit the rest — say why in `summary`).
- **cost** — one of: `blocked` (had to stop or ask the user), `workaround`
  (recovered but burned extra steps), `cosmetic` (noticed, didn't slow down).
- **summary** — one sentence, phrased as a claim about the skill, not a
  narration of what happened.
- **context** — one line on the task/project condition that triggered it.
  Friction is often conditional; don't generalize past what you saw.
- **workaround** — what you actually did to get unblocked. This is the most
  useful field — it's a first draft of the fix.
- **suggested_fix** — optional. Only pass this if you have a concrete edit
  in mind, don't force one.

## Log it

Run this skill's `scripts/report_friction.sh` with those fields as flags:

```
<skill-dir>/scripts/report_friction.sh \
  --skill NAME --category CAT --cost COST \
  --summary "..." --context "..." --workaround "..." \
  [--suggested-fix "..."]
```

For example:

```
<skill-dir>/scripts/report_friction.sh \
  --skill spec-prune --category ambiguous-instruction --cost workaround \
  --summary "Doesn't say what to do when a spec file has zero assertions left after pruning." \
  --context "Minitest project, pruning test/models/user_test.rb" \
  --workaround "Left an empty placeholder test instead of deleting the file."
```

The script creates `~/.local/share/skill-friction/<skill>.md` if needed,
appends a dated entry, and upserts `~/.local/share/skill-friction/INDEX.md`.
It validates `category` and `cost` against the lists above and exits nonzero
with a clear message if either is wrong — fix the flag and rerun.

Don't read or edit those files yourself; the script owns their format.

## Return to the task

Don't announce this at length — the script's own output line is enough to
relay. Then continue the original task; this is a side effect, not the
point of the turn.
