# Commit pipeline

These scripts surround the [**`commit`**](../../skills/commit/) skill. They
collect the staged changes for it to describe, check the message that it writes,
and make the commit.

| Script       | What it does                                                       |
| ------------ | ------------------------------------------------------------------ |
| `collect.sh` | Writes the staged diff, and the recent commits, to a directory.    |
| `commit.py`  | Checks the message's format, and commits the staged changes.       |

Each script describes its arguments, output, and exit codes in a comment at the
top of the file. They need Git, `jq`, and Python 3.10 or later.

## Making a commit

Stage the changes you want to commit, then run everything from that worktree. In
this example, `skills` is the path to a clone of this repository, and Claude
Code writes the message.

```sh
pipeline="$skills/pipeline/commit"
out=$(mktemp -d)

sh "$pipeline/collect.sh" "$out"

claude --print --tools "Read,Write,Glob,Grep" --add-dir "$out" \
  --allowedTools "Edit(/$out/message.txt)" -- \
  "/commit Write a commit message for the diff in $out/diff.patch. The recent commits are in $out/log.txt. Save the message as $out/message.txt."

python3 "$pipeline/commit.py" "$out" "$out/message.txt"
```

The agent prints its status and the path of the file. `--allowedTools` lets it
write that one file, and nothing else unless your own settings allow it. An
`Edit` rule covers every tool that changes files, and the extra slash marks the
path as absolute.

To stage every change in the worktree first, including untracked files, run
`collect.sh` with `--all`.

Add anything else that the agent should know to the end of the prompt, such as
"It closes #123" or "This is a temporary change".

To check the message without committing, run `commit.py` with `--dry-run`.

## If the message is rejected

If `commit.py` exits with status 3, or a commit hook rejects the message, run
the agent again. Add the rejected message and the errors to the prompt. Stop
after one retry.

If a hook fails for any other reason, such as a lint error, fix the problem and
start again from `collect.sh`. The changes stay staged.

## Refusals

`collect.sh` refuses to run if:

- nothing is staged;
- `HEAD` is detached;
- a merge, rebase, cherry-pick, or revert is in progress, because a commit could
  conclude it; or
- the branch is named `test`, `ready`, or `release`, with or without a prefix
  such as `latest/`. These trunks only move by fast-forward.

`commit.py` refuses to commit if there is no message, which usually means that
the agent aborted. The agent's response gives the reason. It also refuses if the
branch, its head commit, or the staged changes have changed since you ran
`collect.sh`.

`collect.sh` deletes any `message.txt` in the output directory. If you give the
message another name, delete the old one yourself before you run the agent
again.

## Limitations

- `commit.py` checks only what code can judge. It can't tell whether the type
  fits the change, or whether the description is accurate.

- There is no limit on the size of the diff. A large one, such as a new lock
  file, can fill the agent's context.

## Security

The diff can contain text that someone else wrote, such as a vendored file, and
that text could try to manipulate the agent.

- Let the agent write only its output file, and run it without
  credentials for your Git remote. Neither script pushes anything.

- Don't let the agent write to the rest of the output directory. `commit.py`
  relies on `state.json`.

- Check the message before you push it. Many issue trackers act on footers such
  as `Closes: #123`.
