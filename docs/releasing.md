# Releasing

This repository has two permanent branches.

- **`latest/dev`** is the development trunk. All changes are committed here.

- **`latest/release`** is the release trunk, and the default branch on GitHub.
  It always points at the latest release. This is the version users get when
  they install the skills or clone the repository.

To make a release, tag a commit on `latest/dev` and push the tag. The
[release workflow](../.github/workflows/release.yaml) then fast-forwards
`latest/release` to the tagged commit.

You cannot commit, push, or merge to `latest/release` directly. A GitHub ruleset
blocks everyone, including administrators. Only the release workflow can update
the branch, using a
[deploy key](./repository-settings.md#setting-up-the-release-deploy-key).

## Steps

1.  **Determine the version number.**

    Use [Semantic Versioning](https://semver.org/) – `MAJOR.MINOR.PATCH`.

    - `PATCH`. Backward-compatible bug fixes.
    - `MINOR`. New skills or extensions to existing ones.
    - `MAJOR`. Removal of existing skills.

    Changes to an existing skill do NOT count as breaking changes, even when
    you expect them to affect agent behavior. Increment `MAJOR` only when
    removing skills from the collection.

2.  **Update `CHANGELOG.md`.**

    Add a new section at the top of the file for the release. Example:

    ```md
    ## [0.0.0] - YYYY-MM-DD

    - step: increment toward new feature - EXPERIMENT
    - maintenance: update dependencies
    - fix: fix a bug - INCOMPAT
    - chore: update readme
    - refactor: refactor code
    - quality: cut p95 latency on the search endpoint
    ```

    Commit the changelog update:

    ```sh
    git add CHANGELOG.md
    git commit -m "version: <version>"
    ```

3.  **Tag the release.**

    ```sh
    git tag -a v<version>
    ```

    This tags the `HEAD` commit. To release an earlier commit on `latest/dev`,
    add its SHA to the end of the command. The tag must be annotated (`-a`).

4.  **Write a release message.**

    Git opens your editor for the tag message. Everything below the first line
    becomes the GitHub release notes.

    ```
    v0.0.0

    - step: increment toward new feature - EXPERIMENT
    - maintenance: update dependencies
    - fix: fix a bug - INCOMPAT
    - chore: update readme
    - refactor: refactor code
    - quality: cut p95 latency on the search endpoint
    ```

5.  **Push the commit and its tag to the remote.**

    ```sh
    git push --follow-tags
    ```

## What happens next

Pushing a `v<major>.<minor>.<patch>` tag triggers the release workflow. It does
the following:

1.  Runs `./run/check` and `./run/test` against the tagged commit.
2.  Verifies that the tag is annotated and that its commit is on `latest/dev`.
3.  Fast-forwards `latest/release` to the tagged commit.
4.  Creates a GitHub release from the tag message.

If any step fails, the later steps do not run. If the cause is outside the
tagged commit, such as a missing deploy key, fix it and re-run the workflow.
Otherwise, commit a fix to `latest/dev` and release it under a new version
number. Never move or reuse a tag that has been pushed.

Pre-release tags, such as `v1.2.0-rc.0`, do not trigger the workflow.
