# Diagnose

Use the **`diagnose`** skill to find the cause of unexpected behavior and
runtime issues. Use it when something breaks, throws an exception, fails, or
slows down — and the cause isn't immediately obvious from the code or logs.

The agent follows a fixed sequence — build a feedback loop →
reproduce → hypothesize → instrument → converge on one cause → capture a failing
regression test → hand over. The key is to build a fast, deterministic
pass/fail check the agent can run _before_ forming a hypothesis.

The skill is evaluation only. It stops at a confirmed cause and applies no
remedy. The outcome is a handover — the symptom, the repro command, the ranked
hypotheses with one confirmed and the rest eliminated, the causal chain, and a
suggested remedy — plus a regression test left deliberately red.

The skill leaves behind the following.

- A handover in the resolved store, carrying the symptom, the repro command,
  the ranked hypotheses, the confirmed causal chain, and a suggested remedy.

- A regression test in the working tree, left deliberately failing.

No remedy is applied, and all debug instrumentation is removed.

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
