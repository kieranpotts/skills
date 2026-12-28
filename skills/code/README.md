# Code

<!-- 📝 DRAFT -->

The **`code`** skill implements one small step whose design is settled. It
commits the code and tests together as a single reviewable diff.

The agent sets up a fast test feedback loop, then works red →
green → refactor in single cycles — one test, one implementation, repeat —
writing unit tests and, where appropriate, integration tests alongside the code.
It reviews its own diff against the quoted step before committing, and stops at
the commit: it does not push, open a review, or start the next step.

It is RECOMMENDED to run this repeatedly, in small increments, toward a larger
feature, refactor, or performance goal. Each pass yields one small, clean diff
for review.

## Interactivity

The agent runs non-interactively, so it is suitable for away-from-keyboard and
continuous integration workflows. If the agent can't find the step or the
codebase, or the step is ambiguous, too large, or still needs designing, it
stops and reports what it needs.

## How to invoke

> Implement step 3 of the plan.

> Code this up.

> Build this change, test-first.

## Outcomes

The target repository has one new commit on the checked-out branch, holding
the implementation and tests for exactly one step of work. The relevant test
suite passes. Nothing is pushed, and no review is opened.

If the step needs a small preparatory refactor, or tests to pin down existing
behavior, the agent commits those separately first.

## Recommended models

A mid-tier coding model is sufficient. The design decisions have already been
made upstream, so this task is disciplined execution — test-first cycles, style
matching, scope policing — rather than open-ended reasoning.

## Suggested workflows

Run this once per planned step. Running it against work that has not been
decomposed is the main anti-pattern: the skill will stop rather than design
the step for you.

```mermaid
flowchart LR
  %% Node labels and classes.
  plan["🤖<br/>plan"]:::agentic
  triage["🤖🧑<br/>triage"]:::interactive
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  plan ==> code
  triage ==> code

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`plan`**](../plan/) — Decomposes an agreed design into a pipeline of small
  changes. Each of those changes is one invocation of this skill.

- [**`triage`**](../triage/) — An alternative upstream trigger, producing small
  scoped fixes rather than planned steps.
