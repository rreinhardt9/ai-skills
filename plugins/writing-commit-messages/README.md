# writing-commit-messages

Composes the commit message itself: which template wins, how the body
reads, and how AI assistance gets noted. It doesn't decide whether or when
to commit, or what to stage — just shapes the text once a commit is
actually happening.

```
commit.template set? ──> follow it exactly
         │
         no ──> generic summary/body convention
                           +
         always: why over what, AI noted via a trailer, not Co-Authored-By
```

## Skills

| Skill | When to use it | What it does |
|---|---|---|
| `writing-commit-messages` | Composing a commit message, after changes are staged | Checks `commit.template` and defers to it if set, otherwise falls back to a generic summary/body convention; asks for *why* over a diff restatement; replaces `Co-Authored-By` with a `Generated-With:` trailer naming the tool/model, whether the work was delegated or paired, how much the user had to intervene, and whether the result was accepted or revised; adds a `Session:` trailer pointing at the transcript, when one is available |

```bash
gh skill install rreinhardt9/ai-skills writing-commit-messages --agent claude-code --scope user
```

See the [main README](../../README.md#installation) for the other install
paths.

## Requirements

- `git` on `PATH`. No other setup or configuration.

## Usage

Just work normally — ask to commit, or let an agent get to the commit step
on its own, and the skill shapes the message it writes. Nothing to
configure, nothing it asks the user.

## Layout

```
skills/
  writing-commit-messages/
    SKILL.md                    template precedence, body guidance, AI-trailer convention
    references/
      commit-format.md          the generic summary/body fallback, used only when no commit.template is set
```

## Gotchas

- **`commit.template` is resolved by git itself**, not by this skill — a
  repo-local `git config commit.template` always beats a global one. The
  skill just reads whatever `git config --get commit.template` already
  resolved to.
- **The AI-assistance mode/details are self-reported and session-scoped.**
  They reflect what happened in the conversation that produced the commit,
  not edits made outside it — there's no way to verify that from inside a
  single session, so don't treat it as an audit trail.
- **No revision count.** `revised` only says a change was requested, not
  how many — counting forces an arbitrary call on what counts as "one
  change," which isn't worth the false precision. Put specifics in the
  commit body if they're worth recording.
- **This is a default, not an override.** If a project or a user's own
  instructions specify a different trailer or format, that wins — the
  skill explicitly defers rather than fighting an explicit convention.
- **The `Session:` trailer is local and machine-scoped, not an audit
  trail.** In Claude Code it points at a transcript file under
  `~/.claude/projects/<project>/`, keyed by the session's UUID. It won't
  resolve from a clone on another machine, and nothing guarantees the
  transcript still exists later — it's a convenience for revisiting the
  change from the same machine, not a durable record.
