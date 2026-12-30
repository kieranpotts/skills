# Resolve

Use the **`resolve`** skill to address outstanding review comments on a pull
request.

The agent treats every open request as work to do. It makes and verifies
the changes, then explains why it left any threads open.

The agent pushes new commits, replies to the threads it addressed, and marks
them as resolved. The pull request stays open for review.

## Interactivity

**🤖 Non-interactive** — The agent acts on open threads without asking which
changes you want. If two requests conflict, it leaves both threads open and
reports the conflict.

## How to invoke

> Action the review comments.

> Address the feedback on this PR.

> Resolve the open review threads on #482.

## Recommended models

A mid-tier coding model works well for independent fixes. Choose a stronger
coding model when changes interact. Clarify ambiguous comments before running
the skill.

## Suggested workflows

Leave open only the requests you want implemented. Review the changes again
after the agent pushes them and before you integrate them.

```mermaid
flowchart LR
  %% Node labels and classes.
  review["🤖<br/>review"]:::agentic
  curate["🧑<br/>Select PR threads to address"]:::anthropic
  resolve["🤖<br/>resolve"]:::agentic
  integrate["⚙️<br/>integrate"]:::scripted

  %% Main workflow sequence.
  review -- changes requested --> curate
  curate ==> resolve
  resolve ==> review
  review == approved ==> integrate

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`review`**](../review/) — Check the revised change against the
  specification and project standards.
