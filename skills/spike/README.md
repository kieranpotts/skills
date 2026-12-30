# Spike

Use the **`spike`** skill to write throwaway code to answer a design question.

Before writing any code, the agent frames one question about feasibility,
performance, API ergonomics, or integration risk. It defines the evidence
needed to answer the question and sets a time limit. It then takes the
shortest path to that evidence, skipping the tests, error handling, auth,
configuration, and abstraction that production code carries, and keeps the
experiment isolated from the production paths. The agent files the findings in
the project store for that type of question, then deletes or quarantines the
spike code.

The agent stops at the answer. Resuming the design, revising the specification,
and re-implementing anything for production are left to the caller.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows. If
the question is not falsifiable, or the agent can't work out where to file the
answer, it stops and reports what it needs. -->

## How to invoke

> Do a spike on whether X is feasible.

> Prototype this to answer the open question.

> Time-box an experiment on whether the new SDK surfaces streaming errors
> mid-stream.

You can name the time-box up front ("spend half a day on…") to fix the budget.
Otherwise the agent sets one proportionate to the question and states it
before starting.

<!-- ## Outcomes

The skill leaves behind the following.

- The answer to the spike's question, filed in whichever store owns that class
  of question, with reproducible findings and a verdict of yes, no, or
  inconclusive.

- No spike code on any production path. It is deleted, or quarantined in a
  clearly-marked throwaway location with a readme.

The production codebase is unchanged. -->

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

- [**`design`**](../design/) — Companion skill that poses the questions a
  spike answers with throwaway code, and that consumes the answer once the
  spike has filed it.

- [**`decide`**](../decide/) — Records an architecturally significant decision.
  A spike's finding is often the evidence such a decision rests on.
