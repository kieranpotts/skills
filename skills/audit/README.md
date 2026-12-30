# Audit

Use the **`audit`** skill to evaluate the as-built architecture of a codebase
for modularity, consistency, coupling, and the placement of structural
boundaries.

The agent is instructed to evaluate the code without consulting design
documentation, architectural decision records, etc. The purpose is to have the
agent independently assess the as-is design of a system, and to suggest
improvements, without being influenced by past decisions and trade-offs.

The agent writes a single architectural audit report.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Audit this codebase.

> Do an architectural audit.

> Is the design still sound?

## Recommended models

A premium frontier reasoning model with a high reasoning setting is best suited
to open-ended analysis like this.

## Suggested workflows

An architecture audit may be scheduled to run periodically, or be triggered by
a big changeset landing on the main trunk, or be configured as a preflight step
in a release workflow. Wherever in a workflow architectural audits are done,
they will precede refactoring steps that act upon the findings of the audit.

```mermaid
flowchart LR
  %% Node labels and classes.
  integrate["⚙️<br/>integrate"]:::scripted
  audit["🤖<br/>audit"]:::agentic
  refactor["🤖<br/>refactor"]:::agentic

  %% Main workflow sequence.
  integrate ==> audit
  audit ==> refactor

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

It is not recommended to run an audit against every commit. Architectural
audits are computationally expensive, and there is little value to be gained
from running them "continuously".

## Related skills

- [**`refactor`**](../refactor/) — Use this skill to pass a specific finding
  from the audit report to a coding agent as the context for a refactor.

- [**`probe`**](../probe/) — The **`audit`** skill is scoped to the static
  structure of code and data. The **`probe`** skill is a companion that
  instructs agents to look specifically at the security and privacy
  implications of a system's design.

- [**`validate`**](../validate/) — The **`audit`** skill asks whether the
  _design_ of a system should evolve. The **`validate`** skill asks whether
  the _specification_ of a system should evolve.
