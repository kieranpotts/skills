# Diagnose

Use the **`diagnose`** skill to find the cause of a bug or performance
regression.

The agent reproduces the problem before proposing possible causes. It then
tests each explanation against the evidence until it can show what went wrong
and why.

The agent documents the cause and a suggested fix, and leaves a failing
regression test that reproduces the problem.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Diagnose this.

> Debug this failure.

> Something is broken / throwing / failing — find out why.

> This got slower — find out why.

## Recommended models

A frontier reasoning or extended-thinking model. Ranking competing hypotheses
and reasoning about what evidence would falsify each of them is open-ended
analysis, and a weaker model tends to anchor on the first plausible cause.

## Suggested workflows

Best run once a bug report has been confirmed as real and reproducible, and
before any repair is attempted. It is deliberately slow work, so it is not
something to run on every commit — reach for it when the cause resists a
reading of the code.

```mermaid
flowchart LR
  %% Node labels and classes.
  triage["🤖🧑<br/>triage"]:::interactive
  diagnose["🤖<br/>diagnose"]:::agentic
  fix["🤖<br/>fix"]:::agentic

  %% Main workflow sequence.
  triage ==> diagnose
  diagnose ==> fix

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
