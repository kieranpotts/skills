---
name: skill-name
description: >-
  Review Markdown files against project conventions. Use when the user
  requests a documentation review or a check for Markdown style violations.
compatibility: requires Read, Glob, Write
license: CC0-1.0
---

# Skill name

Check the requested Markdown files for violations of project conventions.
Report any violations and leave edits to the author.

<!-- Replace sample content and tools. Remove author notes. -->

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Ask the user if a required input is missing or ambiguous.

<!-- For a non-interactive skill, replace the preamble with the following.

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, stop and
report what you need.
-->

- **Target project (REQUIRED)** — Use the project the user names. Otherwise,
  use the Git worktree containing the working directory, then look for a
  project in the conversation. For a bare repository, use the specified
  worktree or its `default` worktree. For a plain repository, use its current
  checkout. If the repository is missing, stop and report the missing path.
  Do not clone it.

- **Scope (REQUIRED)** — Identify the files the user wants to review.

- **Output store (OPTIONAL)** — Use the location given in the conversation
  or the project's existing reports directory. For a separate repository,
  use the specified worktree or its `default` worktree, or the current
  checkout of a plain repository. If the repository is missing, stop and
  report it. If the user specifies no store and you can't find one, return the
  report in the conversation.

## Success criteria

- The report MUST include a result for every file in scope.

- Each finding MUST identify the affected file and explain how to fix it.

## Step-by-step instructions

<!-- Keep at least one of Step-by-step instructions and Rules. -->

1. List the files in scope.

2. Check each file against the project's documented conventions.

3. Write the report and compare its entries with the file list.

## Rules

- The review MUST leave the source files unchanged.

- Findings SHOULD cite the relevant project convention so the reader can
  verify each recommendation.

<!-- All sections from Edge cases onward are optional. -->

## Edge cases

- If a file is unreadable, then mark it as unchecked and explain why.

## Examples

- Given an empty file named `notes.md` in a project that requires a title,
  report "notes.md has no title. Add a level 1 heading."

## Assets

- [Report template](./assets/skill-name/template.md) — Use this layout when
  writing the report.

## References

- [Heading checks](./references/skill-name-headings.md) — Read when reviewing
  Markdown headings.
