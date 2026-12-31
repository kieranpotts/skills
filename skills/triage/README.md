# Triage

Use the **`triage`** skill to assess a bug report, incident, or feature request
before anyone works on it.

The agent reads the issue you give it, compares it with the code, and writes
instructions for handling it to a file. It doesn't fetch the issue, apply
labels, post comments, or change the code. Scripts can do those things more
reliably, and the skill works with any issue tracker as a result.

## Interactivity

**🤖 Non-interactive** — The agent never asks you questions. If the report lacks
detail, the output lists questions for the reporter. If there is no report to
triage, it aborts and gives the reason.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📄 Temporary file** — The agent writes its instructions to a file, as a single
JSON object, and gives you the path. If it aborts, the file gives the reason.

To choose the location, name a path in your request. Otherwise, it goes in the
system's temporary directory, as `triage-instructions-<topic>.json`.

The [instructions schema](./assets/triage-instructions.schema.json) defines the
contents. The main field is `disposition`, which says what should happen next.

| Disposition       | Meaning                                       | Comes with                |
| ----------------- | --------------------------------------------- | ------------------------- |
| `ready_for_agent` | The work is clear, and an agent can do it.    | A brief                   |
| `ready_for_human` | The work is clear, but needs a person.        | A brief, and the reason   |
| `needs_info`      | The reporter needs to answer some questions.  | The questions             |
| `duplicate`       | A known issue already covers it.              | The original issue        |
| `decline`         | No work should follow.                        | The reason                |

The file also gives the type of issue, its severity, and the code that supports
or contradicts the report.

## How to invoke

> Triage the issue in /tmp/triage/issue.md.

> Triage the issue in /tmp/triage/issue.md. Known issues are in
> /tmp/triage/open-issues.md. Our scope decisions are in docs/out-of-scope/.
> Save the instructions as /tmp/triage/instructions.json.

> Triage this incident. [paste the report]

Give the agent the full text of one issue, including its comments. It can't look
up an ID or a URL. It checks for duplicates only among the known issues you
supply.

Run it from a copy of the codebase. Without one, the agent triages from the
report alone, and says so in the output.

The agent only reads the code. It doesn't run anything, so it never confirms
that a bug can be reproduced.

## Recommended models

A mid-tier model is sufficient for most issues. A stronger reasoning model will
help with vague bug reports, where the agent has to trace unfamiliar code from a
thin description.

## Suggested workflows

The
[triage pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/triage)
has scripts that collect a GitHub issue, check the instructions, and update the
issue. They aren't installed with the skill.

Read the instructions before you act on them, especially before you close an
issue or pass a brief to another agent. Anyone who can file an issue can
influence the output.

Don't publish the brief for a security vulnerability. The `human_reason` field
says if an issue needs private handling.

If the issue is ready for an agent, pass the brief to **`code`**. If it's a bug
and the brief's `cause` is `null`, use **`diagnose`** first. If the reporter
answers the questions, triage the issue again with the new comments.

```mermaid
flowchart LR
  %% Node labels and classes.
  fetch["⚙️<br/>Fetch issue"]:::scripted
  triage["🤖<br/>triage"]:::agentic
  check["⚙️<br/>Check instructions"]:::scripted
  approve["🧑<br/>Approve"]:::anthropic
  apply["⚙️<br/>Update issue"]:::scripted
  diagnose["🤖<br/>diagnose"]:::agentic
  code["🤖<br/>code"]:::agentic

  %% Main workflow sequence.
  fetch ==> triage
  triage ==> check
  check == valid ==> approve
  check -- invalid --> triage
  approve ==> apply
  apply -- reporter replies --> fetch
  apply == agent-ready brief ==> code
  apply -- unexplained bug --> diagnose

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`diagnose`**](../diagnose/) — Reproduce a bug and find its cause, when
  triage couldn't establish it from the code.

- [**`code`**](../code/) — Implement one well-defined change from a brief.

## References

- [**💡 Product Ideas**][kieranpotts-ideas] — A reference repository for how to
  record rejected feature requests and the reasons for turning them down.

[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
