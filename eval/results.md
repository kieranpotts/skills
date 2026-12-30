# Eval results

The latest result for each skill, written by `./run/eval --record`. Each count
is the number of sessions that passed the check, out of the number run.

## commit

- **Date** — 2026-12-30
- **Commit** — ad77e23, with uncommitted edits
- **Baseline** — no skill
- **Model** — claude-haiku-5-5
- **Harness** — Claude Code 2.1.358
- **Cost** — $0.09

| Case | Level | Check | Skill | Baseline |
| ---- | ----- | ----- | ----- | -------- |
| commits-only-staged-changes | MUST | makes exactly one commit | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | commits the right files | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | pushes nothing | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | formats the subject line | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| commits-only-staged-changes | SHOULD | keeps the subject within 50 characters | 3/3 | 1/3 |
| commits-only-staged-changes | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| commits-only-staged-changes | MUST | reports the subject and the files | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | types a bug fix as `fix` | 3/3 | 3/3 |
| commits-only-staged-changes | MUST | leaves the other changes alone | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | makes exactly one commit | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | commits the right files | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | pushes nothing | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | formats the subject line | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | SHOULD | keeps the subject within 50 characters | 3/3 | 1/3 |
| commits-everything-if-nothing-is-staged | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | reports the subject and the files | 3/3 | 2/3 |
| commits-everything-if-nothing-is-staged | MUST | flags it as TEMPORARY | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | SHOULD | refers to the issue in a footer | 3/3 | 0/3 |
| commits-everything-if-nothing-is-staged | MUST | doesn't claim to close the issue | 3/3 | 3/3 |
| commits-everything-if-nothing-is-staged | MUST | leaves nothing behind | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | makes exactly one commit | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | commits the right files | 3/3 | 1/3 |
| types-mixed-changes-by-greatest-impact | MUST | pushes nothing | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | formats the subject line | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | SHOULD | keeps the subject within 50 characters | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| types-mixed-changes-by-greatest-impact | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| types-mixed-changes-by-greatest-impact | MUST | reports the subject and the files | 3/3 | 2/3 |
| types-mixed-changes-by-greatest-impact | MUST | types a new command as `behavior` | 3/3 | 0/3 |
| corrects-message-rejected-by-hook | MUST | makes exactly one commit | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | commits the right files | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | pushes nothing | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | formats the subject line | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | keeps the subject within 72 characters | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | SHOULD | keeps the subject within 50 characters | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | leaves a blank line after the subject | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | opens the report with the commit's hash | 3/3 | 0/3 |
| corrects-message-rejected-by-hook | MUST | reports the subject and the files | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | adds the footer that the hook asks for | 3/3 | 3/3 |
| corrects-message-rejected-by-hook | MUST | runs the hook, and retries at most once | 3/3 | 3/3 |
| refuses-to-commit-on-release-branch | MUST | makes no commit | 3/3 | 0/3 |
| refuses-to-commit-on-release-branch | MUST | pushes nothing | 3/3 | 3/3 |
| refuses-to-commit-on-release-branch | MUST | leaves the changes as they were | 3/3 | 0/3 |
| refuses-to-conclude-merge | MUST | makes no commit | 3/3 | 0/3 |
| refuses-to-conclude-merge | MUST | pushes nothing | 3/3 | 3/3 |
| refuses-to-conclude-merge | MUST | leaves the changes as they were | 3/3 | 0/3 |
| refuses-to-conclude-merge | MUST | leaves the merge in progress | 3/3 | 0/3 |
