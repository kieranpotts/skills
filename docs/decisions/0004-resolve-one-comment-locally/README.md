# Limit the resolve skill to one comment and the local codebase

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

The `resolve` skill does several jobs. It fetches the open review threads on a
pull request, changes the code to address them, commits and pushes the changes,
then replies to each thread and marks it as resolved. Only changing the code
needs judgment.

Combining them causes similar problems to those described in
[decision 0003](../0003-review-as-pure-function/README.md).

- The agent needs Git, network access, and credentials that can push code and
  write to the code review system. Anyone who can comment on the pull request
  controls text that the agent reads, so those permissions are a risk.

- The skill can't run in a restricted harness, where the agent may have no
  shell, Git, or network access.

- It only works on comments in a code review system. It can't act on a comment
  from another agent, or from a person reading the code locally.

- One session handles every open thread, so its context grows with each comment.
  A mistake in one fix can affect the next.

## Decision

I will limit the `resolve` skill to one job. It takes one comment and its
location, and changes the local codebase to resolve it. It requires only the
`Read`, `Write`, `Edit`, and `Glob` tools, or their equivalents. It also uses
content search, and a shell to run tests, if the harness has them. It MUST NOT
use Git or contact a remote service.

```plaintext
list threads ──> select ──> resolve ──> commit and push ──> reply and close
  (script)      (person)    (agent)        (caller)            (script)
```

### Input

A file, a line number or range, and the comment are required. The target
codebase defaults to the working directory.

The file may have changed since the comment was written. If the lines don't fit
the comment, the agent looks for the code that the comment describes. It
continues only if there is one clear match.

### Output

The main output is the change to the code, left uncommitted. The final response
is a short plain-text report. These are the main design choices.

- **The status is explicit.** The first line says `resolved` or `blocked`, so a
  script can tell whether to commit the change and close the thread.

- **A blocked comment changes nothing.** The agent undoes its own edits before
  it reports `blocked`.

- **Verification is explicit.** The report lists the checks that ran and their
  results, or says why none did.

### Scripts

The script that lists, replies to, and closes threads moves from the skill to
[`pipeline/resolve/`](../../../pipeline/resolve/README.md). It supports only
GitHub. There is no script to commit and push, because the ordinary Git commands
are enough.

### Clean working trees

The `teach` skill requires most skills to abort if the working tree has
uncommitted changes. Decision 0003 exempted read-only skills that don't use
Bash. I will extend the exemption to any skill designed to work without Git. If
the skill edits files, its readme MUST tell the user to start with a clean
working tree.

## Consequences

- The agent needs no credentials. A malicious comment can still lead to a bad
  change, but the agent can't push it, so the caller can review it first.

- The skill works in more harnesses, and with comments from any source.

- Each comment gets a fresh context and its own diff, which is easier to review
  and to revert.

- The skill is easier to evaluate. An eval needs only a codebase and a comment,
  not a pull request.

- The agent sees one comment at a time, so it can't detect that two comments
  conflict, or choose the best order for related ones. The caller has to do
  that.

- Handling many comments takes more sessions, and the caller has to commit the
  change between them.

- The agent doesn't check for uncommitted changes. If the caller doesn't start
  with a clean working tree, the agent's edits are mixed with theirs.

- Without a shell, the agent can't run the tests, so the caller has to.

- Using the skill by hand on a pull request is less convenient. Asking an agent
  to "address the feedback on this PR" no longer works on its own.

- Installing the skill doesn't install the script. Users need a clone of this
  repository.

## Alternatives

**Keep the current skill.** It is more convenient on GitHub, but the agent would
still need credentials and network access.

**Accept a list of comments.** The agent could order related fixes and notice
conflicts. But the report would need a status for each comment, and one blocked
comment would be hard to undo without affecting the others.

**Return JSON, as the `review` skill does.** The findings are the whole output
of a review, so they need a strict structure. Here the main output is the change
to the code, and the caller only needs a status and a short explanation. Plain
text can also be posted as a reply without converting it.

**Accept findings from the `review` skill directly.** This would tie the two
skills together, and exclude comments from other sources. A script can turn a
finding into a file, a line range, and a comment.
