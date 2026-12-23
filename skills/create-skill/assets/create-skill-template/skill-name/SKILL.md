---
name: skill-name
description: >-
  One sentence describing what the skill does. MUST be used when [specific
  triggers, eg. user phrasings, situations, file types, contexts]. Optional
  third sentence naming any situation in which the skill MUST NOT be used.
compatibility: requires [tool] or [tool], and [tool]
license: [license]
---

# [Skill name]

One or two sentences, adapted from the description, saying what the skill does.

## Parameters

Determine the following information from the session context, the current
working directory, and the local environment, if possible. If you're uncertain
about the required parameters, prompt the user for clarification.

<!--
For a non-interactive skill, use this preamble instead:

Determine the following information from the session context, the current
working directory, and the local environment. You MUST NOT prompt the user
for clarification on this task's requirements. If you cannot determine
the requirements, stop and alert the user with an error message.
-->

- **Target project (REQUIRED)** — The codebase you will work on. This is
  expected to be a version control system that exists on disk. If the current
  working directory sits inside a Git repository, the target is the checked-out
  branch of that repository. If the current working directory sits inside a Git
  worktree, the target is the worktree's checked-out branch. Otherwise try to
  identify the target from the session context, eg. a filesystem path the user
  named. The target MUST already exist on disk — you MUST NOT attempt to clone
  an upstream repository, for example.

- **The first parameter (REQUIRED)** — Describe it, and how to discover it from
  the session context and local environment if the user does not supply it
  explicitly.

- **The second parameter (OPTIONAL)** — Describe it, and its default when absent.

- **Output store (OPTIONAL)** — Where the skill persists what it produces, for
  skills that write artifacts. Resolve it from the last prompt, then from more
  recent session context, then from the local environment. The store may be a
  directory inside the target project, or another location on disk. If the
  store cannot be identified or it cannot be found on disk, stop and alert the
  user.

## Success criteria

- [An artifact MUST exist, named and located.]

- [A state MUST hold, stated so it can be checked.]

- [A deterministic check MUST pass — a linter, a validator, a command.]

- [A boundary MUST have been respected: what the skill did NOT touch.]

- Every success criterion MUST have an RFC 2119 keyword.

## Step-by-step instructions

1.  First step. Write plain prose in the imperative.

    Add extra paragraphs to cover any detail the agent may need.

2.  Second step.

    ```sh
    some --command
    ```

## Rules

- You MUST state each rule as a full sentence or paragraph.

  Follow with additional paragraphs if you want to give the rationale for the
  rule. Explaining _why_ lets an agent apply judgment at the edges.

- You SHOULD keep rules non-sequential. Anything with an order belongs in the
  instructions sections. Anything that holds throughout belongs here.

- Every rule MUST have an RFC 2119 keyword.

- Rules MUST NOT duplicate success criteria.

## Edge cases

- If an edge case arises, stated as the situation the agent finds itself in,
  then describe how the agent should handle it. Add further paragraphs to the
  list item if detailed guidance may be required.

- If the next edge case arises, then describe how the agent should handle it.

## Examples

- Describe a representative input and the expected output or behavior.

- Another example.

## Assets

- [Some template](./assets/skill-name/template.md) —
  The bundled template to fill out in step N.

## References

- [API errors](./references/skill-name-api-errors.md) —
  Read if the API returns a non-200 status code.
