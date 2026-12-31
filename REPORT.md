# Skills report

This report reviews all 27 skills in this collection against one goal. Every
skill should work in a hardened agent harness, such as
[`kieranpotts/genie`](https://github.com/kieranpotts/genie), where the agent can
only read and write local files. A person or a script does everything else.

It is based on a full read of every `SKILL.md` and readme at revision `335e335`
(2026-12-31), and of genie's configuration at revision `161a6ec`. Neither the
skills nor genie were run. See [What wasn't checked](#what-wasnt-checked).

- [Summary](#summary)
- [What the agent can do in genie](#what-the-agent-can-do-in-genie)
- [Findings](#findings)
- [Recommended changes](#recommended-changes)
- [Overview](#overview)
- [Common behavior](#common-behavior)
- [Skill details](#skill-details)
- [What wasn't checked](#what-wasnt-checked)

## Summary

The collection is about halfway there. No skill uses Git, but nine still can't
do their job without a shell, network access, or a path outside the project.

| Result in genie | Skills | Which                                                                                                                               |
| --------------- | ------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| **Works**       | 12     | `commit`, `decide`, `design`, `discover`, `logchanges`, `plan`, `probe`, `proof`, `reflect`, `resolve`, `review`, `triage`           |
| **Weaker**      | 6      | `audit`, `elaborate`, `refine`, `reverse`, `specify`, `validate`                                                                    |
| **Fails**       | 9      | `code`, `diagnose`, `fix`, `handoff`, `refactor`, `research`, `spike`, `teach`, `test`                                              |

- **Works** means that the skill can do its job, perhaps after a small edit.
- **Weaker** means that it finishes, but an instruction that affects the result
  can't be followed.
- **Fails** means that it can't do its job.

These results assume that the skill, its bundled files, and its inputs reach the
agent. At the moment, they don't. [Finding 1](#1-genie-doesnt-load-any-skills)
and [finding 2](#2-the-agent-cant-reach-most-of-the-inputs) affect every skill,
so fix those first.

The most important skill to redesign is `code`. Every delivery workflow in the
readme depends on it, and it can't meet its own success criteria without running
tests. `resolve` already shows how to do this. It changes the code, says which
checks it couldn't run, and leaves them to the caller.

I recommend treating `diagnose` and `spike` as exceptions for now. Both are
about running experiments, so a redesign would need a loop between the agent and
a script that runs code.

## What the agent can do in genie

The assumption is correct. The agent has no shell, no Git, and no network
access. It has eight file tools, and is also more limited than "read and write"
suggests.

| Tool                       | Use                                      |
| -------------------------- | ---------------------------------------- |
| `read_file`                | Read one file.                           |
| `list_directory`           | List one directory.                      |
| `search_files`             | Find files by name, not by content.      |
| `list_allowed_directories` | Find the project's root.                 |
| `write_file`               | Create or overwrite a file.              |
| `edit_file`                | Replace text in a file.                  |
| `move_file`                | Move or rename a file.                   |
| `create_directory`         | Create a directory.                      |

These limits matter to the skills:

- **It can't search file contents.** 21 skills list `Grep` as required.

- **It can't delete files.** It can only empty them or move them.

- **It can only reach one directory.** The project is mounted at `/workspace`.
  The agent can't use `/tmp`, the home directory, or another repository.

- **It doesn't get line numbers.** Files are returned as plain text, so the
  agent has to count lines.

- **It doesn't know the date.** Pi doesn't include it in the system prompt, and
  there is no tool for it.

- **It can't open some files.** Genie refuses names such as `.env`, `.npmrc`,
  and `*.pem`. This includes `.env.example`, which is often the best list of a
  system's settings.

- **It may see altered text.** Genie replaces anything that looks like a secret
  with `[redacted: …]`. If the agent then rewrites the whole file, the
  placeholder overwrites the original value.

## Findings

Findings 1 to 5 prevent skills from working. The others make the results less
reliable.

### 1. Genie doesn't load any skills

- The genie image contains no skills, and genie doesn't load a project's own
  skills by default.

- Installing them in the image isn't enough. Pi lists the available skills for
  the model only if it has a tool named `read`. Genie's tool is named
  `mcp_read_file`, so the model would never see them. Typing `/skill:<name>`
  would still work.

- The files bundled with a skill would be outside `/workspace`, so the agent
  couldn't open them. This affects `discover`, `probe`, `review`, `teach`, and
  `triage`.

The simplest fix needs no change to genie. A script builds one prompt from the
`SKILL.md`, its bundled files, and the inputs, and passes it to
`genie --prompt`. This also makes it certain which skill runs.

Genie passes the prompt as a single command-line argument, which Linux limits to
128 KiB. Larger inputs, such as a long diff, have to be files in the project.

### 2. The agent can't reach most of the inputs

- **Pipelines write inputs where the agent can't read them.** The collect
  scripts for `commit`, `logchanges`, and `review` refuse to write inside the
  worktree. In genie, that is the only place the agent can read. Let them write
  to a directory in the worktree that Git ignores, such as `tmp/`.

- **Stores are often in other repositories.** 17 skills allow a store to be a
  separate repository, and all seven reference repositories in the readme are
  separate. Genie mounts one directory. `plan`, for example, needs the design,
  the specification, and the plan store. Either keep the stores in the
  codebase, or have the caller copy the inputs in and the output back.

- **The working directory is wrong.** With `--prompt`, the agent starts in
  `/home/pi`, not in the project. It doesn't load the project's `AGENTS.md`, so
  it doesn't learn where the stores are. The prompt has to name `/workspace`,
  and tell the agent to read `/workspace/AGENTS.md`.

### 3. Nine skills need something the harness doesn't have

| Skill      | What it needs                  | Could a script do it instead?                                |
| ---------- | ------------------------------ | ------------------------------------------------------------ |
| `code`     | To run tests                   | Yes. Run them afterward, and send failures back.             |
| `fix`      | To run the failing check       | Yes. Supply the output, and rerun the check afterward.       |
| `refactor` | To run tests before and after  | Yes. Both runs are fixed commands.                           |
| `test`     | To run tests and scans         | Mostly. The agent maps the results to the criteria.          |
| `research` | Web access                     | Partly. The caller supplies the sources.                     |
| `teach`    | To run the validator           | Yes. `run/check` already does.                               |
| `handoff`  | To write outside the project   | Yes. The agent returns the text, and the caller saves it.    |
| `diagnose` | To run repeated experiments    | Only in a loop, because each run depends on the last.        |
| `spike`    | To run an experiment           | In two passes. Write the experiment, then interpret results. |

### 4. Skills ask for proof that the agent can't get

`code`, `fix`, and `refactor` require a report of passing tests. `spike`
requires measurements. None of them says what to do if nothing can be run. An
agent under pressure to meet the criteria may invent the results.

Only `resolve` and `triage` forbid claiming a check that wasn't run. Every skill
that reports a result needs that rule. `design` has a milder form of the same
problem. It asks for figures such as "cutting p95 by ~40ms", which the agent can
only estimate.

### 5. A script can't tell whether most skills succeeded

A non-interactive skill aborts if an input is missing. Of the 20 such skills,
only `commit`, `logchanges`, `resolve`, `review`, and `triage` report this in a
fixed format. The other 15 explain it in prose, so a loop would treat an aborted
run as a finished one.

Give them all the same opening as `resolve`: a `Status:` line, followed by the
paths of the files written.

### 6. Undoing work depends on deleting files

`code`, `refactor`, `resolve`, and `specify` have to undo their edits if they
abort. `diagnose` and `spike` have to clean up experiments. Without a delete
tool, any file that they created stays behind.

They don't need to clean up. The worktree is clean at the start, so the caller
can discard everything if the status is `blocked`.

### 7. The `compatibility` field is unreliable

The field lists only what a skill requires, so it can't say that a tool is
optional.

- `decide`, `discover`, `reverse`, and `validate` list web or shell access as
  required, but have a way to work without it.

- `resolve` and `review` use a shell or content search if available, but don't
  mention it.

- `fix` may need to find and create files, but doesn't list `Glob` or `Write`.

A script can't use the field to decide whether a skill will run in genie. Add an
"optional" list, and have the validator check it.

### 8. `teach` creates skills that need a shell

New skills inherit the problem, because `teach` sets the rules for the
collection.

- It requires fixed operations to be bundled as scripts for the agent to run.
  Decisions 0003 to 0007 put them in `pipeline/`, for the caller to run.

- Its template lists `Grep` as required.

- It covers Git, but says nothing about working without a shell, network access,
  content search, or a delete tool.

`AGENTS.md` has the same gap, and the project's readme says that skills that
build, run, or test software need a shell. That contradicts the goal.

### 9. The caller now runs code that the agent wrote

Moving tests out of the agent's container moves the risk too. Tests, build
scripts, and package scripts written by the agent would run on the host, with
the user's credentials. Run them in a separate container with no network access
or secrets.

Git has a similar risk. The agent can write to `.git` in the project, and Git
runs commands from its configuration and hooks. Genie doesn't refuse those
paths. I haven't tested whether this can be exploited, but blocking writes to
`.git` would settle it.

### 10. Few skills guard against instructions in their input

Only `commit`, `logchanges`, `resolve`, `review`, and `triage` tell the agent to
treat its input as data. `code`, `diagnose`, `fix`, and `research` also read
text that other people wrote, such as issues, logs, and web pages. Genie limits
the damage, but the agent can still write bad code.

### 11. Some requirements say the opposite of what they mean

Under RFC 2119, "No lifecycle action MUST have been taken" says only that no
action is required. It should say "You MUST NOT take any lifecycle action". The
same problem appears in `decide`, `probe`, `refine`, `specify`, and `validate`.

## Recommended changes

In this order, because each step makes the next one easier to test.

1.  **Record the target.** Write a decision that every skill MUST work with only
    the eight tools above, unless it is a named exception. It extends decision
    0007 from Git to the shell, the network, content search, and deletion.
    Update `teach`, its template, and `AGENTS.md` to match.

2.  **Deliver skills to genie.** Write the script that builds a prompt from a
    skill, its bundled files, and its inputs. Let the collect scripts write to
    an ignored directory in the worktree. Test both with `commit`, which is the
    simplest skill.

3.  **Standardize the report.** Give every non-interactive skill a status line,
    a list of files written, and a rule against claiming checks that it didn't
    run. Remove the steps that undo edits.

4.  **Redesign `code`, `fix`, and `refactor` together.** They need the same
    three changes.

    - The agent makes the change, and names the command that tests it.

    - A script runs the checks in a sandbox. `pipeline/fix/verify.sh` already
      proves that a test fails without a fix, and could do the same for `code`.

    - The skill accepts the output of a failed check as an input, so that the
      loop can try again.

5.  **Redesign `test` and `research`.** Scripts run the tests or fetch the
    sources, and the agent interprets what they collected. If the agent chooses
    which pages to fetch, have a person approve the URLs, because a URL can leak
    data.

6.  **Make the small edits.** These are listed under
    [Skill details](#skill-details). `handoff` and `teach` need only small edits
    to work.

7.  **Decide what to do with `diagnose` and `spike`.** Label them as needing a
    shell for now. Revisit them if genie gets a separate, sandboxed server for
    running commands.

## Overview

20 skills are non-interactive (🤖) and 7 are interactive (🤖🧑). Interactive
skills need a `genie --tui` session.

| Skill                       | Mode | In genie | Main output                               | Destination                                   |
| --------------------------- | ---- | -------- | ----------------------------------------- | --------------------------------------------- |
| [`audit`](#audit)           | 🤖   | Weaker   | Architecture audit report                 | Audit reports store                           |
| [`code`](#code)             | 🤖   | Fails    | Code and tests for one step               | Target codebase                               |
| [`commit`](#commit)         | 🤖   | Works    | One commit message                        | Final response                                |
| [`decide`](#decide)         | 🤖🧑 | Works    | RFC or ADR                                | Decision store                                |
| [`design`](#design)         | 🤖   | Works    | Decision record                           | Decision store                                |
| [`diagnose`](#diagnose)     | 🤖   | Fails    | Diagnosis and a failing test              | Handover store and target codebase            |
| [`discover`](#discover)     | 🤖🧑 | Works    | Product requirements document (PRD)       | Product requirements store                    |
| [`elaborate`](#elaborate)   | 🤖🧑 | Weaker   | Sharpened design, glossary, and decisions | The draft, the glossary, and decision store   |
| [`fix`](#fix)               | 🤖   | Fails    | Minimal verified repair                   | Target codebase                               |
| [`handoff`](#handoff)       | 🤖   | Fails    | Handoff document                          | Temporary directory, outside the project      |
| [`logchanges`](#logchanges) | 🤖   | Works    | "Unreleased" changelog entries            | The given changelog                           |
| [`plan`](#plan)             | 🤖   | Works    | Numbered delivery plan                    | Plan store                                    |
| [`probe`](#probe)           | 🤖🧑 | Works    | Threat report and register entries        | Risk store                                    |
| [`proof`](#proof)           | 🤖   | Works    | Copy edits                                | The target prose files                        |
| [`refactor`](#refactor)     | 🤖   | Fails    | One small refactor                        | Target codebase                               |
| [`refine`](#refine)         | 🤖🧑 | Weaker   | Revised requirements and rationale        | Specification store                           |
| [`reflect`](#reflect)       | 🤖🧑 | Works    | Approved lessons                          | Agent memory or the project's convention file |
| [`research`](#research)     | 🤖   | Fails    | Cited research report                     | Report store                                  |
| [`resolve`](#resolve)       | 🤖   | Works    | Code change for one review comment        | Target codebase                               |
| [`reverse`](#reverse)       | 🤖   | Weaker   | As-built architecture docs                | Design documentation store                    |
| [`review`](#review)         | 🤖   | Works    | Findings as a JSON object                 | Final response                                |
| [`specify`](#specify)       | 🤖   | Weaker   | Software requirements specification (SRS) | Specification store                           |
| [`spike`](#spike)           | 🤖   | Fails    | Answer to one design question             | Store that owns the question                  |
| [`teach`](#teach)           | 🤖🧑 | Fails    | Skill directory                           | Target project or home directory              |
| [`test`](#test)             | 🤖   | Fails    | Verification report                       | Report store                                  |
| [`triage`](#triage)         | 🤖   | Works    | Triage instructions as a JSON object      | Final response                                |
| [`validate`](#validate)     | 🤖   | Weaker   | Validation report                         | Report store                                  |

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
  the prompt, or else the working directory. This shorter rule suits genie
  better, where the caller has to name `/workspace` anyway.

- **Stores** — A "store" is wherever a project keeps one kind of artifact, such
  as its specifications or decision records. It can be a directory in the
  codebase or a separate local repository. Skills discover stores rather than
  assume a path, and follow each store's own templates and conventions. If a
  store is identified but isn't on disk, they abort. `commit`, `logchanges`,
  `proof`, `resolve`, `review`, and `triage` don't use stores. The caller names
  or supplies what they need.

- **Version control** — No skill uses Git. Skills that write files leave them
  uncommitted. If a skill needs a diff or a log, the caller supplies it.

- **Clean working tree** — No skill checks for uncommitted changes. A person or
  a script is expected to do that first. So when skills run in sequence on the
  same repository, each one's output should be committed before the next starts.
  For example, `diagnose` leaves a failing test that should be committed before
  `fix` runs. The scripts that collect the input for `review` and `logchanges`
  do the check.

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

- **In genie** — Weaker. It can read the code and write the report, but can't
  count on its line numbers.

  - Have it quote the code it cites, as `review` does, so that a script can
    correct the line numbers.

  - Add an optional scope. It has to read all the source code, one file at a
    time, which won't fit in one session for a large codebase.

  - Resolve a contradiction. The codebase must stay "byte-for-byte unchanged",
    but the report's store can be inside it.

  - Add "unhandled failure modes" to the list of smells. The introduction asks
    for them, but the steps never do.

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

- **In genie** — Fails. It has to run tests at almost every step, and has no
  other way to finish.

  - Have the agent write the test and the code, then name the test command. A
    script runs it, and checks that the new tests fail without the change.

  - Accept the output of a failed check as an input. The readme's workflow sends
    build and test failures back to `code`, but the skill doesn't expect them.

  - Remove the edge case about prototypes. That is the job of `spike`.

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

- **In genie** — Works. It needs only the diff and, sometimes, the code around
  it.

  - `collect.sh` has to be able to write inside the worktree, or the diff has to
    go in the prompt.

  - The readme's examples use `/tmp/out`, which the agent can't read in genie.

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

- **In genie** — Works. If it can't check a claim online, it lists it as an open
  question.

  - List web access as optional.

  - Let the user supply sources, because facts about licensing or benchmarks
    can't be checked otherwise.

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

- **In genie** — Works. It reads the specification and the code, and writes a
  record.

  - Relax the rule to abort if any constraint is unclear. Constraints include
    the budget and the team's experience, which are rarely written down, so
    unattended runs would often abort. It could state an assumption instead.

  - Don't ask for precise effects on performance unless there is a measurement
    to cite. The current example invites invented figures.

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

- **In genie** — Fails. It must reproduce the bug first, and must abort if it
  can't, so in genie it always aborts.

  - Label it as needing a shell for now.

  - A later version could work in rounds. The agent writes a probe, a sandboxed
    script runs it, and the output goes into the next session. The state would
    have to be kept in a file.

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

- **In genie** — Works. It needs only a conversation and one file.

  - List web access as optional. It is used only if the draft is a URL.

  - Say whether the bundled template or the store's conventions take priority.
    The last step asks for both.

### `elaborate`

- **Input** — A draft design, the target codebase, and the code the design
  touches, which it locates itself. Optionally, acceptance criteria, a glossary,
  and a decision store.

- **What it does** — Works through the draft's open decisions in dependency
  order. It pins down vague terms, tests assumptions with scenarios, and checks
  claims against the code.

- **Interactive** — Yes. It asks one question at a time, each with a recommended
  answer. It challenges weak answers, but accepts the user's final decision. If
  the user is away, it notes the open questions and ends the session.

- **Output** — Edits to the draft design and the glossary, made as each point is
  settled. It adds decision records only for choices that are hard to reverse,
  surprising, and the result of a real trade-off. It creates a missing glossary
  or decision store when first needed.

- **In genie** — Weaker. Its most valuable step is to compare the draft with the
  code, and it relies on searching the code to do that.

  - Add the fallback that `review` has for working without content search, and
    have it say which claims it couldn't check.

  - Say what happens if the user is away. It is told both to pause and to
    abort.

### `fix`

- **Input** — A target codebase, the breakage, and its established cause, which
  is either a tool's error output or a completed diagnosis. The breakage can
  also be an area of the codebase to check for failures. Optionally, a failing
  regression test.

- **What it does** — Makes the smallest change that removes the cause, then
  re-runs the original command and the project's other checks. If there's a
  regression test, it checks that the test fails before the fix and passes after
  it. It aborts if the cause isn't established.

- **Interactive** — No.

- **Output** — The repair, left uncommitted in the target codebase. The response
  restates the diagnosed cause, if there was a diagnosis. A separate script in
  `pipeline/fix/` checks that the regression test fails without the fix.

- **In genie** — Fails. It has to run the failing check before and after the
  repair.

  - Require the output of the failed check as an input, and leave rerunning it
    to a script. This is the easiest of the three coding skills to change,
    because the pipeline exists.

  - Remove the audit mode, which runs every check to look for failures. A script
    can do that.

  - Leave automated fixes, reinstalling packages, and regenerating lockfiles to
    a script that runs first.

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

- **In genie** — Fails. It must write outside the project, which genie prevents.

  - Return the document as the final response, or write it where the caller
    says. The second option could be an ignored directory in the project.

  - Drop the timestamp from the file name, or have the caller supply it.

  - It can't read `TMPDIR` or `TEMP` in any harness without a shell.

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

- **In genie** — Works. It reads one log and edits one file.

  - `collect.sh` has to be able to write inside the worktree. The log must be in
    an ignored directory, because `check.sh` rejects any other new file.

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

- **In genie** — Works. It reads the design and writes one file.

  - It needs up to three stores at once, so it is the skill most affected by
    [finding 2](#2-the-agent-cant-reach-most-of-the-inputs).

  - Define the `AFK` and `HITL` tags, which appear only in the example. A step
    that runs a migration isn't unattended if the agent has no shell.

  - Remove the edge cases about problems during implementation. The skill has
    finished by then.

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

- **In genie** — Works. It needs only a conversation and two files.

  - Have it ask for the session date and the review dates, because it doesn't
    know today's date.

  - Its template and reference have to be included in the prompt.

### `proof`

- **Input** — A set of prose files, given as a file, glob, or directory.
  It aborts if no files are named.

- **What it does** — Corrects spelling, grammar, punctuation, and inconsistent
  terminology. It leaves code, markup, structure, and facts alone, and flags
  suspected errors, chatbot residue, and overused semicolons for the author.

- **Interactive** — No.

- **Output** — Uncommitted edits to the target files, made in place. The
  response summarizes the changes, skipped files, and flagged items by file.

- **In genie** — Works. It reads and edits the named files.

  - Tell it to make targeted edits, and never to rewrite a whole file. Otherwise
    it could save genie's `[redacted: …]` placeholders.

  - Move the TODO comment out of `SKILL.md`. It is sent to the agent every
    time.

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

- **In genie** — Fails. It has to see the tests pass before and after the
  change.

  - Have a script run both, and check that no existing test was edited.

  - It can't complete a move that removes a file, such as merging two modules.
    It should list files for the caller to delete.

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

- **In genie** — Weaker. It can edit the specification, but can't reliably trace
  the effects on the design, plan, code, and tests.

  - Those are often in other repositories, and it can't search their contents.
    Have it say what it couldn't check, so that a gap isn't read as "no
    change".

  - It is told to raise tracking items, which it can't do. It should list them
    in the report.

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

- **In genie** — Works. It already has a fallback for harnesses with no memory
  system, such as genie.

  - It only works at the end of an interactive session, because it needs the
    conversation.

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

- **In genie** — Fails. Its job is to gather external sources. Without web
  access, it can only report what the project and the model already know.

  - Change its job to answering a question from a set of supplied sources.

  - Before that, it could return a list of what to look up, for the caller to
    fetch.

  - Have the caller supply the date. It defaults to today.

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

- **In genie** — Works. It is the best model for the other coding skills,
  because it says what to do without a shell or content search.

  - If it creates a test file and is then blocked, it can't delete the file. Let
    the caller discard the changes.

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

- **In genie** — Weaker. It can trace the code by reading it, and has a fallback
  for when it can't observe the system running.

  - List the shell as optional.

  - Tracing every writer of a table, or every caller of a service, isn't
    reliable without content search. A script could supply an index of symbols
    and imports.

  - Genie refuses to open `.env.example`, so some settings will be missing.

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

- **In genie** — Works. It was designed for this, and says what to do without
  content search.

  - `collect.sh` refuses to write inside the worktree, so the agent can't read
    the diff unless it is in the prompt.

  - The schema has to be included in the prompt. Its first step is to read it.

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

- **In genie** — Weaker. It can write the specification, but may not be able to
  undo it.

  - It can find a gap in the PRD after creating files. It must then leave the
    store unchanged, but can't delete them. Have it finish every check before it
    writes anything.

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

- **In genie** — Fails. It has to run an experiment, and doesn't say what to do
  if it can't.

  - Label it as needing a shell for now, and add a rule to abort without one.

  - It could later be split in two. One session writes the experiment, a script
    runs it, and a second session interprets the results.

  - It can't enforce a time limit without a clock. The caller should.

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

- **In genie** — Fails. It must run the validator, which needs a shell.

  - Leave validation to `run/check` or a pre-commit hook. The rest of the skill
    needs only files.

  - Its ten bundled guides and templates have to be included in the prompt.

  - It can't install a global skill, because the home directory is out of reach.

  - Change its rules too, as described in
    [finding 8](#8-teach-creates-skills-that-need-a-shell).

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

- **In genie** — Fails. Without a shell, it would mark almost every criterion as
  BLOCKED.

  - Have scripts run the tests, scans, and benchmarks, and record the
    environment. The agent then matches results to criteria, finds criteria with
    no evidence, classifies failures, and gives a verdict.

  - Leave checks that need a screen, such as screen readers and contrast, to a
    person.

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

- **In genie** — Works. It was designed for this, and says what to do without
  content search.

  - The schema has to be included in the prompt. Its first step is to read it.

  - Its collect script can already write inside the worktree.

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

- **In genie** — Weaker. It can't use the software as a user would. It already
  has a fallback, which is to rely on test coverage and interface definitions,
  and to say that the findings are weaker.

  - List the shell as optional.

  - Let the caller supply a recording of a walkthrough as text, such as a
    terminal session or a log. The agent can't open screenshots.

## What wasn't checked

- **No skill was run.** The results come from reading the instructions, not from
  agent sessions. A weaker model may follow them less closely than I assumed.

- **The pinned file server wasn't inspected.** Its image isn't on this machine.
  The tool list comes from genie's own documentation. How the tools search and
  return text comes from the source of a newer release, 2.6.0.

- **Pi's behavior comes from its source.** I read version 0.82.0, which is the
  version that genie pins.

- **The scripts in `pipeline/` were only partly read.** I looked at where they
  read and write, not at whether they are correct.
