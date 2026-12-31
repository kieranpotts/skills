# Specify

Use the **`specify`** skill to turn product requirements into testable
acceptance criteria.

The agent checks that the requirements are clear and complete enough to specify
how the software should behave and how well it should perform. If essential
details are missing, it identifies the gaps and aborts.

## Interactivity

**🤖 Non-interactive** — The agent reports gaps in the product requirements
document (PRD) and aborts if it lacks essential details. Otherwise, it writes
the specification and leaves approval to you.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent writes a software requirements specification (SRS) to
the project's specification store. It leaves it uncommitted for you to review,
and doesn't create a branch or a pull request.

## How to invoke

> Turn this into acceptance criteria.

> Turn this into a spec.

> Prepare these as software requirements.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier model is sufficient for this task. A frontier model helps with
softer, more contestable judgment calls — in particular deciding whether a
gap in the PRD is substantive enough to reject on.

## Suggested workflows

Run this after gathering product requirements. Have the specification reviewed
and approved before starting design work.

```mermaid
flowchart LR
  %% Node labels and classes.
  discover["🤖🧑<br/>discover"]:::interactive
  specify["🤖<br/>specify"]:::agentic
  approve["🧑<br/>Approve specification"]:::anthropic
  design["🤖<br/>design"]:::agentic

  %% Main workflow sequence.
  discover ==> specify
  specify ==> approve ==> design

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`discover`**](../discover/) — Use this skill to gather product requirements
  into a PRD, which the **`specify`** skill subsequently transforms into formal
  acceptance criteria.

- [**`design`**](../design/) — Use this skill after a specification is approved.
  It takes the specification and generates design documentation that realizes
  the new requirements.

- [**`test`**](../test/) — Use this skill to validate progress against the
  acceptance criteria.

## References

- [**💡 Product Ideas**][kieranpotts-ideas] — A reference repository for how to
  store the product requirements documents (PRDs) that this skill takes as
  input.

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs] — A
  reference repository for how to store, review, and approve the specifications
  that this skill writes.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
[kieranpotts-specs]: https://github.com/kieranpotts/specs
