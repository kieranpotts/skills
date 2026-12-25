---
name: skill-name
description: >-
  Review Markdown files against project conventions. Use when the user
  requests a documentation review or a check for Markdown style violations.
compatibility: requires Read, Glob, Grep, Write
license: CC0-1.0
---

# Skill name

Check the requested Markdown files for violations of project conventions.
Report any violations and leave edits to the author.

Interpret capitalized requirement keywords as defined in IETF RFC 2119.

<!-- Save as SKILL.md. Replace the name, tools, and sample content.
Choose one parameter preamble and remove all author notes. -->

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Ask the user if a required input is missing or ambiguous.

<!-- For a non-interactive skill, replace the preamble with the following.

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, stop and
report what you need.

If the skill permits questions about artifact locations or access, use this
variant instead.

Infer the inputs from the conversation, working directory, and environment.
Do not ask the user to clarify requirements. If a required input is missing
or ambiguous, stop and report what you need. The only exception is that you
may ask where to find an artifact or how to access it if you can't determine
this yourself.
-->

- **Target project (REQUIRED)** — Use the project identified in the
  conversation or the Git worktree containing the working directory.
  For a bare repository, use the specified worktree or its `default`
  worktree. For a plain repository, use its current checkout. If the
  repository is missing, stop and report the missing path. Do not clone it.

- **Scope (REQUIRED)** — Use the Markdown files the user names. For a
  directory, include all Markdown files in it and its subdirectories.

- **Conventions (REQUIRED)** — Use the guide the user identifies or find the
  project's documented Markdown conventions in its contributor guidance.

- **Output store (OPTIONAL)** — Use the location given in the conversation
  or the project's existing reports directory. For a separate repository,
  use the specified worktree or its `default` worktree, or the current
  checkout of a plain repository. If the repository is missing, stop and
  report it. If the user specifies no store and you can't find one, return the
  report in the conversation.

## Success criteria

- The report MUST give each file in scope one result — passed, findings, or
  unchecked.

- Each finding MUST identify the location, the convention it violates, and
  a suggested fix.

- The user MUST receive the report in the conversation or the path to the
  saved report.

## Step-by-step instructions

<!-- Keep at least one of Step-by-step instructions and Rules. -->

1. List the files in scope.

2. Check each file against the documented conventions. Use the heading
   checks when the guide covers headings.

3. Fill in the report template. Compare its entries with the file list.
   Save it according to the output store's conventions and return its path,
   or return the report directly if there is no store.

## Rules

- The review MUST leave the source files unchanged.

- You MUST base findings on documented project conventions.

<!-- All sections from Edge cases onward are optional. -->

## Edge cases

- If a file is unreadable, then mark it as unchecked and explain why.

- If the scope contains no Markdown files, then report that and stop.

## Examples

Given an empty file named `notes.md` in a project that requires a title,
include this entry in the report.

```markdown
## notes.md

- Result — Findings.
- Details — The file is empty. The writing guide requires a title.
  Add a level 1 heading at the start of the file.
```

## Assets

- [Report template](./assets/skill-name/template.md) — Use this layout when
  writing the report.

## References

- [Heading checks](./references/skill-name-headings.md) — Read when reviewing
  Markdown headings.
