# Create skill

Use **`create-skill`** to turn a repeatable task into an agent skill or revise
one you already use. Describe when the skill should run, what it should
produce, and where it should stop. An example request and the result you
expect are a useful starting point.

## Interactivity

This skill is interactive. The agent asks about missing requirements or an
unclear destination. If it can't identify a project, it asks before writing
to `$HOME/.agents/skills/`.

## How to invoke

> Create a skill that converts PDF tables to CSV. Ask me which pages to
> extract if I don't specify a range.

> Turn the release checklist we just used into a skill for this project.
> Stop before publishing.

> Review the deploy skill for clarity. Update its instructions and README
> in place.

## Outcomes

The agent creates or updates a skill directory with
[instructions](./assets/create-skill-template/skill-name/SKILL.md),
a [README](./assets/create-skill-template/skill-name/README.md), and any
scripts, references, or assets the skill needs. It updates existing skill
indexes where applicable.

For a new skill, the agent follows the project's directory conventions.
If there are none, it uses `.agents/skills/<skill-name>/` in the project root.
An existing skill keeps its name and location.

The agent checks the result with the
[bundled validator](./scripts/create-skill-validate.sh). The validator always
runs local checks and also runs the canonical Agent Skills checks when
`skills-ref` is installed.

## Recommended models

A mid-tier model can adapt a well-defined checklist or revise an existing
skill. Choose a stronger reasoning model when the agent needs to infer the
workflow from examples or reconcile competing requirements.

## Related skills

- [**`reflect`**](../reflect/) helps identify lessons from a session. If a
  lesson describes a repeatable task, it may be worth turning into a skill.
