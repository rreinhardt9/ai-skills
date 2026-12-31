---
name: writing-commit-messages
description: Compose the commit message itself (format, template precedence, AI-assistance trailer) whenever creating a git commit. Use after changes are staged and ready to commit, before writing the message. Does not cover whether/when to commit, staging, or the git command itself.
license: MIT
---

# Writing commit messages

Shapes the text of a commit message: which template wins, how the body
reads, and how AI assistance gets noted. It doesn't cover whether or when
to commit, what to stage, or the git command itself — those are governed
elsewhere.

## 1. Template precedence

```bash
git config --get commit.template
```

Git resolves repo-local config first, so this single command already picks
the right template without extra logic.

- **If set**: read that file, strip comment lines (`#...`), and follow its
  structure exactly — section headers, required trailers, whatever it
  asks for. A configured template always wins over the default below.
- **If unset**: fall back to [references/commit-format.md](references/commit-format.md)
  — a summary line, blank line, wrapped body, as described there.

## 2. Body content

Regardless of which template applies:

- Lead with *why* the change happened, not a restatement of the diff —
  the commit should tell the story of the change.
- Reference a ticket or issue if the project's workflow uses one and one
  is actually known for this work. Don't invent one or go looking for one
  if it hasn't come up.

## 3. Noting AI assistance

Skip `Co-Authored-By: <AI tool>`. GitHub renders that trailer as joint
human authorship, which overstates what an AI-assisted commit actually
is. Use a dedicated trailer instead:

```
Generated-With: <tool>/<model-id> (<mode>: <details>)
```

- `<tool>/<model-id>` — the actual tool and model that ran, not a generic
  placeholder (e.g. `claude-code/claude-sonnet-5`).
- `<mode>` — how the work got done this session; don't default to one
  value without checking:
  - `paired` — the user worked alongside the agent on the implementation,
    back-and-forth as it went. No further detail needed.
  - `delegated` — the user handed off a ticket or task for the agent to
    complete end-to-end. Add, in order:
    1. `autonomous` or `assisted` — did the agent complete it itself,
       including any of its own review/fix cycles, or did it have to stop
       and have the user personally resolve something — answer a question
       it couldn't infer, catch a bug its own checks missed, make a call
       only the user could make — before it could continue.
    2. *(autonomous only)* `clean` or `self-corrected` — did an automated
       gate the agent ran itself (code review, a verification pass, tests)
       catch and fix something on the way, with no user involvement, or
       did the first pass clear every gate untouched. This is a first-pass
       capability signal, independent of whether the user ever got pulled
       in — worth recording alongside the model name.
    3. `accepted` or `revised` — did the user take the finished diff as
       written, or ask for changes after seeing it. Record only which one,
       not how many changes — a count forces an arbitrary call on what
       counts as "one change" and isn't worth the false precision.

Examples:

```
Generated-With: claude-code/claude-sonnet-5 (delegated: autonomous, clean, accepted)
Generated-With: claude-code/claude-sonnet-5 (delegated: autonomous, self-corrected, revised)
Generated-With: claude-code/claude-sonnet-5 (delegated: assisted, accepted)
Generated-With: claude-code/claude-sonnet-5 (paired)
```

This is a self-reported signal scoped to the current session — it can't
see edits made outside it (an editor, a later manual pass). That's an
accepted limitation, not something to flag or work around.

If the project or user's own conventions specify a different trailer or
format for this, follow that instead — this is a sensible default, not a
rule to enforce over an explicit one.

## 4. Session pointer

If the agent has a stable session identifier available, add it as its own
trailer line:

```
Session: <session-id>
```

In Claude Code, the running session's ID is the UUID in the scratchpad
directory path given at the start of the conversation, and it also names
that session's transcript file under
`~/.claude/projects/<project>/<session-id>.jsonl`. Revisiting this change
later — by this agent or another — means locating that commit's trailer,
then grepping the matching transcript for the actual design conversation
instead of relying on the compressed commit message alone.

Only add this when a real identifier is available — don't invent one. It's
a local, machine-scoped pointer, not a portable or durable audit trail: it
won't resolve from a clone on another machine, and nothing guarantees the
transcript file still exists later. Grep the transcript for the relevant
turns rather than reading it whole; these files get large.
