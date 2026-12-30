# Probe

Use the **`probe`** skill to run a threat modeling workshop for a system or a
proposed design.

The agent guides participants through the system, paying particular attention
to how data crosses trust boundaries. Together they assess security and privacy
threats and consider how to reduce the risks.

The agent writes a workshop report and adds risks that need tracking to the
project's risk register.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
your participation is required throughout the session. The agent acts as a
security analyst, asking you one question at a time, and blocking before
proceeding. You answer the question as the business, technical, and security
stakeholders.

## How to invoke

> Probe the security of the payment flow.

> Run a threat model on the payment flow.

> What are the security risks of this design?

> Do a STRIDE session on the auth service.

> Assess the privacy risks here.

You can name the framework up front ("do a LINDDUN session on…") to skip that
question. Otherwise the agent asks, defaulting to STRIDE, and adds LINDDUN
where personal data is in scope.

## Recommended models

A premium frontier reasoning model. The task is open-ended adversarial analysis
conducted live with a human, and it depends on the model spotting threats the
participant has not thought of and pushing back on optimistic ratings.

## Suggested workflows

Best run against a design that is settled enough to decompose, and re-run when
the architecture, the data handled, or the trust boundaries change materially.
Running it on every commit is an anti-pattern: the register fills with noise
and stops reflecting real risk.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  probe["🤖🧑<br/>probe"]:::interactive
  audit["🤖<br/>audit"]:::agentic

  %% Main workflow sequence.
  design ==> probe
  design ==> audit

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`design`**](../design/) — Use this skill to record changes to a system's
  architecture. Significant design changes are a natural trigger for a fresh
  **`probe`** session.

- [**`audit`**](../audit/) — This is a companion skill that inspects a system's
  structural integrity.

## References

- [TS-54: Threat Modeling][TS-54] is the technical standard that underpins
  this skill.

- [kieranpotts/risks][kieranpotts-risks] is a reference for a risk register
  maintained in Markdown files under version control.

[TS-54]: https://kieranpotts.com/standards/054/AGENTS.md
[kieranpotts-risks]: https://github.com/kieranpotts/risks
