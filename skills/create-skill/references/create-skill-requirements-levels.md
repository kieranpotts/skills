# Requirement levels

Use the following keywords with the meanings defined in
[IETF RFC 2119](https://www.ietf.org/rfc/rfc2119.txt). Only the uppercase
forms carry these meanings.

| Keywords | Meaning |
| --- | --- |
| REQUIRED, MUST | An obligation. |
| MUST NOT | A prohibition. |
| RECOMMENDED, SHOULD, SHOULD NOT | A strong default. Depart from it only for a reason you can explain. |
| OPTIONAL, MAY | A choice. Either option is valid. |

Use REQUIRED or OPTIONAL in parameter labels. Give each rule and success
criterion at least one keyword. Choose the strength by asking whether a
different approach could still produce a valid result.

- A rule constrains the work. For example, "The review MUST leave the source
  files unchanged."

- A criterion describes a result. For example, "The report MUST include a
  result for every file in scope."

Write steps as direct commands. "Run the validator" is enough. Put a
constraint that applies across steps in `## Rules`.
