# Teach

Use the **`teach`** skill to teach an agent a new workflow or improve how it
follows an existing one. The agent writes or revises the instructions in a
`SKILL.md` file that future agent sessions can reuse.

Describe when the skill should run, what it should produce, and when it should
stop or ask for help. Depending on the capability of the model you're using, an
example request and the result you expect can often be enough to get started.

This skill only creates or revises skills compatible with the Agent Skills
standard. It writes to `.agents/skills/<skill-name>/` at the root of the project
containing the current working directory, unless you name another local project.
Alternatively, ask for a global installation, and the skill will be written to
`$HOME/.agents/skills/<skill-name>/`.

> [!TIP]
> Install `skills-ref` with `pipx install skills-ref` to include the canonical
> Agent Skills checks.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This skill is interactive. The agent asks about missing or ambiguous
requirements, and about conflicts or overlaps with your existing skills. It
waits for your confirmation before installing a skill globally. -->

## How to invoke

> Create a skill that reviews Markdown files against our writing guide.
> Ask which files to check if the request leaves that unclear. Report
> violations and leave the files unchanged.

> Turn the release checklist we just used into an unattended skill. Draft
> release notes from the changes and stop before publishing.

> Review the deploy skill. Update its instructions, readme, and examples
> in place so they all explain what happens if a health check fails.

<!-- ## Outcomes

The agent creates or updates a skill directory containing `SKILL.md` for agents
and a `README.md` for humans. It includes any scripts, references, and assets
an agent would need to follow the skill. It also updates any indexes or
manifests in the project that list its skills.

The agent may try out an example and a failure case. It then runs the bundled
validator against the new or updated skill. It reports the files it
changed, the checks it ran, and any warnings or skipped checks. -->

## Recommended models

A mid-tier model can adapt a well-defined checklist or make simple changes to
an existing skill. Choose a stronger reasoning model when the agent needs to
infer a workflow from examples or reconcile competing requirements.

## Suggested workflows

If **`reflect`** identifies a task you expect to repeat, use **`teach`** to
capture the steps in a skill. Try the skill in a fresh session and refine the
instructions if the result differs from what you expected.

```mermaid
flowchart LR
  %% Node labels and classes.
  reflect["🤖🧑<br/>reflect"]:::interactive
  teach["🤖🧑<br/>teach"]:::interactive
  trial["🧑<br/>Try the skill"]:::anthropic

  %% Main workflow sequence.
  reflect == repeatable task ==> teach
  teach ==> trial
  trial -- unexpected result --> teach

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`reflect`**](../reflect/) helps identify lessons from an agent session. If
  a lesson describes a repeatable task, you can turn it into a skill.
