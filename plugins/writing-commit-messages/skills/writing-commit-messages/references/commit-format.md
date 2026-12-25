# Default commit format

Used only when no `commit.template` is configured (see `SKILL.md` §1).
This is the common convention popularized by Tim Pope and Thoughtbot, not
anything specific to this skill:

- Capitalized, imperative summary line, 50 characters or less
  ("Fix bug", not "Fixed bug" or "Fixes bug"). Imperative matches the
  mood Git itself uses for generated messages (merge, revert).
- A blank line, then a body wrapped to about 72 characters.
- Hyphen or asterisk bullets for lists, one blank line between each item,
  hanging indent for wrapped lines.

Source: https://tbaggery.com/2008/04/19/a-note-about-git-commit-messages.html
