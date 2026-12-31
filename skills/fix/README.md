# Fix

Use the **`fix`** skill to repair a problem in code or configuration once the
cause is known.

The agent uses the findings of an investigation or the output of a failing
check to identify the smallest change that addresses the cause. It verifies the
repair and checks for regressions.

## Interactivity

**🤖 Non-interactive** — If the evidence doesn't establish the cause or the
diagnosis no longer matches the code, the agent aborts and reports what needs
investigating.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**🔧 In place** — The agent edits the code or configuration in your working
tree, and leaves the verified fix uncommitted. Its response lists the files it
changed and the results of the checks.

## How to invoke

> Fix the build.

> Fix the lint errors.

> Make the type-checker pass.

> Implement the fix for this known bug.

> Audit the API package for anything broken and fix it.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes. If a diagnosis left a failing test, commit the test first.

## Recommended models

A mid-tier coding model is sufficient for mechanical fixes, where the tool's
message is the specification. A frontier model is worth reaching for when the
fix spans a large surface area, when a type or dependency change cascades, or
when acting on a handed-over diagnosis whose causal chain has to be checked
against the code.

## Suggested workflows

If a failing check identifies the cause, use **`fix`** directly. Otherwise,
investigate the failure with **`diagnose`** first.

The agent checks that a regression test passes with the fix, but not that it
fails without it. The
[fix pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/fix)
has a script that checks both. It isn't installed with the skill.

```mermaid
flowchart LR
  %% Node labels and classes.
  build["⚙️<br/>build"]:::scripted
  diagnose["🤖<br/>diagnose"]:::agentic
  fix["🤖<br/>fix"]:::agentic
  verify["⚙️<br/>Test with and without the fix"]:::scripted

  %% Main workflow sequence.
  build == known cause ==> fix
  build -- unexplained failure --> diagnose
  diagnose == cause confirmed ==> fix
  fix == regression test ==> verify

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`diagnose`**](../diagnose/) — Use this skill to find the underlying cause
  of an issue.
