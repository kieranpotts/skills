# Log changes pipeline

These scripts surround the [**`logchanges`**](../../skills/logchanges/) skill.
They collect the log of the commits since the last release, and check the edits
that the agent makes to the changelog.

| Script       | What it does                                                        |
| ------------ | ------------------------------------------------------------------- |
| `collect.sh` | Finds the trunk's worktree, and writes the log to a directory.      |
| `check.sh`   | Checks that only the changelog's "unreleased" section has changed.  |

Each script describes its arguments, output, and exit codes in a comment at the
top of the file. They need Git and `jq`.

## Updating the changelog

Run this from any worktree of the target repository. In this example, `skills`
is the path to a clone of this repository, and Claude Code makes the edits.

```sh
pipeline="$skills/pipeline/logchanges"
out=$(mktemp -d)

sh "$pipeline/collect.sh" "$out"
trunk=$(jq -r .trunk_worktree "$out/meta.json")

(cd "$trunk" && claude --print --tools "Read,Edit" --add-dir "$out" \
  --permission-mode acceptEdits -- \
  "/logchanges Update CHANGELOG.md from the log in $out/log.txt.") \
  >"$out/report.txt"

sh "$pipeline/check.sh" "$trunk"
```

The first line of the report is `Status: complete` or `Status: aborted`. If it
is `complete`, the second line is `Changelog: updated` or
`Changelog: unchanged`.

If `check.sh` fails, discard the edits or correct them yourself. If it passes,
review them, then commit the changelog in the trunk's worktree.

`collect.sh` takes the delivery pipeline from the branch that you have checked
out. To update another pipeline's changelog, name it with `--pipeline`, eg.
`--pipeline v1`.

## Without the scripts

If your repository has a different branch model, collect the log yourself. The
skill needs only the messages of the commits since the last release.

```sh
git log --no-merges v1.4.0..HEAD >/tmp/log.txt
```

Start with a clean working tree, because the agent doesn't check for uncommitted
changes. `collect.sh` does this check for you.

## Security

Anyone whose commits you merge can put text in the agent's prompt.

- Run the agent without a shell, and without credentials for your Git remote.
  Only `collect.sh` needs them, to fetch.

- Review the edits before you commit them.
