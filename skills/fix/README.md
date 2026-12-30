# Fix

Use the **`fix`** skill to repair a problem in code or configuration once the
cause is known.

The agent uses the findings of an investigation or the output of a failing
check to identify the smallest change that addresses the cause. It verifies the
repair and checks for regressions.

The agent commits the verified fix.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Fix the build.

> Fix the lint errors.

> Make the type-checker pass.

> Implement the fix for this known bug.

> Audit the API package for anything broken and fix it.

## Recommended models

A mid-tier coding model is sufficient for mechanical fixes, where the tool's
message is the specification. A frontier model is worth reaching for when the
fix spans a large surface area, when a type or dependency change cascades, or
when acting on a handed-over diagnosis whose causal chain has to be checked
against the code.

## Suggested workflows

Best run as soon as a gate goes red, on its own branch and in its own commit.
It is not a code-review or refactoring pass — running it to tidy code that is
not broken is an anti-pattern.

```mermaid
flowchart LR
  %% Node labels and classes.
  build["⚙️<br/>build"]:::scripted
  diagnose["🤖<br/>diagnose"]:::agentic
  fix["🤖<br/>fix"]:::agentic

  %% Main workflow sequence.
  build -- fail --> diagnose
  diagnose ==> fix

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`diagnose`**](../diagnose/) — Use this skill to find the underlying cause
  of an issue.
