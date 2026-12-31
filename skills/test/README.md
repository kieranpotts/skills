# Test

Use the **`test`** skill to verify that the software meets its acceptance
criteria.

The agent uses automated and manual tests to check functional behavior and
measure runtime qualities such as performance. It also explores scenarios the
acceptance criteria may have missed.

## Interactivity

**🤖 Non-interactive** — The agent aborts if it can't find the acceptance
criteria or the place to save its report. If it can't check a particular
criterion, it marks it as blocked and explains why.

If the agent can't view images, it measures what it can, such as contrast and
overlapping elements. It lists the other criteria about appearance for you to
check, and won't call the software ready to ship until someone has. It does the
same for criteria that need a screen reader, if it can't run one.

The agent's response starts with `Status: complete` or `Status: aborted`. It
describes the agent's work, not the software, so a report of failed criteria is
still `complete`.

## Output

**📚 Store** — The agent writes a verification report to the place where the
project keeps them, with evidence for each criterion and an overall verdict. It
leaves the report uncommitted, and doesn't change the software.

## How to invoke

> Test this against the spec.

> Verify this meets the acceptance criteria.

> Run acceptance testing before we release.

The agent always tests the whole codebase against the whole specification. It
doesn't look at what has changed.

Mention a time-box ("give it an hour of exploratory testing") to adjust how
long the off-script pass runs. The default is 15-30 minutes of work, or longer
for high-risk areas.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier model can run the suite and match results to acceptance criteria.
Choose a stronger reasoning model for exploratory testing or interpreting
performance measurements. If any criteria are about appearance, the model and
the agent's tools must both support images.

## Suggested workflows

Run acceptance tests on a reviewed build before integration and again on the
release candidate. Investigate implementation failures and revisit any criteria
that turn out to be wrong.

```mermaid
flowchart LR
  %% Node labels and classes.
  build["⚙️<br/>build"]:::scripted
  test["🤖<br/>test"]:::agentic
  integrate["⚙️<br/>integrate"]:::scripted
  diagnose["🤖<br/>diagnose"]:::agentic
  refine["🤖🧑<br/>refine"]:::interactive

  %% Main workflow sequence.
  build ==> test
  test == passed ==> integrate
  test -- unexplained failure --> diagnose
  test -- specification defect --> refine

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`validate`**](../validate/) — Use this skill to ask whether a specification
  is the right one — does it _actually_ fulfill users' needs?

- [**`diagnose`**](../diagnose/) — Find the cause of an unexplained failure.

## References

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs] — A
  reference repository for how to manage the acceptance criteria that this
  skill verifies.

[kieranpotts-specs]: https://github.com/kieranpotts/specs
