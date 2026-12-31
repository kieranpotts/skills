#!/usr/bin/env python3
"""
Check the instructions that a triage agent wrote, and prepare them for use.

Usage:
  check.py <collected-dir> <instructions.json>

<collected-dir> is the output directory of `collect.sh`. <instructions.json> is
the file that the agent wrote. Use `-` to read the instructions from standard
input. Run from the directory that the agent used as
the target codebase, with the same files checked out.

Checks the instructions against the schema and the rules that it can't express.
Checks that each quoted line is in the code, that each file named in the brief
exists, and that a duplicate is one of the known issues. Models often miscount
lines, so if a quote is on a different line, the line number is corrected. If
the right line is ambiguous, the check fails.

Prints the instructions as JSON, with one addition:

  duplicate_number   The number of the original issue. Null if there is none.

Exits 0 on success, 1 if the instructions are invalid, 2 on bad usage. Each
problem is printed to standard error, so that it can be sent back to the agent.
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shared import blank, schema_errors

SCHEMA = (
    Path(__file__).resolve().parents[2]
    / "skills/triage/assets/triage-instructions.schema.json"
)
READY = ("ready_for_agent", "ready_for_human")


def aborted_errors(result):
    errors = []
    if blank(result["abort_reason"]):
        errors.append("response.abort_reason: say why the triage was aborted")
    for field in (
        "type", "severity", "disposition", "rationale", "duplicate_of", "questions",
        "brief", "separate_issues",
    ):  # fmt: skip
        if result[field]:
            errors.append(f"response.{field}: must be empty in an aborted triage")
    return errors


def rule_errors(result):
    """Return the ways in which a result breaks rules the schema can't express."""

    if result["status"] == "aborted":
        return aborted_errors(result)

    errors = []

    def expect(condition, field, message):
        if not condition:
            errors.append(f"response.{field}: {message}")

    disposition = result["disposition"]
    brief = result["brief"]
    evidence = result["evidence"]

    expect(result["abort_reason"] is None, "abort_reason", "must be null")
    expect(not blank(result["summary"]), "summary", "must not be blank")
    expect(not blank(result["rationale"]), "rationale", "must not be blank")
    expect(result["type"], "type", "must not be null in a complete triage")
    expect(disposition, "disposition", "must not be null in a complete triage")
    expect(
        result["severity"] is None or result["type"] in ("bug", "incident"),
        "severity",
        "must be null unless the type is bug or incident",
    )
    expect(
        not blank(evidence["explanation"]), "evidence.explanation", "must not be blank"
    )
    expect(
        evidence["result"] != "not_checked" or not evidence["locations"],
        "evidence.locations",
        "must be empty if the code was not checked",
    )

    # Each of these fields goes with particular dispositions, and no others.
    for field, dispositions in {
        "duplicate_of": ("duplicate",),
        "questions": ("needs_info",),
        "brief": READY,
    }.items():
        names = " or ".join(dispositions)
        if disposition in dispositions:
            expect(result[field], field, f"must not be empty for {names}")
        else:
            expect(not result[field], field, f"must be empty unless {names}")

    for index, item in enumerate(result["questions"]):
        for field in ("question", "reason"):
            where = f"questions[{index}].{field}"
            expect(not blank(item[field]), where, "must not be blank")

    if brief:
        for field in ("problem", "expected_behavior"):
            expect(not blank(brief[field]), f"brief.{field}", "must not be blank")
        expect(
            any(not blank(item) for item in brief["acceptance_criteria"]),
            "brief.acceptance_criteria",
            "must have at least one entry",
        )
        if disposition == "ready_for_human":
            expect(
                not blank(brief["human_reason"]),
                "brief.human_reason",
                "say why this needs a person",
            )
        else:
            expect(
                brief["human_reason"] is None,
                "brief.human_reason",
                "must be null unless ready_for_human",
            )
    return errors


def find_file(root, path):
    """Return a file in the codebase. Raise ValueError if it isn't there."""

    file = (root / path).resolve()
    # Never read a file outside the codebase, because quotes confirm its content.
    if not file.is_relative_to(root) or not file.is_file():
        raise ValueError(f"{path} is not a file in the codebase")
    return file


def locate(location, root):
    """Return a location with the right line. Raise ValueError if it's wrong."""

    path, line = location["path"], location["line"]
    quote = location["quote"].strip()
    if not quote:
        raise ValueError("quote must not be blank")
    text = find_file(root, path).read_bytes().decode(errors="replace")
    matches = [n for n, item in enumerate(text.split("\n"), 1) if item.strip() == quote]
    if not matches:
        raise ValueError(f"quote is not a line of {path}")
    if line not in matches:
        if len(matches) > 1:
            lines = ", ".join(map(str, matches))
            raise ValueError(f"quote is not on line {line} of {path}, but is on {lines}")
        line = matches[0]
    return {**location, "line": line}


def duplicate_number(reference, issue, known):
    """Return the number of the original issue. Raise ValueError if unknown."""

    repository = issue["url"].rpartition("/")[0]
    pattern = rf"(?:#|{re.escape(repository)}/)?(\d+)"
    match = re.fullmatch(pattern, reference.strip())
    if not match or int(match[1]) not in known:
        raise ValueError(f"{reference} is not one of the known issues")
    return int(match[1])


def check(result, issue, known, root):
    """Return the prepared instructions, and any errors."""

    schema = json.loads(SCHEMA.read_text())
    errors = schema_errors(result, schema, schema) or rule_errors(result)
    if errors:
        return None, errors

    locations = []
    for index, location in enumerate(result["evidence"]["locations"]):
        try:
            locations.append(locate(location, root))
        except ValueError as error:
            errors.append(f"response.evidence.locations[{index}]: {error}")

    for index, path in enumerate((result["brief"] or {}).get("likely_files", [])):
        try:
            find_file(root, path)
        except ValueError as error:
            errors.append(f"response.brief.likely_files[{index}]: {error}")

    original = None
    if result["duplicate_of"]:
        try:
            original = duplicate_number(result["duplicate_of"], issue, known)
        except ValueError as error:
            errors.append(f"response.duplicate_of: {error}")

    evidence = {**result["evidence"], "locations": locations}
    return {**result, "evidence": evidence, "duplicate_number": original}, errors


def main(args):
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    collected = Path(args[0])
    try:
        issue = json.loads((collected / "issue.json").read_text())
        known = json.loads((collected / "known.json").read_text())
        text = sys.stdin.read() if args[1] == "-" else Path(args[1]).read_text()
    except (OSError, ValueError) as error:
        sys.exit(f"check: {error}")

    try:
        result = json.loads(text)
    except ValueError as error:
        sys.exit(f"check: the instructions are not valid JSON: {error}")

    checked, errors = check(result, issue, known, Path.cwd().resolve())
    if errors:
        sys.exit("\n".join(f"check: {error}" for error in errors))
    print(json.dumps(checked, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
