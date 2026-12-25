# Requirement levels

Use the following keywords with the meanings defined in
[IETF RFC 2119](https://www.ietf.org/rfc/rfc2119.txt). Only the uppercase
forms carry these meanings.

| Keywords                        | Meaning                                                             |
| ------------------------------- | ------------------------------------------------------------------- |
| REQUIRED, MUST                  | An obligation.                                                      |
| MUST NOT                        | A prohibition.                                                      |
| RECOMMENDED, SHOULD, SHOULD NOT | A strong default. Depart from it only for a reason you can justify. |
| OPTIONAL, MAY                   | A choice. Either option is valid.                                   |

Use "REQUIRED" or "OPTIONAL" in parameter labels.

Each rule and success criterion MUST have at least one requirement keyword.
Choose the requirement strength by asking whether a different approach could
still produce a valid result.

Write steps as direct commands. "Run the validator" is enough. Constraints that
apply across one or more steps MUST be defined as rules or success criteria.
