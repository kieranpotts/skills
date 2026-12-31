# Log Changes

Use the **`logchanges`** skill to bring a project's changelog up to date before
a release.

The agent reviews the changes since the last release and identifies the ones
that matter to users. It checks these against the existing entries to find
omissions, inaccuracies, and duplicates.

The agent updates the "unreleased" section on the development trunk and leaves
the edits uncommitted.

## Interactivity

**🤖 Non-interactive** — The agent aborts and explains why if the development
worktree has pending changes or the changelog disagrees with the release tags.

## How to invoke

> Update the changelog.

> Bring the changelog up to date.

## Recommended models

A mid-tier model usually works well for distinguishing changes users will notice
from internal maintenance.

## Suggested workflows

Run this once changes for the next version are committed, but before preparing
the next version and its release. Commit the changelog edits before moving on.

```mermaid
flowchart LR
  %% Node labels and classes.
  commit["🧑<br/>Commit changes"]:::anthropic
  logchanges["🤖<br/>logchanges"]:::agentic
  commitChangelog["🧑<br/>Commit changelog"]:::anthropic

  %% Main workflow sequence.
  commit ==> logchanges
  logchanges ==> commitChangelog

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`commit`**](../commit/) — Use this skill to write the commit message for
  the changes made to the changelog.

## References

- [**TS-10: Releasing**][TS-10] — The technical standard this skill encodes.

- [**TS-9: Version Control**][TS-9] — The commit conventions and delivery
  pipelines the skill reads.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
[TS-10]: https://kieranpotts.com/standards/010/AGENTS.md
