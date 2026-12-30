# Resolve

Use the **`resolve`** skill to address open review comments on a pull request,
and mark them as resolved when done.

For each open thread, the agent implements the requested change and verifies it
with a test. It commits the fixes separately from the changes under review and
pushes the branch for another review. It then replies to each thread with what
changed and where, and marks the thread resolved.

It assumes the review has already been curated, such that every comment still
open requires a resolution. Comments that need no action are assumed to have
been resolved already by the author.

If the agent cannot address a comment, it leaves the thread open and explains
why in its report. The skill stops at that point — it does not merge, close, or
otherwise advance the pull request.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
The agent runs non-interactively. It never blocks for user input, so it is
suitable for away-from-keyboard and CI workflows. Where it cannot determine the
pull request, the review host, or the base commit, it stops with an error
instead of asking. -->

## How to invoke

> Action the review comments.

> Address the feedback on this PR.

> Resolve the open review threads on #482.
<!--
## Outcomes

The target pull request is changed in the following ways.

- Each open review comment is addressed in new commits, separate from those
  under review, and the branch is pushed.

- Each addressed thread gets a reply naming what changed and where, and is
  marked resolved.

The pull request is left open, in review. -->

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

- [**`review`**](../review/) — Leaves the comments that this skill then actions.
  Curate its output before running this skill, since every comment left open
  gets implemented.
