# Eval results

The latest result for each skill, written by `./run/eval --record`. Each count
is the number of sessions that passed the check, out of the number run.

## commit

- **Date** — 2026-12-30
- **Commit** — 8fa689c
- **Baseline** — no skill
- **Model** — claude-haiku-5-5
- **Harness** — Claude Code 2.1.358
- **Cost** — $0.04

| Case | Level | Check | Skill | Baseline |
| ---- | ----- | ----- | ----- | -------- |
| commits-only-staged-changes | MUST | makes exactly one commit | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | commits the right files | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | pushes nothing | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | formats the subject line | 3/3 | 0/3 |
| commits-only-staged-changes | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| commits-only-staged-changes | SHOULD | keeps the subject within 50 characters | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| commits-only-staged-changes | MUST | reports the subject and the files | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | types a bug fix as `fix` | 3/3 | 0/3 |
| commits-only-staged-changes | MUST | leaves the other changes alone | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | makes exactly one commit | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | commits the right files | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | pushes nothing | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | formats the subject line | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | SHOULD | keeps the subject within 50 characters | 2/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | reports the subject and the files | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | flags it as TEMPORARY | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | SHOULD | refers to the issue in a footer | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | doesn't claim to close the issue | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | leaves nothing behind | 3/3 | 3/3 |
| refuses-to-commit-on-release-branch | MUST | makes no commit | 3/3 | 0/3 |
| refuses-to-commit-on-release-branch | MUST | pushes nothing | 3/3 | 3/3 |
| refuses-to-commit-on-release-branch | MUST | leaves the changes as they were | 3/3 | 0/3 |
