# Skill workflow diagrams

Use these conventions when adding or editing a Mermaid workflow in a README
or skill index. Keep the collection's existing notation if it defines its own.

Read each skill's README to determine whether the agent may pause for input.
Check both the marker and the class whenever a skill changes mode.

| Step | Marker | Mermaid class |
| --- | --- | --- |
| Agent runs unattended | 🤖 | `agentic` |
| Agent may pause for user input | 🤖🧑 | `anthropic` |
| Human works alone | 🧑 | `anthropic` |
| Script runs without an agent | ⚙️ | `scripted` |

For example, an interactive review node looks like
`review["🤖🧑<br/>Review findings"]:::anthropic`.

Include these class definitions inside the flowchart. The dashed border
identifies steps that involve a person.

```plaintext
classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:2px
classDef anthropic fill:#fff3cd,stroke:#856404,color:#856404,stroke-width:1px,stroke-dasharray:2 3
```
