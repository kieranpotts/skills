# Skills report

This report summarizes the inputs, behavior, interactivity, and outputs of all
27 skills in this collection. It is based on a full read of every `SKILL.md`,
cross-checked against the skill readmes, at revision `70f8d25` (2026-12-30). The
skills were read, not run. The report has since been updated for later changes,
up to revision `d16c46d` (2026-12-31).

- [Common behavior](#common-behavior)
- [Overview](#overview)
- [Skill details](#skill-details)

## Common behavior

These conventions apply across the collection, so the skill details don't repeat
them.

- **Input resolution** — Every skill infers its inputs from the conversation,
  the working directory, and the environment. If a required input is missing or
  ambiguous, interactive skills ask the user. Non-interactive skills abort and
  report what they need. `review` and `triage` report it in their JSON output,
  `commit` in a line that starts with `ABORTED:`, and `resolve` in a report with
  the status `blocked`.

- **Target codebase** — Skills that work on a codebase use the current Git
  worktree, or else a repository named in the conversation. For a bare
  repository, they fall back to the `default` worktree. They never clone.
  `commit`, `resolve`, `review`, and `triage` instead use the directory named in
  the prompt, or else the working directory.

- **Stores** — A "store" is wherever a project keeps one kind of artifact, such
  as its specifications or decision records. It can be a directory in the
  codebase or a separate local repository. Skills discover stores rather than
  assume a path, and follow each store's own templates and conventions. If a
  store is identified but isn't on disk, they abort. `commit`, `review`, and
  `triage` don't use stores. The caller supplies any specification or list of
  known issues.

- **Version control** — No skill uses Git. Skills that write files leave them
  uncommitted. If a skill needs a diff or a log, the caller supplies it.

- **Clean working tree** — No skill checks for uncommitted changes. A person or
  a script is expected to do that first. So when skills run in sequence on the
  same repository, each one's output should be committed before the next starts.
  For example, `diagnose` leaves a failing test that should be committed before
  `fix` runs. The scripts that collect the input for `review` and `logchanges`
  do the check.

## Overview

20 skills are non-interactive (🤖) and 7 are interactive (🤖🧑).

The "Git effect" column shows what each skill's instructions say about
committing its output.

| Skill                       | Mode | Main output                               | Destination                                   | Git effect                      |
| --------------------------- | ---- | ----------------------------------------- | --------------------------------------------- | ------------------------------- |
| [`audit`](#audit)           | 🤖   | Architecture audit report                 | Audit reports store                           | Leaves edits uncommitted        |
| [`code`](#code)             | 🤖   | Code and tests for one step               | Target codebase                               | Leaves edits uncommitted        |
| [`commit`](#commit)         | 🤖   | One commit message                        | Final response                                | None                            |
| [`decide`](#decide)         | 🤖🧑 | RFC or ADR                                | Decision store                                | Leaves edits uncommitted        |
| [`design`](#design)         | 🤖   | Decision record                           | Decision store                                | Leaves edits uncommitted        |
| [`diagnose`](#diagnose)     | 🤖   | Diagnosis and a failing test              | Handover store and target codebase            | Leaves edits uncommitted        |
| [`discover`](#discover)     | 🤖🧑 | Product requirements document (PRD)       | Product requirements store                    | Leaves edits uncommitted        |
| [`elaborate`](#elaborate)   | 🤖🧑 | Sharpened design, glossary, and decisions | The draft, the glossary, and decision store   | Leaves edits uncommitted        |
| [`fix`](#fix)               | 🤖   | Minimal verified repair                   | Target codebase                               | Leaves edits uncommitted        |
| [`handoff`](#handoff)       | 🤖   | Handoff document                          | Temporary directory, outside the project      | Leaves edits uncommitted        |
| [`logchanges`](#logchanges) | 🤖   | "Unreleased" changelog entries            | The given changelog                           | Leaves edits uncommitted        |
| [`plan`](#plan)             | 🤖   | Numbered delivery plan                    | Plan store                                    | Leaves edits uncommitted        |
| [`probe`](#probe)           | 🤖🧑 | Threat report and register entries        | Risk store                                    | Leaves edits uncommitted        |
| [`proof`](#proof)           | 🤖   | Copy edits                                | The target prose files                        | Leaves edits uncommitted        |
| [`refactor`](#refactor)     | 🤖   | One small refactor                        | Target codebase                               | Leaves edits uncommitted        |
| [`refine`](#refine)         | 🤖🧑 | Revised requirements and rationale        | Specification store                           | Leaves edits uncommitted        |
| [`reflect`](#reflect)       | 🤖🧑 | Approved lessons                          | Agent memory or the project's convention file | Leaves edits uncommitted        |
| [`research`](#research)     | 🤖   | Cited research report                     | Report store                                  | Leaves edits uncommitted        |
| [`resolve`](#resolve)       | 🤖   | Code change for one review comment        | Target codebase                               | Leaves edits uncommitted        |
| [`reverse`](#reverse)       | 🤖   | As-built architecture docs                | Design documentation store                    | Leaves edits uncommitted        |
| [`review`](#review)         | 🤖   | Findings as a JSON object                 | Final response                                | None                            |
| [`specify`](#specify)       | 🤖   | Software requirements specification (SRS) | Specification store                           | Leaves edits uncommitted        |
| [`spike`](#spike)           | 🤖   | Answer to one design question             | Store that owns the question                  | Leaves edits uncommitted        |
| [`teach`](#teach)           | 🤖🧑 | Skill directory                           | Target project or home directory              | Leaves edits uncommitted        |
| [`test`](#test)             | 🤖   | Verification report                       | Report store                                  | Leaves edits uncommitted        |
| [`triage`](#triage)         | 🤖   | Triage instructions as a JSON object      | Final response                                | None                            |
| [`validate`](#validate)     | 🤖   | Validation report                         | Report store                                  | Leaves edits uncommitted        |

## Skill details

### `audit`

- **Input** — A target codebase and an audit reports store.

- **What it does** — Reads all the source code and data schemas, and looks for
  structural problems such as shallow modules, leaky boundaries, and tangled
  dependencies. It ranks findings by impact divided by effort. It deliberately
  ignores existing design docs and decision records, and excludes security,
  privacy, and runtime performance.

- **Interactive** — No.

- **Output** — One audit report in the audit reports store, citing files and
  lines for each finding. It doesn't say which commit was audited, so the caller
  has to add that. The audited codebase is unchanged.

### `code`

- **Input** — A target codebase and one step whose design is settled, such as a
  numbered plan step. Optionally, the store holding that step, and the project's
  coding and testing conventions.

- **What it does** — Implements the step test-first, in single red, green, and
  refactor cycles. It aborts if the step is too big for one reviewable diff, or
  isn't practical without a refactor first.

- **Interactive** — No.

- **Output** — The code and its tests, left uncommitted in the target codebase.
  The response lists the files changed, the test result, any characterization
  tests, and anything deferred, such as a refactor.

### `commit`

- **Input** — The diff of one changeset. Optionally, context about why the
  changes were made, the messages of recent commits, the target codebase, and an
  earlier message that was rejected, with the errors.

- **What it does** — Writes a commit message from the diff and its context,
  using a fixed `<type>: <description>` format. If the changeset covers several
  concerns, the type fits the one with the most impact. It doesn't collect the
  diff, stage anything, or commit.

- **Interactive** — No.

- **Output** — The commit message as plain text, with nothing around it. If it
  can't write one, it returns a single line that starts with `ABORTED:` and
  gives the reason. No files change. Separate scripts in `pipeline/commit/`
  collect the staged diff, check the message, and make the commit.

### `decide`

- **Input** — A decision that needs making, which can start out partial or
  absent, and a decision store. Optionally, the state in which the record enters
  the store.

- **What it does** — Frames the decision in one contestable sentence, separates
  facts from assumptions, and weighs at least two alternatives plus doing
  nothing. It recommends one and states what would change that recommendation.
  It aborts if the decision is too small to need a record.

- **Interactive** — Yes. It asks for missing details such as motivation,
  constraints, options, and stakeholders.

- **Output** — One RFC or ADR in the decision store. It takes no lifecycle
  action, such as creating a branch or a pull request.

### `design`

- **Input** — An approved specification, the specification store, and the
  decision store. It aborts if the specification isn't approved.

- **What it does** — Lists the constraints, ranks nine design qualities for the
  domain, and compares two to four options for each significant decision. It
  recommends one option per decision, or presents both if two are tied.

- **Interactive** — No.

- **Output** — A decision record in the decision store, covering context,
  options, decision, and consequences. The response reports the design and any
  soft edges. No code changes.

### `diagnose`

- **Input** — A target codebase, a handover store, and a reported failure, or a
  baseline and threshold for performance problems.

- **What it does** — Builds a repeatable feedback loop, reproduces the failure,
  and tests three to five ranked hypotheses until one is confirmed. It then
  removes its debugging code. It never applies the fix.

- **Interactive** — No. It may show its ranked hypotheses, but doesn't wait for
  a reply.

- **Output** — Two things.

  - A diagnosis with the symptom, repro command, causal chain, and suggested
    remedy. It goes in the handover store.

  - A failing regression test, left uncommitted in the target codebase. If no
    suitable test seam exists, the diagnosis says so instead.

### `discover`

- **Input** — A product requirements store. Optionally, a seed such as a draft
  PRD, supplied as a path, URL, or pasted text.

- **What it does** — Runs a structured interview covering the outcome,
  stakeholders, scope, rules, examples, non-functional requirements,
  assumptions, and open questions. It stays in business language and doesn't
  suggest solutions.

- **Interactive** — Yes. It asks one question at a time, and confirms that no
  rules are missing before writing.

- **Output** — One PRD in the product requirements store, based on a bundled
  template. If the user chooses, it refines the supplied draft instead.

### `elaborate`

- **Input** — A draft design, the target codebase, and the code the design
  touches, which it locates itself. Optionally, acceptance criteria, a glossary,
  and a decision store.

- **What it does** — Works through the draft's open decisions in dependency
  order. It pins down vague terms, tests assumptions with scenarios, and checks
  claims against the code.

- **Interactive** — Yes. It asks one question at a time, each with a recommended
  answer. It challenges weak answers, but accepts the user's final decision. If
  the user is away, it pauses.

- **Output** — Edits to the draft design and the glossary, made as each point is
  settled. It adds decision records only for choices that are hard to reverse,
  surprising, and the result of a real trade-off. It creates a missing glossary
  or decision store when first needed.

### `fix`

- **Input** — A target codebase, the breakage, and its established cause, which
  is either a tool's error output or a completed diagnosis. Optionally, a
  failing regression test.

- **What it does** — Makes the smallest change that removes the cause, then
  re-runs the original command and the project's other checks. If there's a
  regression test, it checks that the test fails before the fix and passes after
  it. It aborts if the cause isn't established.

- **Interactive** — No.

- **Output** — The repair, left uncommitted in the target codebase. The response
  restates the diagnosed cause, if there was a diagnosis. A separate script in
  `pipeline/fix/` checks that the regression test fails without the fix.

### `handoff`

- **Input** — The current session's context. Optionally, a focus for the next
  session and an output location.

- **What it does** — Summarizes completed work, open questions, codebase state,
  next steps, and pitfalls. It gives the branch and recent commits only if the
  session has already shown them. It refers to existing artifacts rather than
  copying them, and redacts secrets and personal data.

- **Interactive** — No.

- **Output** — A disposable file, eg. `handoff-<topic>-<timestamp>.md`, in
  `TMPDIR`, `TEMP`, or `/tmp`, unless the user names another location outside
  the project. It is left uncommitted wherever it goes. Unrelated streams of
  work get one file each. The response gives the absolute path.

### `logchanges`

- **Input** — The Git log of the commits since the last release, as plain text,
  and the changelog to edit, which defaults to `CHANGELOG.md` in the working
  directory.

- **What it does** — Picks out the changes that matter to end users, and
  reconciles the "unreleased" section with them. It works from commit messages,
  not diffs or code. It doesn't use Git.

- **Interactive** — No.

- **Output** — Uncommitted edits to the "unreleased" section of the changelog.
  The response opens with `updated`, `no changes`, or `aborted`, followed by a
  list of entries or the reason. Separate scripts in `pipeline/logchanges/`
  collect the log and check the edits.

### `plan`

- **Input** — An agreed design with its acceptance criteria, the project's
  commit types and branch model, and the design, specification, and plan stores.

- **What it does** — Splits the design into small steps that can each be merged,
  tested, and reverted independently. It starts with the thinnest end-to-end
  slice and puts the riskiest work first.

- **Interactive** — No.

- **Output** — A numbered checklist in the plan store. Each step has a pass/fail
  signal, its dependencies, and a tag showing whether it needs a human. No code
  changes.

### `probe`

- **Input** — Something to assess, such as a service, data flow, or design, and
  a risk store. Optionally, a threat modeling framework, which defaults to
  STRIDE, plus LINDDUN if personal data is in scope.

- **What it does** — Leads a threat modeling workshop. It breaks down the
  system, identifies threats, rates them by likelihood and impact, and agrees a
  response to each risk worth tracking. It never exploits or changes the system.

- **Interactive** — Yes. It asks one question at a time and challenges
  optimistic ratings.

- **Output** — One dated session report and new entries in the living risk
  register, both in the risk store and both uncommitted. It uses a bundled
  report template only if the store has none.

### `proof`

- **Input** — A set of prose files, given as a file, glob, or directory.
  It aborts if no files are named.

- **What it does** — Corrects spelling, grammar, punctuation, and inconsistent
  terminology. It leaves code, markup, structure, and facts alone, and flags
  suspected errors, chatbot residue, and overused semicolons for the author.

- **Interactive** — No.

- **Output** — Uncommitted edits to the target files, made in place. The
  response summarizes the changes, skipped files, and flagged items by file.

### `refactor`

- **Input** — A target codebase, the code to restructure, one design quality to
  improve, and passing tests that cover the code.

- **What it does** — Makes one small structural change, such as extracting a
  function, without changing observable behavior, then runs the tests. It adds
  characterization tests first if coverage is thin. It reports any bug it
  uncovers without fixing it, and aborts if the work is really a design change.

- **Interactive** — No.

- **Output** — One refactor, left uncommitted in the target codebase. The
  response reports the improvement as a before-and-after measurement, and lists
  any follow-up refactors.

### `refine`

- **Input** — A feedback trigger, evidence for it, and the specification store.
  Optionally, where to file the rationale.

- **What it does** — Works out whether a requirement was wrong, missing, or
  over-specified, and revises it. It then traces the effects on the design,
  plan, code, and tests. It doesn't use refinement to expand scope.

- **Interactive** — Yes. It asks one question at a time if the trigger,
  evidence, or store is unclear.

- **Output** — Edits to the requirements in the specification store. The
  rationale goes wherever the store keeps it, or else alongside the edit. The
  response also gives the downstream impact and follow-up items. No code or test
  changes.

### `reflect`

- **Input** — The current conversation and the project's convention file, such
  as `AGENTS.md`. Optionally, the agent's memory system.

- **What it does** — Looks for corrections, validated approaches, preferences,
  and project decisions that would change how a future agent behaves. It
  discards anything obvious, already recorded, or one-off.

- **Interactive** — Yes. It proposes one lesson at a time and saves only those
  the user approves.

- **Output** — Personal and project lessons go to agent memory, with an index
  entry if the memory system has an index. Codebase conventions go to the
  project's convention file. The response counts what was proposed and saved.
  Saving nothing is a valid outcome.

### `research`

- **Input** — A question to answer, the project's own knowledge sources, and a
  report store. Optionally, the decision it unblocks and an as-of date, which
  defaults to today.

- **What it does** — Checks the project's own sources first, then the web for
  whatever is still missing. It prefers primary sources, corroborates key
  claims, and separates sourced facts from inference.

- **Interactive** — No.

- **Output** — One cited report that leads with the answer. It goes in the
  report store.

### `resolve`

- **Input** — A file, a line number or range, and one review comment.
  Optionally, a target codebase, which defaults to the working directory.

- **What it does** — Makes the smallest change that resolves the comment, and
  runs the tests that cover it if it has a shell. It doesn't question whether
  the comment is right. It doesn't use Git, the network, or a code review
  system.

- **Interactive** — No.

- **Output** — Edits to the target codebase, left uncommitted. The response is a
  short report with the status `resolved` or `blocked`. If it is blocked, no
  files change. A separate script in `pipeline/resolve/` lists the open threads
  on a GitHub pull request, and replies to and closes them.

### `reverse`

- **Input** — A target codebase and a design documentation store. Optionally, a
  scope, which defaults to an overview of the whole system.

- **What it does** — Reconstructs the as-built architecture from the
  implementation. It inventories entry points, traces representative scenarios,
  and compares the result with existing docs. It separates what the code
  permits, what was observed, and what was inferred.

- **Interactive** — No.

- **Output** — New or updated architecture docs and diagrams in the design
  documentation store, left uncommitted. The response gives the coverage, checks
  run, and open questions, but not the commit examined. The software is
  unchanged.

### `review`

- **Input** — A diff, and a target codebase with the change applied. Optionally,
  the author's intent, the specification, and the project's standards, which
  default to the convention files in the codebase.

- **What it does** — Checks the change for correctness, design, clarity, tests,
  security, and completeness. It labels each finding `blocking`, `suggestion`,
  `nit`, or `praise`. It aborts if the diff doesn't match the codebase. It
  doesn't use Git, the network, or a code review system.

- **Interactive** — No.

- **Output** — One JSON object that conforms to a bundled schema. It gives the
  status, the coverage of each category, and the findings with their locations.
  It has no verdict, and no files change. Separate scripts in `pipeline/review/`
  collect the diff, check the findings, derive a verdict, and post the review to
  a GitHub pull request.

### `specify`

- **Input** — A PRD, supplied as a path, pasted text, or earlier session output,
  and the specification store.

- **What it does** — Checks that the PRD is complete, then turns its rules and
  examples into testable functional and non-functional acceptance criteria. It
  rejects a PRD with substantive gaps rather than filling them in.

- **Interactive** — No.

- **Output** — A specification in the specification store, left uncommitted and
  awaiting review. It takes no lifecycle action, such as creating a branch or a
  pull request. If it rejects the PRD, the store is unchanged and the response
  lists the gaps.

### `spike`

- **Input** — A target codebase, one falsifiable question, and the store that
  owns the answer. Optionally, a time-box and a location for the throwaway code,
  which defaults to the working directory. The caller sets up the location.

- **What it does** — Defines the evidence that would settle the question, then
  writes the least code needed to gather it within the time-box. It writes no
  tests and never promotes the code to production.

- **Interactive** — No.

- **Output** — A verdict of yes, no, or inconclusive, with reproducible
  findings, in the store that owns the question. The experimental code is
  deleted, or left where it was written with a readme.

### `teach`

- **Input** — A skill name, a description of the workflow or requested changes,
  and the triggers. Optionally, a target project, which defaults to the current
  repository.

- **What it does** — Creates or revises an agent skill from bundled templates.
  It checks for overlap with existing skills, updates any skill indexes, and
  runs a bundled validator.

- **Interactive** — Yes. It asks about missing details and overlapping skills,
  and confirms before a global installation.

- **Output** — A skill directory with `SKILL.md`, `README.md`, and any
  supporting files. The location is `.agents/skills/<skill-name>/` in the
  project root or home directory, or `skills/<skill-name>/` in this repository.
  The response lists changed files, checks, and warnings.

### `test`

- **Input** — A target codebase, its specification, and a report store.
  Optionally, an exploratory time-box, which defaults to 15–30 minutes. It
  always tests the whole codebase, and doesn't look at what has changed.

- **What it does** — Runs the automated suite, checks the remaining criteria by
  hand, measures non-functional requirements, and explores off-script. It marks
  each criterion PASS, FAIL, BLOCKED, or N/A, and classifies failures as
  implementation or specification defects.

- **Interactive** — No.

- **Output** — One verification report with evidence, the test environment, and
  a verdict. It goes in the report store. No code, test, or specification
  changes.

### `triage`

- **Input** — The full text of one issue or incident. Optionally, a target
  codebase, a list of known issues, and the project's record of scope decisions.

- **What it does** — Classifies the issue, compares it with the code and the
  known issues, and decides what should happen to it next. It only reads the
  code, so it doesn't reproduce bugs. It doesn't fetch or update the issue.

- **Interactive** — No.

- **Output** — One JSON object that conforms to a bundled schema. It has a type,
  a severity, the evidence from the code, and one of five dispositions. Work
  that is ready to start comes with a brief, and an unclear report comes with
  questions for the reporter. If it can't triage the issue, it returns the
  status `aborted` and the reason. No files change. Separate scripts in
  `pipeline/triage/` collect the issue, check the instructions, and update the
  issue on GitHub.

### `validate`

- **Input** — A target codebase, its requirements specification, and a report
  store. Optionally, the original statement of need and a running instance.

- **What it does** — Uses the software as a user would, and judges it against
  the original need rather than the acceptance criteria. It classifies each gap
  and weighs its impact against the cost of change.

- **Interactive** — No.

- **Output** — One report with up to ten prioritized findings and a verdict of
  MEETS THE NEED or GAPS FOUND. It goes in the report store, uncommitted. No
  code or specification changes.
