# Audit

Use the **`audit`** skill to evaluate the as-built architecture of a codebase
for modularity, consistency, coupling, and the placement of structural
boundaries.

The agent examines the implementation without consulting design documents,
decision records, or risk registers. It ranks structural findings by impact
and effort and cites the relevant files and lines.

## Interactivity

**🤖 Non-interactive** — If the agent can't identify the codebase or locate the
directory or repository for audit reports, it aborts and reports what's missing.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent writes one audit report to the place where the project
keeps them, and leaves it uncommitted. It doesn't change the code.

## How to invoke

> Audit this codebase.

> Do an architectural audit.

> Is the design still sound?

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

The report doesn't say which commit the agent audited. Add that before you
commit the report, so that readers can trace each finding to the code. Run
`git rev-parse HEAD` in the audited codebase to get the commit.

## Recommended models

Choose a strong reasoning model with enough context to trace dependencies across
modules and compare the impact and cost of proposed changes.

## Suggested workflows

An architecture audit may be scheduled to run periodically, or be triggered by
a big changeset landing on the main trunk, or be configured as a preflight step
in a release workflow. Wherever in a workflow architectural audits are done,
they will precede refactoring steps that act upon the findings of the audit.

```mermaid
flowchart LR
  %% Node labels and classes.
  integrate["⚙️<br/>integrate"]:::scripted
  audit["🤖<br/>audit"]:::agentic
  refactor["🤖<br/>refactor"]:::agentic

  %% Main workflow sequence.
  integrate ==> audit
  audit == selected finding ==> refactor

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

It is not recommended to run an audit against every commit. Architectural
audits are computationally expensive, and there is little value to be gained
from running them "continuously".

## Related skills

- [**`refactor`**](../refactor/) — Use this skill to pass a specific finding
  from the audit report to a coding agent as the context for a refactor.

- [**`probe`**](../probe/) — The **`audit`** skill is scoped to the static
  structure of code and data. The **`probe`** skill is a companion that
  instructs agents to look specifically at the security and privacy
  implications of a system's design.

- [**`validate`**](../validate/) — The **`audit`** skill asks whether the
  _design_ of a system should evolve. The **`validate`** skill asks whether
  the _specification_ of a system should evolve.

## References

- [**🔍 Architecture Audits**][kieranpotts-audits] — A reference repository for
  how to file and organize the architectural audit reports that this skill
  writes.

[kieranpotts-audits]: https://github.com/kieranpotts/audits
