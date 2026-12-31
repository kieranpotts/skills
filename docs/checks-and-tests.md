# Checks and tests

Two scripts tell you whether a change is safe to commit. Run them from the
repository root, directly or through Make.

| Script        | Make target  | Run it                                  |
| ------------- | ------------ | --------------------------------------- |
| `./run/check` | `make check` | After any change to the collection.     |
| `./run/test`  | `make test`  | After changing a script that has tests. |

Both exit with a nonzero status if anything fails.

## Checking the collection

`./run/check` checks that:

- every skill is listed in `skills.sh.json` and in the readme tables, and
  nothing is listed that doesn't exist;
- no `SKILL.md` depends on another skill;
- every skill passes the
  [validator](../skills/teach/scripts/teach-validate.sh);
- the installer preserves multiline descriptions in Cursor rules;
- every non-interactive skill
  [reports its status](./decisions/0008-one-status-convention/README.md) in the
  same way;
- every readme
  [says how the skill writes its outcome](./decisions/0009-save-every-outcome-to-disk/README.md),
  and the main readme's table agrees; and
- the bundled scripts and the scripts in `pipeline/` and `run/` pass
  [ShellCheck](https://www.shellcheck.net/). This check is skipped if
  ShellCheck isn't installed.

By default it checks your working tree. To check only what you have staged, use
`./run/check --staged`. The pre-commit hook does this for you, once you have
run `pre-commit install`. GitHub Actions also runs the check on every push to a
branch.

## Testing the bundled scripts

`./run/test` runs the [pytest](https://docs.pytest.org/) suite in
[`test/`](../test/). It uses your installed pytest. If you don't have one, it
uses [`uvx`](https://docs.astral.sh/uv/) to run pytest in a temporary
environment.

Any arguments are passed to pytest:

```sh
# Run only the tests with "Check" in their names, and list each one.
./run/test -k Check -v
```

The tests create throwaway Git repositories in the system's temporary directory.
They don't read your Git configuration or touch your own repositories.

The suite covers the following scripts so far:

- the `teach` skill's
  [`teach-validate.sh`](../skills/teach/scripts/teach-validate.sh);
- the [commit](../pipeline/commit/README.md),
  [fix](../pipeline/fix/README.md), and
  [logchanges](../pipeline/logchanges/README.md) pipelines; and
- the [review pipeline](../pipeline/review/README.md) and the
  [triage pipeline](../pipeline/triage/README.md), using a stand-in for the `gh`
  CLI.

Tests reported as `xfailed` record known defects. When you fix one, its test
fails until you remove its `xfail` marker.

GitHub Actions runs the suite on every push to a branch, and again before each
release. The pre-commit hook doesn't, so run it yourself before you commit a
change to a script.

### Adding tests

Name the file after the script, as in `test/test_logchanges_pipeline.py`. For
scripts that need a Git repository, use the fixtures in
[`test/conftest.py`](../test/conftest.py):

- `make_repo` creates a plain repository with a committed changelog.
- `make_bare_layout` clones one into a bare-clone project, with worktrees beside
  `.bare`.

For the validator, use the `skill` fixture in `test/test_teach_validate.py`. It
creates a minimal valid skill. Break one thing, then assert which check fails.
