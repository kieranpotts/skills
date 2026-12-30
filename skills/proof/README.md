# Proof

Use the **`proof`** skill to check prose for spelling, grammar, and consistency.
Make conservative edits in place.

The agent is instructed to make the edits a careful human editor would make on
a final pass, and nothing more, across Markdown, AsciiDoc, reStructuredText,
and plain text. It fixes spelling, grammar, punctuation, and typos; smooths
genuinely awkward phrasing where the meaning is preserved; and makes
terminology and capitalization consistent, editing in place one file at
a time.

The agent leaves code, markup syntax, links, identifiers, version numbers, and
technical facts untouched. Anything that would amount to a rewrite —
restructuring, deleting chatbot residue, unpicking a semicolon —
is reported for the author rather than done.

The agent stops at the edits. It does not stage or commit anything.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively. It never blocks for user input, so it suits
away-from-keyboard workflows such as a pre-release pass or a CI job. Where it
cannot work out what to proofread — no files named and a clean working tree — it
stops with an error rather than asking. -->

## How to invoke

> Proofread this document.

> Check this for spelling and grammar.

> Proofread the docs I've changed.

Name a file, a glob, or a directory to set the target. With no target named,
the skill proofreads the prose files changed in the working tree.

<!-- ## Outcomes

The target files are edited in place, with word-level prose fixes only. The
edits are left unstaged.

The agent's report says which files changed, which were left unchanged, and
which were skipped, and lists every item flagged for the author to resolve. -->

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
