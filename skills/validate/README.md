# Validate

Use the **`validate`** skill to ask the question: "Did we build the right
thing?"

The agent finds the original statement of need and walks through the software
as a user pursuing that goal. It identifies gaps between what was _specified_
and what the user actually wanted. The agent classifies each gap, cites
evidence, and estimates the cost of addressing it. It reports up to ten of the
findings that matter most.

This is evaluation only. The agent produces a prioritized report and an
explicit verdict — MEETS THE NEED or GAPS FOUND — but changes no specification
and no code. If the agent finds a report store, it saves the report there.
Otherwise, it returns the report to the caller.

Note the distinction from verification: checking the code against its acceptance
criteria is a different job. Validation questions the acceptance criteria
themselves.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it is safe in away-from-keyboard and
continuous integration workflows. If it can't find the codebase or the
specification, it stops and reports what it needs.

If the original statement of need is missing, the agent reports that as its
first finding and works from the specification's stated goals. If it can't run
the software, it uses the next-best evidence and says so. -->

## How to invoke

> Did we build the right thing?

> Does the software fulfill its goals?

> What gaps can you find in the requirements specification?

<!-- ## Outcomes

The skill writes a validation report to the resolved report store, or returns
it to the caller where none resolves. It holds up to ten prioritized
findings, and one verdict: MEETS THE NEED or GAPS FOUND. The specification and
code are unchanged. -->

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

- [**`refine`**](../refine/) — Acts on the specification gaps this skill
  surfaces, turning suggested directions into revised requirements.

- [**`audit`**](../audit/) — Checks the architectural integrity of the evolving
  system, where this skill checks its fitness for the user's need.

- [**`test`**](../test/) — Verifies the system against its specification, where
  this skill questions whether that specification was right.
