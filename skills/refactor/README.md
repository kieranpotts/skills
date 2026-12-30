# Refactor

Use the **`refactor`** skill to improve the internal design of a system while
preserving its observable behavior.

The agent focuses on one goal, such as making the code easier to read or
reducing coupling between modules. It makes small, reversible changes and runs
the tests after each change to check that the system still behaves as before.

The agent commits each change separately and reports how the design improved.

## Interactivity

**🤖 Non-interactive** — If the agent can't identify the target code or the
quality to improve, it stops and reports what's missing. If it uncovers a bug,
it stops and reports it separately.

## How to invoke

> Refactor this for readability.

> Clean up the structure of this module.

> Reduce the coupling here without changing behavior.

Name one quality to improve. If a legacy module has several problems, the
agent can outline a sequence of follow-up refactors for the others.

## Recommended models

A frontier reasoning model, fine-tuned for programming tasks, is best suited
to this task. Small, well-scoped refactors can use a mid-tier coding model.

## Suggested workflows

Run this after a change has landed and the tests are green, typically on the
back of an audit that has surfaced structural drift. Do not run it on every
commit, and do not run it alongside feature work on the same branch — the
point of a refactor is a diff that contains nothing else.

```mermaid
flowchart LR
  %% Node labels and classes.
  integrate["⚙️<br/>integrate"]:::scripted
  audit["🤖<br/>audit"]:::agentic
  refactor["🤖<br/>refactor"]:::agentic

  %% Main workflow sequence.
  integrate ==> audit
  audit == selected finding ==> refactor

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`audit`**](../audit/) — Use this skill to surface structural drift, which
  the **`refactor`** skill subsequently acts on.

- [**`design`**](../design/) — Use this skill to redraw module boundaries,
  change public interfaces, or alter a data model. These
  changes fall outside the scope of a refactor.

- [**`test`**](../test/) — Use this skill to check a completed change against
  its acceptance criteria.
