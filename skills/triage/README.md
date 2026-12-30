# Triage

Use the **`triage`** skill to checks whether a reported bug is reproducible, or
a feature request well specified. The agent will recommend how best to classify
the issue.

The agent takes a single issue from the project's tracker, reads the whole
thread, explores the code it touches, and tries to reproduce any reported bug.
It then proposes a category label and a state label, drawn from the vocabulary
the project actually uses, and — once the maintainer agrees — posts the
accompanying comment and applies the labels.

The agent's role is to _recommend_ a classification. The maintainer must
_decide_ before anyone assigns the issue to a person or an agent. The
agent stops at classification. It writes neither the fix nor the specification
for it.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This interactive skill requires a maintainer's participation.

The agent pauses for a human decision at the point of classification, and
prompts for anything it cannot discover on its own: which issue to work on,
which tracker the project uses, what its label vocabulary is, and where the
project records ideas it has rejected. -->

## How to invoke

> Triage this issue.

> Work the incoming issue queue.

> Prep this issue for an agent.

Name the issue in the prompt — a URL, or an ID like `#42` — to skip the
queue-selection step. Name the target state ("this one's a wontfix") to
steer the recommendation, though the agent will still say so if it disagrees.

<!-- ## Outcomes

Once the maintainer confirms, the target issue is changed in the following
ways.

- It carries exactly one category label and one state label.

- It has a new comment, marked as AI-generated: an agent brief, triage notes,
  or a closing explanation.

- If it's closed as out-of-scope, its rationale is added to the project's
  record of rejected ideas.

No other issue is changed, except any split out of the target. No code is
changed. -->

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

- [**`code`**](../code/) — Picks up the agent brief this skill produces, and
  drives the build loop from it.

## References

- This skill is adapted from Matt Pocock's `triage` skill. See
  <https://github.com/mattpocock/skills/blob/main/skills/engineering/triage/SKILL.md>.
