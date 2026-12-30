# Code

Use the **`code`** skill to implement one small increment in a delivery plan.
Code and tests are written together.

The agent is instructed to set up a fast feedback loop driven by tests. It works
in short red-green-refactor cycles, writing unit tests and, where appropriate,
integration and systems tests ahead of writing the corresponding code.

Nothing is committed. All the changes are left "dirty" in the working tree.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, for example if the requirements are
ambiguous, rather than blocking by prompting you for clarification, the agent
is instead instructed to stop and return an error message. This makes the skill
suitable for using in unattended workflows.

## How to invoke

> Implement step 3 of the plan.

> Code this up.

> Build this change, test-first.

## Recommended models

A mid-tier coding model is sufficient. The design decisions have already been
made upstream, so this task is more about code generation than open-ended
reasoning.

## Suggested workflows

The input to the **`code`** is intended to be one small step in a delivery plan
toward a pre-approved design. Alternatively, the **`code`** skill can be used
to implemented fixes for previously triaged issues.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  triage["🤖🧑<br/>triage"]:::interactive
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  design ==> plan
  plan ==> code
  triage ==> code

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`plan`**](../plan/) — Use this skill to decompose an agreed design into a
  pipeline of small changes. Each of those steps in the delivery plan is
  intended to become input to a single invocation of the **`code`** skill.

- [**`triage`**](../triage/) — This skill can be an alternative upstream trigger
  for **`code`** tasks. It produces small scoped fixes rather than planned
  delivery steps. Those fixes cna be used as input to single invocations of
  the **`code`** skill.
