# Reflect

Use the **`reflect`** skill to capture lessons from an agent session for future
work.

The agent reviews the conversation for corrections, preferences, and project
decisions that would help it work with you again. It asks you which lessons to
keep.

## Interactivity

**🤖🧑 Interactive** — The agent shows you one proposed lesson at a time,
including the wording and where it would be saved. It waits for your decision on
each one and saves only the lessons you approve.

## Output

**📚 Store** — The agent saves approved lessons in its own memory, or in the
project's guidelines for contributors, such as `AGENTS.md`. It leaves its
changes uncommitted.

## How to invoke

> Reflect on this session.

> What should you remember from this?

> Save the lessons from our work today.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

A mid-tier model is sufficient. The judgment calls — is this lesson durable,
is it already captured, is it a memory or a repository convention — are
well-bounded, and the user reviews every proposal before it lands.

## Suggested workflows

Best run at the end of a working session, once the shape of the work is
settled and any corrections have played out. Running it mid-task tends to
capture provisional decisions that later get reversed.

```mermaid
flowchart LR
  %% Node labels and classes.
  code["🤖<br/>code"]:::agentic
  reflect["🤖🧑<br/>reflect"]:::interactive
  handoff["🤖<br/>handoff"]:::agentic

  %% Main workflow sequence.
  code == lessons to capture ==> reflect
  reflect == work remaining ==> handoff
  code -- unfinished work, no lessons --> handoff

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

It pairs naturally with, but is independent of, whatever step persists task
state for the next session. Reflection is about lessons; task state is a
separate concern.

Do not run it on every session by reflex. Most sessions teach nothing durable,
and an empty result is the correct outcome.

## Related skills

- [**`handoff`**](../handoff/) — This is a companion skill for persisting task
  state between discrete agent sessions. Where **`reflect`** records what was
  learnt from a session, **`handoff`** records where the work got to.
