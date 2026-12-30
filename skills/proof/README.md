# Proof

Use the **`proof`** skill to proofread technical documentation and other prose.

The agent corrects spelling, grammar, and punctuation and makes terminology
consistent. It preserves the author's meaning and flags passages that need more
substantial revision.

The agent edits the files in place and reports any questions for the author.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Proofread this document.

> Check this for spelling and grammar.

> Proofread the docs I've changed.

Name a file, a glob, or a directory to set the target. With no target named,
the skill proofreads the prose files changed in the working tree.

## Recommended models

A small, fast model is sufficient. The work is bounded, mechanical, and
governed by an explicit list of allowed and forbidden edits, so it does not
warrant a frontier reasoning model.

## Suggested workflows

Once your draft is ready, run **`proof`** on the changed files. Review the edits
and resolve any questions the agent flagged before you commit.

```mermaid
flowchart LR
  %% Node labels and classes.
  draft["🧑<br/>Write draft"]:::anthropic
  proof["🤖<br/>proof"]:::agentic
  inspect["🧑<br/>Review edits"]:::anthropic
  commit["🤖<br/>commit"]:::agentic

  %% Main workflow sequence.
  draft ==> proof
  proof ==> inspect
  inspect ==> commit

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`logchanges`**](../logchanges/) — You could use the **`proof`** skill to
  proofread new CHANGELOG entries, produced by the **`logchanges`** skill.

- [**`commit`**](../commit/) — Use this skill to commit the proofreading edits
  once you've reviewed them.
