# Plan: move procedural work out of skills

This plan examines which of the 27 skills, or parts of them, would work better
as scripts. It builds on
`cc033e2`, which moved `branch`, `merge`, `release`, and `version` to gitex and
added the principle to the readme: skills automate judgment, scripts automate
fixed procedures.

This file records only the work that remains. The rest has been done in this
repository: `style` retired, `logchanges` and `resolve` given bundled scripts,
the skill-or-script gate added to `teach`, `run/check` added, and the
minor defects fixed. The rules in `commit` are now enforced by the
`validate-commit-message` hook (v0.6.0) and the matching CI action.

## Summary

- The lifecycle skills in the sibling store repositories are probably the
  biggest script candidates in the workspace. They sit outside this repository.

- Two small fragments remain, in `proof` and `triage`. They belong in project
  tooling, not in a new script. See [minor fragments](#7-minor-fragments).

## Remaining work

In the suggested order. Work through one item at a time.

- [ ] Test `resolve-threads.sh`, which needs a real pull request.

- [ ] Finish the follow-ons from enforcing the commit format. See
      [item 4](#4-finish-aligning-the-commit-format).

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

- [ ] A separate pass per store repository on the lifecycle skills. Start
      with `rfc` as a pilot, then `specs`, `plans`, `design`, `audits`, and
      `risks`.

- [ ] Optional item 7 leftovers: Vale rules and a `cspell` setup for `proof`,
      and a queue-query helper for `triage`. Drop these unless a need arises.

- [ ] At release time, write the first release entry in `CHANGELOG.md`. The
      file is only a placeholder today, and nothing has been tagged.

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

## Findings by skill

Only skills with outstanding work appear here. The others require judgment
throughout and need no changes.

| Skill     | Verdict                          | Reason                                                                                                       |
| --------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `triage`  | Keep; optional query helper      | Interactive and judgment-led. Only the step-2 queue query is mechanical.                                     |
| `proof`   | Keep; optional prose-lint rules  | Copy editing is judgment. The "flag semicolons and chatbot residue" rules are regex lints.                   |

## Recommendations

Each one names the repository it touches, because changes to sibling
repositories are separate units of work.

### 4. Finish aligning the commit format

Repositories: `devtools` and `standards`, as separate changes.

- Turn off Claude Code's `Co-Authored-By` attribution in
  `devtools/etc/claude/settings.json`. The hook rejects trailers, so it rejects
  any commit that carries this one.

- Update TS-9 to match the hook. It still says that commit messages MAY include
  footers, and recommends `Closes:` and `Refs:`. It also doesn't list the
  punctuation permitted in descriptions.

### 7. Minor fragments

Optional, and low priority. These don't justify new scripts in this
repository, but each skill could hand its procedural fragment to tooling.

- `proof`: the "flag, don't fix" rules for semicolons, misused colons, and
  chatbot residue are regex matches. A Vale style could report them
  deterministically, and `cspell` with the `dictionary` repository could
  report spelling candidates. The agent keeps the corrections, which need
  judgment.

- `triage`: the step-2 queue query, especially "awaiting information, with new
  reporter activity since the last triage note", is a complex but deterministic
  tracker query. A bundled helper would help only if triage runs often enough
  to justify it.
