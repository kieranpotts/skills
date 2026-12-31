# Skills report

This report reviews all 27 skills in this collection against one goal. Every
skill should work in a hardened agent harness, such as
[`kieranpotts/genie`](https://github.com/kieranpotts/genie), where the agent has
only the access that its caller chooses to give it. A person or a script does
everything else.

It describes the skills as they are on 2026-12-31, including changes that aren't
committed yet. It compares genie as it is now with genie as its `PLAN.md`
describes it. Genie wasn't run, and `commit` is the only skill that was. See
[What wasn't checked](#what-wasnt-checked).

- [Summary](#summary)
- [What genie needs](#what-genie-needs)
- [What has changed in the skills](#what-has-changed-in-the-skills)
- [Findings](#findings)
- [Recommended changes](#recommended-changes)
- [Overview](#overview)
- [Common behavior](#common-behavior)
- [Skill details](#skill-details)
- [What wasn't checked](#what-wasnt-checked)

## Summary

Most of the remaining work is in genie, not in the skills. If everything in
genie's plan is built, I expect 26 of the 27 skills to work there. The other
one, `test`, would do most of its job, but a person would still have to do any
checks that need a screen reader.

| Result                     | Now | After the plan |
| -------------------------- | --- | -------------- |
| **Works**                  | 12  | 26             |
| **Weaker**, or **Partly**  | 6   | 1              |
| **Fails**                  | 9   | 0              |

- **Works** means that the skill can do its job.
- **Weaker** means that it finishes, but can't follow an instruction that
  affects the result. **Partly** means that a person still has to do some of the
  checks.
- **Fails** means that it can't do its job.

The results for now assume that the caller puts the skill and its inputs in the
prompt or the project, because genie doesn't load any skills yet. The results
after the plan depend on the caller. The container needs the right tools, and
each run needs the right programs, directories, and web access turned on. To
judge how something looks, it also needs a model that accepts images.

## What genie needs

The agent in genie has eight file tools. It has no shell, no Git, no network,
and no way to search the contents of files or view images. Each item below is in
genie's `PLAN.md`.

| Change to genie                          | Skills that need it                                                         |
| ---------------------------------------- | --------------------------------------------------------------------------- |
| Load skills and their bundled files      | All                                                                         |
| Start in the project, and read `AGENTS.md` | All, to find the project's stores and conventions                         |
| Run programs that the caller allows      | `code`, `diagnose`, `fix`, `refactor`, `spike`, `teach`, `test`, `validate` |
| View images                              | `test` and `validate`, for software with a visual interface                 |
| Web access                               | `research`, and optionally `decide`, `discover`, and `test`                 |
| Search the contents of files             | Most, and above all `elaborate`, `refine`, and `reverse`                    |
| Mount several directories                | The 17 skills whose stores can be in another repository                     |
| Share a `/tmp` directory with the caller | `commit`, `handoff`, `review`, and `triage` for outputs, and all but `handoff`, plus `logchanges`, for inputs |
| Line numbers                             | `audit`, `reverse`, `review`, and `triage`                                  |
| Delete files                             | `code`, `diagnose`, `refactor`, `resolve`, `specify`, and `spike`           |
| Today's date                             | Skills that write dated documents, such as `decide` and `probe`             |
| Open safe hidden files                   | `reverse`, which needs files such as `.env.example`                         |

The plan also has two items that protect the project. They stop the agent
writing to `.git`, and stop it saving redacted placeholders over real values.

## What has changed in the skills

These five problems are fixed in the instructions. The first four fixes have
been tested with an agent only in `commit`. The last one hasn't been tested with
an agent at all.

- **Success and failure look the same in every skill.** All 20 non-interactive
  skills report `complete` or `aborted`. `run/check` enforces it. See
  [decision 0008](./docs/decisions/0008-one-status-convention/README.md).

- **Agents can't claim what they haven't verified.** `code`, `fix`, `refactor`,
  and `spike` now abort at the start if they can't run anything. Before, they
  asked for proof without saying what to do if there was none.

- **Untrusted input is handled in every skill.** Before, only five skills
  covered it. `teach` now requires all three rules in new skills.

- **Agents can't judge the look of something they haven't seen.** `test` now
  marks criteria about appearance as BLOCKED if it can't view images or settle
  them by measurement. `validate` says that its verdict doesn't cover how the
  software looks. Before, it could report MEETS THE NEED without saying that it
  hadn't seen the interface.

- **Every skill saves its outcome to disk.** `commit`, `review`, and `triage`
  used to return their whole result in the conversation. They now write a
  temporary file, as `handoff` does, and report its path. Every readme says
  which of [three kinds of output](#common-behavior) the skill has, and
  `run/check` enforces it. See
  [decision 0009](./docs/decisions/0009-save-every-outcome-to-disk/README.md).

  This has two costs. The three agents are no longer read-only, so the caller
  should let them write only their output file. Genie can't do that now, because
  the project is one writable directory. Once its plan is built, mount the
  project read-only and let them write to `/tmp`. The other cost is that a
  harness can't enforce the JSON schema of `review` and `triage` on a file, so
  `check.py` is the only check.

## Findings

### 1. The new rules are mostly untested

Only `commit` has evals, and these results are from before it wrote its message
to a file. With a diff, the agent used the right format in all 12 sessions.
Without one, it should abort, but it did so in only two of six sessions. In the
other four, it ran `git diff` and wrote a message anyway. The skill now checks
for a diff as an explicit first step, and has aborted in all three sessions
since. That is a small sample.

Other skills may have the same weakness. A rule not to collect an input may not
be enough if the agent has a shell and can see how to collect it. Genie would
prevent this case, because the agent has no Git there.

### 2. The `compatibility` field is unreliable

The field lists only what a skill requires, so it can't say that a tool is
optional.

- `decide`, `discover`, `reverse`, and `validate` list web or shell access as
  required, but have a way to work without it.

- `resolve` and `review` use a shell or content search if available, but don't
  mention it.

- `fix` may need to find and create files, but doesn't list `Glob` or `Write`.

This matters more now. Genie's planned built-in commands need to know which
programs and web access to turn on for each skill.

### 3. `teach` puts scripts in the wrong place

It requires every fixed operation to be bundled as a script for the agent to
run. Decisions 0003 to 0007 put them in `pipeline/`, for the caller to run. New
skills will repeat the old pattern.

### 4. Code that the agent wrote can still run on the host

Genie's plan runs the agent's own commands in a container. But the caller also
runs tests, for example with `pipeline/fix/verify.sh`, and those tests may have
been written by the agent. Run that script in a container too, with no network
access or secrets.

### 5. Some requirements say the opposite of what they mean

Under RFC 2119, "No lifecycle action MUST have been taken" says only that no
action is required. It should say "You MUST NOT take any lifecycle action". The
same problem appears in `decide`, `probe`, `refine`, `specify`, and `validate`.

## Recommended changes

1.  **Test whether the agent in genie can write to `.git`.** It is quick, and it
    shows whether the agent could already run code on the host.

2.  **Build genie's plan.** Start with the working directory, loading skills,
    and mounting directories, because every skill depends on them. Then add
    content search and running programs, which unblock the most skills.

3.  **Write evals for the new rules.** Start with `code` and `research`. They
    take the most risk with untrusted input.

4.  **Make the `compatibility` field reliable.** Add an "optional" list, and
    have the validator check it. Do this before designing genie's built-in
    commands.

5.  **Correct the rule on scripts in `teach`,** so that new skills follow the
    decisions.

6.  **Make the small edits.** They are marked "Still to do" under
    [Skill details](#skill-details). Correct the wording in
    [finding 5](#5-some-requirements-say-the-opposite-of-what-they-mean) at the
    same time.

7.  **Run the `commit` evals again.** They now check the file that the agent
    writes, but haven't been run since that change. They cost money.

## Overview

20 skills are non-interactive (🤖) and 7 are interactive (🤖🧑). Interactive
skills need a `genie --tui` session.

| Skill | Mode | Now | After the plan | Main output | Destination |
| --- | --- | --- | --- | --- | --- |
| [`audit`](#audit) | 🤖 | Weaker | Works | Architecture audit report | Audit reports store |
| [`code`](#code) | 🤖 | Fails | Works | Code and tests for one step | Target codebase |
| [`commit`](#commit) | 🤖 | Works | Works | One commit message | Temporary file |
| [`decide`](#decide) | 🤖🧑 | Works | Works | RFC or ADR | Decision store |
| [`design`](#design) | 🤖 | Works | Works | Decision record | Decision store |
| [`diagnose`](#diagnose) | 🤖 | Fails | Works | Diagnosis and a failing test | Handover store and target codebase |
| [`discover`](#discover) | 🤖🧑 | Works | Works | Product requirements document (PRD) | Product requirements store |
| [`elaborate`](#elaborate) | 🤖🧑 | Weaker | Works | Sharpened design, glossary, and decisions | The draft, the glossary, and decision store |
| [`fix`](#fix) | 🤖 | Fails | Works | Minimal verified repair | Target codebase |
| [`handoff`](#handoff) | 🤖 | Fails | Works | Handoff document | Temporary file |
| [`logchanges`](#logchanges) | 🤖 | Works | Works | "Unreleased" changelog entries | The given changelog |
| [`plan`](#plan) | 🤖 | Works | Works | Numbered delivery plan | Plan store |
| [`probe`](#probe) | 🤖🧑 | Works | Works | Threat report and register entries | Risk store |
| [`proof`](#proof) | 🤖 | Works | Works | Copy edits | The target prose files |
| [`refactor`](#refactor) | 🤖 | Fails | Works | One small refactor | Target codebase |
| [`refine`](#refine) | 🤖🧑 | Weaker | Works | Revised requirements and rationale | Specification store |
| [`reflect`](#reflect) | 🤖🧑 | Works | Works | Approved lessons | Agent memory or the project's convention file |
| [`research`](#research) | 🤖 | Fails | Works | Cited research report | Report store |
| [`resolve`](#resolve) | 🤖 | Works | Works | Code change for one review comment | Target codebase |
| [`reverse`](#reverse) | 🤖 | Weaker | Works | As-built architecture docs | Design documentation store |
| [`review`](#review) | 🤖 | Works | Works | Findings as a JSON object | Temporary file |
| [`specify`](#specify) | 🤖 | Weaker | Works | Software requirements specification (SRS) | Specification store |
| [`spike`](#spike) | 🤖 | Fails | Works | Answer to one design question | Store that owns the question |
| [`teach`](#teach) | 🤖🧑 | Fails | Works | Skill directory | Target project or home directory |
| [`test`](#test) | 🤖 | Fails | Partly | Verification report | Report store |
| [`triage`](#triage) | 🤖 | Works | Works | Triage instructions as a JSON object | Temporary file |
| [`validate`](#validate) | 🤖 | Weaker | Works | Validation report | Report store |

## Common behavior

These conventions apply across the collection, so the skill details don't repeat
them.

- **Input resolution** — Every skill infers its inputs from the conversation,
  the working directory, and the environment. If a required input is missing or
  ambiguous, interactive skills ask the user. Non-interactive skills abort and
  report what they need.

- **Target codebase** — Skills that work on a codebase use the current Git
  worktree, or else a repository named in the conversation. For a bare
  repository, they fall back to the `default` worktree. They never clone.
  `commit`, `resolve`, `review`, and `triage` instead use the directory named in
  the prompt, or else the working directory. This shorter rule suits genie
  better, where the caller has to name `/workspace` anyway.

- **Output** — Every skill writes its outcome to disk in one of three ways. The
  symbol is for its main outcome. For example, `diagnose` also leaves a failing
  test in the codebase.

  | Output | Skills |
  | --- | --- |
  | 📚 Store (16) | `audit`, `decide`, `design`, `diagnose`, `discover`, `elaborate`, `plan`, `probe`, `refine`, `reflect`, `research`, `reverse`, `specify`, `spike`, `test`, `validate` |
  | 🔧 In place (7) | `code`, `fix`, `logchanges`, `proof`, `refactor`, `resolve`, `teach` |
  | 📄 Temporary file (4) | `commit`, `handoff`, `review`, `triage` |

  For `reflect`, the store is the agent's memory or the project's convention
  file. The caller can name the path of a temporary file. Otherwise, it goes in
  `TMPDIR`, `TEMP`, or `/tmp`.

- **Stores** — A "store" is wherever a project keeps one kind of artifact, such
  as its specifications or decision records. It can be a directory in the
  codebase or a separate local repository. Skills discover stores rather than
  assume a path, and follow each store's own templates and conventions. If a
  store is identified but isn't on disk, they abort. `code` can also read its
  step from a store, although it doesn't write to one. The other skills that
  edit in place or write temporary files don't use stores.

- **Version control** — No skill uses Git. Skills that write files leave them
  uncommitted. If a skill needs a diff or a log, the caller supplies it.

- **Clean working tree** — No skill checks for uncommitted changes. A person or
  a script is expected to do that first. So when skills run in sequence on the
  same repository, each one's output should be committed before the next starts.
  For example, `diagnose` leaves a failing test that should be committed before
  `fix` runs. The scripts that collect the input for `review` and `logchanges`
  do the check.

- **Status** — The first line of a non-interactive skill's response is
  `Status: complete` or `Status: aborted`. The files that `review` and `triage`
  write have the same values in a `status` field. `complete` means that the
  agent met the skill's success criteria, even if the result is bad news.

- **Evidence** — Every skill forbids claims that the agent hasn't verified, and
  says what counts as verified for that task.

- **Untrusted input** — Every skill treats what it reads as data. Skills that
  run commands or use the web also limit what that input can cause them to run
  or send.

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

- **In genie** — Weaker now, because it can't count on its line numbers.

- **Still to do**

  - Add an optional scope. It has to read all the source code, which won't fit
    in one session for a large codebase.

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

- **In genie** — Fails now, because it can't run tests. It aborts before it
  changes any code. After the plan, the project's test runner and dependencies
  have to be in the container.

- **Still to do**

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

- **Output** — A temporary text file that holds only the commit message. The
  response gives the status and the path. If it aborts, it writes no file. No
  other files change. Separate scripts in `pipeline/commit/` collect the staged
  diff, check the message, and make the commit.

- **In genie** — Works now, if the caller names an output path in the project.
  It needs only the diff and, sometimes, the code around it. After the plan, it
  can write to the shared `/tmp` directory.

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

- **In genie** — Works now, with claims that it can't check online left as open
  questions. After the plan, it can check them.

- **Still to do** — List web access as optional.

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

- **In genie** — Works now. It reads the specification and the code, and writes
  a record.

- **Still to do** — Relax the rule to abort if any constraint is unclear.
  Constraints include the budget and the team's experience, which are rarely
  written down, so unattended runs would often abort. It could state an
  assumption instead.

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

- **In genie** — Fails now. It must reproduce the bug first, so it always
  aborts. After the plan, it can run its own experiments. It still can't
  reproduce a bug that needs a network service, unless a copy runs in the
  container.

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

- **In genie** — Works now. It needs only a conversation and one file.

- **Still to do**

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

- **In genie** — Weaker now, because it can't search the code to compare it with
  the draft.

- **Still to do** — Say what happens if the user is away. It is told both to
  pause and to abort.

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

- **In genie** — Fails now, because it can't run the failing check. It aborts
  before it changes any code. After the plan, it still can't reinstall packages
  or regenerate a lockfile that needs the network.

- **Still to do**

  - Say what to do if the repair needs the network. The caller could install the
    packages and run it again.

  - Add `Glob` and `Write` to the `compatibility` field. It may need to find and
    create files.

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

- **In genie** — Fails now, because it must write outside the project. After the
  plan, it can write to the shared `/tmp` directory, if the caller mounts one.

- **Still to do** — Drop the timestamp from the file name, or use only the date.
  The agent won't know the time.

### `logchanges`

- **Input** — The Git log of the commits since the last release, as plain text,
  and the changelog to edit, which defaults to `CHANGELOG.md` in the working
  directory.

- **What it does** — Picks out the changes that matter to end users, and
  reconciles the "unreleased" section with them. It works from commit messages,
  not diffs or code. It doesn't use Git.

- **Interactive** — No.

- **Output** — Uncommitted edits to the "unreleased" section of the changelog.
  The response says whether the changelog was updated, and lists the entries.
  Separate scripts in `pipeline/logchanges/` collect the log and check the
  edits.

- **In genie** — Works now. It reads one log and edits one file.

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

- **In genie** — Works now, if its three stores are in the project. After the
  plan, they can be in other repositories.

- **Still to do**

  - Define the `AFK` and `HITL` tags, which appear only in the example.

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

- **In genie** — Works now. It needs only a conversation and two files.

### `proof`

- **Input** — A set of prose files, given as a file, glob, or directory.
  It aborts if no files are named.

- **What it does** — Corrects spelling, grammar, punctuation, and inconsistent
  terminology. It leaves code, markup, structure, and facts alone, and flags
  suspected errors, chatbot residue, and overused semicolons for the author.

- **Interactive** — No.

- **Output** — Uncommitted edits to the target files, made in place. The
  response summarizes the changes, skipped files, and flagged items by file.

- **In genie** — Works now. It reads and edits the named files.

- **Still to do** — Move the TODO comment out of `SKILL.md`. It is sent to the
  agent every time.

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

- **In genie** — Fails now, because it can't run tests. It aborts before it
  changes any code. After the plan, it has the same needs as `code`.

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

- **In genie** — Weaker now, because it can't search the design, plan, code, and
  tests, which are often in other repositories.

- **Still to do** — Have it list follow-up items in its report. It is told to
  raise them, which it has no way to do.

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

- **In genie** — Works now, at the end of an interactive session. It already has
  a fallback for harnesses with no memory system, such as genie.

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

- **In genie** — Fails now, because it can't reach the web. After the plan, it
  can read only what the caller's rules on web access allow.

### `resolve`

- **Input** — A file, a line number or range, and one review comment.
  Optionally, a target codebase, which defaults to the working directory.

- **What it does** — Makes the smallest change that resolves the comment, and
  runs the tests that cover it if it has a shell. It doesn't question whether
  the comment is right. It doesn't use Git, the network, or a code review
  system.

- **Interactive** — No.

- **Output** — Edits to the target codebase, left uncommitted. The response is a
  short report. If it aborts, no files change. A separate script in
  `pipeline/resolve/` lists the open threads on a GitHub pull request, and
  replies to and closes them.

- **In genie** — Works now. After the plan, it can also run the tests.

- **Still to do** — List the shell as optional.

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

- **In genie** — Weaker now, because it can't search the code. Tracing every
  writer of a table, or every caller of a service, isn't reliable without that.

- **Still to do** — List the shell as optional.

### `review`

- **Input** — A diff, and a target codebase with the change applied. Optionally,
  the author's intent, the specification, and the project's standards, which
  default to the convention files in the codebase.

- **What it does** — Checks the change for correctness, design, clarity, tests,
  security, and completeness. It labels each finding `blocking`, `suggestion`,
  `nit`, or `praise`. It aborts if the diff doesn't match the codebase. It
  doesn't use Git, the network, or a code review system.

- **Interactive** — No.

- **Output** — A temporary file that holds one JSON object, which conforms to a
  bundled schema. It gives the status, the coverage of each category, and the
  findings with their locations. It has no verdict. The response gives the
  status and the path. No other files change. Separate scripts in
  `pipeline/review/` collect the diff, check the findings, derive a verdict, and
  post the review to a GitHub pull request.

- **In genie** — Works now, if the caller names an output path in the project.
  After the plan, it can write to the shared `/tmp` directory.

- **Still to do** — List content search as optional.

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

- **In genie** — Weaker now. If it finds a gap in the PRD after creating files,
  it can't delete them.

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

- **In genie** — Fails now, because it can't run an experiment. It aborts before
  it writes any code. After the plan, it can, if the container has the tools and
  the question doesn't need the network.

- **Still to do** — Leave the time limit to the caller. The agent has no
  reliable way to tell how long it has been working.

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

- **In genie** — Fails now, because it can't run the validator. After the plan,
  it can. It still can't install a global skill, because the home directory is
  out of reach.

- **Still to do** — Correct its rule on scripts, as described in
  [finding 3](#3-teach-puts-scripts-in-the-wrong-place).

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

- **In genie** — Fails now, because it would mark almost every criterion as
  BLOCKED. After the plan, it can run the tests, and use a web application if
  the container has a browser. It can judge how a page looks if the caller also
  chooses a model that accepts images. Without one, it can still measure
  contrast and layout, and it lists the rest for a person to check. A person
  still has to do any checks that need a screen reader.

### `triage`

- **Input** — The full text of one issue or incident. Optionally, a target
  codebase, a list of known issues, and the project's record of scope decisions.

- **What it does** — Classifies the issue, compares it with the code and the
  known issues, and decides what should happen to it next. It only reads the
  code, so it doesn't reproduce bugs. It doesn't fetch or update the issue.

- **Interactive** — No.

- **Output** — A temporary file that holds one JSON object, which conforms to a
  bundled schema. The response gives the status and the path. The object has a
  type, a severity, the evidence from the code, and one of five dispositions.
  Work that is ready to start comes with a brief, and an unclear report comes
  with questions for the reporter. If it can't triage the issue, the file has
  the status `aborted` and the reason. No other files change. Separate scripts
  in `pipeline/triage/` collect the issue, check the instructions, and update
  the issue on GitHub.

- **In genie** — Works now, if the caller names an output path in the project.
  After the plan, it can write to the shared `/tmp` directory.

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

- **In genie** — Weaker now, because it can't use the software. After the plan,
  it can use a command-line program or an API, and a web application if the
  container has a browser. It can judge how a page looks if the caller also
  chooses a model that accepts images. Without one, it limits its verdict to
  what it observed, and lists the screens for a person to check.

- **Still to do**

  - List the shell as optional.

  - Let the caller supply a recording of a walkthrough as text, such as a
    terminal session.

## What wasn't checked

- **Only `commit` was run.** The other results come from reading the
  instructions, not from agent sessions. A weaker model may follow them less
  closely than I assumed.

- **Genie's plan hasn't been built.** The results after the plan are
  predictions. Several items still have open questions that could change them.
  In particular, nobody has yet sent an image through genie's model proxy.

- **The latest version of `commit` wasn't evaluated.** Its evals were updated
  when it started writing to a file, but haven't been run since. Before that,
  only the case with no diff was run again after the explicit first step was
  added.

- **The commands in the pipeline readmes weren't run.** The rule that limits the
  agent to one output file follows Claude Code's documentation.

- **The pinned file server wasn't inspected.** Its image isn't on this machine.
  The tool list comes from genie's own documentation. How the tools search and
  return text comes from the source of a newer release, 2.6.0.

- **Pi's behavior comes from its source.** I read version 0.82.0, which is the
  version that genie pins.
