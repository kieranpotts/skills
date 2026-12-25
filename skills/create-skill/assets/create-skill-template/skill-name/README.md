# Skill name

Explain what the skill does, when someone would use it, and where it stops.
If the skill launches subagents, explain why and what extra work they do.

## Interactivity

State whether the skill is interactive. List any questions the agent may
ask. For a non-interactive skill, explain what happens when a required
input is missing or an action needs approval.

## How to invoke

Give realistic requests that demonstrate the task and its optional inputs.

> Review the Markdown files I changed against our documentation conventions.

> Review the files in docs/ and save the report in the project's reports
> directory.

## Outcomes

Describe what a successful run creates or changes and where to find the
result. If another tool reads the report, include any required opening line.

## Examples

Optional. Show a typical input alongside the output a user can expect.

## Recommended models

Recommend a class of model and explain what makes it a good fit.

## Suggested workflows

Optional. Explain where the skill fits in a wider process. If a diagram helps,
adapt the steps, markers, and classes to the actual workflow.

```mermaid
flowchart LR
  build["⚙️<br/>Build docs"]:::scripted
  check["🤖<br/>Check links"]:::agentic
  review["🤖🧑<br/>Review findings"]:::interactive

  build ==> check ==> review

  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

Optional. Link to related skills and explain when a reader might use each.

## References

Optional. Link to relevant standards, tool documentation, or other sources
for readers who want more detail.
