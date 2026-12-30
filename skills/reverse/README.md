# Reverse

Use the **`reverse`** skill to reverse engineer a legacy software system, and
document it for the people who maintain it.

The agent works in both directions. It checks the claims in the existing
documentation against the implementation. It also examines the code, build
scripts, data structures, and configuration for relationships the documentation
overlooks. Where there are no docs, it starts with what users and other systems
can do.

The agent then walks through representative scenarios to check that the
different views of the system agree. A trace can confirm what
happened in one run. The code may reveal other paths, including what happens
when an operation fails halfway through.

## Interactivity

**🤖 Non-interactive** — This skill instructs the agent to complete the task on
its own. If it can't complete the task, rather than blocking by prompting you
for clarification on anything it is unsure about, the agent is instead
instructed to stop and return an error message. This makes the skill suitable
for using in unattended workflows.
<!--
This skill runs non-interactively, so it suits away-from-keyboard workflows.
If the agent cannot identify the codebase or the design documentation store,
it stops with an error explaining what's missing. -->

## How to invoke

> Reverse engineer this legacy system and write up the architecture.

> Reconstruct the missing architecture diagrams for the billing service.

> Bring the design docs up to date. Trace a refund from the checkout to the
> nightly settlement file.

By default, the agent examines the current worktree and writes an overview
for a new maintainer. Name a subsystem, workflow, or question to narrow the
scope. From outside a worktree, give the path to the local codebase. You can
also name the directory or local repository where the design docs live.

<!-- ## Outcomes

The agent creates or updates architectural artifacts in the design
documentation store, following its conventions. These can include a system
context diagram, a map of components to source modules, a data model, a
deployment diagram, and sequences showing how the parts interact.

The artifacts link back to the evidence. Readers can tell which behavior the
agent observed, which it inferred from the code, and which parts of the
deployment it could verify.

The agent's report opens with the scope and revision examined. It links to
the artifacts and lists the checks performed, gaps in coverage, and open
questions. The documentation changes are left uncommitted. The software is
unchanged. -->

## Examples

Suppose an old diagram shows Checkout calling Settlement to issue a refund.
Tracing the code reveals a handoff through a shared table and a nightly job.

```mermaid
sequenceDiagram
  participant Checkout
  participant Refunds as Refunds table
  participant Job as Nightly job
  participant Settlement
  participant BankFile as Bank file
  Checkout->>Refunds: Insert pending refund
  Job->>Settlement: Start export
  Settlement->>Refunds: Select all pending refunds
  Refunds-->>Settlement: Pending refunds
  Settlement->>BankFile: Write refund records
```

The accompanying notes might read as follows.

> Checkout records the refund as pending (`checkout/refunds.py`,
> `approve_refund`). The nightly job (`jobs/close-day`) starts Settlement,
> which reads pending refunds and writes the bank file (`settle/export.py`,
> `export_pending`).
>
> The query in `export_pending` selects by status alone. This suggests that
> if the job misses a night, refunds still pending the next day qualify for
> export. The available traces cover only successful runs.

## Recommended models

A frontier reasoning model with a large context window. The agent has to
connect evidence spread across languages, build scripts, and configuration
while testing competing explanations for the same behavior.

## Suggested workflows

Run this when taking ownership of a legacy system or before planning a
migration. For a large system, start with an overview, then follow up with
focused runs on the workflows you expect to change. Ask a maintainer to
check the uncertain parts against the deployed system.

```mermaid
flowchart LR
  %% Node labels and classes.
  reverse["🤖<br/>reverse"]:::agentic
  verify["🧑<br/>Check against deployment"]:::anthropic
  design["🤖<br/>design"]:::agentic

  %% Main workflow sequence.
  reverse ==> verify
  verify -- needs a closer look --> reverse
  verify == ready to plan a migration ==> design

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`audit`**](../audit/) — Evaluates the structural quality of the
  implementation independently of the design docs.

- [**`design`**](../design/) — Explores options for changing the architecture
  once you understand what exists today.

## References

- The [C4 diagram review checklist](https://c4model.com/diagrams/checklist)
  covers scope, notation, and the meaning and direction of relationships.

- In
  [Feature Location in Source Code](https://onlinelibrary.wiley.com/doi/10.1002/smr.567),
  Dit et al. survey techniques for finding the code behind a behavior, including
  comparing traces with and without the feature.

- Ducasse and Pollet classify bottom-up, top-down, and hybrid approaches in
  [Software Architecture Reconstruction](https://www.researchgate.net/publication/44961315_Software_Architecture_Reconstruction_A_Process-Oriented_Taxonomy).

- In
  [Database Reverse Engineering](https://staff.info.unamur.be/dbm/Documents/Publications-LIBD/DB-Encyclopedia/db-encyclopedia-DB-reverse-engineering-2007.pdf),
  Hainaut et al. explain how application code reveals relationships and
  constraints that database schemas leave implicit.

- The Software Engineering Institute's
  [Architecture Reconstruction Guidelines](https://www.sei.cmu.edu/library/architecture-reconstruction-guidelines-third-edition/)
  explain how to combine evidence from different sources and build up
  architectural views from implementation details.

- Kruchten's
  [4+1 view model](https://ics.uci.edu/~michele/Teaching/INF117-S08/Krutchten%204%2B1View%20SWArch.pdf)
  uses scenarios to illustrate and check the connections between views.

- In
  [Software Reflexion Models](https://www.cs.ubc.ca/~murphy/papers/rm/reflexion_model_fse95.pdf),
  Murphy, Notkin, and Sullivan describe how to compare expected dependencies
  with those found in code.

- [TS-3](https://kieranpotts.com/standards/003/AGENTS.md) describes the views
  used in the [design docs template](https://github.com/kieranpotts/design).

- The [Symphony](https://ir.cwi.nl/pub/4070) method starts with the reader's
  questions and works out which views to recover and how to derive them from
  the available evidence.
