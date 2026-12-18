---
name: navigating-with-ctags
description: Use Universal Ctags (readtags) to jump straight to a class, module, or method definition instead of grepping for it, and to survey what domain objects already exist in a codebase before adding a new one. Use whenever a tags, .tags, or .ctags file exists at the project root and the task involves finding where something is defined, checking whether a similarly-named class/module already exists, or regenerating a stale tags file. Do not use this for finding callers or usages of a symbol — ctags only indexes definitions.
compatibility: Requires Universal Ctags installed (`ctags`, `readtags` on PATH) and a generated tags file at the project root.
license: MIT
---

# Navigating with ctags

Some projects keep a ctags file at the root for editor navigation (vim,
Emacs, and others jump to definitions with it). When one is present,
`readtags` answers "where is this defined" faster and more precisely than
Grep, because it indexes definitions by name and kind instead of matching
text anywhere in the file (calls, comments, strings).

## When to use this vs. Grep/Explore

Reach for `readtags` when:
- You know (or can guess) the name of a class, module, method, or constant
  and want its definition, not every place it's mentioned.
- You're about to add a new class/service/presenter and want to check
  whether something with a similar name or responsibility already exists,
  before introducing a duplicate abstraction.
- Grep on a common name (`save`, `valid?`, `name`) is returning too much
  noise to find the actual definition among call sites.

Stick with Grep/Explore when:
- You're looking for **callers or usages** of something. Ctags indexes
  definitions only — it has no idea who calls a method. `readtags` returning
  one hit for `#process` tells you where it's *defined*, nothing about who
  sends it that message.
- No tags file exists and generating one isn't warranted for a one-off
  lookup (see "Generating or refreshing" below — don't do this unprompted).

## Detect the tags file

Check the project root, in this order: `tags`, `.tags`, `.ctags`. If none
exist, fall back to Grep/Glob immediately rather than proposing to generate
one — that's a bigger decision than a single lookup warrants.

## Look up a definition

```bash
readtags -t tags ClassOrMethodName        # exact match, case-sensitive
readtags -t tags -i methodname            # case-insensitive
readtags -t tags -p PartialName           # prefix match
readtags -t tags -e -n ClassOrMethodName  # include kind and line number (see below)
```

A miss prints nothing **and still exits 0** — check for empty output, not a
nonzero exit code, to tell "not found" apart from "found."

Kind codes for Ruby (`ctags --list-kinds=Ruby`): `c` class, `m` module,
`f` method, `S` singleton method, `C` constant, `A` accessor, `a` alias.
Other languages use different letters — `ctags --list-kinds=<Language>` if
the repo tags more than one language (e.g. JS/CSS alongside Ruby).

## Jumping straight to the line

The third column is a search pattern (e.g.
`/^class Widget < ApplicationRecord$/`), not a line number, unless the tags
file was generated with `--fields=+n`. Check which you've got — `-e` alone
never shows a line number even when the file has one, `-n` is required
alongside it:

```bash
readtags -t tags -e -n ClassOrMethodName
```

- If the output has a `line:N` field, read that file at that offset
  directly.
- If it only has the `/pattern/` field, strip the `^`/`$`/slash delimiters
  and grep that exact text in the target file to get a line number — don't
  guess from the pattern's position in the tags file.

## Multiple hits are a signal, not noise

If `readtags` returns more than one definition for a name, that's real
information, not ambiguity to shrug off:
- Different classes legitimately defining the same method name (normal).
- The *same* class/module reopened in more than one file (worth flagging —
  it's easy to miss a monkey-patch this way with plain Grep, since grep
  mixes definitions and call sites together).

## Surveying existing domain objects

Before introducing a new class, list what's already there instead of
grepping the whole tree for `^class `/`^module `:

```bash
readtags -t tags -Q '(eq? $kind "c")' -l   # every class
readtags -t tags -Q '(eq? $kind "m")' -l   # every module
```

This is a fast way to build a mental map of what domain concepts already
exist, cheaper than reading files one by one — useful before deciding
whether a new responsibility belongs on an existing object or a new one.

## Don't trust it blindly — check staleness

A tags file is a snapshot. If source has changed since it was generated
(including edits made this session), `readtags` can point at a line that's
moved or a symbol that's gone. Before relying on a hit for a file you
suspect has changed recently:

```bash
find . -newer tags -type f -not -path '*/vendor/*' -not -path '*/node_modules/*'
```

Drop the `-type f` filter (or add a `-name` filter back) if you want to
narrow this to the languages the tags file actually indexes.

Files listed are newer than the tags file — their symbols may not be
indexed, or may be indexed at stale line numbers. Also distrust it for
anything created or renamed this session; that location is already known,
no lookup needed. When in doubt, read the line `readtags` points to and
confirm it's actually what's expected before acting on it.

## Generating or refreshing a tags file

Only if explicitly asked, or after checking with the project owner first —
this may be someone's personal navigation file (an editor may use it too),
and a tags file generated without asking could use different excludes or
field options than they expect:

```bash
ctags -R --fields=+n --exclude=.git --exclude=node_modules --exclude=vendor --exclude=tmp --exclude=log -f tags .
```

`--fields=+n` is what gives you the `line:N` field above — worth including
if you're the one generating it. If a `.gitignore` exists at the root,
`--exclude=@.gitignore` is a good addition over listing directories by hand.
