---
name: ticket-ship
description: Chain ticket-apply, a /code-review gate, and ticket-verify's completeness check into one pass, then commit and open a draft PR with inline comments pointing reviewers at the key parts. Use when the user says "ticket ship", or asks to implement a ticket all the way through to a draft PR.
compatibility: Requires the gh CLI, signed in. The GitHub Projects backend needs the project scope; the Jira backend needs curl, jq, the jira CLI, and a JIRA_API_TOKEN environment variable.
license: MIT
---

# Ship

Runs the usual manual sequence — apply, review, verify, commit, open a draft
PR, point out the key parts — as one pass. Each stage is a gate: a stage that
finds a problem stops the whole run rather than handing a broken PR to the
next stage.

## 1. Apply

Run `ticket-apply` (`../ticket-apply/SKILL.md`) for the named ticket. If the
user didn't name one, ask which, the same way `ticket-apply` does.

Stop and hand back to the user on anything `ticket-apply` itself would pause
on: an ambiguous task, a blocker, an interrupt, or the plan turning out to be
wrong. Don't move on with incomplete or deferred work.

## 2. Review

Run `/code-review --fix` as a sub-agent against `git diff
<default-branch>...HEAD` plus any uncommitted changes. This is the
code-quality gate — bugs, simplification, efficiency — independent of the
ticket. Running it as a sub-agent keeps its full review output out of this
skill's own context; only the pass/fail result matters here.

If anything CRITICAL remains after `--fix`, stop and report it rather than
continuing.

## 3. Verify completeness and correctness

Run `ticket-verify`'s (`../ticket-verify/SKILL.md`) Completeness and
Correctness checks (its step 2) against the ticket. Skip its Coherence check
here; step 2 above already covers code quality, and this stage is only the
cheap final gate for "did we build what the ticket asked for."

If anything's CRITICAL — an unchecked task, a scenario with no test, a
failing test — stop and report it rather than continuing.

## 4. Commit

Check `git config --get commit.template` for a path (expand a leading `~`
yourself — the shell won't do it from a substituted value). If it's set,
read that file and follow its guidance when writing the message. A
comment-only template describes style (subject form, wrapping, trailers)
rather than sections to fill in — write in that style rather than copying
the comments in literally, since committing with `-m` doesn't strip them.
If no template is set, or the file is empty, describe what the ticket
asked for in the project's usual style.

## 5. Open a draft PR

Push, and open a draft PR (`gh pr create --draft`) that summarizes the change
and links the ticket the way the backend describes — the same step
`ticket-verify`'s hand-off uses to open a PR.

## 6. Point out the key parts

On the opened PR, leave inline comments on the diff pointing reviewers at
non-obvious design choices and tricky edge cases — not a restatement of the
diff. If nothing needs a pointer, skip this step.

## When to pause

Stop at whichever stage raises an issue, and report:
- what's done so far, as a stage count (for example, "stopped at 2/6: review");
- the problem;
- two or three options.

Never commit or open a PR past a stage that found something CRITICAL.
