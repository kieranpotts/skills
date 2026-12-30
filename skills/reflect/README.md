# Reflect

Use the **`reflect`** skill to identify lessons from an agent session. Capture
those learnings for future agent sessions.

The agent scans the conversation for four signals — corrections, quietly
accepted non-obvious choices, revealed preferences, and project decisions that
are not in version control. It discards anything evident from the code,
standard best practices, and one-off details. Each surviving candidate is
classified by type, which decides where it goes —
agent-private memory for working-style and project context, the project's
committed convention file for codebase rules other contributors need to see.
Nothing is written until the user approves it.

The skill captures _working-style_ continuity, ie. how to collaborate well with
this user on this project. It does not record where a task got to.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This skill is interactive. The agent proposes each candidate lesson individually
— a summary, the proposed type and destination, and a draft of the entry — and
waits for your approval before saving it. It may also prompt to
establish where memory and the project's convention file live. It is therefore
not suitable for unattended or CI use. -->

## How to invoke

> Reflect on this session.

> What should you remember from this?

> Save the lessons from our work today.

<!-- ## Outcomes

The skill persists the lessons the user approved, and no others.

- Working-style and project-context lessons go to the agent's memory store,
  linked from its index.

- Codebase rules that other contributors need go to the project's convention
  file, eg. `AGENTS.md`.

The agent's report gives the number of candidates proposed and persisted, and
the paths of new and updated entries. -->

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

- [**`handoff`**](../handoff/) — Companion skill for persisting task state
  between discrete agent sessions. Where **`reflect`** records what was learned,
  **`handoff`** records where the work got to.
