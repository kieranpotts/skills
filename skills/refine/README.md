# Refine

Use the **`refine`** skill o revise a requirements specification in response to
feedback from acceptance tests or real-world use of the software.

The agent edits only the _specification_ and leaves the code unchanged. It names
the trigger and the evidence behind it, resolves where the requirements actually
live, classifies the change (correction, addition, removal, reclassification,
threshold adjustment), drafts the edit in the store's own conventions as a
before-and-after, files the rationale, and traces the downstream impact on
design, plans, code, and tests.

If the code fails to meet a correct specification, the task calls for a defect
fix. A new capability needs its own specification.

The skill edits the requirements artifacts in the resolved store, and files a
rationale with each edit. Further gaps noticed along the way are recorded as
follow-up items. Application code and tests are unchanged.

The agent presents each edit as before and after, with a list of the
downstream design decisions, delivery steps, code, and tests it affects.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.

## How to invoke

> Refine the spec based on this feedback.

> The acceptance criteria are wrong — fix the requirements.

> Update the specification to match what we learned.

Name the failing criterion, the measurement, or the stakeholder report in the
same breath, and the agent has less to ask for.

## Recommended models

A mid-tier reasoning model is sufficient for most refinements, which are
localized edits with a clear trigger. Escalate to a frontier model where the
feedback implies a deeper misreading of the requirements, or where the
downstream impact is wide.

## Suggested workflows

Run this after acceptance testing or a round of real use has produced concrete
feedback, and before any implementation work responds to it. Do not run it to
tidy a specification speculatively — with no trigger and no evidence, there is
nothing to refine against.

```mermaid
flowchart LR
  %% Node labels and classes.
  validate["🤖<br/>validate"]:::agentic
  refine["🤖🧑<br/>refine"]:::interactive
  specify["🤖<br/>specify"]:::agentic

  %% Main workflow sequence.
  validate ==> refine
  refine ==> specify

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`validate`**](../validate/) — Use this skill to report gaps between the
  documented specification and what users _actually_ need. The outcome of this
  analysis is what the **`refine`** skill can subsequently act on.

- [**`test`**](../test/) — Use this skill to run acceptance checks against the
  specification. Any specification defects surface by this step can be triggers
  for a **`refine`** step.

- [**`specify`**](../specify/) — Use this skills to write or update
  specifications from scratch. Use this route to define new-new capabilities.

- [**`refactor`**](../refactor/) — Refactoring is the structural analogue to
  refinement. Refactoring improves the shape of code without changing behavior.
  Refinement improves the shape of requirements without changing the fundamental
  human need the underpin them.
