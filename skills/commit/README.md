# Commit

<!-- 📝 DRAFT -->

The **`commit`** skill records pending changes in a single Git commit,
following the conventions defined in [TS-9: Version Control][TS-9].

The agent commits the staged changes, or everything (including untracked files)
in the working tree if nothing is yet staged. It writes the commit message from
the changeset, read alongside the session's conversation and the repository's
recent history, in the format `<type>: <description>[ - <flag>]`. The message
describes only what the commit contains. If you mention a related issue, or
someone you paired with, the agent records them in footers.

The skill works in any Git repository. The agent stops before committing if
`HEAD` is detached, if a merge, rebase, cherry-pick, or revert is in progress,
or if the checked-out branch is a `test`, `ready`, or `release` trunk. Where
the project installs the [`validate-commit-message`][hooks] hook, the hook
enforces the message format.

## Interactivity

The agent runs non-interactively. If it can't complete the task from the
initial prompt, it stops and reports what's missing without asking questions.
This makes the skill suitable for unattended workflows and automated delivery
pipelines.

Invoking the skill counts as permission to commit. The commit stays local
until you push it, so you can still review it with `git show` and undo it with
`git reset HEAD~1`.

## How to invoke

> Commit this.

> Commit the staged changes.

> Commit this — it's temporary debug logging.

> Commit this. It closes #123, and I paired with Alice <alice@example.com>.

## Outcomes

The target repository has one new commit on the checked-out branch. Nothing is
pushed.

The first line of the report gives the new commit's short hash so an
orchestrator can read it. The commit subject and list of changed files follow.

## Recommended models

A small, fast model is sufficient. The work is a constrained transformation
against a fixed vocabulary, not open-ended reasoning.

## Suggested workflows

```mermaid
flowchart LR
  %% Node labels and classes.
  code["🤖<br/>code"]:::agentic
  commit["🤖<br/>commit"]:::agentic
  logchanges["🤖<br/>logchanges"]:::agentic

  %% Main workflow sequence.
  code ==> commit
  commit ==> logchanges

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`logchanges`**](../logchanges/) — Summarizes the headline changes in the
  commits since the last release.

## References

- [TS-9: Version Control][TS-9] — The technical standard this skill encodes.

- [Validate commit messages action](https://github.com/kieranpotts/actions/tree/dev/validate-commit-messages)
  — The GitHub action that validates commit messages against these conventions.

- [Pre-commit hooks][hooks] — Validate commit messages against the same
  conventions, locally.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
[hooks]: https://github.com/kieranpotts/pre-commit-hooks
