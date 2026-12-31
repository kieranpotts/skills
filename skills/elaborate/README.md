# Elaborate

Use the **`elaborate`** skill to refine a draft software design.

The agent compares the proposed design with the existing code and asks you
about the reasoning behind key decisions. Together you work through
contradictions, clarify terminology, and decide which questions can wait.

## Interactivity

**🤖🧑 Interactive** — The agent asks one question at a time, suggests an
answer, and explains why. It waits for your response, challenges answers that
look weak or contradict the code, and records decisions as you make them. The
final decision is always yours. You can defer a decision by saying why and when
you'll revisit it.

## Output

**📚 Store** — The agent revises the draft design where it is stored, and
updates the project's glossary and decision store as needed. It leaves its
changes uncommitted, and doesn't change the software.

## How to invoke

> Interrogate this design.

> Grill me on this draft.

> Stress-test this design before we build it.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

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

## References

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  organize the architectural views that this skill helps clarify.

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to record the acceptance criteria that the
  draft design must satisfy.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to record significant decisions made during the interview.

[kieranpotts-design]: https://github.com/kieranpotts/design
[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
