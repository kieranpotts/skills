#!/usr/bin/env python3
"""
Render checked triage instructions as Markdown.

Usage:
  render.py [--brief] <checked.json>

<checked.json> is the output of `check.py`. Use `-` to read standard input.

By default, prints everything, for a person to read before acting on it. With
--brief, prints only the brief, to pass to whoever does the work. Fails if there
is no brief.

Exits 0 on success, 1 on failure, 2 on bad usage.
"""

import json
import sys
from pathlib import Path


def label(value):
    """Return an identifier as words, eg. "Ready for agent"."""

    return value.replace("_", " ").capitalize()


def bullets(items):
    return "\n".join(f"- {item.strip()}" for item in items)


def questions_text(questions):
    return "\n".join(
        f"{number}. {item['question'].strip()} {item['reason'].strip()}"
        for number, item in enumerate(questions, 1)
    )


def brief_text(brief, level=2):
    """Return a brief as Markdown, leaving out anything that is empty."""

    files = [f"`{path}`" for path in brief["likely_files"]]
    sections = {
        "Problem": brief["problem"],
        "Reproduction": brief["reproduction"],
        "Cause": brief["cause"],
        "Expected behavior": brief["expected_behavior"],
        "Acceptance criteria": bullets(brief["acceptance_criteria"]),
        "Files likely involved": bullets(files),
        "Out of scope": bullets(brief["out_of_scope"]),
    }
    return "\n\n".join(
        f"{'#' * level} {title}\n\n{text.strip()}"
        for title, text in sections.items()
        if text
    )


def triage_text(result):
    """Return everything in the instructions as Markdown."""

    if result["status"] == "aborted":
        return f"Triage aborted. {result['abort_reason'].strip()}"

    facts = [f"Type: {label(result['type'])}"]
    if result["type"] in ("bug", "incident"):
        facts.append(f"Severity: {label(result['severity'] or 'unknown')}")
    if result["duplicate_number"]:
        facts.append(f"Duplicate of: #{result['duplicate_number']}")

    evidence = result["evidence"]
    parts = [
        f"# {label(result['disposition'])}",
        result["summary"].strip(),
        bullets(facts),
        "## Rationale",
        result["rationale"].strip(),
        f"## Evidence: {label(evidence['result']).lower()}",
        evidence["explanation"].strip(),
    ]
    if evidence["locations"]:
        parts.append(
            bullets(
                f"`{item['path']}:{item['line']}`" for item in evidence["locations"]
            )
        )
    if result["questions"]:
        parts += ["## Questions", questions_text(result["questions"])]
    if brief := result["brief"]:
        if brief["human_reason"]:
            parts += ["## Why this needs a person", brief["human_reason"].strip()]
        parts += ["## Brief", brief_text(brief, level=3)]
    if result["separate_issues"]:
        parts.append("## Separate issues")
        parts += [
            f"### {item['title'].strip()}\n\n{label(item['type'])}. "
            f"{item['description'].strip()}"
            for item in result["separate_issues"]
        ]
    return "\n\n".join(parts)


def load(name):
    """Read a file of checked instructions, or standard input."""

    result = json.loads(sys.stdin.read() if name == "-" else Path(name).read_text())
    if not isinstance(result, dict) or "duplicate_number" not in result:
        raise ValueError(f"{name} is not the output of check.py")
    return result


def main(args):
    only_brief = "--brief" in args
    args = [arg for arg in args if arg != "--brief"]
    if len(args) != 1:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    try:
        result = load(args[0])
    except (OSError, ValueError) as error:
        sys.exit(f"render: {error}")

    if not only_brief:
        print(triage_text(result))
    elif result["brief"]:
        print(brief_text(result["brief"]))
    else:
        sys.exit("render: there is no brief")


if __name__ == "__main__":
    main(sys.argv[1:])
