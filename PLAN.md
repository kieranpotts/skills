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

- One script test and the first release remain in this repository.

- The rest belongs to sibling repositories. It doesn't block the release.

- The lifecycle skills in the sibling store repositories are probably the
  biggest script candidates in the workspace.

## Remaining work

In the suggested order. Work through one item at a time.

### In this repository

- [ ] Finish testing `resolve-threads.sh`. Listing, replying, resolving, and
      the failure cases pass against a real pull request. Only the `isOutdated`
      flag is still to check.

- [ ] Make the first release, `v0.0.0`. Skills marked `DRAFT` can ship in it.
      Write its entry in `CHANGELOG.md`, which is only a placeholder today,
      then follow [the release steps](docs/releasing.md).

- [ ] Move the items below to their own repositories, then delete this file.
      First check that the skill-or-script rules in `teach` still cover
      [the test](#the-test).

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

- [ ] A pilot on the lifecycle skills in `rfc`. None of the six store
      repositories has ever had a pull request, so these skills have
      apparently never been run end to end there.

  - Take one RFC through the existing skills in a scratch copy before
    scripting anything.
  - Then script the Git, label, merge, and numbering steps. `complete-rfc` and
    `reject-rfc` share most of them. Keep the readiness and approval checks in
    the skills.
  - Fix the step order in `propose-rfc`. It marks the pull request ready before
    it pushes `Status: PROPOSED`, so a failed push leaves reviewers with a
    document that still says `DRAFT`.

- [ ] After the pilot, decide whether to do the same in `specs`, `plans`,
      `design`, `audits`, and `risks`.

## The test

A task belongs in a script when all three of these hold.

1.  Its inputs are machine-readable: refs, files, config, API responses. They
    are not prose intent, conversation, or what some code means.

2.  Each set of inputs has one correct output that a machine can verify.

3.  The script can handle every failure by explaining why it stopped and
    exiting with a nonzero status. No judgment is needed to choose a response.

A task belongs in a skill when any step needs interpretation. That means
reading intent from prose or conversation, choosing among valid options,
writing for an audience, or judging what code means.

Most real tasks are mixed. For those, put the deterministic part in a script
and have the skill run it, so the agent spends tokens only on judgment. Which
side owns the flow depends on the main output:

- If the main output is a judgment artifact, such as changelog prose or a code
  fix, the agent owns the flow and calls the script for facts. This is the
  pattern for `logchanges` and `resolve`.

- If the main output is a state change, such as a tag, a merge, or a version
  bump, the script owns the flow and takes the judgment as an argument.
  `git integrate -m <description>` already works this way.

These warning signs in a `SKILL.md` suggest that some or all of a skill should
be a script:

- The readme recommends a small, fast model because the work is mechanical.
- Steps quote exact commands, and the agent's only freedom is to stop.
- Every success criterion is a shell check.
- The same plumbing appears word for word in several skills. `cc033e2` removed
  four copies of the `.bare` layout checks.
- A command appears in a skill that nobody has run.
