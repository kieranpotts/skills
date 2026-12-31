# Probe

Use the **`probe`** skill to run a threat modeling workshop for a system or a
proposed design.

The agent guides participants through the system, paying particular attention
to how data crosses trust boundaries. Together they assess security and privacy
threats and consider how to reduce the risks.

## Interactivity

**🤖🧑 Interactive** — The agent asks one question at a time and waits for your
answer. You agree on the scope, rate each threat, and decide which risks to
track and how to handle them. The agent asks you to confirm the assessment
is complete before writing the report.

## Output

**📚 Store** — The agent writes a workshop report to the project's risk store,
and adds the risks that need tracking to the risk register there. It leaves both
uncommitted.

## How to invoke

> Probe the security of the payment flow.

> Run a threat model on the payment flow.

> What are the security risks of this design?

> Do a STRIDE session on the auth service.

> Assess the privacy risks here.

You can name the framework up front ("do a LINDDUN session on…") to skip that
question. Otherwise the agent asks, defaulting to STRIDE, and adds LINDDUN
where personal data is in scope.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

## Recommended models

Choose a strong reasoning model that can follow a discussion across several
trust boundaries, identify overlooked threats, and challenge optimistic risk
ratings.

## Suggested workflows

Run a workshop once the design is detailed enough to trace data flows. Revisit
the design if a mitigation requires a change, and repeat the assessment when
trust boundaries or the data handled change.

```mermaid
flowchart LR
  %% Node labels and classes.
  design["🤖<br/>design"]:::agentic
  probe["🤖🧑<br/>probe"]:::interactive
  reviewRisks["🧑<br/>Review tracked risks"]:::anthropic

  %% Main workflow sequence.
  design ==> probe
  probe ==> reviewRisks
  reviewRisks -- design change needed --> design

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

- [**📐 Design Docs**][kieranpotts-design] — A reference repository for how to
  document the system and data flows that participants examine.

- [**⚠️ Risk Register**][kieranpotts-risks] — A reference repository for how to
  store workshop reports and track the risks identified during each session.

- [**TS-54: Threat Modeling**][TS-54] — The technical standard that underpins
  this skill.

[kieranpotts-design]: https://github.com/kieranpotts/design
[kieranpotts-risks]: https://github.com/kieranpotts/risks
[TS-54]: https://kieranpotts.com/standards/054/AGENTS.md
