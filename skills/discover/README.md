# Discover

Use the **`discover`** skill to run a discovery workshop with a customer.

The agent interviews the customer about the business problem, who it affects,
and what a successful outcome would look like. Together they agree on the scope
of the product and identify questions that still need answers.

The agent writes a product requirements document (PRD).

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent interviews you, asking one question at a time and waiting for each
answer. This makes the skill unsuitable for using in unattended workflows.

## How to invoke

> Let's discover the requirements for…

> Run a discovery session on…

> Help me understand what the customer actually needs.

> Interview me about this feature.

You can seed the session by pointing the agent at an existing draft — a file
path, a URL, or pasted text — and it will ask whether to refine that draft in
place or to build a fresh PRD from it.

## Recommended models

A frontier model with strong conversational reasoning. The value here is in the
follow-up questions: noticing a vague answer, spotting a contradiction between
two rules, and pushing for the counterexample that pins a boundary down.
Smaller models tend to accept the first answer and move on.

## Suggested workflows

Run this before any specification work, and re-run it when a feature's
requirements turn out to be less settled than assumed. It is not a
per-change step — a PRD covers a capability, not a commit.

```mermaid
flowchart LR
  %% Node labels and classes.
  discover["🤖🧑<br/>discover"]:::interactive
  specify["🤖<br/>specify"]:::agentic
  design["🤖<br/>design"]:::agentic

  %% Main workflow sequence.
  discover ==> specify
  specify ==> design

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`specify`**](../specify/) — Use this skill to turn the PRD's rules and
  examples into testable acceptance criteria.

## References

- [kieranpotts/ideas][kieranpotts-ideas] is a reference
  repository for how to store and manage the PRDs that this skill writes.

- [Example Mapping][example-mapping] (Matt Wynne, 2015) — The core technique —
  rules, examples, and questions, captured in a discovery session.

- [Specification by Example][specification-by-example] (Gojko Adzic) — The
  broader philosophy — to refine requirements through concrete cases, not
  abstract prose.

- [Impact Mapping][impact-mapping] (Gojko Adzic) — Source of the
  goal/actor/impact framing used in the outcome section.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
[example-mapping]: https://cucumber.io/blog/bdd/example-mapping-introduction/
[specification-by-example]: https://gojko.net/books/specification-by-example/
[impact-mapping]: https://www.impactmapping.org/
