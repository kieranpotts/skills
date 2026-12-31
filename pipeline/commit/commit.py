#!/usr/bin/env python3
"""
Check the message that an agent wrote, and commit the staged changes with it.

Usage:
  commit.py [--dry-run] <collected-dir> <message.txt>

<collected-dir> is the output directory of `collect.sh`. <message.txt> is the
agent's whole response, which starts with a status line. Use `-` to read it from
standard input. Run from inside the same worktree.

Checks the parts of the message format that code can judge. If the branch, its
head commit, or the staged changes are no longer what `collect.sh` recorded,
nothing is committed, because the message may not describe them.

The repository's own hooks run as usual, and can reject the commit. After any
failure, the changes stay staged. Nothing is ever pushed.

Prints the new commit's full hash. With --dry-run, prints the message, and
doesn't commit. Exits as follows. Problems are printed to standard error.

  0  Success.
  1  The commit was refused or failed, or the agent aborted.
  2  Bad usage.
  3  The response has no status line, or the message breaks the format. Send the
     errors back to the agent.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

COMPLETE = "Status: complete"
ABORTED = "Status: aborted"
MAX_SUBJECT = 72
TYPES = (
    "behavior", "quality", "fix", "step", "refactor", "style", "maintenance", "chore",
    "create", "update", "delete",
)  # fmt: skip
FLAGS = ("BREAKING", "INCOMPAT", "WIP", "TEMPORARY", "EXPERIMENT")
FLAG = re.compile(rf" - (?:{'|'.join(FLAGS)})$")
DESCRIPTION = re.compile(r"[a-z0-9][a-z0-9 `'\"\-.,:;/()#+*_&%=<>@]*")


def message_errors(message):
    """Return the ways in which a message breaks the skill's format."""

    lines = message.split("\n")
    subject = lines[0]
    kind, separator, rest = subject.partition(": ")
    if not separator or kind not in TYPES:
        return [
            "the first line must be `<type>: <description>`, where the type is one of "
            + ", ".join(TYPES)
        ]

    errors = []
    description = FLAG.sub("", rest)
    if not DESCRIPTION.fullmatch(description):
        errors.append(
            "the description must start with a lowercase letter or a digit, and use "
            "only lowercase ASCII letters, digits, spaces, and the permitted "
            f"punctuation; the only flags are {', '.join(FLAGS)}"
        )
    if description.endswith((".", " ")):
        errors.append("the description must not end with a period or a space")
    if len(subject) > MAX_SUBJECT:
        errors.append(
            f"the first line has {len(subject)} characters, and the limit is "
            f"{MAX_SUBJECT}"
        )
    if len(lines) > 1 and lines[1].strip():
        errors.append("the second line must be blank")
    return errors


def git(*args):
    """Return a command's output, or None if it fails."""

    result = subprocess.run(["git", *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def current_state():
    return {
        "branch": git("symbolic-ref", "--quiet", "--short", "HEAD"),
        "head": git("rev-parse", "--verify", "--quiet", "HEAD"),
        "tree": git("write-tree"),
    }


def main():
    parser = argparse.ArgumentParser(
        usage="commit.py [--dry-run] <collected-dir> <message.txt>"
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("collected", type=Path)
    parser.add_argument("message")
    options = parser.parse_args()

    try:
        collected = json.loads((options.collected / "state.json").read_text())
        if options.message == "-":
            message = sys.stdin.read()
        else:
            message = Path(options.message).read_text()
    except (OSError, ValueError) as error:
        sys.exit(f"commit: {error}")

    status, _, message = message.strip().partition("\n")
    message = message.strip()
    if status.rstrip() == ABORTED:
        sys.exit(f"commit: the agent aborted: {message.removeprefix('Reason:').strip()}")
    if status.rstrip() == COMPLETE:
        errors = message_errors(message)
    else:
        errors = [f"the first line must be `{COMPLETE}` or `{ABORTED}`"]
    if errors:
        for error in errors:
            print(f"commit: {error}", file=sys.stderr)
        sys.exit(3)

    state = current_state()
    changed = [name for name in state if state[name] != collected.get(name)]
    if changed:
        sys.exit(f"commit: changed since collection: {', '.join(changed)}; collect again")

    if options.dry_run:
        print(message)
        return

    # Keep lines that start with "#", whatever the user's configuration says. Send
    # the output of Git and its hooks to standard error, to leave only the hash.
    result = subprocess.run(
        ["git", "commit", "--quiet", "--cleanup=whitespace", "--file=-"],
        input=message + "\n",
        stdout=sys.stderr,
        text=True,
    )
    if result.returncode != 0:
        sys.exit("commit: git did not make the commit")
    print(git("rev-parse", "HEAD"))


if __name__ == "__main__":
    main()
