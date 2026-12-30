# Specify

Use the **`specify`** skill to turn a business-oriented product requirements
document (PRD), or similar informal artifact, into a formal software
requirements specification (SRS) written as testable acceptance criteria.

The agent validates the PRD first. If it's too vague or incomplete to support a
specification, the agent rejects it and lists each gap. It never invents
missing details. Where the PRD passes, the agent discovers where the project
keeps its requirements, learns that store's own template, lifecycle, and filing
mechanics, then authors the specification and leaves it awaiting the user's
review. Approval and design remain with the user.

The outcome covers both functional behaviors and non-functional runtime
qualities. Those acceptance criteria can then serve as a stable contract that
agents operate against in away-from-keyboard, specs-to-code workflows — a
fitness function to iterate toward, giving a deterministic signal of how close
an implementation is to the desired outcome, rather than relying on judgment.
This is acceptance test-driven development (ATDD) applied to agentic workflows.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows. An
inadequate PRD is rejected rather than negotiated. If the agent can't find where
the project keeps its requirements, it stops and reports what it needs. -->

## How to invoke

> Turn this into acceptance criteria.

> Turn this into a spec.

> Prepare these as software requirements.
<!--
## Outcomes

The skill files a software requirements specification in the project's store,
following that store's own procedure, and leaves it awaiting review.

The agent's closing message links whatever the store produced, and says that
design can't begin until the user approves the specification. -->

## Recommended models

A mid-tier model is sufficient for this task. A frontier model helps with
softer, more contestable judgment calls — in particular deciding whether a
gap in the PRD is substantive enough to reject on.

## Suggested workflows

Run this after requirements have been gathered and written up, and before any
design or implementation work begins. It is not a per-commit or per-PR skill.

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

- [**`discover`**](../discover/) — Gathers the requirements and produces the
  PRD that this skill transforms into acceptance criteria. See
  [kieranpotts/ideas](https://github.com/kieranpotts/ideas) for a reference
  store of PRDs.

- [**`design`**](../design/) — Runs after approval, designing an implementation
  against the acceptance criteria this skill produces.

- [**`test`**](../test/) — Validates progress against the acceptance criteria,
  letting agents use deterministic tools rather than judgment to decide whether
  work is done.
