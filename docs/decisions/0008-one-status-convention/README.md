# Use one status convention in every non-interactive skill

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

<!-- Replaces the status words in decisions 0004 and 0006. The rest of those
decisions still stands. -->

## Context

A script that runs a skill unattended has to know whether it worked. The 20
non-interactive skills don't make that easy.

- 15 of them explain a failure only in prose, so a script would treat a failed
  run as a finished one.

- The other five each report it in their own way. `resolve` uses `resolved` and
  `blocked`, `logchanges` uses `updated`, `no changes`, and `aborted`, and
  `commit` starts a failure with `ABORTED:`. `review` and `triage` have a JSON
  field with the values `complete` and `aborted`.

## Decision

Every non-interactive skill MUST report one of two statuses, `complete` or
`aborted`. These are the words that `review` and `triage` already use.

The status is the first line of the final response.

```plaintext
Status: complete
<the report>
```

```plaintext
Status: aborted
Reason: <what stopped the agent, and what would unblock it>
```

- **`complete` means that every success criterion was met.** It describes the
  agent's work, not the thing it worked on. A `test` report that lists failures
  is `complete`.

- **Anything else is `aborted`.** A caller should also treat a missing or
  unknown status as `aborted`.

- **JSON responses keep the status in a field.** A line of text before the
  object would make it invalid. The field has the same name and values.

- **`commit` has a status line too.** `commit.py` removes it before it makes the
  commit.

`run/check` fails if a non-interactive skill has neither form.

## Consequences

- One small function can read the result of any skill.

- An agent can still report the wrong status. Scripts should go on checking the
  output itself where they can.

- An agent may put text before the status line. The caller then treats a good
  result as a failure, which is the safer mistake.

- A person who uses `commit` without the scripts has to leave out the first
  line.

- Scripts written for the old formats need to be updated. The ones in
  `pipeline/` have been.

## Alternatives

**Use a status for each outcome, such as `failed` or `rejected`.** The words
would say more, but every caller would need to know which ones each skill uses.
The details are in the report.

**Have every skill return JSON.** It is easier to parse, but harder for people
to read, and most skills write their main output to a file.

**Rely on the harness's exit code.** It shows only whether the session ran, not
whether the agent did the job.
