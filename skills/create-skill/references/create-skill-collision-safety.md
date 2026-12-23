# Naming bundled resources

This collection's installer merges each skill's `assets/`, `references/`,
and `scripts/` into shared directories for Copilot and Cursor. If two skills
supply the same relative path, one file can overwrite the other.

Give every immediate child of these directories a name unique to the skill.
For a group of files, use the skill name as a directory name or prefix.
For a standalone file, prefix its name with the skill name and a hyphen.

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

In `SKILL.md`, give the relative path and explain when to use each resource.
For a group, link its entry point, such as `./assets/review-docs/report.md`.

Check for duplicate paths even if the validator passes. It checks the prefix
and looks for the path in the instructions. It cannot compare the bundle
with every other skill a user might install.
