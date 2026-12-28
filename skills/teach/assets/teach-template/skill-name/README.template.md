# [Skill name]

<!-- This is a template for a skill readme. The rendered text is placeholder
content — replace it, but keep the headings. Remove all authoring comments.
Save the file as `README.md`. -->

Use this skill to check Markdown files against your project's writing guide.
The agent reports violations and leaves the files unchanged.

## Interactivity

This skill is interactive. The agent asks which project, files, or conventions
to use if it can't work them out from your request and the project.

<!-- For a non-interactive skill, explain when the agent stops and what it
reports. Mention any exception for locating or accessing artifacts. -->

## How to invoke

> Review README.md and CONTRIBUTING.md against our Markdown conventions.

> Review the Markdown files under docs/ and save the report in reports/.

## Outcomes

You get a result for each file, with a suggested fix for each violation. If
the agent can't read a file, it marks the file as unchecked and explains why.

The agent saves the report in the directory you specify and gives you its
path. If you omit the destination, it uses your project's existing reports
directory or returns the report in the conversation.

## Examples

<!-- Optional. Pair a representative input with its expected output. -->

If your writing guide requires a title and `notes.md` is empty, the report
flags the missing title and suggests adding a level 1 heading.

## Recommended models

A mid-tier model can apply a short, explicit guide. Choose a stronger reasoning
model if the guide contains exceptions that depend on the intended audience.

## Suggested workflows

<!-- Optional. Adapt the steps, markers, and classes to the actual workflow. -->

Run the link checker first. Then review the Markdown with the agent and
decide which suggestions to apply yourself.

```mermaid
flowchart LR
  check["⚙️<br/>Check links"]:::scripted
  review["🤖🧑<br/>Review Markdown"]:::interactive
  decide["🧑<br/>Choose fixes"]:::anthropic

  check ==> review ==> decide

  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

<!-- Optional. Link to related skills and explain when to use each. -->

## References

<!-- Optional. Link to further reading for people who use the skill. -->
