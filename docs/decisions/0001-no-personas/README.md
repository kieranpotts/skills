# No personas in skills

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-30
- **Decision date** — 2026-12-30
- **PR** — N/A

## Status

ACCEPTED

## Context

A common prompting technique is to open with a persona, such as "You are a
skeptical staff engineer". The question is whether each skill in this collection
should assign a persona.

No skill assigns a persona today, but no rule prevents it. Each skill opens with
a direct instruction. Some skills use rules to specify how the agent
should behave. For example, `discover` tells the agent to push back rather than
agree, and `review` tells it not to edit the code because a reviewer who starts
editing loses their independence.

Three constraints bear on the choice.

- Skills are meant to produce consistent output across mainstream models.

- Skills are independent, but users combine them. Several skills can load into
  the same session, and nothing unloads one when the next begins.

- Skills should be token-efficient.

Published evidence does not make a strong case for personas. Zheng et al. (2024)
tested 162 roles on 2,410 factual questions and found no improvement over having
no persona. Basil et al. (2025) found no consistent benefit from expert personas
on graduate-level multiple-choice questions. Hu et al. (2026) reported that
personas can steer tone and improve alignment with human preferences on
generative tasks but can reduce accuracy.

## Decision

I will not assign personas in skills. A `SKILL.md` file tells the agent what to
do, not who to be.

When a task calls for a particular stance, I will express it as a set of rules
and explain each one. A stance covers what the agent should question, whose
interests it represents, and what it should resist doing.

- ❌ "You are a skeptical staff engineer."
- ✅ "You MUST push back rather than agree, because the user's answers may rest
  on untested assumptions."

Not every skill needs a stance. It matters most in skills that judge work, such
as `review` and `audit`, and in skills that interview the user, such as
`discover` and `probe`. Mechanical skills such as `commit` can do without one.

The `teach` skill, which governs how skills are written, now includes two
new rules that reflect this decision.

This decision covers skills only. Agent and subagent definitions, which are
maintained outside this collection, may still use personas. An agent's identity
lasts for its whole context, so it does not conflict with the skills it loads.

## Consequences

Expected behavior is explicit, so authors can review it and users can check
whether an agent followed it. Skills can be combined in one session without
competing identities. An agent with its own persona can load any skill.

Authors have to work out which behaviors they want, which takes more thought
than naming a role. Rules with reasons can also take more words than a one-line
persona. Personas might improve the tone of conversational skills.

The validator does not check for personas, so authors and reviewers must
enforce the rules.

## Alternatives

**A distinct persona for every skill.** This would give each skill a
recognizable character. But each model would interpret the persona in its own
way, and personas would accumulate as skills load into the same session. It
would also mean writing and maintaining 27 personas, many of them for mechanical
tasks that gain nothing from one.

**Personas only for skills that judge or converse.** These are the skills where
attitude matters most. But they are also the ones most likely to run in the same
session as the work they judge, where a lingering or conflicting persona does
the most harm. Rules can set the same attitude more precisely.

**One shared persona for the whole collection.** This avoids conflicts between
skills, but every skill would repeat the same text. The shared persona could
also conflict with the agent's own persona. Behavior that applies to all
tasks belongs in the agent's own configuration.

**No rule, leaving the choice to each author.** This is the status quo. It has
worked so far, but nothing would stop personas from being added one skill at a
time.

## References

- Basil et al. (2025),
  [_Playing Pretend: Expert Personas Don't Improve Factual Accuracy_](https://arxiv.org/abs/2512.05858),
  Prompting Science Report 4.

- Hu, Rostami, and Thomason (2026),
  [_Expert Personas Improve LLM Alignment but Damage Accuracy_](https://arxiv.org/abs/2603.18507),
  arXiv preprint.

- Zheng et al. (2024),
  [_When "A Helpful Assistant" Is Not Really Helpful_](https://aclanthology.org/2024.findings-emnlp.888/),
  Findings of EMNLP 2024.
