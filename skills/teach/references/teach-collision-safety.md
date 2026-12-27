# Naming bundled resources

This collection's installer merges the contents of each skill's `assets/`,
`references/`, and `scripts/` into shared directories for Copilot and Cursor.
Two files with the same relative path will silently overwrite each other.

To avoid this, give each immediate child of these directories a name unique
across the collection. Use the skill name as a file prefix.

```plaintext
review-docs/
├── assets/
│   └── review-docs-report.md
├── references/
│   └── review-docs-headings.md
└── scripts/
    └── review-docs-check.sh
```

Before adding a resource, check the same directory in neighboring skills.
A prefix alone cannot rule out a collision. For example, skills named both
`review` and `review-docs` could create a collision on a file named
`scripts/review-docs-check.sh`.

Link to each bundled resource from `SKILL.md`, using paths relative to the skill
file. Explain to agents when to dynamically load each resource into context.
