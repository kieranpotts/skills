# Validate

Use the **`validate`** skill to check whether the software meets the user's
original need.

The agent works through the task from the user's perspective. It looks for gaps
between what the user wanted and what the software delivers, even when the
software meets every acceptance criterion.

The agent writes a validation report with an overall verdict and ranks any gaps
by priority.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Did we build the right thing?

> Does the software fulfill its goals?

> What gaps can you find in the requirements specification?

## Recommended models

A premium frontier reasoning model. The task is open-ended judgment — inferring
unstated user needs, weighing impact against change cost, and resisting the
pull toward manufacturing findings — none of which a small model does reliably.

## Suggested workflows

Run this once a body of work is complete and demonstrable, not on every commit.
Validation needs working software to walk through, and its output is an input
to the next round of requirements refinement.

```mermaid
flowchart LR
  %% Node labels and classes.
  audit["🤖<br/>audit"]:::agentic
  validate["🤖<br/>validate"]:::agentic
  deploy["⚙️<br/>deploy"]:::scripted
  refine["🤖🧑<br/>refine"]:::interactive

  %% Main workflow sequence.
  audit ==> validate
  validate ==> deploy

  %% Feedback loop.
  validate --> refine

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`refine`**](../refine/) — Use this skill to act on the specification gaps
  that the **`validate`** skill surfaces.

- [**`audit`**](../audit/) — Use this skill to check the architectural integrity
  of an evolving system.

- [**`test`**](../test/) — Use this skill to verify a system against its
  specification.
