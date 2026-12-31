# Triage pipeline

These scripts surround the [**`triage`**](../../skills/triage/) skill. They
collect a GitHub issue for it to assess, check the JSON that it returns, and
update the issue.

| Script       | What it does                                                         |
| ------------ | -------------------------------------------------------------------- |
| `collect.sh` | Writes the issue, and the other open issues, to a directory.         |
| `check.py`   | Validates the instructions, and checks them against the code.        |
| `render.py`  | Prints the checked instructions, or only the brief, as Markdown.     |
| `apply.py`   | Labels the issue, posts a comment, and optionally closes the issue.  |

Each script describes its arguments, output, and exit codes in a comment at the
top of the file. They need `jq`, Python 3.10 or later, and an authenticated
[`gh`](https://cli.github.com/) CLI.

## Triaging an issue

Run everything from the root of a worktree of the issue's repository. In this
example, `skills` is the path to a clone of this repository, and Claude Code
runs the triage.

```sh
pipeline="$skills/pipeline/triage"
schema="$skills/skills/triage/assets/triage-instructions.schema.json"
out=$(mktemp -d)

sh "$pipeline/collect.sh" 42 "$out"

claude --print --output-format json --json-schema "$(cat "$schema")" \
  --tools "Read,Glob,Grep" --add-dir "$out" -- \
  "/triage Triage the issue in $out/issue.md. Known issues are in $out/known-issues.md." |
  jq .structured_output >"$out/instructions.json"

python3 "$pipeline/check.py" "$out" "$out/instructions.json" >"$out/checked.json"
python3 "$pipeline/render.py" "$out/checked.json"
python3 "$pipeline/apply.py" --dry-run "$out" "$out/checked.json"
```

The last two commands print the instructions, and what would be done to the
issue. If you agree with them, run `apply.py` again without `--dry-run`. Add
`--close` to close an issue that is a duplicate or has been declined.

If `check.py` fails, send its error messages back to the agent and ask for a
corrected response. Stop after one retry.

If the project records its scope decisions outside the codebase, name the files
in the prompt.

To find issues that need triage, list those with no labels:

```sh
gh issue list --search "no:label sort:created-asc"
```

## Passing on the brief

If the issue is ready for an agent, print the brief on its own and use it as the
next agent's prompt. If a bug's brief has no "Cause" section, have the bug
diagnosed first.

```sh
python3 "$pipeline/render.py" --brief "$out/checked.json" >"$out/brief.md"
```

## Labels

[`labels.json`](./labels.json) maps each type, severity, and disposition to a
label, or to `null` for no label. By default, issues that are ready or need more
information get no label for that, but the comment says so.

To use other names, copy the file, change it, and pass it to `apply.py` with
`--labels`.

Create the labels first. If one doesn't exist, `apply.py` fails before it
changes anything. For example, this creates the default severity labels:

```sh
for severity in critical high medium low; do
  gh label create "severity: $severity"
done
```

`apply.py` removes any label in the map that no longer applies, even if a person
added it. It leaves all other labels alone.

## Limitations

- The agent looks for duplicates only among the newest 100 open issues. Use
  `--known` to change the number. Closed issues aren't included.

- `apply.py` doesn't create the issues listed in `separate_issues`. It names
  them in the comment.

- `apply.py` never posts a brief that is meant for a person, because the issue
  may need private handling. Use `render.py` to read it.

- If the issue changes after you collect it, `apply.py` refuses to update it.
  Triage it again.

## Security

Anyone who can file an issue, or comment on one, can put text in the agent's
prompt.

- Run the agent with read-only tools, and without the credentials for your issue
  tracker. Only `collect.sh` and `apply.py` need them.

- Use a checkout that contains no secrets, because the instructions can quote
  any file that the agent can read.

- Read the instructions before you apply them, and before you pass a brief to
  another agent. That agent may be able to change code and run commands.
