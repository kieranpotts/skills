# 📜 Decision records

This is a permanent, append-only archive of every significant technical decision
made about this project, including ideas that were ultimately rejected.

An decision record covers a technical decision — _how_ the skills are built.
_What_ each skill does is documented in its own readme, under
[`skills/`](../../skills/).

## Structure

One file per decision, numbered in the order the decisions were made.

```plaintext
decisions/
├── TEMPLATE.md         # The starting point for a new record.
└── 0001-<slug>/        # One decision.
    ├── README.md       # The decision record itself.
    └── …               # Diagrams and other materials referenced from the README.
```

An ADR's index number is unique and permanent.

## Lifecycle

```plaintext
PROPOSED ──> ACCEPTED ──> SUPERSEDED
    │
    └──────> REJECTED
```

A record is written as `PROPOSED`, reviewed via a pull request, and merged once
it is `ACCEPTED` or `REJECTED`.

Once merged, the document is immutable. Only the value of a merged report's
`Status` field may later be changed to `SUPERSEDED`, with a pointer added to
the newer decision record that overrides it.

To revisit a past decision, write a new record. Do not edit an old one.

## Index

- [0001 No personas in skills](./0001-no-personas/README.md)
- [0002 Evaluate skills by running them in real agent harnesses](./0002-skill-evals/README.md)
- [0003 Limit the review skill to reviewing a diff](./0003-review-as-pure-function/README.md)
- [0004 Limit the resolve skill to one comment and the local codebase](./0004-resolve-one-comment-locally/README.md)
- [0005 Limit the triage skill to assessing one issue](./0005-triage-as-pure-function/README.md)
- [0006 Limit the commit skill to writing the message](./0006-commit-as-pure-function/README.md)
- [0007 Leave Git to the caller](./0007-leave-git-to-the-caller/README.md)
- [0008 Use one status convention in every non-interactive skill](./0008-one-status-convention/README.md)
- [0009 Save every skill's outcome to disk](./0009-save-every-outcome-to-disk/README.md)
- [0010 Suggest a role in each skill's front-matter](./0010-suggest-a-role/README.md)
