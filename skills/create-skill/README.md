# Create skill

Use the **`create-skill`** skill to turn a repeatable task into an agent skill,
or to improve a skill you already use.

Describe when the agent should use the skill, what output it should product,
and under which conditions it should stop or prompt the user.

## Interactivity

This skill is interactive. The agent asks about missing requirements. If it
can't identify a target project in which to install the new skill, it will
assume the target is `$HOME/.agents/skills/` — but it will prompt for your
confirmation before writing to your home directory.

## How to invoke

> Create a skill that converts PDF tables to CSV. Ask me which pages to
> extract if I don't specify a range.

> Turn the release checklist we just used into a skill for this project.
> Stop before publishing.

> Review the deploy skill for clarity. Update its instructions and readme
> in place.

## Outcomes

The agent creates or updates a skill directory with `README.md` and `SKILL.md`
files, plus any scripts, references, or assets a future agent may need to follow
the skill.

The agent checks the new or updated with the built-in validator. In addition, if
the `skills-ref` program is installed locally, it will be run to validate the
skill against the canonical Agent Skills checks.

> [!TIP]
> Run `pipx install skills-ref` to install the validator, then run
> `skills-ref --help` to check that it's on your `PATH`.

## Recommended models

A mid-tier model can adapt a well-defined checklist to a new skill, or make
mechanical changes to an existing skill. Choose a stronger reasoning model when
the agent needs to infer the workflow from examples, or reconcile competing
requirements.

## Related skills

- [**`reflect`**](../reflect/) helps identify lessons from an agent session. If
  a lesson describes a repeatable task, it may be worth turning that into a
  reusable agent skill.
