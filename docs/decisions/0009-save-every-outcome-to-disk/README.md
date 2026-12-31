# Save every skill's outcome to disk

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

<!-- Replaces the output format in decisions 0003, 0005, and 0006, and the rule
on JSON responses in decision 0008. The rest of those decisions still stands.
-->

## Context

Skills are meant to be loosely coupled. One agent writes something to disk, and
the next agent, script, or person picks it up from there.

24 of the 27 skills work like that. The other three, `commit`, `review`, and
`triage`, return their whole result as the final response, so that the agent
needs only read access. This causes some problems.

- If a person runs the skill without the scripts in `pipeline/`, the result
  exists only in the conversation.

- A commit message comes with a status line that has to be removed before it is
  passed to Git.

- `review` and `triage` can't start with the status line that the other skills
  use, because it would make the JSON invalid.

It also isn't obvious from the readmes where each skill puts its outcome.

## Decision

Every skill in this collection MUST write its outcome to disk, in one of three
ways. The final response only reports what was written, and where.

- **📚 Store** — Writes to the place where the project keeps that kind of
  artifact, such as its specifications or decision records.

- **🔧 In place** — Edits files that are already in the workspace, or that
  belong there, such as code, tests, and prose.

- **📄 Temporary file** — Writes one or more disposable files outside the
  project.

A skill that does more than one of these is labeled for its main outcome. For
example, `diagnose` writes to a store, and also leaves a failing test in the
codebase.

Each readme has an `Output` section that starts with one of these labels. The
table in the main readme shows the same symbol. `run/check` fails if either is
missing, or if they differ.

### `commit`, `review`, and `triage`

These three now write temporary files, as `handoff` does. They need the `Write`
tool, or its equivalent.

- **The caller can name the path.** Otherwise, the agent creates a file in the
  system's temporary directory, and doesn't replace an existing one.

- **The file holds only the result.** For `commit`, that is the message. For
  `review` and `triage`, it is the same JSON object as before, so the schemas
  don't change.

- **The response has two lines.** These are the status, and the path or the
  reason for aborting.

- **An aborted review or triage still writes its file,** so that a script can't
  mistake a failure for a clean result. An aborted `commit` writes nothing,
  because there is no valid message to save.

### Scripts

- `collect.sh` deletes any output from an earlier run. Otherwise, if the agent
  aborted, the next script could use the old file.

- The documented commands let the agent write only its output file. The same
  directory holds files that the scripts trust, such as the number of the pull
  request to post to.

## Consequences

- The result outlives the session, whether or not a script ran the skill.

- `git commit -F <file>` works on a commit message without any editing.

- Every non-interactive skill reports its status in the same way, with no
  exception for JSON.

- These three agents are no longer read-only. They read text that other people
  wrote, and one that is manipulated could try to write elsewhere. The skills
  forbid it, but only the harness can prevent it.

- A harness can no longer enforce the JSON schema on the response. `check.py`
  still rejects a file that breaks the schema, but only after the agent has
  finished, so there may be more retries.

- A harness that hides the temporary directory needs the caller to name a path
  that the agent can write to.

- Scripts written for the old responses need to be updated. The ones in
  `pipeline/` have been.

## Alternatives

**Leave it to the caller to save the response.** The scripts already did this,
and the agent stayed read-only. But a person who runs the skill by hand has to
copy the result out of the conversation.

**Write the file, and return the result as well.** The harness could still
enforce the JSON schema. But the two copies could differ, and the result would
cost twice as many tokens.

**Write to a store in the project.** Commit messages and reviews already have a
permanent home, in Git and in the code review system. A copy in the project
would have to be ignored or cleaned up.
