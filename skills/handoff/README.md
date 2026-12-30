# Handoff

Use the **`handoff`** skill to summarize an agent session, so the next agent can
pick up the remaining tasks.

The agent writes one temporary handoff document covering completed work,
outstanding items, the state of the codebase, suggested next steps, and
potential pitfalls. Durable artifacts — specifications, designs, plans,
issues, commits — are referenced rather than copied, so the handoff cannot
drift from them. Anything that turns out to be durable is promoted into the
project's own artifacts instead.

The agent writes the document outside the project tree, by default in the
operating system's temporary directory. The document is disposable and should
never be committed. The agent reports its absolute path and stops there.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively. It never blocks for user input, so it is safe
in away-from-keyboard and unattended workflows. If it cannot determine what it
needs, it stops with an error rather than asking. -->

## How to invoke

> Hand this off to the next session.

> Write up where we've got to.

> I'm going to bed now, see you tomorrow.

An optional argument scopes the handoff to what the next session will work on,
eg. "hand off — next session continues with the API integration". Without one,
the handoff covers the full state of the current work.

<!-- ## Outcomes

The skill writes one handoff document outside the project tree, in the OS temp
directory by default. Durable artifacts are referenced, not copied. No file in
the project is changed.

The agent's report gives the document's absolute path. -->

## Recommended models

A mid-tier model is sufficient. The task is summarization over context the
agent already holds, not open-ended analysis.

## Related skills

- [**`reflect`**](../reflect/) — Companion skill that distills durable lessons
  from an agent session, while this skill persists task state for the next one.

## References

- This skill is adapted from Matt Pocock's `handoff` skill. See
  <https://github.com/mattpocock/skills/blob/main/skills/productivity/handoff/SKILL.md>.
