# Teach

Use the **`teach`** skill to create or revise a reusable agent skill.

You describe when the agent should follow the workflow, what it should produce,
and when it should abort or ask for help. The agent turns that guidance into
instructions it can follow in future sessions.

The agent validates the skill before it finishes.

## Interactivity

**🤖🧑 Interactive** — Name the skill explicitly. The agent asks for any missing
details about the workflow or when to use it. If an existing skill overlaps
significantly, it asks you to clarify the scope before proceeding.

## Output

**🔧 In place** — The agent creates or edits the skill's directory in your
project, or in your home directory for a global skill. It also updates any index
that lists the project's skills. It leaves its changes uncommitted.

## How to invoke

> Create a `check-prose` skill that reviews Markdown files against our writing
> guide. Ask which files to check if the request leaves that unclear.
> Report violations and leave the files unchanged.

> Turn the release checklist we just used into an unattended `draft-notes`
> skill. Draft release notes from the changes and end before publishing.

> Review the deploy skill. Update its instructions, readme, and examples
> in place so they all explain what happens if a health check fails.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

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

- [**`reflect`**](../reflect/) — Use this skill to identify lessons learnt from
  an agent session. If a lesson describes a repeatable task, you can turn it
  into a reusable skill using **`teach`**.
