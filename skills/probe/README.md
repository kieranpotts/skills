# Probe

Use the **`probe`** skill to run an interactive threat modeling workshop. Record
the security and privacy risks surfaced during the session.

The agent guides participants through the system's components, data flows,
trust boundaries, and assets. They assess each part against one or more threat
modeling frameworks such as STRIDE, LINDDUN, or the OWASP Top 10. The agent
rates each threat by likelihood and impact, then combines the ratings to rank
threats by severity. The agent adds threats with residual exposure worth
tracking to the project's risk register. The rest stay in the session report.

The skill is discovery and record-keeping only. The agent is explicitly
instructed not to change the assessed system, and threat identification never
includes actively exploiting it. The agent stops once the report and the
register entries are written — it does not commit, branch, or file issues.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent may block to prompt you for clarification on anything it is unsure
about. This makes the skill unsuitable for using in unattended workflows.
<!--
This interactive skill requires your participation throughout the session. The
agent acts as the security analyst facilitating the session, asking one question
at a time. The user answers as the business, technical, and security
stakeholders. -->

## How to invoke

> Probe the security of the payment flow.

> Run a threat model on the payment flow.

> What are the security risks of this design?

> Do a STRIDE session on the auth service.

> Assess the privacy risks here.

You can name the framework up front ("do a LINDDUN session on…") to skip that
question. Otherwise the agent asks, defaulting to STRIDE, and adds LINDDUN
where personal data is in scope.

<!-- ## Outcomes

The risk store is changed in the following ways.

- It has one new, dated session report, covering the system decomposition, the
  threat assessment, the risks raised, and their mitigations.

- Each risk raised is added to the living risk register, with a unique
  reference, a mitigation or accept decision, a residual risk, and a review
  date.

Nothing is committed: the changes are left uncommitted in the risk store. The
assessed system is unchanged. -->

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

- [**`design`**](../design/) — Records changes to a system's architecture. A
  significant design change is a natural trigger for a fresh threat modeling
  session.

- [**`audit`**](../audit/) — Companion skill that inspects a system's
  structural integrity, where this one inspects its exposure to attack.

## References

- [TS-54: Threat Modeling][TS-54] is the technical standard that underpins
  this skill.

- [kieranpotts/risks](https://github.com/kieranpotts/risks) is a reference for
  a risk register maintained in Markdown files under version control.

[TS-54]: https://kieranpotts.com/standards/054/AGENTS.md
