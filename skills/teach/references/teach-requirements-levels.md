# Requirement levels

Use the keywords defined in [IETF RFC 2119](https://www.ietf.org/rfc/rfc2119.txt).
Only the uppercase forms carry these meanings. Declare this convention near
the start of the skill.

| Keywords | Meaning |
| --- | --- |
| MUST, REQUIRED | The requirement is mandatory. |
| MUST NOT | The action is prohibited. |
| SHOULD, RECOMMENDED | Follow this advice unless a specific reason justifies an exception. |
| SHOULD NOT | Avoid the action unless a specific reason justifies an exception. |
| MAY, OPTIONAL | Either choice is valid. |

Label each parameter `REQUIRED` or `OPTIONAL`. A required input can come from
the environment. An optional input needs a default, which can be to omit a
step or return the result in the conversation.

Give each rule and success criterion at least one keyword. Choose its strength
by asking whether another approach could still produce a valid result.

- A rule constrains the work. "The review MUST leave source files unchanged."

- A success criterion describes a result. "The report MUST give a result for
  every file in scope."

- A step tells the agent what to do. Use a direct command such as "Compare the
  report with the list of files."
