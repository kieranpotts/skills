# Code

Use the **`code`** skill to implement one small, already designed change.

The agent writes a failing test for the next behavior, adds just enough code to
make the test pass, and refactors the code. It repeats this cycle until the
step is complete.

## Interactivity

**🤖 Non-interactive** — If the step is ambiguous or too large for a single
reviewable change, the agent aborts and explains what needs clarifying or
splitting.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**🔧 In place** — The agent edits the code and tests in your working tree, and
leaves the changes uncommitted. Its response lists the files it changed and the
test results.

## How to invoke

> Implement step 3 of the plan.

> Implement the change described in the brief for issue #42.

> Build this change, test-first.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier coding model works well for a clearly scoped step. Choose a stronger
coding model if isolating the behavior for testing is difficult.

## Suggested workflows

Implement one step of an agreed plan at a time. A triaged issue can also supply
the step if the design is settled and the change fits in one reviewable diff.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  triage["🤖<br/>triage"]:::agentic
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  design ==> plan
  plan ==> code
  triage == agent-ready step ==> code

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

- [**`triage`**](../triage/) — Use the brief from an issue marked as
  `ready_for_agent` as input when it describes one well-defined change.

## References

- [**🗺️ Delivery Plans**][kieranpotts-plans] — A reference repository for how to
  organize the delivery steps that this skill implements one at a time.

[kieranpotts-plans]: https://github.com/kieranpotts/plans
