"""
Helpers that more than one pipeline uses. Not a script.
"""

import json
import re

TYPES = {
    "array": list,
    "boolean": bool,
    "integer": int,
    "null": type(None),
    "object": dict,
    "string": str,
}

# The JSON Schema keywords that `schema_errors` understands.
ANNOTATIONS = {"$schema", "title", "description", "definitions"}
KEYWORDS = {
    "$ref", "type", "enum", "required", "properties", "additionalProperties", "items",
}  # fmt: skip

CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)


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


def mute(text):
    """Stop GitHub from notifying anyone that the text mentions."""

    # GitHub ignores mentions in code, so leave that as it is.
    parts = CODE.split(text)
    parts[::2] = [re.sub(r"@(?=\w)", "@\u200b", part) for part in parts[::2]]
    return "".join(parts)
