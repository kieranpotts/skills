---
name: logchanges
description: >-
  Write or update the "unreleased" section of the project's changelog, so that
  it summarizes the headline changes committed since the delivery pipeline's
  last release tag, in sentences written for the software's end users. Use
  when notable changes have been committed, before preparing a release, or when
  the user says something like "update the changelog", "write the changelog
  entries", or "bring the changelog up to date". Do not use it to promote the
  "unreleased" section to a released version, to edit released sections, or to
  commit the changelog.
compatibility: >-
  requires Bash (git status, logchanges-range.sh, git diff), Edit, Glob, Grep,
  Read
license: CC0-1.0
---

# Log Changes

<!-- 📝 DRAFT -->

Compare the changelog's "unreleased" section with the commits since the
delivery pipeline's last release. Update it so end users get an accurate
summary of the main changes in the next release. Edit only the changelog and
leave the changes uncommitted in the development trunk's worktree.

> [!IMPORTANT]
> Interpret capitalized requirement keywords as defined in IETF RFC 2119. See
> <https://www.ietf.org/rfc/rfc2119.txt>.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, abort and
report what you need.

- **The current worktree (REQUIRED)** — If the current directory is in a Git
  worktree, use that worktree. Otherwise, identify the repository from the
  conversation and use the specified worktree or, if none was specified, the
  `default` worktree. It MUST already exist locally. If you can't find it, abort
  and report the missing worktree. Do not clone the repository.

- **The delivery pipeline (OPTIONAL)** — This is usually a major version number
  like "v1" or "v2", or the word "latest". It may be unnamed for
  continuously released software that has a single perpetual delivery pipeline.
  Take it from the session context where it names one, eg. "update the v1
  changelog", and pass it to the script as `--pipeline`. Otherwise the script
  determines it from the branch checked out in the current worktree.

  The name of the delivery pipeline, if any, forms the optional
  `[<pipeline>/]` component in branch names.

- **The development trunk (REQUIRED)** — The branch `[<pipeline>/]dev`. The
  changelog edits land on it, in its own worktree, whichever branch the
  current worktree has checked out. The script finds or creates that worktree.

- **The changelog (REQUIRED)** — Look for `CHANGELOG.md` at the root of the
  trunk's worktree. If it's missing, abort and report it.

## Success criteria

- The "unreleased" section MUST describe every headline change committed
  between the release baseline and `HEAD`.

- The `HEAD` of every worktree MUST NOT move. You MUST NOT commit anything.

- Your edits MUST sit unstaged in the trunk's worktree, in the changelog only:
  `git -C <trunk-worktree> status --porcelain` MUST print nothing but
  ` M CHANGELOG.md`. Compared with its state before your run, the changelog
  MUST differ inside the "unreleased" section only. Every "released" section
  of the changelog MUST be byte-for-byte unchanged.

- Every other worktree MUST be as you found it.

- Your report MUST open with `updated` or `no changes`, on a line of its own,
  so an orchestrating script can read it. The second line MUST give the path
  of the trunk's worktree. After that, your report MUST list each entry added,
  revised, merged, removed, or kept in the changelog.

## Step-by-step instructions

1.  Prepare the range. Set `skill_dir` to the directory containing these
    instructions. Run the bundled script from the current worktree. Add
    `--pipeline <name>` if the conversation identifies the pipeline.

    ```sh
    "$skill_dir/scripts/logchanges-range.sh" prepare
    ```

    The script resolves the pipeline and the trunk's worktree, refuses unless
    that worktree is clean, fetches, finds the release baseline, and checks that
    the changelog and the pipeline agree. It exits 2 and prints a reason on a
    refusal: abort and report that reason. It exits 1 if you called it
    incorrectly: correct the arguments and retry. Otherwise it prints a header
    of `key=value` lines, a line holding `---`, and then the commits since the
    baseline, oldest first, merges excluded. The header holds:

    - `trunk_worktree`: the path to edit in, and to run every later command
      from.
    - `pipeline`: the pipeline's name, empty if it is unnamed.
    - `baseline`: the release tag the range starts from, empty if the
      pipeline has had no release yet.
    - `fetched`: `no` where the repository has no `origin`, in which case say
      in your report that you worked from local refs.

2.  Read the whole changelog in `trunk_worktree`, and learn its conventions and
    formatting before writing anything. The newest releases are expected to be
    listed first, with an "unreleased" section at the very top. Under each
    release, changelog entries may be grouped under "Added", "Changed",
    "Deprecated", "Removed", "Fixed", and "Security". For smaller releases,
    changelog entries may form a single contiguous list.

3.  Pick out the headline changes from the commits the script printed — those
    that end users would notice and want to read about. These are new
    capabilities, changes in behavior, deprecations, removals, fixes to defects
    in a released version, security fixes, and marked shifts in performance,
    compatibility, or supported platforms.

    Work from the commit messages alone, not their diffs, nor any uncommitted
    or untracked changes. Uncommitted work may never ship, and the commit
    message states what a change means in its author's words. Where a message
    is too thin to tell what changed for end users, leave the commit out and
    report it.

    Be selective, because a changelog that lists every tweak buries the
    changes that matter. Leave out minor adjustments, small fixes few end users
    would notice, and internal work such as refactoring. Always give breaking
    changes, deprecations, removals, and security fixes an entry, because end
    users may need to act on them.

    Describe the net effect of the range. Fold many commits toward one change
    into one entry, describing its final form. A defect introduced and fixed
    within the range gets no entry, and nor does a change reverted within it:
    a `revert:` commit quotes the header of the commit it reverts, and names
    its hash in a `Reverts:` footer.

    Use the commit types as hints for sorting, letting each commit's subject
    and body decide:

    | Commit                                          | Usual category                      |
    | ----------------------------------------------- | ----------------------------------- |
    | `behavior`                                      | Added, Changed, Deprecated, Removed |
    | `fix`                                           | Fixed, or Security                  |
    | `quality`                                       | Changed, or Security                |
    | `maintenance`                                   | None, unless end users see it       |
    | `step`, `refactor`, `style`, `chore`, `version` | None                                |
    | Flagged `BREAKING`                              | A breaking change                   |
    | Flagged `INCOMPAT`                              | None: internal only                 |

4.  Reconcile the "unreleased" section with the headline changes:

    - Keep the exact wording of each entry that is still accurate. A human
      may have written or moderated it.

    - Revise an entry whose change has since grown or been altered, and merge
      entries that turn out to describe one change.

    - Remove an entry whose change was reverted within the range, or released
      before the baseline.

    - If an entry has no matching commit in the range and neither removal
      condition applies, keep it and report it. A human may have written it
      ahead of the work.

    - Add an entry for each headline change no entry yet covers. Where there is
      no "unreleased" section, create one above the most recent released
      section, in the changelog's heading style, eg. `## [Unreleased]`.

5.  Leave the edits in the trunk's worktree. Do not stage or commit the
    changelog: committing it is a separate task, for a human or another tool to
    take on. Then verify them. The script exits 0 only if nothing but the
    changelog changed, and every released section is byte-for-byte as it was.
    Where it exits 2, fix your edits and run it again.

    ```sh
    "$skill_dir/scripts/logchanges-range.sh" check <trunk_worktree>
    ```

6.  Report. Open with `updated` where you edited the changelog, or
    `no changes` if it was already accurate, then give the trunk's worktree
    path, so the caller knows where to commit. Also list any commit you left
    out where the call was close, so a human can overrule you.

## Rules

- You MUST edit the changelog only on the development trunk, so that every
  branch cut from the trunk afterwards inherits one account of the next
  release, rather than each branch carrying its own conflicting version of it.

- You MUST NOT switch the branch checked out in any worktree, and you MUST
  edit the trunk's worktree only after the script has found it clean. Each
  worktree belongs to whoever works in it, and uncommitted changes there are
  someone's work in progress, which your edits would tangle with.

- You MUST write each new or revised entry as a complete sentence, from the end
  user's side of the change: what they can now do, what behaves differently,
  or what they must change — "the API now returns 429 when a client exceeds
  its rate limit", not "add rate limiting middleware".

- An entry MUST NOT carry a commit type, a commit flag, or a commit subject
  copied verbatim. A changelog that restates `git log` adds nothing.

- An entry for a breaking change MUST say so plainly, with the changelog's own
  marker where it has one, and say what end users must do in response.

- The "unreleased" section MUST read as finished release history after every
  run, because it is promoted word for word when a version is prepared.

- You MUST NOT edit a released section. Where you find an error in one, report
  it: released sections are the permanent record of what shipped.

- You MUST NOT stage any change, including your own.

- You MUST abort if any Git working tree you read from or write to isn't clean.
  Check each working tree you identify before you make your first edit to any
  files within in. Run `git status --porcelain --untracked-files=normal` in each
  working tree. Any output means the working tree has staged, unstaged, or
  untracked changes. Report those paths and abort. You MUST NOT stash, stage,
  commit, or discard anything to get past this check. This check applies only
  only to the parts of a filesystem that fall within a Git repository.

## Edge cases

- If the script's `prepare` command refuses, ie. exits 2, then abort and report
  its message. It covers a missing trunk, a refused `git worktree add`, a dirty
  trunk worktree, a changelog whose latest release falls outside the pipeline's
  version series, and a released version with no tag. Do not create the trunk,
  remove or prune any worktree, or tag a release to get past a refusal.

## Examples

- Commits since the baseline, in a changelog whose released sections group
  entries under Keep a Changelog headings:

  ```plaintext
  step: extract csv writer
  step: add json writer
  behavior: add format option to export
  fix: keep header row in json export
  behavior: return 429, not 503, when rate limited - BREAKING
  fix: escape apostrophes in search query
  fix: align columns in --help output
  refactor: simplify config loader
  ```

  The steps fold into the export entry. The header-row fix gets no entry,
  because that defect never shipped. The help-text fix is too minor, and the
  refactor is invisible to end users.

  ```md
  ## [Unreleased]

  ### Added

  - The `export` command accepts a `--format` option, which writes CSV or
    JSON.

  ### Changed

  - Breaking: the API now returns 429 Too Many Requests, not 503, when a
    client exceeds its rate limit. Clients that retry on 503 should also retry
    on 429.

  ### Fixed

  - Searching for a term that contains an apostrophe no longer returns no
    results.
  ```
