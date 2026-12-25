# Releasing

We release skills continuously. The `HEAD` commit on `latest/dev` is always the
current production-ready release.

We reserve version tags for important milestones in the project's history.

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

4.  **Write a release message.**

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

The release workflow in GitHub Actions will automatically generate a new GitHub
release from the version tag.
