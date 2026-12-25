# Teach

Use the **`teach`** skill to teach an agent a new workflow or improve how it
follows an existing one. The agent writes or revises the instructions that
future sessions will use.

Describe when the skill should run, what it should produce, and when it should
stop or ask for help. An example request and the result you expect can be
enough to get started.

## Interactivity

This skill is interactive. The agent asks about missing requirements or an
ambiguous destination. You can use it to write a skill that runs unattended.

For a new skill, the agent follows your project's directory conventions,
defaulting to `.agents/skills/` at the project root. If it can't identify a
project, it asks before creating the skill in `$HOME/.agents/skills/`. For a
revision, it edits the existing source in place.

## How to invoke

> Create a skill that reviews Markdown files against our writing guide.
> Ask which files to check if the request leaves that unclear. Report
> violations and leave the files unchanged.

> Turn the release checklist we just used into an unattended skill. Draft
> release notes from the changes and stop before publishing.

> Review the deploy skill. Update its instructions, readme, and examples
> in place so they all explain what happens if a health check fails.

## Outcomes

The agent creates or updates a skill directory containing
[`SKILL.md`](./assets/teach-template/skill-name/SKILL.template.md) for agents
and a [readme](./assets/teach-template/skill-name/README.md) for people.
It includes any scripts, references, or assets the skill needs and updates
existing project indexes that list skills.

If the whole workflow can run as a script without judgment, the agent explains
why and stops before writing files.

The agent walks through an example and a failure case, then runs the
[bundled validator](./scripts/teach-validate.sh). It reports the files it
changed, the checks it ran, and any warnings or skipped checks.

> [!TIP]
> Install `skills-ref` with `pipx install skills-ref` to include the canonical
> Agent Skills checks. The bundled checks run either way.

## Recommended models

A mid-tier model can adapt a well-defined checklist or revise an existing
skill. Choose a stronger reasoning model when the agent needs to infer a
workflow from examples or reconcile competing requirements.

## Related skills

- [**`reflect`**](../reflect/) helps identify lessons from an agent session. If
  a lesson describes a repeatable task, you can turn it into a skill.
