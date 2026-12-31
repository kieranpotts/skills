# [Skill name]

<!-- This is a template for a skill readme. The rendered text is placeholder
content — replace it, but keep the headings. Remove all authoring comments.
Save the file as `README.md`. -->

Use this skill to check Markdown files against your project's writing guide.
The agent reports violations and leaves the files unchanged.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to abort and return an error message. This makes the skill suitable
for using in unattended workflows.

The agent's response starts with `Status: complete` or `Status: aborted`.

<!-- OR: -->

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.

## Output

<!-- Keep one of these. If the skill writes in more than one way, choose the one
that suits its main outcome, and describe the others in the same paragraph. -->

**📚 Store** — The agent writes a report to the project's reports directory, and
leaves it uncommitted.

<!-- OR: -->

**🔧 In place** — The agent edits the files you name, and leaves the changes
uncommitted.

<!-- OR: -->

**📄 Temporary file** — The agent writes a report to the system's temporary
directory, unless you name another path. It gives you the path.

## How to invoke

> Review README.md and CONTRIBUTING.md against our Markdown conventions.

> Review the Markdown files under docs/ and save the report in reports/.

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
