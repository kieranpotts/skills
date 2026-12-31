#!/usr/bin/env python3
"""
Post checked findings to a GitHub pull request, as one review.

Usage:
  publish.py [--dry-run] <collected-dir> <checked.json>

<collected-dir> is the output directory of `collect.sh`, which must have been
run with `--pr`. <checked.json> is the output of `check.py`. Use `-` to read it
from standard input. Run from inside a worktree of the same repository. Requires
an authenticated `gh` CLI.

Each finding on a line of the diff becomes an inline comment. Praise, and
findings that aren't on a line of the diff, go in the body of the review.

The review is always a comment, never a formal approval or request for changes.
A formal approval could satisfy a merge gate that is meant for a person.

If this account has already posted a review of the same commit, nothing is
posted. An aborted review is never posted.

Prints the URL of the review. With --dry-run, prints the request instead, and
doesn't contact GitHub. Exits 0 on success, 1 on failure, 2 on bad usage.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

from render import by_severity, finding_text, load, review_text

MARKER = "<!-- skills:review-pipeline -->"
SIDES = {"new": "RIGHT", "old": "LEFT"}

REVIEWS = """
query($owner: String!, $repo: String!, $number: Int!, $endCursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviews(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { url body viewerDidAuthor commit { oid } }
      }
    }
  }
}
"""

CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)


def mute(text):
    """Stop GitHub from notifying anyone that the text mentions."""

    # GitHub ignores mentions in code, so leave that as it is.
    parts = CODE.split(text)
    parts[::2] = [re.sub(r"@(?=\w)", "@\u200b", part) for part in parts[::2]]
    return "".join(parts)


def is_inline(finding):
    location = finding["location"]
    return finding["severity"] != "praise" and bool(location) and location["in_diff"]


def comment(finding):
    location = finding["location"]
    side = SIDES[location["side"]]
    result = {
        "path": location["path"],
        "line": location["end_line"],
        "side": side,
        "body": mute(finding_text(finding, with_position=False)),
    }
    if location["start_line"] != location["end_line"]:
        result |= {"start_line": location["start_line"], "start_side": side}
    return result


def request(review, meta):
    findings = by_severity(review["findings"])
    inline = [finding for finding in findings if is_inline(finding)]
    others = [finding for finding in findings if not is_inline(finding)]
    body = mute(review_text(review, others, inline=len(inline)))
    return {
        "commit_id": meta["head"],
        "event": "COMMENT",
        "body": f"{body}\n\n{MARKER}",
        "comments": [comment(finding) for finding in inline],
    }


def gh(*args, stdin=None):
    try:
        result = subprocess.run(
            ["gh", "api", *args], input=stdin, capture_output=True, text=True
        )
    except FileNotFoundError:
        sys.exit("publish: the gh CLI is not installed")
    if result.returncode != 0:
        # `gh` prints the reason for a rejected request to standard output.
        sys.exit(f"publish: {result.stderr.strip()}\n{result.stdout.strip()}".strip())
    return result.stdout.strip()


def existing_review(meta):
    """Return the URL of this account's earlier review of the commit, if any."""

    nodes = gh(
        "graphql", "--paginate",
        "-F", "owner={owner}", "-F", "repo={repo}", "-F", f"number={meta['pr']}",
        "-f", f"query={REVIEWS}",
        "--jq", ".data.repository.pullRequest.reviews.nodes[] | tojson",
    )  # fmt: skip
    for line in nodes.splitlines():
        node = json.loads(line)
        # Anyone could copy the marker, so check the author too.
        if (
            node["viewerDidAuthor"]
            and MARKER in node["body"]
            and (node["commit"] or {}).get("oid") == meta["head"]
        ):
            return node["url"]
    return None


def main(args):
    dry_run = "--dry-run" in args
    args = [arg for arg in args if arg != "--dry-run"]
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    try:
        meta = json.loads((Path(args[0]) / "meta.json").read_text())
        review = load(args[1])
    except (OSError, ValueError) as error:
        sys.exit(f"publish: {error}")

    if meta["pr"] is None:
        sys.exit("publish: the diff was not collected from a pull request")
    if review["status"] == "aborted":
        sys.exit(f"publish: the review was aborted: {review['abort_reason']}")

    payload = json.dumps(request(review, meta), indent=2, ensure_ascii=False)
    if dry_run:
        print(payload)
        return

    if url := existing_review(meta):
        print("publish: this commit has already been reviewed", file=sys.stderr)
        print(url)
        return

    path = f"repos/{{owner}}/{{repo}}/pulls/{meta['pr']}/reviews"
    print(gh(path, "--input", "-", "--jq", ".html_url", stdin=payload))


if __name__ == "__main__":
    main(sys.argv[1:])
