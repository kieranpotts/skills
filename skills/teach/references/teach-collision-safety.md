# Naming bundled resources

This collection's installer merges the contents of each skill's `assets/`,
`references/`, and `scripts/` into shared directories for Copilot and Cursor.
Two files with the same relative path can overwrite each other.

Give each immediate child of these directories a name unique across the
collection. Use the skill name as the directory name or file stem, as in
`review-docs.sh`. Separate any additional words with a hyphen. Inside a
dedicated directory, short names are fine.

```plaintext
review-docs/
├── assets/
│   └── review-docs/
│       └── report.md
├── references/
│   └── review-docs-headings.md
└── scripts/
    └── review-docs-check.sh
```

Before adding a resource, check the same directory in neighboring skills.
A prefix alone cannot rule out a collision. For example, both `review` and
`review-docs` could supply `scripts/review-docs-check.sh`.

Link to the entry point from `SKILL.md`, such as
`./assets/review-docs/report.md`. Explain when to use it. Resolve script paths
relative to the directory containing the instructions, even when the agent
runs a command from a different project.

Use a name such as `SKILL.template.md` for a bundled skill template. A nested
`SKILL.md` can make an agent discover the example as a separate skill.
