# Review pipeline

These scripts surround the [**`review`**](../../skills/review/) skill. They
collect a diff for it to review, check the JSON that it writes, and post the
findings to a GitHub pull request.

| Script       | What it does                                                         |
| ------------ | -------------------------------------------------------------------- |
| `collect.sh` | Writes the diff, the author's intent, and the commit IDs to a directory. |
| `check.py`   | Validates the findings, corrects line numbers, and adds a verdict.   |
| `publish.py` | Posts the checked findings to a pull request, as one review.         |
| `render.py`  | Prints the checked findings as Markdown.                             |

Each script describes its arguments, output, and exit codes in a comment at the
top of the file. They need Git, `jq`, and Python 3.10 or later. Working with
pull requests also needs an authenticated [`gh`](https://cli.github.com/) CLI.

## Reviewing a pull request

Check out the pull request's head commit in a worktree with no uncommitted
changes, and run everything from there. In this example, `skills` is the path to
a clone of this repository, and Claude Code runs the review.

```sh
pipeline="$skills/pipeline/review"
out=$(mktemp -d)

sh "$pipeline/collect.sh" --pr 482 "$out"

claude --print --tools "Read,Write,Glob,Grep" --add-dir "$out" \
  --allowedTools "Edit(/$out/findings.json)" -- \
  "/review Review the diff in $out/diff.patch. The intent is in $out/intent.md. Save the findings as $out/findings.json."

python3 "$pipeline/check.py" "$out" "$out/findings.json" >"$out/checked.json"
python3 "$pipeline/publish.py" --dry-run "$out" "$out/checked.json"
```

The agent prints its status and the path of the file. `--allowedTools` lets it
write that one file, and nothing else unless your own settings allow it. An
`Edit` rule covers every tool that changes files, and the extra slash marks the
path as absolute.

The last command prints the review without posting it. Remove `--dry-run` to
post it. If there is a specification, name it in the prompt.

If `check.py` fails, send its error messages back to the agent and ask it to
correct the file. Stop after one retry. If there is no file, read the agent's
response to find out why.

Not every harness can use files outside the project. In those cases, put the
diff and intent in the prompt, and name an output path in the project that Git
ignores.

## Reviewing a branch

Before you open a pull request, compare the branch with its base and read the
result as Markdown.

```sh
sh "$pipeline/collect.sh" --base latest/dev "$out"
# Run the review and check.py, as before.
python3 "$pipeline/render.py" "$out/checked.json"
```

## Security

The author of a change controls the diff and the description, and could use them
to try to manipulate the agent.

- Let the agent write only its output file, and run it without the
  credentials for your code review system. Only `collect.sh` and `publish.py`
  need them.

- Don't let the agent write to the rest of the output directory. `meta.json`
  decides which pull request `publish.py` posts to.

- Use a checkout that contains no secrets, because findings can quote any file
  that the agent can read.

- Don't treat the verdict as an approval. `publish.py` only ever posts a
  comment.
