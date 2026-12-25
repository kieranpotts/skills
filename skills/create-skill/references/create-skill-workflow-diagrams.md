# Skill workflow diagrams

When documenting an agentic workflow in a readme or other user guide, use the
markers and Mermaid classes below to show who or what performs each step.

| Operation                               | Marker | Mermaid class |
| --------------------------------------- | ------ | ------------- |
| Agent runs unattended                   | 🤖     | `agentic`     |
| Agent works interactively with the user | 🤖🧑   | `interactive` |
| Human works alone                       | 🧑     | `anthropic`   |
| Script runs without an agent            | ⚙️     | `scripted`    |

Mark a workflow step as "interactive" only if the skill _requires_ the user to
take part, for example by answering interview questions or approving a change.
Mark a step as "agentic" if the agent runs unattended and only asks for
information it can't find in the conversation or environment.

Add the following class definitions to the Mermaid flowchart. A dashed border
shows where a person takes part in the workflow.

```plaintext
classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

Example:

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
