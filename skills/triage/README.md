# Triage

Use the **`triage`** skill to assess a bug report or feature request before
assigning it for work.

For a bug report, the agent tries to reproduce the problem. For a feature
request, it checks whether the proposed behavior is clear. It then recommends
how to classify the issue.

Depending on the decision, the agent may label the issue, post a brief,
request more information, or close the issue with an explanation.

## Interactivity

**🤖🧑 Interactive** — If you don't name an issue, the agent summarizes the
queue and lets you choose one. It recommends a category and state, then waits
for the maintainer's approval before changing labels, posting comments, or
closing the issue.

## How to invoke

> Triage this issue.

> Work the incoming issue queue.

> Prep this issue for an agent.

Name the issue in the prompt — a URL, or an ID like `#42` — to skip the
queue-selection step. Name the target state ("this one's a wontfix") to
steer the recommendation, though the agent will still say so if it disagrees.

## Recommended models

A mid-tier model is sufficient for this task. A frontier model will help with
the more ambiguous bug reports, where reproducing the fault means reasoning
about unfamiliar code from a thin description.

## Suggested workflows

Work through the queue one issue at a time. Pass a well-defined, agent-ready
change to **`code`** or investigate a reproducible bug with **`diagnose`** if
the cause is unclear.

```mermaid
flowchart LR
  %% Node labels and classes.
  triage["🤖🧑<br/>triage"]:::interactive
  code["🤖<br/>code"]:::agentic
  diagnose["🤖<br/>diagnose"]:::agentic

  %% Main workflow sequence.
  triage == agent-ready step ==> code
  triage -- unexplained bug --> diagnose

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`code`**](../code/) — Implement one well-defined change from an agent-ready
  brief.

## References

- [**💡 Product Ideas**][kieranpotts-ideas] — A reference repository for how to
  record rejected feature requests and the reasons for turning them down.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
