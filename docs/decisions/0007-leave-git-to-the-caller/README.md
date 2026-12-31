# Leave Git to the caller

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

<!-- Replaces the rule on clean working trees in decisions 0003 and 0004. The
rest of those decisions still stands. -->

## Context

Decisions [0003](../0003-review-as-pure-function/README.md) to
[0006](../0006-commit-as-pure-function/README.md) removed Git from the `review`,
`resolve`, `triage`, and `commit` skills. The other 23 skills still use it.

All of them tell the agent to run `git status` before it starts, and to abort if
a working tree has uncommitted changes. This keeps the agent's edits separate
from the user's.

- The check needs no judgment. A script can do it in one line, before any tokens
  are spent.

- For ten of these skills, it is the only reason that the agent needs a shell.

- An instruction to an agent isn't a guarantee. The agent can skip the check, or
  get it wrong.

- The same paragraph is repeated in every skill.

Some skills also use Git for part of the task. They find a range of commits,
record a revision, search the history, compare versions of a file, or create a
worktree. Most of that is deterministic too.

## Decision

The skills in this collection MUST NOT use Git. The caller, which is a person or
a script, supplies any diff, log, or revision that a skill needs, and commits
its output.

This rule is for this collection. The `teach` skill still allows Git in a skill
whose job is to operate on a repository, because it also creates skills for
other projects.

### Clean working trees

The caller checks for a clean working tree before the skill runs. The readme of
each skill that edits files in a project says so.

### `logchanges`

I will limit the `logchanges` skill to one job. It takes the output of `git log`
as plain text, and updates the "unreleased" section of a changelog.

```plaintext
collect ──> logchanges ──> check ──> review and commit
(script)     (agent)     (script)       (person)
```

- **Any log will do.** The skill needs only the commit messages, so the user can
  run `git log` by hand.

- **The caller chooses the range.** The skill no longer knows about delivery
  pipelines, trunks, or release tags.

- **The agent edits the changelog directly.** The change is an edit to an
  existing file, as it is for `resolve`.

The bundled script moves to
[`pipeline/logchanges/`](../../../pipeline/logchanges/README.md), as two
scripts. One collects the log, and still refuses if the trunk's worktree isn't
clean. The other checks that only the "unreleased" section has changed.

### Other skills

| Skill      | Used Git to                                       | Instead                                                                                              |
| ---------- | ------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `audit`    | Record the revision it audited                    | The caller adds the revision to the report.                                                          |
| `diagnose` | Search the history with `git bisect`              | The method is removed. The readme explains how a script can do it before the agent starts.           |
| `fix`      | Revert the fix, to prove that a test fails        | A script does this, in [`pipeline/fix/`](../../../pipeline/fix/README.md).                           |
| `handoff`  | Read the current branch and recent commits        | It uses only what the session has already shown.                                                     |
| `proof`    | Compare its edits with the original               | The same limits are stated as rules. The person who reviews the edits checks them.                   |
| `reverse`  | Record the revision, and review its own edits     | The caller adds the revision. The agent rereads each file that it changed.                           |
| `spike`    | Create a throwaway branch and worktree            | The caller prepares a location. The agent writes to it, or to the working directory if none is named. |
| `test`     | Find the change under test                        | It always tests the whole codebase against the whole specification.                                  |

## Consequences

- Fourteen more skills no longer need a shell, so they work in more harnesses.

- The skills are shorter, and no longer repeat the same paragraph.

- Skills can run on a working tree that has uncommitted changes, if the user
  wants that.

- Nothing stops a user who forgets the check. The agent's edits are then mixed
  with theirs, and are harder to review or undo. Skills that undo their own
  edits, such as `refactor`, are the most exposed.

- Audit reports and reconstructed design docs don't name a revision until the
  caller adds one. If the caller forgets, it is hard to trace a finding to the
  code. No script does this yet.

- An agent can no longer search the history for the commit that caused a
  regression, so some diagnoses will take longer unless the caller does it
  first.

- The `fix` agent sees the test fail before the fix and pass after it, but only
  the script proves that the fix made the difference.

- A handoff leaves out the branch and recent commits if they didn't come up in
  the session.

- A spike runs wherever the caller starts it. If that is a production worktree,
  the throwaway code goes there.

- Testing can take longer on a large system, because the agent can't focus on
  what has changed.

- Workflows that run skills in sequence need a script to do the check, and to
  commit each skill's output before the next one starts.

- Asking an agent to "update the changelog" no longer works on its own.

- Installing the skills doesn't install the scripts. Users need a clone of this
  repository.

## Alternatives

**Keep the check in the skills.** It protects users who forget, but every skill
would still need a shell and Git.

**Use Git only if the agent has it.** The behavior would then depend on the
harness, and users couldn't rely on it.

**Allow read-only Git commands.** The agent couldn't damage the repository, but
it would still need a shell. A harness can't easily allow only some Git
commands.

**Use a hook in the agent harness.** A hook could check the working tree before
each skill. But hooks differ between harnesses, and the skills are meant to be
portable. Users can still add one of their own.

**Pass the revision to `audit` and `reverse` as an input.** The agent would only
copy it into the report, which the caller can do.

**Have `logchanges` return the new section as text.** A script would then edit
the changelog. The agent would need no write access, but merging the text into
the file is harder to do reliably than checking the agent's edit.
