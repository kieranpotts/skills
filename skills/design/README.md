# Design

Use the **`design`** skill to explore architectural options for meeting a set
of software requirements.

The agent identifies the decisions that will shape the architecture. For each
decision, it weighs the trade-offs between the options and recommends one
unless the options are tied.

## Interactivity

**🤖 Non-interactive** — The agent aborts if the specification lacks approval or
a key constraint is unclear. If two options tie, it presents both and leaves the
choice to you.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent writes a decision record, which explains its
recommendations, to the project's decision store. It leaves the record
uncommitted, and doesn't change the software.

## How to invoke

> Design this feature.

> What are the options for building this?

> Work out the architecture for this change.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

Choose a strong reasoning model that can generate alternatives and weigh them
against competing requirements such as performance and maintainability.

## Suggested workflows

Once the specification is approved, compare design options. Use a spike to
settle feasibility questions or an interview to clarify a draft. Plan delivery
once you've agreed on the design.

```mermaid
flowchart LR
  %% Node labels and classes.
  specify["🤖<br/>specify"]:::agentic
  approve["🧑<br/>Approve specification"]:::anthropic
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  spike["🤖<br/>spike"]:::agentic
  elaborate["🤖🧑<br/>elaborate"]:::interactive

  %% Main workflow sequence.
  specify ==> approve ==> design
  design == agreed ==> plan
  design -- feasibility question --> spike
  spike -- evidence --> design
  design -- open decisions --> elaborate
  elaborate -- agreed design --> plan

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

## References

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to manage the approved requirements that
  guide the design.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to record the options, trade-offs, and recommendations that this skill
  produces.

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  document the resulting architecture and link it to the decision records.

[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-design]: https://github.com/kieranpotts/design
