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

The agent writes a decision record to disk.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, for example if the requirements are
unclear or ambiguous, rather than blocking by prompting you for clarification,
the agent is instead instructed to stop and return an error message. This makes
the skill suitable for using in unattended workflows.

## How to invoke

> Design this feature.

> What are the options for building this?

> Work out the architecture for this change.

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

- [**`specify`**](../specify/) — Use this skill to supply the approved
  requirements that become the input to the **`design`** step.

- [**`plan`**](../plan/) — Use this skill to subsequently decompose the final
  design into incremental delivery steps.

- [**`elaborate`**](../elaborate/) — Use this skill to stress-test a draft
  design, before proceeding with its implementation.

- [**`spike`**](../spike/) — Use this skill to answer feasibility questions in
  a proposed design.
