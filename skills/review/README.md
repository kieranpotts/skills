# Review

Use the **`review`** skill to assess a proposed code change against its
specification and the project's technical standards.

The agent examines the changes in commit order, checking whether the
implementation satisfies the acceptance criteria and follows the project's
conventions. It points to the relevant lines of code for each finding.

The agent reports its findings, rates their severity, and gives an overall
verdict.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Review this PR.

> Review my changes before I push.

> Check this diff against the spec and our conventions.

Name the comparison base if it is not obvious — for example, "review this branch
against `latest/release/2.1`" — otherwise the agent pins one itself and states
which it used.

## Recommended models

A frontier reasoning model is best suited to this task. Judging whether an
implementation genuinely satisfies an acceptance criterion, and spotting the
edge case nobody wrote down, is open-ended analysis rather than a mechanical
transformation.

## Suggested workflows

Run this skill once the automated checks are green. Style, formatting, and
lint findings are cheaper to catch mechanically, and this skill is explicitly
told not to spend its attention there.

```mermaid
flowchart LR
  %% Node labels and classes.
  test["⚙️<br/>run tests"]:::scripted
  review["🤖<br/>review"]:::agentic
  resolve["🤖<br/>resolve"]:::agentic

  %% Main workflow sequence.
  test ==> review
  review ==> resolve

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`resolve`**](../resolve/) — Use this skill to action the open comments that
  the **`review`** skill leaves behind on an open PR.

- [**`audit`**](../audit/) — This is a wider, design-level companion to the
  **`review`** skill's change-level pass. Reach for audit when the question is
  about the whole system design rather than a diff.
