# Teach

Use the **`teach`** skill to teach an agent a new workflow or improve how it
follows an existing one. The agent writes or revises the instructions in a
`SKILL.md` file that future agent sessions can reuse.

Describe when the skill should run, what it should produce, and when it should
stop or ask for help. Depending on the capability of the model you're using, an
example request and the result you expect can often be enough to get started.

This only installs or revises skills compatible with the Agent Skills standard.
It uses `.agents/skills/<skill-name>/` at the root of the project identified
from the current working directory, unless you name another project that exists
elsewhere on the local filesystem. Alternatively you can prompt to install
the skill globally — it will be put in your home directory, at
`$HOME/.agents/skills/<skill-name>/`.

## Interactivity

This workflow is interactive. The agent asks about missing requirements or
anything ambiguous.

## How to invoke

> Create a skill that reviews Markdown files against our writing guide.
> Ask which files to check if the request leaves that unclear. Report
> violations and leave the files unchanged.

> Turn the release checklist we just used into an unattended skill. Draft
> release notes from the changes and stop before publishing.

> Review the deploy skill. Update its instructions, readme, and examples
> in place so they all explain what happens if a health check fails.

## Outcomes

The agent creates or updates a skill directory containing `SKILL.md` for agents
and a `README.md` for humans. It includes any scripts, references, and assets
an agent would need to follow the skill.

If the whole workflow can run as a deterministic script, the agent will stop
and explain why that may be a better option than creating a new agent skill.

The agent walks through an example and a failure case, then runs the
built-in validator against the new or updated skill. It reports the files it
changed, the checks it ran, and any warnings or skipped checks.

> [!TIP]
> Install `skills-ref` with `pipx install skills-ref` to include the canonical
> Agent Skills checks.

## Recommended models

A mid-tier model can adapt a well-defined checklist or make simple changes to
an existing skill. Choose a stronger reasoning model when the agent needs to
infer a workflow from examples or to reconcile competing requirements.

## Related skills

- [**`reflect`**](../reflect/) helps identify lessons from an agent session. If
  a lesson describes a repeatable task, you can turn it into a skill.
