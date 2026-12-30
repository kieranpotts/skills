# Design

Use the **`design`** skill to explore architectural options and their
trade-offs.

The agent takes an approved software requirements specification, or a proposed
set of changes to one, and enumerates design options for each architecturally
significant decision needed to realize a solution. Each option is evaluated
against nine qualities: completeness, correctness, performance, reliability,
experience, habitability, cohesiveness, changeability, and simplicity.

The agent records one recommendation per decision and explains its reasoning in
the project's existing decision store. The agent stops there. It doesn't write
requirements, break the design into delivery steps, or change the software.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows. If
the requirements are unclear or unapproved, or it can't find the specification
or decision store, it stops and reports what it needs. -->

## How to invoke

> Design this feature.

> What are the options for building this?

> Work out the architecture for this change.
<!--
## Outcomes

The skill writes a decision record to the project's decision store,
recommending one option per decision point, with the alternatives considered
and the reasons each lost. The software itself is unchanged. -->

## Recommended models

A frontier reasoning model, ideally with extended thinking enabled. The task
is open-ended comparative analysis — enumerating alternatives that are not
given, and weighing qualities against one another — which smaller models tend
to collapse into a single confident recommendation.

## Suggested workflows

Run this once the specification is approved and before any delivery planning.
It is not a per-commit activity: reach for it when a change carries decisions
that would be expensive to reverse.

```mermaid
flowchart LR
  %% Node labels and classes.
  specify["🤖<br/>specify"]:::agentic
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  spike["🤖<br/>spike"]:::agentic
  elaborate["🤖🧑<br/>elaborate"]:::interactive

  %% Main workflow sequence.
  specify ==> design
  design ==> plan

  %% Callouts to helpers.
  design <-.-> spike
  design <-.-> elaborate

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`specify`**](../specify/) — Supplies the approved requirements that this
  skill proposes a solution to. Design is gated on its output.

- [**`plan`**](../plan/) — Decomposes the resulting design into incremental
  delivery steps, picking up where this skill stops.

- [**`elaborate`**](../elaborate/) — Stress-tests a draft design — its ambiguous
  terms and unstated assumptions — before it is decomposed.

- [**`spike`**](../spike/) — Answers feasibility questions the design turns on,
  feeding evidence back into the evaluation.
