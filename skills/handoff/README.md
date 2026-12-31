# Handoff

Use the **`handoff`** skill to help another agent pick up unfinished work in a
new session.

The agent summarizes what you've completed, what remains to be done, and where
to start. It links to relevant project files and highlights potential pitfalls.

The agent writes a temporary handoff document outside the project, leaves it
uncommitted, and gives you its path.

## Interactivity

**🤖 Non-interactive** — The agent uses the current conversation. If there's no
substantive work to hand over and you haven't named a topic, it says so and
skips the file.

The agent's response starts with `Status: complete` or `Status: aborted`.

## How to invoke

> Hand this off to the next session.

> Write up where we've got to.

> I'm going to bed now, see you tomorrow.

An optional argument scopes the handoff to what the next session will work on,
eg. "hand off — next session continues with the API integration". Without one,
the handoff covers the full state of the current work.

The agent mentions the branch and recent commits only if they came up in the
session. If they matter to the next session, include them in your request.

## Recommended models

A mid-tier model is sufficient. The task is summarization over context the
agent already holds, not open-ended analysis.

## Suggested workflows

If you pause a coding task, commit your work, then run **`handoff`** before
closing the session. Give the next agent the path to the handoff document and
ask it to resume the work.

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

## References

- [**💡 Product Ideas**][kieranpotts-ideas] — A reference repository for how to
  store the product requirements that a handoff can point to.

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to organize the specifications that a handoff
  can link to.

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  maintain the architectural views relevant to the next session.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to preserve the reasoning behind decisions referenced in a handoff.

- [**🗺️ Delivery Plans**][kieranpotts-plans] — A reference repository for how to
  organize the completed and outstanding steps that a handoff identifies.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-design]: https://github.com/kieranpotts/design
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-plans]: https://github.com/kieranpotts/plans
