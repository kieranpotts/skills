# Proof

Use the **`proof`** skill to proofread technical documentation and other prose.

The agent corrects spelling, grammar, and punctuation and makes terminology
consistent. It preserves the author's meaning and flags passages that need more
substantial revision.

## Interactivity

**🤖 Non-interactive** — The agent leaves ambiguous passages unchanged and lists
questions in its report. It doesn't wait for answers or commit the edits.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**🔧 In place** — The agent edits the files you name, and leaves the changes
uncommitted. Its response lists what changed, and any questions for the author.

## How to invoke

> Proofread this document.

> Check this for spelling and grammar.

> Proofread everything under `docs/`.

Name a file, a glob, or a directory to set the target. The skill aborts if you
name none.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A small, fast model works well for routine corrections. Choose a stronger
language model for technical prose where a small wording change could alter the
meaning.

## Suggested workflows

Once you've committed your draft, run **`proof`** on those files. Review the
edits and resolve any questions the agent flagged before you commit.

```mermaid
flowchart LR
  %% Node labels and classes.
  draft["🧑<br/>Write draft"]:::anthropic
  proof["🤖<br/>proof"]:::agentic
  inspect["🧑<br/>Review edits"]:::anthropic
  commit["🧑<br/>Commit edits"]:::anthropic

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

- [**`commit`**](../commit/) — Use this skill to write the commit message for
  the proofreading edits, once you've reviewed them.
