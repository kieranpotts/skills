# Refine

Use the **`refine`** skill to revise a requirements specification in response
to acceptance testing or real-world use.

The agent examines the evidence to determine whether the requirement itself
needs to change. It traces the effects of a proposed revision on the design,
delivery plan, code, and tests.

## Interactivity

**🤖🧑 Interactive** — If the feedback or evidence is unclear, the agent asks
one question at a time and waits for each answer. If stakeholders disagree about
the requirement, it records both positions and leaves the decision to the
project's usual process.

## Output

**📚 Store** — The agent edits the requirements in the project's specification
store, and records the reason for each change. It leaves its changes
uncommitted.

## How to invoke

> Refine the spec based on this feedback.

> The acceptance criteria are wrong — fix the requirements.

> Update the specification to match what we learned.

Include the failing criterion, measurement, or stakeholder report that
prompted the change.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier reasoning model is sufficient for most refinements, which are
localized edits with a clear trigger. Escalate to a frontier model where the
feedback implies a deeper misreading of the requirements, or where the
downstream impact is wide.

## Suggested workflows

Use findings from acceptance testing or validation to correct the specification.
Review the impact on the design, code, and tests before implementing changes.

```mermaid
flowchart LR
  %% Node labels and classes.
  validate["🤖<br/>validate"]:::agentic
  refine["🤖🧑<br/>refine"]:::interactive
  test["🤖<br/>test"]:::agentic
  impact["🧑<br/>Review downstream changes"]:::anthropic

  %% Main workflow sequence.
  validate == unmet need ==> refine
  test == specification defect ==> refine
  refine ==> impact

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

- [**`test`**](../test/) — Run acceptance checks. A failure can reveal an error
  in the specification itself.

- [**`specify`**](../specify/) — Write a specification for a new capability.

- [**`refactor`**](../refactor/) — Improve the structure of existing code while
  preserving its behavior.

## References

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to manage the requirements and acceptance
  criteria that this skill revises.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to trace decisions that relied on a requirement before it changed.

- [**🗺️ Delivery Plans**][kieranpotts-plans] — A reference repository for how to
  identify delivery steps affected by a revised requirement.

[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-plans]: https://github.com/kieranpotts/plans
