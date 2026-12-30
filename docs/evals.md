# Skill evals

`./run/eval` runs a skill in Claude Code against prepared Git repositories, then
checks the results. It runs each case with the skill and again with a baseline,
so you can see what is the effect of using the skill.

See also [decision record 0002](./decisions/0002-skill-evals/README.md).

> [!WARNING]
> Every eval session costs tokens, and therefore real money. And it can get
> expensive. By default, each case runs six agent sessions — three with the
> skill in the system prompt, and three without it. Be judicious in your
> execution of the eval suite.

## Setup

You need Linux, [Bubblewrap](https://github.com/containers/bubblewrap), Claude
Code, and either pytest or `uv`.

**Run the evals on the host, not in the devcontainer.**

Then give the evals a credential of their own. Use either of these:

- **A subscription token.** Run `claude setup-token` to create one, which needs
  a paid Claude plan. It lasts for a year. Running the evals will count towards
  your plan's usage limits.

  ```sh
  export EVAL_CLAUDE_CODE_OAUTH_TOKEN=…
  ```

- **An API key.** Create one with a spending limit, in an Anthropic account that
  has prepaid credit.

  ```sh
  export EVAL_ANTHROPIC_API_KEY=…
  ```

If you set both, the evals use the subscription token.

The names differ from the usual `CLAUDE_CODE_OAUTH_TOKEN` and
`ANTHROPIC_API_KEY` so that your regular Claude Code sessions don't use these
credentials.

> [!CAUTION]
> The agent can read the credential, and it has network access. Use an API key
> with a spending limit, not a subscription token, for any eval that reads
> content you don't control, such as web pages.

## Running evals

```sh
# Try one run first, to check the setup and the cost.
./run/eval commit --runs 1 -k 'staged_changes and candidate'

# Run every case for one skill.
./run/eval commit

# Do the same, and save the results in eval/results.md.
./run/eval commit --record
```

| Option               | Default                  | Meaning                                                   |
| -------------------- | ------------------------ | --------------------------------------------------------- |
| `--runs N`           | 3                        | Sessions per case, for each version of the skill.         |
| `--baseline REV`     | See below                | A Git revision of the skill, or `none` for no skill.      |
| `--candidate DIR`    | `skills/<skill>`         | Test the copy of the skill in this directory.             |
| `--model ID`         | Set in each test file    | The model to run.                                         |
| `--time-limit SECS`  | 300                      | Stop a session after this long.                           |
| `--budget USD`       | 0.50                     | Stop a session once it has cost this much.                |
| `--record`           | Off                      | Save the results. Needs every case, and no `--candidate`. |

If the skill has uncommitted edits, the baseline is the last committed version.
Otherwise, the baseline is no skill at all.

Any other arguments are passed to pytest.

## Reading the results

Each check shows how many sessions passed, first with the skill and then with
the baseline.

- A "MUST" check has to pass in every session with the skill. If it doesn't,
  the command exits with a nonzero status.

- A "SHOULD" check is reported, but never fails the command.

- The baseline never fails the command.

- Sessions that hit an error or a limit are reported as failures, but their
  checks aren't counted.

- If the API refuses a session outright, for example because the credential is
  wrong, the account has no credit, or your plan has reached its usage limit,
  the whole run stops with the API's message.

Transcripts and the finished repositories are kept in `tmp/evals/`. Read them
when a check fails, because the check itself may be wrong.

Costs are Claude Code's own estimates, at API prices. With a subscription token,
you aren't charged these amounts, but `--budget` still applies to them. A
version of Claude Code that is older than the model doesn't know its price, and
can report several times the real cost. Update Claude Code before you rely on
the figures.

## Confirming that the evals catch a bad skill

Delete a rule from a copy of the skill, and compare it with the original. At
least one check should fail for the copy but not for the baseline.

```sh
mkdir -p tmp && cp -r skills/commit tmp/commit-broken
# Delete the "MUST NOT commit on a branch named…" rule from the copy, then run…
./run/eval commit --candidate tmp/commit-broken -k release
```

## Adding evals

Create `eval/test_<skill>.py`, and set `SKILL` and `MODEL` at the top. Each test
function is one case. It uses the `trial` fixture to prepare the repository, run
the agent, and record checks.

```python
def test_does_something(trial):
    trial.git("init", "-q")
    trial.write("notes.txt", "Hello.\n")

    report = trial.run("The user's prompt.")

    trial.must("says what it did", "notes.txt" in report)
```

Don't name the skill in the prompt. The runner invokes the skill when it's
installed, and gives the baseline the prompt alone.
