# Review

Use the **`review`** skill to assess a proposed code change against its
specification and the project's technical standards.

The agent examines the changes in commit order, checking whether the
implementation satisfies the acceptance criteria and follows the project's
conventions. It points to the relevant lines of code for each finding.

The agent posts its findings to the open pull request, with a severity for each
and an overall verdict. If no pull request is open, it reports them in the
conversation.

## Interactivity

**🤖 Non-interactive** — If the agent can't identify the change, specification,
or applicable standards, it aborts and reports what's missing. It posts
the review without asking you to confirm, and leaves the working tree unchanged.

## How to invoke

> Review this PR.

> Review my changes before I push.

> Check this diff against the spec and our conventions.

Name the comparison base if it is not obvious — for example, "review this branch
against `latest/release/2.1`" — otherwise the agent pins one itself and states
which it used.

## Recommended models

Choose a strong reasoning model that can trace a change across files, check it
against the acceptance criteria, and spot overlooked edge cases.

## Suggested workflows

Run this after automated checks pass. The agent opens a thread on the pull
request for each change it suggests, including optional ones. Close the threads
you don't want implemented before running **`resolve`**.

The agent gives its verdict as a comment. Formal approval of the pull request is
left to you.

```mermaid
flowchart LR
  %% Node labels and classes.
  test["⚙️<br/>run tests"]:::scripted
  review["🤖<br/>review"]:::agentic
  curate["🧑<br/>Select PR threads to address"]:::anthropic
  resolve["🤖<br/>resolve"]:::agentic

  %% Main workflow sequence.
  test ==> review
  review -- changes requested --> curate
  curate ==> resolve

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`resolve`**](../resolve/) — Address open PR threads after you've decided
  which recommendations to act on.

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
