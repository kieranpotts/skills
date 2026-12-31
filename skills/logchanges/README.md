# Log Changes

Use the **`logchanges`** skill to bring a project's changelog up to date before
a release. Give the agent the Git log of the commits since the last release.

The agent identifies the changes that matter to users. It checks these against
the existing entries to find omissions, inaccuracies, and duplicates.

The agent doesn't need Git, a shell, or network access. It doesn't collect the
log itself.

## Interactivity

**🤖 Non-interactive** — The agent never asks questions. It aborts and explains
why if it has no log, or can't find the changelog.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**🔧 In place** — The agent edits the "unreleased" section of the changelog, and
leaves the changes uncommitted. Its response lists the entries it added,
revised, merged, removed, or kept.

## How to invoke

> Update the changelog from the log in /tmp/out/log.txt.

> Write the changelog entries for these commits. [paste the log]

To collect the log yourself, name the tag of the last release:

```sh
git log --no-merges v1.4.0..HEAD >/tmp/out/log.txt
```

Run the agent from the worktree that has the changelog you want to edit, or give
the path to the changelog.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier model usually works well for distinguishing changes users will notice
from internal maintenance.

## Suggested workflows

Run this once changes for the next version are committed, but before preparing
the next version and its release. Commit the changelog edits before moving on.

The
[logchanges pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/logchanges)
has scripts that find the last release, collect the log, and check the edits.
They aren't installed with the skill.

```mermaid
flowchart LR
  %% Node labels and classes.
  commit["🧑<br/>Commit changes"]:::anthropic
  collect["⚙️<br/>Collect log"]:::scripted
  logchanges["🤖<br/>logchanges"]:::agentic
  check["⚙️<br/>Check edits"]:::scripted
  commitChangelog["🧑<br/>Review and commit changelog"]:::anthropic

  %% Main workflow sequence.
  commit ==> collect ==> logchanges
  logchanges ==> check ==> commitChangelog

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

- [**TS-9: Version Control**][TS-9] — The commit conventions the skill
  reads.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
[TS-10]: https://kieranpotts.com/standards/010/AGENTS.md
