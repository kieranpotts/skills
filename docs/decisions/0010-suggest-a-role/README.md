# Suggest a role in each skill's front-matter

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2027-01-01
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

Under [decision 0001](../0001-no-personas/README.md), skills don't assign
personas. Personas belong to agents, which are defined outside this collection.

But most skills suit one kind of agent. A review suits an agent that is set up
as a code reviewer, with a strong reasoning model. Today, the user has to know
this and set up the agent before loading the skill.

An agent harness could be configured to automatically select an appropriate
model and thinking level for the loaded skill, if the skill gave direction as
to which models and thinking levels would be appropriate.

The Agent Skills specification has no field for this. Its reference validator,
`skills-ref`, rejects top-level fields that it doesn't know. But the
specification allows any keys under its `metadata` field.

## Decision

I will let a skill suggest a role by name, in an optional `role` key under
`metadata` in its front-matter.

```yaml
metadata:
  role: code-reviewer
```

The key is only a hint. It names a role, but doesn't define it. Each agent
decides what the role means, if anything. A skill's instructions must not depend
on it, so skills work in the same way in agents that ignore it.

Separately, the author has implemented a `role-switcher` extension for the Pi
coding agent, which does precisely this. The values such as "code-reviewer" map
directly to role configurations bundled with that extension. The user sets the
recommended model and thinking level in the role configuration.

## Consequences

Agents that support the key can set themselves up for each task. Personas don't
accumulate, because a new role replaces the last one.

The skills still conform to the specification, and pass `skills-ref` unchanged.

The names are only a convention. Nothing checks that a role exists. Another tool
could give `metadata.role` a different meaning.

## Alternatives

**Use a top-level `x-role` key.** This is slightly easier to read and write. But
the specification doesn't allow it, so a strict agent could refuse to load the
skills. Checks my `skills-ref` would fail.

**Name a model instead of a role.** Model names go out of date quickly, and
depend on which providers the user has. The concept of roles introduces an
abstraction layer between skills and the models that run them.
