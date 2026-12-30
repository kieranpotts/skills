# Discover

Use the **`discover`** skill to run a discovery workshop with the customer.
The purpose is to elicit high-level product requirements, and to record them.

The agent runs an interview that turns a vague business need
into a clear product requirements document (PRD) covering the outcome,
stakeholders, scope, business rules with examples and counterexamples,
non-functional requirements, assumptions, and open questions. It acts as a
business analyst, and the user answers as the customer — either directly, or
by relaying what real customers have said.

The agent uses business language throughout and stops at the PRD. It does not
write acceptance criteria, propose a design, or touch code.

Use this skill when the product requirements are unclear or you need help
writing the PRD.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This skill is interactive. The agent interviews you, asking one question at a
time and waiting for each answer, so it is not suited to unattended or CI use. -->

## How to invoke

> Let's discover the requirements for…

> Run a discovery session on…

> Help me understand what the customer actually needs.

> Interview me about this feature.

You can seed the session by pointing the agent at an existing draft — a file
path, a URL, or pasted text — and it will ask whether to refine that draft in
place or to build a fresh PRD from it.

<!-- ## Outcomes

The skill writes one product requirements document (PRD) to the resolved
store. Code, configuration, and tests are unchanged. -->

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

- [**`specify`**](../specify/) — Turns the PRD's rules and examples into
  testable acceptance criteria. This skill deliberately stops short of that.

## References

- [kieranpotts/ideas](https://github.com/kieranpotts/ideas) is a reference for
  how to store the PRDs that this skill writes, and manage them through review
  to a decision.

- [Example Mapping](https://cucumber.io/blog/bdd/example-mapping-introduction/)
  (Matt Wynne, 2015) — The core technique — rules, examples, and questions,
  captured in a discovery session.

- [Specification by Example](https://gojko.net/books/specification-by-example/)
  (Gojko Adzic) — The broader philosophy — refine requirements through concrete
  cases, not abstract prose.

- [Impact Mapping](https://www.impactmapping.org/) (Gojko Adzic) — Source of
  the goal/actor/impact framing used in the outcome section.
