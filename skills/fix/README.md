# Fix

Use the **`fix`** skill to repair a problem in the code or configuration of a
software system.

The cause may have been named by a tool — a failing build, compile, lint, or
type-check — or by a completed investigation that reproduced a bug and handed
over a confirmed cause. In either case, the agent already knows what caused the
problem.

The skill tells the agent to read the failing tool's output literally rather
than guessing at it, prefer automated fixes where they exist, make the minimal
change at the established location, and then verify in both directions: the
check passes after the change, and a handed-over regression test goes red again
when the change is reverted. Suppressions are allowed but must name the rule
and state why it does not apply. Refactors, renames, and feature work are kept
out of the diff.

If the cause is still unknown, the agent stops and reports that.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows such
as CI-triggered repairs. If it can't identify the breakage, its cause, or the
codebase, it stops and reports what it needs. -->

## How to invoke

> Fix the build.

> Fix the lint errors.

> Make the type-checker pass.

> Implement the fix for this known bug.

> Audit the API package for anything broken and fix it.
<!--
## Outcomes

The target repository holds the minimal repair, and nothing else. The check
that failed now passes, as do the project's other checks. The change is
recorded following the project's own commit convention, restating the cause
where it came from a diagnosis. -->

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

- [**`diagnose`**](../diagnose/) — Finds the underlying cause of an issue,
  and hands over a confirmed causal chain and a failing regression test that
  this skill then acts on. Reach for it first whenever the cause of a breakage
  is not already established.
