# Test

Use the **`test`** skill to check the evolving software for both functional
correctness and runtime qualities.

The agent retrieves all acceptance criteria from the project's specification
and runs the automated suite tier by tier. It manually checks criteria that
can't be automated, captures evidence, and measures every non-functional
requirement against its stated threshold. It then runs exploratory tests within
a set time limit.

The output is a verification report mapping every acceptance criterion to a
status — PASS, FAIL, BLOCKED, or N/A — with a pointer to evidence, a record
of the environment the checks ran in, and one explicit verdict. Failures are
classified as implementation defects or specification defects and handed back.
The skill fixes neither, and does not release the change.

If the agent finds a report store, it saves the report there. Otherwise, it
returns the report to the caller and leaves the working tree unchanged.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows such
as continuous integration. If it can't find the specification or the change to
test, it stops and reports what it needs. -->

## How to invoke

> Test this against the spec.

> Verify this meets the acceptance criteria.

> Run acceptance testing on this change.

Mention a time-box ("give it an hour of exploratory testing") to adjust how
long the off-script pass runs. The default is 15-30 minutes of work for a
typical change, longer for high-risk areas.

<!-- ## Outcomes

The skill writes a verification report to the resolved report store, or
returns it to the caller where none resolves. It maps every acceptance
criterion to PASS, FAIL, BLOCKED, or N/A, with evidence, and ends with one
verdict. Source code, tests, and the specification are unchanged. -->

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

- [**`validate`**](../validate/) — Asks whether the specification this skill
  verifies against was the right specification in the first place.

- [**`diagnose`**](../diagnose/) — Takes on the implementation defects this
  skill reports but deliberately leaves unfixed.
