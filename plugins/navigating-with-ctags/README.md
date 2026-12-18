# navigating-with-ctags

Uses [Universal Ctags](https://ctags.io/) to jump straight to a class,
module, or method definition instead of grepping for it, and to survey
what domain objects already exist in a codebase before adding a new one.

Grep finds every place a name appears - the definition, every call site,
comments, strings. A ctags file indexes definitions only, so `readtags`
answers "where is this defined" directly, without the noise, and tells you
its kind (class, module, method, constant, ...) along with it.

```
tags file present? ──> readtags by name/kind ──> confirm freshness ──> read the line
         │
         no ──> fall back to Grep/Explore
```

## Skills

| Skill | When to use it | What it does |
|---|---|---|
| `navigating-with-ctags` | A `tags`/`.tags`/`.ctags` file exists and the task is finding a definition, checking whether a similar class/module already exists, or refreshing a stale tags file | Looks up definitions by name/kind/prefix with `readtags`, explains how to jump straight to the right line, flags when multiple hits mean something (a reopened class, not just ambiguity), and covers staleness checks and regeneration |

```bash
gh skill install rreinhardt9/ai-skills navigating-with-ctags --agent claude-code --scope user
```

See the [main README](../../README.md#installation) for the other install
paths.

## Requirements

- [Universal Ctags](https://ctags.io/) installed, with `ctags` and
  `readtags` on `PATH` (`brew install universal-ctags` on macOS).
- A tags file already generated at the project root. The skill explains
  the command to generate one, but only offers it - it won't generate one
  unprompted, since it may be someone's personal editor-navigation file
  with its own excludes or field options.

There's no other setup or configuration.

## Usage

Just work normally - ask to find where something's defined ("where's
`Widget` defined?", "is there already a presenter for this?") and the
skill triggers when a tags file is present. When installed as a Claude
Code plugin, the slash command is namespaced:
`/navigating-with-ctags:navigating-with-ctags`.

## Layout

```
skills/
  navigating-with-ctags/
    SKILL.md    detection, lookup commands, line-jumping, staleness, regeneration
```

## Gotchas

- **A miss from `readtags` exits 0.** Check for empty output, not a
  nonzero exit code, to tell "not found" apart from "found."
- **The third column is a search pattern, not a line number**, unless the
  tags file was generated with `--fields=+n`. The skill covers both cases.
- **Ctags only indexes definitions.** It has no idea who calls a method -
  don't reach for it when the task is finding usages or callers.
