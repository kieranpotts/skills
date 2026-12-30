# Log Changes

Use the **`logchanges`** skill to update the "unreleased" section of a project's
changelog to accurately reflect the headline user-facing changes since the last
release point.

The agent follows the conventions defined in [TS-10: Releasing][TS-10]. The
changelog format is based on [Keep a Changelog](https://keepachangelog.com/).

The edits always land on the delivery pipeline's development trunk, eg.
`latest/dev`. A bundled script finds the trunk's worktree. Where no worktree
has the trunk checked out, the script creates one, but only in a bare clone
whose worktrees sit beside its `.bare` directory, eg. `<project>/.bare` and
`<project>/default`. The agent stops if the trunk's worktree has uncommitted
changes.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively. If it can't complete the task from the
initial prompt, it stops and reports what's missing without asking questions.
This makes the skill suitable for unattended workflows and automated delivery
pipelines. -->

## How to invoke

> Update the changelog.

> Bring the changelog up to date.

<!-- ## Outcomes

The target repository is changed in the following ways.

- The "unreleased" section of the changelog is updated to cover every headline
  change since the last release. Released sections are left untouched.

- The edits are left uncommitted and unstaged in the development trunk's
  worktree, which is created if it did not exist. No commit is made.

The first line of the report reads `updated` or `no changes` so an orchestrator
can read the result. The second line gives the trunk's worktree path. The
report then lists the entries added, revised, merged, or removed. -->

## Recommended models

A mid-range model is RECOMMENDED. Small models can struggle to identify which
changes merit a changelog entry.

## Suggested workflows

Run this once changes for the next version are committed, but before preparing
the next version and its release. Commit the changelog edits before moving on.

```mermaid
flowchart LR
  %% Node labels and classes.
  commit["🤖<br/>commit"]:::agentic
  logchanges["🤖<br/>logchanges"]:::agentic
  commitChangelog["🤖<br/>commit"]:::agentic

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

- [**`commit`**](../commit/) — Use this skill to commit the changes made to
  the changelog.

## References

- [TS-10: Releasing][TS-10] — The technical standard this skill encodes.

- [TS-9: Version Control][TS-9] — The commit conventions and delivery pipelines
  the skill reads.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
[TS-10]: https://kieranpotts.com/standards/010/AGENTS.md
