# Decide

Use the **`decide`** skill to weigh the alternatives before making a technical
decision that would be expensive to reverse.

The agent interviews you about the proposed change, why you need it, and who it
affects. It challenges your assumptions by presenting alternative ways to
achieve the same goal.

The agent writes a Request for Comments (RFC) or an Architecture Decision
Record (ADR).

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent prompts you with questions about the motivation, constraints, options,
and stakeholders.

## How to invoke

> Write an RFC for this.

> Draft an RFC proposing we move to trunk-based development.

> We need to decide whether to adopt pnpm across the TypeScript services.

> Help me make the case for replacing the audit log.

## Recommended models

A frontier reasoning model, ideally with extended thinking enabled. The task is
open-ended analysis.

## Suggested workflows

When a design raises a question that would be expensive to revisit, use
**`decide`** to draft an RFC. Ask the stakeholders to review the recommendation
before you plan the work.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  decide["🤖🧑<br/>decide"]:::interactive
  reviewRFC["🧑<br/>Review RFC"]:::anthropic
  plan["🤖<br/>plan"]:::agentic

  %% Main workflow sequence.
  design ==> decide
  decide ==> reviewRFC
  reviewRFC == accepted ==> plan
  reviewRFC -- revisions requested --> decide

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`research`**](../research/) — Use this skill to establish external facts
  that could help to inform a technical decision.

- [**`spike`**](../spike/) — Use this skill to answer the question, "Will this
  actually work?" The skill develops throwaway code to settle assumptions made
  in a technical decision, that would otherwise remain open questions.

- [**`design`**](../design/) — Use this skill to develop architectural diagrams
  and other artifacts that record a proposed solution.

- [**`elaborate`**](../elaborate/) — Use this skill to interrogate a proposed
  design and surfaces the decisions embedded in it.
