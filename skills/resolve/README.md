# Resolve

Use the **`resolve`** skill to address outstanding review comments on a pull
request.

The agent assumes each open thread calls for a change. It makes and verifies
the requested changes, then explains any comments it couldn't address.

The agent pushes new commits, replies to the threads it addressed, and marks
them as resolved. The pull request stays open for review.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.

## How to invoke

> Action the review comments.

> Address the feedback on this PR.

> Resolve the open review threads on #482.

## Recommended models

A mid-tier coding model is sufficient for this task, since each comment names
the change it wants. Escalate to a frontier model where the review comments are
ambiguous, or where the fixes interact with each other.

## Suggested workflows

Run this after a review has been left and curated, and before the change goes
back for re-review or integration. Do not run it against a review that has not
been curated: the skill implements everything left open, so an un-triaged
review will be implemented in full.

```mermaid
flowchart LR
  %% Node labels and classes.
  review["🤖<br/>review"]:::agentic
  resolve["🤖<br/>resolve"]:::agentic
  integrate["⚙️<br/>integrate"]:::scripted

  %% Main workflow sequence.
  review ==> resolve
  resolve ==> integrate

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`review`**](../review/) — Use this skill to leave comments on a PR, which
  the **`resolve`** skill subsequently acts on.
