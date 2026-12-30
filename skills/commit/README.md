# Commit

Use the **`commit`** skill to record changes in a single Git commit.

If there are staged changes, the agent commits only those. Otherwise it commits
everything, including untracked files, in the working tree. It then reads the
changeset and determines an appropriate commit message. Following the
[TS-9: Version Control][TS-9] conventions, the agent writes a commit message
in the form `<type>: <description>[ - <flag>]`, optionally with additional
body and footers.

The agent stops if: `HEAD` is detached; a merge, rebase, cherry-pick, or
revert is in progress; or if the checked-out branch is a `test`, `ready`, or
`release` trunk — which should not be committed to directly.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Commit this.

> Commit the staged changes.

> Commit this — it's temporary debug logging.

> Commit this. It closes #123, and I paired with Alice <alice@example.com>.

## Recommended models

A small, fast model is sufficient.

## Suggested workflows

The skill will typically be applied after an operation that leaves dirty working
changes in a repository. Commonly, the [**`commit`**](../commit/) operation will
follow the generation of [**`code`**](../code/). But this skill may be used to
commit all sorts of artifacts, not limited to code changes.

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

- [**`logchanges`**](../logchanges/) — User this skill to summarize the headline
  changes in the commits since the last release. Capture in a CHANGELOG file
  at the root of the target project.

## References

- [TS-9: Version Control][TS-9] — The technical standard this skill encodes.

[TS-9]: https://kieranpotts.com/standards/009/AGENTS.md
