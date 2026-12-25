---
name: commit-message
description: Compose the commit message itself (format, template precedence, AI-assistance trailer) whenever creating a git commit. Use after changes are staged and ready to commit, before writing the message. Does not cover whether/when to commit, staging, or the git command itself.
license: MIT
---

# Commit message

Shapes the text of a commit message: which template wins, how the body
reads, and how AI assistance gets noted. It doesn't cover whether or when
to commit, what to stage, or the git command itself — those are governed
elsewhere.

## 1. Template precedence

```bash
git config --get commit.template
```

Git resolves repo-local config ahead of global config on its own, so this
one command already picks up a project's own template ahead of anyone's
personal global one — no extra logic needed to pick a winner.

- **If set**: read that file, strip comment lines (`#...`), and follow its
  structure exactly — section headers, required trailers, whatever it
  asks for. A configured template always wins over the default below.
- **If unset**: fall back to `references/commit-format.md` — a summary
  line, blank line, wrapped body, as described there.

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
Generated-With: <tool>/<model-id> (<status>)
```

- `<tool>/<model-id>` — the actual tool and model that ran, not a generic
  placeholder (e.g. `claude-code/claude-sonnet-5`).
- `<status>` — reflects what happened in *this* session; don't default to
  one value without checking:
  - `unreviewed` — the diff was accepted as presented, no revision rounds.
  - `directed` — the user reviewed and asked for changes before approving.
  - `co-written` — a substantial share of the diff came from the user's
    own edits, not generated output.

This is a self-reported signal scoped to the current session — it can't
see edits made outside it (an editor, a later manual pass). That's an
accepted limitation, not something to flag or work around.

If the project or user's own conventions specify a different trailer or
format for this, follow that instead — this is a sensible default, not a
rule to enforce over an explicit one.
