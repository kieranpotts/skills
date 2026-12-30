# Refine

Use the **`refine`** skill o revise a requirements specification in response to
feedback from acceptance tests or real-world use of the software.

The agent edits only the _specification_ and leaves the code unchanged. It names
the trigger and the evidence behind it, resolves where the requirements actually
live, classifies the change (correction, addition, removal, reclassification,
threshold adjustment), drafts the edit in the store's own conventions as a
before-and-after, files the rationale, and traces the downstream impact on
design, plans, code, and tests.

If the code fails to meet a correct specification, the task calls for a defect
fix. A new capability needs its own specification.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This skill is interactive. The agent may prompt for the trigger, the evidence
behind it, where the specification lives, and where rationale should be filed
— asking one question at a time. It is not suited to unattended runs, because
a refinement without a human-supplied trigger is guesswork. -->

## How to invoke

> Refine the spec based on this feedback.

> The acceptance criteria are wrong — fix the requirements.

> Update the specification to match what we learned.

Name the failing criterion, the measurement, or the stakeholder report in the
same breath, and the agent has less to ask for.

<!-- ## Outcomes

The skill edits the requirements artifacts in the resolved store, and files a
rationale with each edit. Further gaps noticed along the way are recorded as
follow-up items. Application code and tests are unchanged.

The agent presents each edit as before and after, with a list of the
downstream design decisions, delivery steps, code, and tests it affects. -->

## Recommended models

A mid-tier reasoning model is sufficient for most refinements, which are
localized edits with a clear trigger. Escalate to a frontier model where the
feedback implies a deeper misreading of the requirements, or where the
downstream impact is wide.

## Suggested workflows

Run this after acceptance testing or a round of real use has produced concrete
feedback, and before any implementation work responds to it. Do not run it to
tidy a specification speculatively — with no trigger and no evidence, there is
nothing to refine against.

```mermaid
flowchart LR
  %% Node labels and classes.
  validate["🤖<br/>validate"]:::agentic
  refine["🤖🧑<br/>refine"]:::interactive
  specify["🤖<br/>specify"]:::agentic

  %% Main workflow sequence.
  validate ==> refine
  refine ==> specify

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`validate`**](../validate/) — Reports gaps between the specification and
  what users need, which this skill can then act on.

- [**`test`**](../test/) — Runs the acceptance checks. The specification defects
  it reports are triggers for this skill.

- [**`specify`**](../specify/) — Writes specifications from scratch. Take that
  route for a net-new capability, which is out-of-scope here.

- [**`refactor`**](../refactor/) — The structural analogue — **`refactor`**
  improves the shape of code without changing behavior, while **`refine`**
  improves the shape of requirements without changing the underlying need.
