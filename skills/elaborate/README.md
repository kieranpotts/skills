# Elaborate

Use the **`elaborate`** skill to refine a proposed solution by interrogating its
design documentation. This triggers an interactive agent session that aims to
settle an architectural design and mitigate the main risks in a proposed
solution.

Provide a draft design in any text format and access to the code it would
affect. Some models also accept images. The agent reads the draft, maps its open
decisions in dependency order, then interviews the user one question at a time
on the rationale behind each choice. Every question carries a recommended
answer, so the user can agree quickly or articulate a disagreement. Along the
way the agent pins down fuzzy terms in the project's glossary, probes assertions
with concrete scenarios, and surfaces contradictions between the stated design
and what the code actually does.

The agent writes only to the glossary, the project's decision store, and the
draft itself. It does not touch application code, and it stops short of
decomposing the design into implementation increments.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This skill is interactive. It interviews the user one question at a time and
waits for each answer before continuing, so it is not suitable for unattended
or away-from-keyboard runs. The agent also prompts for anything it cannot
discover on its own, such as where the glossary and decision store live. -->

## How to invoke

> Interrogate this design.

> Grill me on this draft.

> Stress-test this design before we build it.
<!--
## Outcomes

The project is changed in the following ways.

- The draft design is revised, with every open decision resolved or deferred
  with a stated reason.

- Terms settled during the session are added to the project's glossary. If the
  project has no glossary or decision store, the agent creates one when it's
  first needed.

- The agent saves a record in the decision store for each decision that
  warrants one.

Application code, configuration, and tests are unchanged. -->

## Recommended models

A frontier reasoning model is best suited to this task. The work is open-ended
analysis — spotting unstated assumptions, judging which decisions genuinely
warrant a record, and keeping a long interview on track.

## Suggested workflows

Run this once a draft design exists but before anyone breaks it into
implementation steps. Running it earlier wastes the interview on a design that
has not yet taken a position; running it later means re-deciding work already
decomposed.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  elaborate["🤖🧑<br/>elaborate"]:::interactive
  plan["🤖<br/>plan"]:::agentic

  %% Main workflow sequence.
  design ==> elaborate
  elaborate ==> plan

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`design`**](../design/) — Produces the draft architectural change that
  this skill interrogates.

- [**`plan`**](../plan/) — Decomposes the sharpened design into implementation
  increments once elaboration is done.

- [**`decide`**](../decide/) — Writes up a single decision in full, where
  elaboration surfaces one too large to settle in the interview.

## References

- [Matt Pocock's `grill-me` skill](https://github.com/mattpocock/skills/blob/main/skills/productivity/grill-me/SKILL.md)
  is the inspiration for this one.

- The name of this skill is taken from the elaboration phase in the
  [Unified Process](https://www.amazon.co.uk/dp/0201571692). The goal of this
  phase is to establish and validate a proposed system architecture.
