# Commit

Use the **`commit`** skill to write the message for a Git commit. Give the agent
a diff, and anything it should know about why you made the changes.

The agent returns only the message, formatted to the project's version control
conventions, so that a script can pass it straight to Git.

The agent doesn't need Git, a shell, or network access. It doesn't collect the
diff, stage anything, or make the commit.

## Interactivity

**🤖 Non-interactive** — The agent never asks questions. If it can't write the
message, for example because there is no diff, it aborts and gives the reason.

The response starts with `Status: complete` or `Status: aborted`. If you're not
using the scripts, leave that line out of the commit message.

## How to invoke

> Write a commit message for the diff in /tmp/out/diff.patch. The recent commits
> are in /tmp/out/log.txt.

> Write a commit message for this diff. It's temporary debug logging.

> Write a commit message for the diff in changes.patch. It closes #123, and I
> paired with Alice <alice@example.com>.

Asking an agent to "commit this" isn't enough, because the agent doesn't look
for the changes itself.

The recent commits are optional. They help the agent to tell whether a change
completes earlier work.

If a commit hook rejects the message, run the skill again with the same diff,
the rejected message, and the errors.

## Recommended models

A small, fast model is sufficient.

## Suggested workflows

The
[commit pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/commit)
has scripts that collect the staged changes, check the message, and make the
commit. They aren't installed with the skill.

```mermaid
flowchart LR
  %% Node labels and classes.
  stage["🧑<br/>Review and stage edits"]:::anthropic
  collect["⚙️<br/>Collect diff"]:::scripted
  message["🤖<br/>commit"]:::agentic
  commit["⚙️<br/>Check message and commit"]:::scripted

  %% Main workflow sequence.
  stage ==> collect ==> message ==> commit
  commit -- message rejected --> message

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`logchanges`**](../logchanges/) — Update the changelog with user-facing
  changes since the last release. The agent leaves the edits uncommitted.

## References

- [**TS-9: Version Control**][TS-9] — The technical standard this skill encodes.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
