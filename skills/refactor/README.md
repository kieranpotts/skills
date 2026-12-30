# Refactor

Use the **`refactor`** skill to improve the design of a system in small steps.
Use system tests to check stability of end-to-end behaviors while the internal
changes are being made.

The agent restructures code without changing observable behavior. It focuses on
one named quality — eg. readability, cohesion, coupling, naming, decomposition.

The agent works in a sequence of small moves — eg. rename one symbol, extract
one function, inline one variable — each of which compiles, passes tests, and
could be independently reverted. The outcome is restructured code with all
externally observable behavior identical to what it was before, and green
tests throughout. The agent leaves existing tests untouched because they provide
the only evidence that behavior stayed the same. Where coverage is thin, it
first adds tests that pin down the current behavior, in their own commits.

The agent stops at a series of committed refactoring moves. Reviewing them,
integrating the branch, and acting on anything the refactor surfaced — a bug,
a needed design change — are left to the caller.

You should only use this skill on an existing codebase that has comprehensive
test coverage, especially at the system level. Refactoring, especially by
agents, is not recommended on codebases with poor coverage.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, so it suits
away-from-keyboard workflows, including continuous integration. The agent
does not prompt for answers to its questions. Where it cannot determine the
target code, the target quality, or the safety net, it stops with an error
message rather than guessing. -->

## How to invoke

> Refactor this for readability.

> Clean up the structure of this module.

> Reduce the coupling here without changing behavior.

Name the quality you want improved. The agent improves one quality per session,
so asking for several at once will get you the first one and a plan for the
rest.

<!-- ## Outcomes

The target repository has a series of new commits on the checked-out branch, one
per refactoring move, with the tests green at every commit. Any new tests are
committed separately, before the first move. Existing tests are unchanged.

The agent's report measures the improvement, eg. lines, branches, or imports,
before and after. -->

## Recommended models

A frontier reasoning model, fine-tuned for programming tasks, is best suited
to this task. Small, well-scoped refactors can use a mid-tier coding model.

## Suggested workflows

Run this after a change has landed and the tests are green, typically on the
back of an audit that has surfaced structural drift. Do not run it on every
commit, and do not run it alongside feature work on the same branch — the
point of a refactor is a diff that contains nothing else.

```mermaid
flowchart LR
  %% Node labels and classes.
  integrate["⚙️<br/>integrate"]:::scripted
  audit["🤖<br/>audit"]:::agentic
  refactor["🤖<br/>refactor"]:::agentic

  %% Main workflow sequence.
  integrate ==> audit
  audit ==> refactor

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`audit`**](../audit/) — Surfaces the structural drift that this skill
  then acts on. Run it first to decide which quality is worth improving.

- [**`design`**](../design/) — Takes over when a move would redraw module
  boundaries, change a public interface, or alter the data model — changes
  this skill refuses to make.

- [**`test`**](../test/) — Checks a completed change against its acceptance
  criteria. Use it afterwards to confirm the system still meets them.
