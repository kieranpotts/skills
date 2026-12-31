# Spike

Use the **`spike`** skill to answer a design question with a short experiment.

The agent defines what evidence would settle the question, then writes
throwaway code to gather that evidence within a time limit. It keeps the
experiment separate from production code.

## Interactivity

**🤖 Non-interactive** — If the agent can't identify a single testable question,
it aborts and explains why. When time runs out, it reports the result, even if
it's inconclusive.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent records its findings and conclusion in the store that
the question belongs to, such as the decision store. It leaves them uncommitted.

It deletes the experimental code, or leaves it in the location you gave, with a
readme.

## How to invoke

> Do a spike on whether X is feasible.

> Prototype this to answer the open question.

> Time-box an experiment on whether the new SDK surfaces streaming errors
> mid-stream.

You can name the time-box up front ("spend half a day on…") to fix the budget.
Otherwise the agent sets one proportionate to the question and states it
before starting.

Set up the place where you want the prototype before you start, such as a
scratch directory or a throwaway worktree. Run the agent from there, or give the
path. The agent writes its code in the working directory if you don't name a
location. It doesn't create branches or worktrees.

If that location is in a repository, start with a clean working tree, because
the agent doesn't check for uncommitted changes.

## Recommended models

A mid-tier coding model is sufficient: the code is small, disposable, and
deliberately unpolished. Reach for a frontier reasoning model when the open
question itself is subtle, or when framing a falsifiable version of it is the
hard part.

## Suggested workflows

Best run when a design decision is blocked on evidence that reasoning cannot
supply, and closed as soon as that evidence exists. Running a spike as a way
to start building the real thing is an anti-pattern: the code carries none of
the discipline production work needs, and keeping it skips the specification
and design steps the spike was meant to inform.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  spike["🤖<br/>spike"]:::agentic

  %% Main workflow sequence.
  design ==> spike
  spike ==> design

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`design`**](../design/) — Use this skill to take the findings from a
  technical spike and incorporate them into the design docs, for subsequent
  implementation.

- [**`decide`**](../decide/) — Use this skill to record architecturally
  significant decisions, including those that rest on the findings from a
  technical spike.

## References

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to record findings that inform an architectural decision.

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to capture findings that clarify a
  requirement.

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  document what the experiment reveals about the structure of the system.

[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-design]: https://github.com/kieranpotts/design
