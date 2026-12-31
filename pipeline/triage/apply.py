#!/usr/bin/env python3
"""
Carry out checked triage instructions on a GitHub issue.

Usage:
  apply.py [--dry-run] [--close] [--labels <labels.json>] <collected-dir>
           <checked.json>

<collected-dir> is the output directory of `collect.sh`. <checked.json> is the
output of `check.py`. Use `-` to read it from standard input. Requires an
authenticated `gh` CLI.

Sets the issue's labels, then posts one comment. With --close, it also closes an
issue whose disposition is `duplicate` or `decline`.

--labels names a file that maps each type, severity, and disposition to a label,
or to null for no label. The default is `labels.json`, beside this script. The
labels must already exist. Any label in the file that no longer applies is
removed from the issue. Labels that aren't in the file are left alone.

The brief for `ready_for_human` is never posted, because the issue may need
private handling. Read it with `render.py`.

If the issue has changed since it was collected, nothing is done. After a
failure, it is safe to run the same command again. The comment isn't posted
twice. An aborted triage is never applied.

Prints the URL of the comment. With --dry-run, prints what would be done, and
doesn't contact GitHub. Exits 0 on success, 1 on failure, 2 on bad usage.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from render import brief_text, bullets, load, questions_text
from shared import mute

MARKER = "<!-- skills:triage-pipeline -->"
DISCLAIMER = "> _AI-generated triage._"
LABELS = Path(__file__).resolve().parent / "labels.json"
SCHEMA = (
    Path(__file__).resolve().parents[2]
    / "skills/triage/assets/triage-instructions.schema.json"
)
NEXT_STEPS = {
    "ready_for_agent": "This is ready for an agent to work on.",
    "ready_for_human": "This needs a person to work on it.",
    "needs_info": "We need some more information.",
    "duplicate": "Duplicate of #{duplicate_number}",
    "decline": "No work is planned.",
}
CLOSABLE = ("duplicate", "decline")


def load_labels(path):
    """Read a label map. Raise ValueError if it doesn't fit the schema."""

    labels = json.loads(Path(path).read_text())
    properties = json.loads(SCHEMA.read_text())["properties"]
    for group in ("type", "severity", "disposition"):
        values = {value for value in properties[group]["enum"] if value}
        if not isinstance(labels, dict) or set(labels.get(group) or {}) != values:
            raise ValueError(f"{path}: {group} must have the keys {sorted(values)}")
    return labels


def label_changes(result, labels, current):
    """Return the labels to add to the issue, and the labels to remove."""

    # GitHub ignores case in label names.
    current = {name.casefold(): name for name in current}
    wanted, stale = {}, {}
    for group in ("type", "severity", "disposition"):
        value = result[group]
        if value is None:
            # The agent couldn't tell, so keep whatever is there.
            continue
        for key, name in labels[group].items():
            if name:
                (wanted if key == value else stale)[name.casefold()] = name
    add = [name for key, name in wanted.items() if key not in current]
    remove = [current[key] for key in stale if key in current and key not in wanted]
    return add, remove


def comment_text(result):
    disposition = result["disposition"]
    parts = [
        DISCLAIMER,
        NEXT_STEPS[disposition].format(**result),
        result["rationale"].strip(),
    ]
    if result["questions"]:
        parts.append(questions_text(result["questions"]))
    if disposition == "ready_for_agent":
        parts.append(brief_text(result["brief"]))
    if result["separate_issues"]:
        titles = bullets(item["title"] for item in result["separate_issues"])
        parts.append(f"These need issues of their own:\n\n{titles}")
    return mute("\n\n".join(parts)) + f"\n\n{MARKER}"


def gh(*args, stdin=None):
    try:
        result = subprocess.run(
            ["gh", "issue", *args], input=stdin, capture_output=True, text=True
        )
    except FileNotFoundError:
        sys.exit("apply: the gh CLI is not installed")
    if result.returncode != 0:
        sys.exit(f"apply: {result.stderr.strip()}\n{result.stdout.strip()}".strip())
    return result.stdout.strip()


def normalize(text):
    return (text or "").replace("\r\n", "\n").strip()


def posted_comment(before, now, body):
    """
    Return the URL of this comment if an earlier run posted it, or else None.
    Raise ValueError if the issue has changed in any other way.
    """

    for field in ("title", "body"):
        if normalize(before[field]) != normalize(now[field]):
            raise ValueError(f"the {field} has changed")

    old = {item["id"]: normalize(item["body"]) for item in before["comments"]}
    new = {item["id"]: normalize(item["body"]) for item in now["comments"]}
    if any(new.get(key) != text for key, text in old.items()):
        raise ValueError("a comment was edited or deleted")

    url = None
    for item in now["comments"]:
        if item["id"] in old:
            continue
        # Anyone could copy the comment, so check the author too.
        if item["viewerDidAuthor"] and new[item["id"]] == normalize(body):
            url = item["url"]
        else:
            raise ValueError("there is a new comment")
    return url


def dry_run_text(issue, add, remove, close, body):
    return "\n".join(
        [
            f"Issue: {issue['url']}",
            f"Add labels: {', '.join(add) or 'none'}",
            f"Remove labels: {', '.join(remove) or 'none'}",
            f"Close: {'yes' if close else 'no'}",
            "Comment:",
            "",
            body,
        ]
    )


def parse(args):
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=False,
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--close", action="store_true")
    parser.add_argument("--labels", default=LABELS)
    parser.add_argument("collected")
    parser.add_argument("checked")
    return parser.parse_args(args)


def main(args):
    options = parse(args)
    try:
        before = json.loads((Path(options.collected) / "issue.json").read_text())
        labels = load_labels(options.labels)
        result = load(options.checked)
    except (OSError, ValueError) as error:
        sys.exit(f"apply: {error}")
    if result["status"] == "aborted":
        sys.exit(f"apply: the triage was aborted: {result['abort_reason']}")

    body = comment_text(result)
    close = options.close and result["disposition"] in CLOSABLE
    names = [item["name"] for item in before["labels"]]
    if options.dry_run:
        add, remove = label_changes(result, labels, names)
        print(dry_run_text(before, add, remove, close, body))
        return

    # The URL identifies the repository, wherever this is run from.
    issue = before["url"]
    now = json.loads(gh("view", issue, "--json", "title,body,state,labels,comments"))
    try:
        url = posted_comment(before, now, body)
    except ValueError as error:
        sys.exit(f"apply: {error} since the issue was collected; triage it again")
    if now["state"] != "OPEN" and not url:
        sys.exit("apply: the issue is no longer open")

    # Do this first, because it fails if a label doesn't exist.
    names = [item["name"] for item in now["labels"]]
    add, remove = label_changes(result, labels, names)
    if add or remove:
        flags = [f"--add-label={name}" for name in add]
        flags += [f"--remove-label={name}" for name in remove]
        gh("edit", issue, *flags)

    if not url:
        url = gh("comment", issue, "--body-file", "-", stdin=body)

    if close and now["state"] == "OPEN":
        if result["duplicate_number"]:
            gh("close", issue, f"--duplicate-of={result['duplicate_number']}")
        else:
            gh("close", issue, "--reason=not planned")
    print(url)


if __name__ == "__main__":
    main(sys.argv[1:])
