# Diagnose

Use the **`diagnose`** skill to find the cause of a bug or performance
regression.

The agent reproduces the problem before proposing possible causes. It then
tests each explanation against the evidence until it can show what went wrong
and why.

The agent documents the cause and suggests a fix. It leaves a failing regression
test where possible. Otherwise, it explains how to verify the fix. It leaves its
changes uncommitted.

## Interactivity

**🤖 Non-interactive** — If the agent can't establish a reliable way to
reproduce and check the failure, it aborts and explains what's missing. It also
aborts if it can't find where the project records diagnoses.

## How to invoke

> Diagnose this.

> Debug this failure.

> Something is broken / throwing / failing — find out why.

> This got slower — find out why.

## Recommended models

Choose a strong reasoning model that can rank competing explanations and design
tests to rule them out.

## Suggested workflows

Use this for a reported failure whose cause is unclear. Once the agent has
established the cause, pass the diagnosis to **`fix`**.

```mermaid
flowchart LR
  %% Node labels and classes.
  triage["🤖🧑<br/>triage"]:::interactive
  diagnose["🤖<br/>diagnose"]:::agentic
  fix["🤖<br/>fix"]:::agentic

  %% Main workflow sequence.
  triage == unexplained failure ==> diagnose
  diagnose == cause confirmed ==> fix

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`triage`**](../triage/) — Use this skill to establish whether or not a
  reported bug is real and reproducible, before anyone spends time on it.

- [**`fix`**](../fix/) — Use this skill to apply a remedy, once the
  **`diagnose`** step has confirmed the cause.
