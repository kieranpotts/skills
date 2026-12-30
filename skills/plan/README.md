# Plan

Use the **`plan`** skill to break delivery if requirements into small, stable
increments of development work. The agent turns a design into an ordered
sequence of development tasks, supporting incremental development and continuous
integration.

The agent finds the smallest end-to-end first step, splits the rest
of the work into steps that can each be merged, tested, and reverted on their
own, and orders them so the team resolves unknowns before starting
time-consuming work. Every step gets an observable pass/fail signal, a mode tag
saying whether it needs a human, and a note of any flag, fixture, or migration
it depends on. The agent writes the plan and stops, leaving the code untouched.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits unattended workflows. If it can't
determine the design or its acceptance criteria, or can't find the design,
specification, or plan store, it stops and reports what it needs. -->

## How to invoke

> Break this design into steps.

> Plan the implementation.

> How should we sequence this work?
<!--
## Outcomes

The skill writes one delivery plan to the project's plan store: a numbered
checklist of small steps, each with a pass/fail signal, a mode tag, and any
dependencies. The software itself is unchanged. -->

## Recommended models

A frontier reasoning model, ideally with extended thinking, is best suited
to this task. Judging which steps carry real risk, and finding the thinnest
slice that still proves something end-to-end, is open-ended reasoning about
a whole system rather than a mechanical transformation.

## Suggested workflows

Run this once a design has been agreed and before any code is written. It is
an anti-pattern to re-run it per commit; instead, revise the existing plan as
the work teaches you things.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  design ==> plan
  plan ==> code

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`design`**](../design/) — Supplies the agreed architectural option and its
  trade-offs, which this skill decomposes into delivery steps.

- [**`code`**](../code/) — Picks up each step this plan produces, one at a time,
  and implements it.
