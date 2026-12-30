# Elaborate

Use the **`elaborate`** skill to refine a draft software design.

The agent compares the proposed design with the existing code and asks you
about the reasoning behind key decisions. Together you work through
contradictions, clarify terminology, and decide which questions can wait.

The agent revises the draft and updates the project's glossary and decision
records as needed.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent interviews you, one question at a time, and waits for the answer to
each before continuing. This makes the skill unsuitable for using in unattended
workflows.

## How to invoke

> Interrogate this design.

> Grill me on this draft.

> Stress-test this design before we build it.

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

- [**`design`**](../design/) — Use this skill to prepare the architectural
  design artifacts that the **`elaborate`** skill subsequently interrogates.

- [**`plan`**](../plan/) — Use this skill to decompose a sharpened design into
  implementation increments, once elaboration is done.

- [**`decide`**](../decide/) — Use this skill to write up a technical decision.
