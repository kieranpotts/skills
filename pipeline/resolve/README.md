# Resolve pipeline

The [**`resolve`**](../../skills/resolve/) skill changes the local codebase to
address one review comment. The `threads.sh` script connects it to the review
threads on a GitHub pull request.

| Command              | What it does                               |
| -------------------- | ------------------------------------------ |
| `threads.sh list`    | Prints each open thread as a line of JSON. |
| `threads.sh reply`   | Posts the contents of a file as a reply.   |
| `threads.sh resolve` | Marks a thread as resolved.                |

A comment at the top of the script describes its arguments, output, and exit
codes. It needs an authenticated [`gh`](https://cli.github.com/) CLI. The
examples below also need `jq`.

## Resolving the threads on a pull request

1.  Close the threads you don't want implemented. The agent acts on every
    comment it is given.

2.  Check out the pull request's branch in a worktree with no uncommitted
    changes, and run everything from there.

3.  List the open threads. In this example, `skills` is the path to a clone of
    this repository.

    ```sh
    threads="$skills/pipeline/resolve/threads.sh"
    out=$(mktemp -d)

    sh "$threads" list 482 >"$out/threads.jsonl"
    ```

4.  Turn a thread into a prompt. This example takes the first one.

    ```sh
    thread=$(sed -n 1p "$out/threads.jsonl")
    printf '%s\n' "$thread" | jq -r '
      (.line // .originalLine) as $end
      | "File: \(.path)\nLines: \(.startLine // $end)-\($end)\nComment:\n\(.body)"'
    ```

5.  Run the skill with that prompt, and save its report to `$out/report.txt`.

6.  If the report starts with `Status: complete`, review the change, run the
    tests, then commit and push. If it starts with `Status: aborted`, or has no
    status line, leave the thread open and settle it yourself.

7.  After the push succeeds, reply to the thread and mark it as resolved.

    ```sh
    id=$(printf '%s\n' "$thread" | jq -r .id)
    sh "$threads" reply "$id" "$out/report.txt" &&
      sh "$threads" resolve "$id"
    ```

8.  Repeat from step 4 for the next thread.

## Limitations

- The script returns only the first comment in each thread. If a later reply
  changes the request, write the comment yourself.

- A thread about a whole file has no line number, so the skill can't act on it.

- The agent sees one thread at a time, so it can't tell if two threads conflict.
  Close one of them first.

## Security

Anyone who can comment on the pull request can put text in the agent's prompt.

- Run the agent without network access, or credentials for your code review
  system. Only `threads.sh` and the push need them.

- Tests run code from the pull request. Use a sandbox if you don't trust its
  author.

- Review the change before you commit it.
