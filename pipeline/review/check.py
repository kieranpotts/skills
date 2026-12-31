#!/usr/bin/env python3
"""
Check the findings that a reviewer returned, and prepare them for delivery.

Usage:
  check.py <collected-dir> <findings.json>

<collected-dir> is the output directory of `collect.sh`. Use `-` to read the
findings from standard input. Run from inside a worktree of the same repository.

Checks the findings against the schema, and each quoted line against the code.
Models often miscount lines, so if the quote is on a different line, the line
numbers are corrected. If the right line is ambiguous, the check fails.

Prints the findings as JSON, with two additions:

  verdict            "request_changes" if any finding is blocking, otherwise
                     "approve". Null if the review was aborted.
  location.in_diff   Whether a code review system can attach a comment there.

Exits 0 on success, 1 if the findings are invalid, 2 on bad usage. Each problem
is printed to standard error, so that it can be sent back to the reviewer.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

SCHEMA = (
    Path(__file__).resolve().parents[2]
    / "skills/review/assets/review-findings.schema.json"
)

TYPES = {
    "array": list,
    "boolean": bool,
    "integer": int,
    "null": type(None),
    "object": dict,
    "string": str,
}

# The JSON Schema keywords that this script understands.
ANNOTATIONS = {"$schema", "title", "description", "definitions"}
KEYWORDS = {
    "$ref", "type", "enum", "required", "properties", "additionalProperties", "items",
}  # fmt: skip

HUNK = re.compile(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def is_type(value, name):
    # In Python, booleans are integers.
    if isinstance(value, bool):
        return name == "boolean"
    return isinstance(value, TYPES[name])


def schema_errors(value, schema, root, where="response"):
    """Return the ways in which a value breaks the schema."""

    unknown = set(schema) - ANNOTATIONS - KEYWORDS
    if unknown:
        raise NotImplementedError(f"schema keywords: {sorted(unknown)}")

    if "$ref" in schema:
        definition = root["definitions"][schema["$ref"].rpartition("/")[2]]
        return schema_errors(value, definition, root, where)

    types = schema["type"]
    types = [types] if isinstance(types, str) else types
    if not any(is_type(value, name) for name in types):
        return [f"{where}: must be {' or '.join(types)}"]
    if "enum" in schema and value not in schema["enum"]:
        return [f"{where}: must be one of {json.dumps(schema['enum'])}"]

    errors = []
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{where}: {name} is missing")
        for name, item in value.items():
            if name in properties:
                errors += schema_errors(item, properties[name], root, f"{where}.{name}")
            elif schema.get("additionalProperties") is False:
                errors.append(f"{where}: {name} is not a known field")
    elif isinstance(value, list):
        for index, item in enumerate(value):
            errors += schema_errors(item, schema["items"], root, f"{where}[{index}]")
    return errors


def blank(text):
    return text is None or not text.strip()


def rule_errors(review):
    """Return the ways in which a review breaks rules the schema can't express."""

    errors = []
    aborted = review["status"] == "aborted"

    if aborted and blank(review["abort_reason"]):
        errors.append("response.abort_reason: say why the review was aborted")
    if aborted and review["findings"]:
        errors.append("response.findings: an aborted review can't have findings")
    if not aborted and review["abort_reason"] is not None:
        errors.append("response.abort_reason: must be null in a complete review")
    if not aborted and blank(review["summary"]):
        errors.append("response.summary: must not be blank")

    for category, coverage in review["coverage"].items():
        where = f"response.coverage.{category}"
        if aborted and coverage["assessed"]:
            errors.append(f"{where}.assessed: must be false in an aborted review")
        if not aborted and not coverage["assessed"] and blank(coverage["note"]):
            errors.append(f"{where}.note: say why the category was not assessed")

    for index, finding in enumerate(review["findings"]):
        where = f"response.findings[{index}]"
        for field in ("title", "problem"):
            if blank(finding[field]):
                errors.append(f"{where}.{field}: must not be blank")
        if finding["severity"] != "praise":
            if blank(finding["suggestion"]):
                errors.append(f"{where}.suggestion: only praise can omit this")
            if finding["basis"] is None:
                errors.append(f"{where}.basis: only praise can omit this")
        basis = finding["basis"]
        if basis and basis["type"] != "defect":
            for field in ("source", "quote"):
                if blank(basis[field]):
                    errors.append(f"{where}.basis.{field}: must not be blank")
    return errors


def parse_diff(text):
    """
    Return the changed files, keyed by path. Each has its path on either side,
    and the range of lines that each hunk covers on either side.
    """

    files = {}
    old = current = None
    # Lines left in the hunk. Until these run out, a line that starts with
    # "---" or "+++" is content, not a header.
    left = {"old": 0, "new": 0}

    for line in text.split("\n"):
        if left["old"] > 0 or left["new"] > 0:
            if not line.startswith(("+", "\\")):
                left["old"] -= 1
            if not line.startswith(("-", "\\")):
                left["new"] -= 1
        elif line.startswith("--- "):
            old = side_path(line)
        elif line.startswith("+++ "):
            new = side_path(line)
            current = {"old": old, "new": new, "hunks": []}
            files[new or old] = current
        elif match := HUNK.match(line):
            start = {"old": int(match[1]), "new": int(match[3])}
            left = {"old": int(match[2] or 1), "new": int(match[4] or 1)}
            current["hunks"].append(
                {side: range(start[side], start[side] + left[side]) for side in left}
            )
    return files


def side_path(header):
    """Return the path from a "---" or "+++" line, or None for a missing file."""

    # Git ends the line with a tab if the path contains a space.
    path = header[4:].removesuffix("\t")
    return None if path == "/dev/null" else path[2:]


def read_lines(revision, path):
    """Return a file's lines at a revision, or None if there is no such file."""

    result = subprocess.run(
        ["git", "cat-file", "blob", f"{revision}:{path}"], capture_output=True
    )
    if result.returncode != 0:
        return None
    lines = result.stdout.decode(errors="replace").split("\n")
    return lines[:-1] if lines[-1] == "" else lines


def locate(location, files, meta):
    """Correct a location and add `in_diff`. Raise ValueError if it's wrong."""

    side = location["side"]
    path = location["path"]
    if path not in files:
        # The reviewer may have given the old name of a renamed file.
        path = next((new for new, file in files.items() if file["old"] == path), path)
    file = files.get(path, {"old": path, "new": path, "hunks": []})

    revision = meta["head"] if side == "new" else meta["base"]
    lines = read_lines(revision, file[side]) if file[side] else None
    if lines is None:
        raise ValueError(f"{path} does not exist on the {side} side")

    quote = location["quote"].strip()
    if not quote:
        raise ValueError("quote must not be blank")

    start, end = location["start_line"], location["end_line"]
    if end < start:
        raise ValueError("end_line is before start_line")

    hunks = [hunk[side] for hunk in file["hunks"]]
    matches = [n for n, line in enumerate(lines, 1) if line.strip() == quote]
    if start not in matches:
        in_hunks = [n for n in matches if any(n in hunk for hunk in hunks)]
        candidates = matches if len(matches) == 1 else in_hunks
        if not matches:
            raise ValueError(f"quote is not a line of {path} on the {side} side")
        if len(candidates) != 1:
            raise ValueError(
                f"quote is not on line {start} of {path}, but is on lines "
                + ", ".join(map(str, matches))
            )
        end += candidates[0] - start
        start = candidates[0]

    # A comment has to start and end in the same hunk.
    hunk = next((hunk for hunk in hunks if start in hunk), None)
    end = min(end, hunk[-1] if hunk else len(lines))
    return {
        **location,
        "path": path,
        "start_line": start,
        "end_line": end,
        "in_diff": hunk is not None,
    }


def check(review, diff, meta):
    """Return the prepared review, and any errors."""

    schema = json.loads(SCHEMA.read_text())
    errors = schema_errors(review, schema, schema) or rule_errors(review)
    if errors:
        return None, errors

    files = parse_diff(diff)
    findings = []
    for index, finding in enumerate(review["findings"]):
        if finding["location"]:
            try:
                location = locate(finding["location"], files, meta)
                finding = {**finding, "location": location}
            except ValueError as error:
                errors.append(f"response.findings[{index}].location: {error}")
        findings.append(finding)

    verdict = None
    if review["status"] == "complete":
        blocked = any(finding["severity"] == "blocking" for finding in findings)
        verdict = "request_changes" if blocked else "approve"
    return {**review, "verdict": verdict, "findings": findings}, errors


def main(args):
    if len(args) != 2:
        print(__doc__.strip(), file=sys.stderr)
        sys.exit(2)
    collected = Path(args[0])
    try:
        # Keep carriage returns, which would otherwise count as line endings.
        diff = (collected / "diff.patch").read_bytes().decode(errors="replace")
        meta = json.loads((collected / "meta.json").read_text())
        text = sys.stdin.read() if args[1] == "-" else Path(args[1]).read_text()
    except (OSError, ValueError) as error:
        sys.exit(f"check: {error}")

    try:
        review = json.loads(text)
    except ValueError as error:
        sys.exit(f"check: the response is not a JSON object: {error}")

    checked, errors = check(review, diff, meta)
    if errors:
        sys.exit("\n".join(f"check: {error}" for error in errors))
    print(json.dumps(checked, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
