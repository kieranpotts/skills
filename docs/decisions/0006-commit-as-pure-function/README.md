# Limit the commit skill to writing the message

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

The `commit` skill does several jobs. It checks the state of the repository,
stages the changes, reads the diff, writes the message, makes the commit, and
retries if a hook rejects it. Only writing the message needs judgment.

Combining them causes similar problems to those described in
[decision 0003](../0003-review-as-pure-function/README.md).

- The agent needs a shell and permission to write to the repository. A mistake
  can commit the wrong files, or commit to the wrong branch.

- Rules that code could enforce, such as never committing to a release trunk,
  depend on the agent following its instructions.

- The skill can't run in a restricted harness, where the agent may have no shell
  or Git.

It is also the only skill that commits. The others leave that to the caller.

## Decision

I will limit the `commit` skill to one job. It takes a diff, and returns a
commit message as its final response. It requires only the `Read` and `Glob`
tools, or their equivalents. It MUST NOT use Git.

```plaintext
stage ──> collect ──> commit ──> check and commit
(person)  (script)    (agent)        (script)
```

### Input

Only the diff is required. The context, the messages of recent commits, and the
codebase are optional. The agent doesn't look for the changes itself, so if
there is no diff, it aborts.

The caller can also supply a message that was rejected, and the errors, for the
agent to correct.

### Output

The final response is the message, as plain text, with nothing around it.

If the agent can't write a message, it returns a single line that starts with
`ABORTED:`. Every commit type is in lowercase, so this can't be mistaken for a
valid message.

### Scripts

The scripts live in [`pipeline/commit/`](../../../pipeline/commit/README.md),
not in the skill, for the reasons given in decision 0003. These are the main
design choices.

- **The refusals move to the script.** It refuses to work on a release trunk, on
  a detached `HEAD`, or during a merge or similar operation.

- **Staging everything is opt-in.** The skill staged every change if nothing was
  staged. The script does so only if it is told to.

- **Changed repositories are refused.** If the branch, its head commit, or the
  staged changes differ from what was collected, the message may be wrong.

- **The format is checked before the commit.** This catches aborted and
  malformed responses, even in a repository that has no commit hooks.

## Consequences

- The agent can't damage the repository, or commit the wrong files.

- The refusals are enforced by code, and are covered by tests.

- The skill works in more harnesses, and with other version control tools.

- No skill commits any more. Decision 0004 set the same rule for `resolve`.

- The skill is easier to evaluate, because its whole output is a short text.

- Using the skill by hand is less convenient. Asking an agent to "commit this"
  no longer works on its own.

- The skill keeps the name `commit`, although it no longer commits.

- The agent no longer lists the files that the user's description didn't cover.
  It still has to describe those changes in the message.

- The message format is now defined in both the skill and the script. A test
  checks that the script accepts every type, flag, and example in the skill.

- Installing the skill doesn't install the scripts. Users need a clone of this
  repository.

## Alternatives

**Keep the current skill.** It is more convenient by hand, but the agent would
still need a shell and write access to the repository.

**Let the agent run read-only Git commands.** It could then collect the diff
itself. But the skill would still need a shell, and the changes could differ
between the time it reads them and the time the script commits them.

**Return JSON, as the `review` and `triage` skills do.** Separate fields for the
type, description, and footers would be easier to check. But the message already
has a strict format, and as plain text it can be passed to Git unchanged.

**Rename the skill.** A name such as `describe` would be more accurate, but it
would break existing installations and prompts.
