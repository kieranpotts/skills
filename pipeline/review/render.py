#!/usr/bin/env python3
"""
Render checked findings as Markdown, for reading outside a code review system.

Usage:
  render.py <checked.json>

<checked.json> is the output of `check.py`. Use `-` to read standard input.

Exits 0 on success, 1 on failure, 2 on bad usage.
"""

import json
import sys
from pathlib import Path

DISCLAIMER = "> _AI-generated review._"
VERDICTS = {"approve": "Approve", "request_changes": "Request changes"}
SEVERITIES = ["blocking", "suggestion", "nit", "praise"]


def position(location):
    """Return a location in the form `path:line`."""

    start, end = location["start_line"], location["end_line"]
    lines = str(start) if start == end else f"{start}-{end}"
    deleted = " (deleted)" if location["side"] == "old" else ""
    return f"`{location['path']}:{lines}`{deleted}"


def finding_text(finding, with_position=True):
    """Return one finding as Markdown, opening with its severity label."""

    parts = [f"[{finding['severity'].capitalize()}] **{finding['title'].strip()}**"]
    if with_position and finding["location"]:
        parts.append(position(finding["location"]))
    parts.append(finding["problem"].strip())
    if finding["suggestion"]:
        parts.append(f"Suggestion: {finding['suggestion'].strip()}")
    basis = finding["basis"]
    if basis and basis["type"] != "defect":
        quote = "\n".join(f"> {line}" for line in basis["quote"].strip().split("\n"))
        parts.append(f"{basis['type'].capitalize()}: {basis['source']}\n\n{quote}")
    return "\n\n".join(parts)


def review_text(review, findings, inline=0):
    """
    Return the review as Markdown, with the given findings in full. `inline` is
    the number of findings that appear elsewhere.
    """

    if review["status"] == "aborted":
        return f"{DISCLAIMER}\n\nReview aborted. {review['abort_reason'].strip()}"

    parts = [DISCLAIMER, f"**{VERDICTS[review['verdict']]}**", review["summary"].strip()]
    if inline:
        parts.append(f"Inline comments: {inline}.")
    elif not findings:
        parts.append("No findings.")
    if findings:
        parts.append("## Findings")
        parts += [finding_text(finding) for finding in findings]

    parts.append("## Coverage")
    rows = []
    for category, coverage in review["coverage"].items():
        count = sum(
            finding["category"] == category and finding["severity"] != "praise"
            for finding in review["findings"]
        )
        result = f"{count} finding{'' if count == 1 else 's'}"
        if not coverage["assessed"]:
            result = "not assessed" + (f", {result}" if count else "")
        note = f" — {coverage['note'].strip()}" if coverage["note"] else ""
        rows.append(f"- {category.capitalize()}: {result}{note}")
    parts.append("\n".join(rows))
    return "\n\n".join(parts)


def by_severity(findings):
    return sorted(findings, key=lambda finding: SEVERITIES.index(finding["severity"]))


def load(name):
    """Read a file of checked findings, or standard input."""

    review = json.loads(sys.stdin.read() if name == "-" else Path(name).read_text())
    if not isinstance(review, dict) or "verdict" not in review:
        raise ValueError(f"{name} is not the output of check.py")
    return review


def main(args):
    if len(args) != 1:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    try:
        review = load(args[0])
    except (OSError, ValueError) as error:
        sys.exit(f"render: {error}")
    print(review_text(review, by_severity(review["findings"])))


if __name__ == "__main__":
    main(sys.argv[1:])
