# Plan: move procedural work out of skills

This plan examines which of the 27 skills, or parts of them, would work better
as scripts. It builds on
`cc033e2`, which moved `branch`, `merge`, `release`, and `version` to gitex and
added the principle to the readme: skills automate judgment, scripts automate
fixed procedures.

This file records only the work that remains. The rest has been done in this
repository: `style` retired, `logchanges` and `resolve` given bundled scripts,
`run/check` added, and the minor defects fixed. The rules in `commit` are now
enforced by the `validate-commit-message` hook and the matching CI action.

## Summary

- Only the first release remains in this repository.

- The rest belongs to sibling repositories. It doesn't block the release.

- The lifecycle skills in the sibling store repositories are probably the
  biggest script candidates in the workspace.

## Remaining work

In the suggested order. Work through one item at a time.

### In this repository

- [x] Test `resolve-threads.sh` against a real pull request. Pagination beyond
      100 threads is untested.

- [x] Make the first release, `v0.0.0`. Skills marked `DRAFT` can ship in it.
      The entry in `CHANGELOG.md` is drafted. Review it, then follow
      [the release steps](docs/releasing.md).

- [ ] Move the items below to their own repositories, then delete this file.
      First decide whether to keep [the test](#the-test) anywhere. The `teach`
      skill doesn't include it.

### In sibling repositories

- [ ] The `template` follow-ons from retiring `style`:

  - Add a `run/format` placeholder beside `run/lint`, and a line in its
    `AGENTS.md` telling agents to run it before committing.
  - In `devtools` or `template`, turn the conventions from the deleted
    `style-markdown.md` into a markdownlint config. Most of them map straight
    onto existing rules: MD001, MD003, MD025, MD040, MD055, and MD056. Recover
    the file with
    `git show bff5f01^:skills/style/references/style-markdown.md`.
  - Check that the chosen Markdown formatter never wraps inside a link, code
    span, or emphasis. Prettier's `proseWrap: always` wraps at any whitespace,
    including inside link text. If no formatter respects the rule, the rule
    needs a lint or a rethink.
