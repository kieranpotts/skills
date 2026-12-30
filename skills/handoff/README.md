# Handoff

Use the **`handoff`** skill to help another agent pick up unfinished work in a
new session.

The agent summarizes what you've completed, what remains to be done, and where
to start. It links to relevant project files and highlights potential pitfalls.

The agent writes a temporary handoff document outside the project and gives you
its path.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Hand this off to the next session.

> Write up where we've got to.

> I'm going to bed now, see you tomorrow.

An optional argument scopes the handoff to what the next session will work on,
eg. "hand off — next session continues with the API integration". Without one,
the handoff covers the full state of the current work.

## Recommended models

A mid-tier model is sufficient. The task is summarization over context the
agent already holds, not open-ended analysis.

## Suggested workflows

If you pause a coding task, run **`handoff`** before closing the session. Give
the next agent the path to the handoff document and ask it to resume the work.

```mermaid
flowchart LR
  %% Node labels and classes.
  code["🤖<br/>code"]:::agentic
  handoff["🤖<br/>handoff"]:::agentic
  share["🧑<br/>Share document path"]:::anthropic

  %% Main workflow sequence.
  code ==> handoff
  handoff ==> share
  share == next session ==> code

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`reflect`**](../reflect/) — This is a companion skill that distills durable
  lessons from an agent session.
