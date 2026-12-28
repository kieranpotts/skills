# Plan: move procedural work out of skills

This plan examines which of the 27 skills, or parts of them, would work better
as scripts. It builds on
`cc033e2`, which moved `branch`, `merge`, `release`, and `version` to gitex and
added the principle to the readme: skills automate judgment, scripts automate
fixed procedures.

This file records only the work that remains. The rest has been done in this
repository: `style` retired, `logchanges` and `resolve` given bundled scripts,
the skill-or-script gate added to `teach`, `run/check` added, and the
minor defects fixed.

## Summary

- Keep **`commit`** as a skill, but move its mechanical rules into hooks that
  enforce them. The commit-message hook checks only `<type>: <lowercase>`
  today. The flag syntax, character set, length limits, the ban on trailers,
  and the forbidden branches all go unchecked.

- Two dependencies sit outside this repository:

  - The gitex commands that replaced the deleted VCS skills are scaffolds that
    refuse to run.
  - The lifecycle skills in the sibling store repositories are probably the
    biggest script candidates in the workspace.

- Two small fragments remain, in `proof` and `triage`. They belong in project
  tooling, not in a new script. See [minor fragments](#7-minor-fragments).

## Remaining work

In the suggested order. Work through one item at a time.

- [x] Test `logchanges-range.sh` against fixture repositories, and settle the
      test harness: a pytest suite in `test/`, run with `run/test`.

- [x] Fix the three defects in `logchanges-range.sh` that the suite exposed:
      undetected cherry-picks and other stopped operations, a lost final
      newline passing `check`, and an undocumented exit code.

- [x] Add tests for the `teach` validator.

- [x] Fix the three defects in `teach-validate.sh` that the suite exposed: a
      `<!--` in a code span hiding the rest of the file, an `**Output**:` label
      occasionally missed, and a YAML comment taken for the H1.

- [x] Run `run/test` in the `check.yaml` workflow.

- [ ] Test `resolve-threads.sh`, which needs a real pull request.

- [ ] Finish the gitex pipeline commands, in `gitex`, as a separate project.
      See [Dependencies and risks](#dependencies-and-risks).

- [ ] Item 4, in `pre-commit-hooks`, as a separate change:

  - First, decide the character rule. See
    [item 4](#4-enforce-commits-format-in-hooks-not-just-in-prose).
  - Extend `validate_commit_message.py` with the format checks listed there.
  - Bump its version and changelog, then update the pin in the repositories
    that use it, including this one (`v0.5.0`).
  - Add `no-commit-to-branch` with
    `--pattern '^(.+/)?(test|ready|release)$'`, after checking that no
    repository's branch names clash with it.
  - Turn off Claude Code's `Co-Authored-By` attribution wherever the
    no-trailers check applies.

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

- [ ] A separate pass per store repository on the lifecycle skills, as
      described under [Out of scope](#out-of-scope-the-lifecycle-skills-in-the-store-repositories).
      Start with `rfc` as a pilot, then `specs`, `plans`, `design`, `audits`,
      and `risks`.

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
| `commit`  | Keep; enforce the rules in hooks | Typing and describing a changeset is judgment. The format rules are a lint spec that the hook half-enforces. |
| `triage`  | Keep; optional query helper      | Interactive and judgment-led. Only the step-2 queue query is mechanical.                                     |
| `proof`   | Keep; optional prose-lint rules  | Copy editing is judgment. The "flag semicolons and chatbot residue" rules are regex lints.                   |

## Recommendations

Each one names the repository it touches, because changes to sibling
repositories are separate units of work.

### 4. Enforce `commit`'s format in hooks, not just in prose

Repository: `pre-commit-hooks`, as a separate change, plus a config change
here and in `template`.

`commit` stays a skill: choosing the type and writing the description and body
from the diff and the conversation is judgment. But its rules are a precise
lint spec, and
[`validate_commit_message.py`](../../../pre-commit-hooks/default/hooks/validate_commit_message.py)
checks only the type prefix and a lowercase first character. The skill's
success criterion says the hook "accepted" the message, but that's a weak
guarantee today.

- Extend the hook to check:

  - The description has no trailing period, and uses only the permitted
    characters (to be decided, see below).
  - Any flag is one of ` - BREAKING|INCOMPAT|WIP|TEMPORARY|EXPERIMENT`.
  - There is no scope parenthetical and no `!`.
  - The subject is at most 72 characters, with a warning above 50.
  - A blank line separates the subject from the body.
  - There are no trailers. Use `git interpret-trailers --parse` rather than a
    regex.

  The hook's own `AGENTS.md` treats any change to it as breaking, so it needs
  a version bump and a changelog entry.

- Decide the character rule before writing the hook. The `commit` skill allows
  `[a-z0-9 ]` only, but existing practice is looser. Checked on 2026-12-28
  against up to 100 recent non-merge subjects per repository, the character and
  flag rules together would reject:

  | Repository         | Would fail |
  | ------------------ | ---------- |
  | `skills`           | 44 of 100  |
  | `gitex`            | 64 of 100  |
  | `pre-commit-hooks` | 36 of 62   |
  | `rfc`              | 37 of 100  |
  | `standards`        | 94 of 100  |
  | `template`         | 52 of 100  |

  The suggestion is to allow common punctuation, such as backticks and hyphens,
  and to enforce the length, flag, scope, and trailer rules. The `commit` skill
  and TS-9 would then need to match.

- Add the upstream `no-commit-to-branch` hook from `pre-commit/pre-commit-hooks`
  with `--pattern '^(.+/)?(test|ready|release)$'`. This protects humans and
  every agent, not just agents running the `commit` skill. Check that its
  default `main`/`master` protection doesn't clash with any repository's
  branch names.

- Keep the rules in the skill: the agent needs the format to write a message.
  The hook verifies that the message follows those rules.

Watch for this interaction: Claude Code adds a `Co-Authored-By` trailer by
default. A hook that rejects trailers will reject those commits unless
attribution is turned off in Claude Code's settings.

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

## Dependencies and risks

- **The gitex replacements don't exist yet.** `cc033e2` deleted `branch`,
  `merge`, `release`, and `version`. But per gitex's `TODO.md`, the
  `git temp`, `git epic`, `git integrate`, `git bump`, and `git release`
  scripts "handle `--help` and otherwise refuse to run", and the shared
  `lib/pipeline.sh` hasn't been written. Until it is, nothing automates those
  operations, and the skills are no longer installed either. Either make
  `lib/pipeline.sh` and those five commands the next gitex priority, or
  restore the deleted skills from `cc033e2^` to an unpublished local path as
  a stopgap.

- **Scripts add a maintenance surface this repository didn't have before.** The
  bundled scripts need ShellCheck at minimum, which `run/check` now runs, and
  ideally fixture-based tests along the lines of gitex's pytest suite.

## Out of scope: the lifecycle skills in the store repositories

The question was about this repository, but the biggest script candidates in
the workspace are probably the lifecycle skills in the sibling store
repositories. These are about 3,000 lines across 17 skills in `rfc`, `specs`,
and `plans` alone, before counting `design`, `audits`, and `risks`:

- `accept-*`, `reject-*`, `supersede-*`
- `release-spec`
- `abandon-plan`, `complete-plan`
- `propose-*`

I read [`accept-rfc`](../../../rfc/default/.agents/skills/accept-rfc/SKILL.md)
as a sample. It confirms that `Status` is `PROPOSED`, edits four header fields,
swaps a PR label with `gh pr edit`, then commits and pushes. Its gates ("review
has concluded", "contention is resolved") aren't things an agent can check:
they're the human's decision, which a script would record. That fits the
"script owns the flow, takes the judgment as an argument" pattern exactly.
Something like `run/transition accept --decided-by <name>` would do it, in each
store repository. Recommend a separate pass per store repository.
`draft-*` and `complete-*` probably stay as skills, because they write prose.
