# Review

Use the **`review`** skill to review a diff for defects, and against its
specification and the project's technical standards.

The agent reads the diff and the surrounding code, then writes its findings to a
file. It doesn't fetch the diff, post the findings, or change the code. Scripts
can do those things more reliably, and the skill works with any code review
system as a result.

## Interactivity

**🤖 Non-interactive** — The agent never asks questions. If the diff is missing,
or doesn't match the code on disk, it aborts and gives the reason.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📄 Temporary file** — The agent writes its findings to a file, as a single
JSON object, and gives you the path. If it aborts, the file gives the reason.

To choose the location, name a path in your request. Otherwise, it goes in the
system's temporary directory, as `review-findings-<topic>.json`.

The [findings schema](./assets/review-findings.schema.json) defines the
contents. Each finding has a severity, a category, a location, and the
requirement or standard it rests on. The file also says which categories were
assessed, so you can tell a clean result from a skipped one. There is no overall
verdict, because a script can work that out from the severities.

## How to invoke

> Review the diff in /tmp/review/diff.patch.

> Review the diff in /tmp/review/diff.patch. The author's intent is in
> /tmp/review/intent.md. The specification is specs/orders.md. Save the findings
> as /tmp/review/findings.json.

> Check this patch against our conventions. [paste the diff]

The agent needs a copy of the codebase with the change already applied. The
specification is optional. Without one, the agent marks completeness as not
assessed.

## Recommended models

Choose a strong reasoning model that can trace a change across files, check it
against the acceptance criteria, and spot overlooked edge cases.

## Suggested workflows

Run this after automated checks pass. The
[review pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/review)
has scripts that collect the diff, check the findings, and post them to a GitHub
pull request. They aren't installed with the skill.

Each inline comment opens a thread on the pull request. Close the threads you
don't want implemented, then run **`resolve`** once for each of the others.

```mermaid
flowchart LR
  %% Node labels and classes.
  collect["⚙️<br/>Collect diff"]:::scripted
  review["🤖<br/>review"]:::agentic
  check["⚙️<br/>Check findings"]:::scripted
  publish["⚙️<br/>Post to PR"]:::scripted
  curate["🧑<br/>Select PR threads to address"]:::anthropic
  resolve["🤖<br/>resolve"]:::agentic

  %% Main workflow sequence.
  collect ==> review
  review ==> check
  check == valid ==> publish
  check -- invalid --> review
  publish ==> curate
  curate ==> resolve

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`resolve`**](../resolve/) — Change the code to address one comment, after
  you've decided which recommendations to act on.

- [**`audit`**](../audit/) — This is a wider, design-level companion to the
  **`review`** skill's change-level pass. Reach for audit when the question is
  about the whole system design rather than a diff.

## References

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs]
  — A reference repository for how to document the acceptance criteria used
  to review the change.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — A reference repository
  for how to record the design decisions that inform the review.

[kieranpotts-specs]: https://github.com/kieranpotts/specs
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
