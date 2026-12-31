# Plan

Use the **`plan`** skill to break an agreed design into small, independently
deliverable steps.

The agent identifies the smallest end-to-end change that delivers value. It
orders the remaining work to resolve uncertainties early and defines how to
tell when each step is complete.

## Interactivity

**🤖 Non-interactive** — If the agent can't establish the agreed design,
acceptance criteria, or project conventions, it aborts and reports what's
missing.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent writes a delivery plan, as an ordered checklist, to the
place where the project keeps them. It leaves the plan uncommitted, and doesn't
change the software.

## How to invoke

> Break this design into steps.

> Plan the implementation.

> How should we sequence this work?

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

Choose a strong reasoning model that can identify dependencies, weigh risks, and
find the smallest end-to-end change that delivers value.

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

- [**`design`**](../design/) — Use this skill to supply the agreed architectural
  design, which the **`plan`** skill subsequently decomposes into delivery
  increments.

- [**`code`**](../code/) — Use this skill to implement a single step in a
  delivery [**`plan`**](../plan/).

## References

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  document the architecture that the delivery plan builds on.

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to manage the acceptance criteria that define
  when each step is complete.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to record the technical decisions behind the agreed design.

- [**🗺️ Delivery Plans**][kieranpotts-plans] — A reference repository for how to
  store and manage the delivery plans that this skill writes.

[kieranpotts-design]: https://github.com/kieranpotts/design
[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-plans]: https://github.com/kieranpotts/plans
