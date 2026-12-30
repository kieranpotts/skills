# Review

Use the **`review`** skill to audit a proposed code change against the
requirement it claims to satisfy, and also against the project's own technical
standards.

The agent pins the diff to an explicit comparison base and analyzes it
statically in commit order. It checks correctness, design, clarity, test
coverage, security, and completeness. It reports its findings and leaves the
code and configuration unchanged.

Findings are specific and actionable, each carrying a severity (blocking,
suggestion, nit, praise) and organized along two axes:

- **Specification.** Does the change faithfully implement the issue and its
  acceptance criteria?

- **Standards.** Does it conform to the project's documented conventions?

The review closes with a single verdict: approve, request changes, or comment.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits away-from-keyboard workflows such
as continuous integration. If it can't find the change, the specification, the
decision records, or the standards, it stops and reports what it needs. -->

## How to invoke

> Review this PR.

> Review my changes before I push.

> Check this diff against the spec and our conventions.

Name the comparison base if it is not obvious — for example, "review this branch
against `latest/release/2.1`" — otherwise the agent pins one itself and states
which it used.
<!--
## Outcomes

The skill reports its findings, split between Specification and Standards,
each with a file and line, a severity, and a suggested direction. The review
closes with one verdict: Approve, Request changes, or Comment.

The working tree is left as found, and no review thread is resolved. -->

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

- [**`resolve`**](../resolve/) — Actions the open comments this skill leaves
  behind. Review reports and stops; resolve does the fixing.

- [**`audit`**](../audit/) — A wider, design-level companion to this skill's
  change-level pass. Reach for audit when the question is about the system
  rather than the diff.
