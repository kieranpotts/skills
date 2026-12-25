# Skill workflow diagrams

When documenting an agentic workflow in a readme or other user guide, use the
markers and Mermaid classes below to show who or what performs each step.

| Operation                               | Marker | Mermaid class |
| --------------------------------------- | ------ | ------------- |
| Agent runs unattended                   | 🤖     | `agentic`     |
| Agent works interactively with the user | 🤖🧑   | `interactive` |
| Human works alone                       | 🧑     | `anthropic`   |
| Script runs without an agent            | ⚙️     | `scripted`    |

Use the skill's [interactivity mode](./teach-interactive.md) for agent steps.
Use `interactive` if the agent may ask about requirements or seek a decision,
even when a complete request would let it finish without asking. A limited
exception for locating or accessing an artifact still counts as `agentic`.

Use `scripted` for an independent script step. If the agent calls a helper
script as part of its own work, keep the agent's marker for that step.

Add the following class definitions to the Mermaid flowchart. A dashed border
shows where a person takes part in the workflow.

```plaintext
classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

In this example, an agent writes code and a script runs the tests. A failed
test or an issue found during the interactive review sends the work back to
the agent. A person approves the release after the review passes.

```mermaid
flowchart LR
  code["🤖<br/>Write code"]:::agentic
  test["⚙️<br/>Run tests"]:::scripted
  review["🤖🧑<br/>Review findings"]:::interactive
  approve["🧑<br/>Approve release"]:::anthropic

  code ==> test
  test == pass ==> review
  review == pass ==> approve
  test -- fail --> code
  review -- fail --> code

  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```
