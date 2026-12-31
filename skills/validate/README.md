# Validate

Use the **`validate`** skill to check whether the software meets the user's
original need.

The agent works through the task from the user's perspective. It looks for gaps
between what the user wanted and what the software delivers, even when the
software meets every acceptance criterion.

## Interactivity

**🤖 Non-interactive** — If the agent can't run the software, it uses evidence
such as screenshots, telemetry, or acceptance tests and flags the missing
walkthrough in its report. It aborts if it can't find where to save the report.

If the agent can't view images, it can still walk through the software using its
text and behavior. The report then says that the verdict doesn't cover how the
software looks, and lists the screens for you to check.

The agent's response starts with `Status: complete` or `Status: aborted`. It
describes the agent's work, not the software, so a report of gaps is still
`complete`.

## Output

**📚 Store** — The agent writes a validation report to the place where the
project keeps them, with an overall verdict and any gaps in order of priority.
It leaves the report uncommitted, and doesn't change the software.

## How to invoke

> Did we build the right thing?

> Does the software fulfill its goals?

> What gaps can you find in the requirements specification?

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

Choose a strong reasoning model that can relate observed behavior to the user's
original goal and distinguish unmet needs from requests for new features. If the
software has a visual interface, the model and the agent's tools must both
support images.

## Suggested workflows

Once you've tested the software against the specification, check whether it
meets the original need. Use any gaps you find to guide the next revision of the
requirements.

```mermaid
flowchart LR
  %% Node labels and classes.
  test["🤖<br/>test"]:::agentic
  validate["🤖<br/>validate"]:::agentic
  inspect["🧑<br/>Review findings"]:::anthropic
  refine["🤖🧑<br/>refine"]:::interactive

  %% Main workflow sequence.
  test ==> validate
  validate == gaps found ==> inspect
  inspect -- requirement needs revision --> refine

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

## References

- [**💡 Product Ideas**][kieranpotts-ideas] — A reference repository for how to
  preserve the original user need in a product requirements document (PRD).

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs] — A
  reference repository for how to manage the requirements that this skill
  compares with the original need.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
[kieranpotts-specs]: https://github.com/kieranpotts/specs
