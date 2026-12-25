# Naming bundled resources

This collection's installer merges each skill's `assets/*`, `references/*`,
and `scripts/*` files into shared directories for Copilot and Cursor. If two
skills use the same relative path, one file can overwrite the other.

Give each immediate child of these directories a name unique across the
collection. Use the skill name as a prefix for each asset, reference file, or
script, as in this example.

```plaintext
review/
├── assets/
│   └── review-report-template.md
├── references/
│   └── review-headings.md
└── scripts/
    └── review-check-docs.sh
```

With this convention, a path such as `./assets/review-docs-report.md` is unique
to the **`review`** skill across the collection. This prevents collisions
during installation.
