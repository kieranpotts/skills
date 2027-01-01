# Changelog

## [Unreleased]

### Added

- Every skill now suggests a role for the agent, such as `code-reviewer`, in an
  optional `role` key under `metadata` in their front-matter. Coding harnesses
  such as Pi can be configured to automatically switch models and thinking
  models based on this setting.

## [0.0.0] - 2026-12-29

This is the first release. Every skill except `teach` is still marked as a
draft, so expect its instructions to change.

### Added

- The collection provides 27 agent skills for software development. Each skill
  works on its own, and you can combine them into workflows.

  - Workflow skills cover discovery, requirements, design, planning, coding,
    review, testing, and maintenance: `audit`, `code`, `decide`, `design`,
    `diagnose`, `discover`, `elaborate`, `fix`, `plan`, `probe`, `refactor`,
    `refine`, `resolve`, `reverse`, `review`, `specify`, `spike`, `test`,
    `triage`, and `validate`.
  - Version control skills write commit messages and changelog entries:
    `commit` and `logchanges`.
  - Auxiliary skills research topics and proofread documents: `research` and
    `proof`.
  - Workflow-optimization skills hand over sessions, record lessons, and write
    new skills: `handoff`, `reflect`, and `teach`.

- Each skill has a readme that explains how to invoke it, whether it asks
  questions, what it produces, and which class of model suits it.

- You can install the skills with the skills.sh CLI, using
  `npx skills add kieranpotts/skills`.

- You can also install the skills from a clone of the repository with
  `./run/install`. It supports Claude Code, Pi, Copilot, Cursor, and the
  vendor-neutral `.agents/skills/` directory. It installs to your home
  directory or a single project, as copies or symlinks, and can uninstall what
  it installed.
