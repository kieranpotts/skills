# Triage

Use the **`triage`** skill to assess a bug report or feature request before
assigning it for work.

For a bug report, the agent tries to reproduce the problem. For a feature
request, it checks whether the proposed behavior is clear. It then recommends
how to classify the issue.

With the maintainer's approval, the agent labels the issue and posts a comment
explaining the decision.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.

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

Run this on incoming issues, in batches, rather than on every filing as it
arrives. Triage is cheapest when the maintainer is already in the queue.

```mermaid
flowchart LR
  %% Node labels and classes.
  triage["🤖🧑<br/>triage"]:::interactive
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  triage ==> code

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`code`**](../code/) — Use this skill to pick up triaged work.
