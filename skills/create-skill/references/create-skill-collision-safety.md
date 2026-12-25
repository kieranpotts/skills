# Naming bundled resources

This collection's installer merges each skill's `assets/*`, `references/*`,
and `scripts/*` files into shared directories for Copilot and Cursor. If two
skills have sub-files on the same relative path, a file in one skill could
overwrite a file in the other skill.

To solve this, give every immediate child of these directories a unique name
across all skills in the whole collection. Do this by using the skill's name as
a namespace. The skill's name becomes a prefix for each asset, reference file,
or script, as shown in the following example.

```plaintext
review/
├── assets/
│   └── review-report-template.md
├── references/
│   └── review-headings.md
└── scripts/
    └── review-check-docs.sh
```

Thus, the relative path `./assets/review-docs-report.md` is not only unique to
the **`review`** skill, but to every other skill in the same collection. Risk
of collisions in the installed artifacts are eliminated.
