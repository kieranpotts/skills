# Research

Use the **`research`** skill to gather external sources on a topic, and produce
a cited research report.

The agent frames the topic as specific, answerable questions. It checks the
project's documentation and memory first, then finds and retrieves
authoritative external sources to fill any gaps. It writes a report that opens
with a direct answer, cites and dates every claim the decision rests on, keeps
sourced fact visibly separate from its own inference, and lists what it could
not settle.

Use this skill when a decision is blocked on missing knowledge — how a library
behaves, what a protocol mandates, what a regulation requires, whether an
approach is still current.

The skill is discovery and synthesis only. The agent produces a report and
stops. It does not change code, configuration, or project documentation, and
it does not file the findings into a design document or decision record — it
names where they should go and leaves that step to the caller.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively, using only its inputs and the workspace to
identify the research question. If the question is unclear, it stops with an
error. This makes the skill suitable for unattended workflows, including
continuous integration. -->

## How to invoke

> Research X.

> Look into X.

> Find out how X works.

> What are the options for X?

Name the decision the research unblocks, if you know it — the agent uses it to
set the depth of the research and the point at which it stops. Name a
destination for the report if you want it saved and the project has no
convention for one.

<!-- ## Outcomes

The skill writes one research report to the resolved report store, or returns it
in the conversation if there is none. It opens with a direct answer, cites and
dates its sources, and lists what it could not settle. Code, configuration, and
project documentation are unchanged. -->

## Recommended models

A frontier reasoning model with strong long-context handling. The task calls
for judging source quality, reconciling sources that disagree, and holding a
lot of retrieved material in context while synthesizing it — none of which a
small model does reliably.

## Related skills

- [**`spike`**](../spike/) — Answers a question with throwaway code, where
  external sources alone cannot settle it. Reach for a spike when the
  uncertainty is about how something behaves in this codebase rather than
  what the documentation says.

- [**`design`**](../design/) — Consumes research reports as evidence when
  weighing architectural trade-offs. Research supplies the facts. Design
  makes the call.

- [**`decide`**](../decide/) — Records the decision a piece of research
  unblocks. Run research first, then hand its report to the decision record
  as supporting evidence.
