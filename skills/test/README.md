# Test

Use the **`test`** skill to verify that the software meets its acceptance
criteria.

The agent uses automated and manual tests to check functional behavior and
measure runtime qualities such as performance. It also explores scenarios the
acceptance criteria may have missed.

The agent writes a verification report with evidence for each criterion and an
overall verdict.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Test this against the spec.

> Verify this meets the acceptance criteria.

> Run acceptance testing on this change.

Mention a time-box ("give it an hour of exploratory testing") to adjust how
long the off-script pass runs. The default is 15-30 minutes of work for a
typical change, longer for high-risk areas.

## Recommended models

A mid-tier model is sufficient for running the suite and mapping criteria to
evidence, which is largely mechanical. Escalate to a frontier reasoning model
where the non-functional criteria carry real weight, or where the exploratory
pass matters — probing for what the specification failed to anticipate rewards
stronger reasoning.

## Suggested workflows

Run this after a change has cleared review, before it is integrated, and again
over the release candidate before a release. Running it on a change that has
not yet been reviewed wastes the run: static defects surface in review far
more cheaply.

```mermaid
flowchart LR
  %% Node labels and classes.
  build["⚙️<br/>build"]:::scripted
  test["🤖<br/>test"]:::agentic
  integrate["⚙️<br/>integrate"]:::scripted
  diagnose["🤖<br/>diagnose"]:::agentic

  %% Main workflow sequence.
  build ==> test
  test ==> integrate
  test <-.-> diagnose

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`validate`**](../validate/) — Use this skill to ask whether a specification
  is the right one — does it _actually_ fulfil users' needs?

- [**`diagnose`**](../diagnose/) — Use this skill to find solutions to reported
  defects.
