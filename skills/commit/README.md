# Commit

Use the **`commit`** skill to record changes in a single Git commit.

If you've staged changes, the agent commits only those. Otherwise, it stages
all changes in the working tree, including untracked files.

The agent creates a single commit with a message that follows the project's
version control conventions.

## Interactivity

**🤖 Non-interactive** — The agent commits without asking you to confirm the
file list. It aborts if the branch prohibits commits, `HEAD` is detached, or a
Git operation such as a rebase is in progress.

## How to invoke

> Commit this.

> Commit the staged changes.

> Commit this — it's temporary debug logging.

> Commit this. It closes #123, and I paired with Alice <alice@example.com>.

## Recommended models

A small, fast model is sufficient.

## Suggested workflows

Use this after making changes you want to record together. For example, review
the edits to the changelog and stage just that file before committing it.

```mermaid
flowchart LR
  %% Node labels and classes.
  inspect["🧑<br/>Review and stage edits"]:::anthropic
  commit["🤖<br/>commit"]:::agentic
  logchanges["🤖<br/>logchanges"]:::agentic

  %% Main workflow sequence.
  logchanges ==> inspect ==> commit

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
