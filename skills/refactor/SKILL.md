---
name: refactor
description: >-
  Restructure existing code to improve one named design quality, without
  changing any externally observable behavior. Use this skill when readability,
  cohesion, coupling, naming, or decomposition needs improving, or when the
  user says something like "refactor this for readability", "clean up the
  structure of this module", or "reduce the coupling here without changing
  behavior". Do not use this skill to fix a bug or to add a feature.
compatibility: >-
  requires Read, Write, Edit, Glob, Grep, Bash (test runner, git)
license: CC0-1.0
---

# Refactor

<!-- 📝 DRAFT -->

Improve the internal quality of the code without changing its observable
behavior. Work in small, reversible steps and keep the tests passing
throughout. Leave bug fixes, new features, and integration to others.

> [!IMPORTANT]
> Interpret capitalized requirement keywords as defined in IETF RFC 2119. See
> <https://www.ietf.org/rfc/rfc2119.txt>.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, stop and
report what you need.

- **Target codebase (REQUIRED)** — The project you plan to refactor. If the
  current directory is in a Git worktree, use that worktree. Otherwise,
  identify the repository from the conversation, for example from a path the
  user mentioned. For a bare repository, use the specified worktree or, if none
  was specified, the `default` worktree. For a plain repository, use the
  current branch. The target MUST already exist locally. Do not clone it.

- **Target code (REQUIRED)** — The existing code to restructure, within the
  target codebase. Take it from the user's prompt, the current diff, or the
  files under discussion. This skill does not choose for itself what to work on.

- **Target quality (REQUIRED)** — The single design quality being improved —
  readability, cohesion, coupling, naming, decomposition. If the user names none
  and the session context implies none, stop rather than guess: a refactor
  with no named target is aimless churn.

- **Safety net (REQUIRED)** — The tests that cover the target code and currently
  pass. Discover them from the project's own test layout and runner
  configuration rather than assuming a path or a command.

## Success criteria

- Every test that passed before the refactor MUST still pass when run with the
  project's own test command.

- Refactoring commits MUST NOT touch test files. Editing the safety net to
  accommodate the change destroys the only evidence that behavior held. New
  characterization tests MUST be in their own commits, before the first
  refactoring commit.

- Each commit MUST contain exactly one change that a reviewer can check in
  minutes and revert independently.

- The tests MUST have been green at every commit, not only at the end, so that
  any commit is a safe point to stop or roll back to.

- The improvement MUST be reported as a concrete measurement — lines, branches,
  imports, or responsibilities before and after. "This is cleaner" is not a
  result.

- The work MUST stop at a series of committed refactoring moves. Reviewing them,
  integrating the branch, and carrying out any behavior change the refactor
  surfaced MUST be left to the caller.

## Step-by-step instructions

1.  In one sentence, identify the code, describe the defect, and name the
    quality you want to improve.

    For example: "Improve cohesion: this module mixes order parsing with email
    rendering — split them." Or "Improve changeability: the price calculation is
    duplicated across three call sites — extract one helper."

2.  Verify the safety net before changing anything.

    Identify the tests covering the target code, run them, and confirm they
    pass. A refactor is only safe if a fast, trustworthy suite can confirm that
    behavior was preserved.

    If coverage is thin, first add characterization tests — tests that
    pin down current behavior, whatever it happens to be — and commit them as
    their own maintenance change, separate from any refactoring commit.

3.  Plan the work as a sequence of small reversible moves.

    Make each move one that compiles, passes the tests, and can be reverted on
    its own. Size them like this: rename one symbol, extract one function,
    inline one variable, move one method, replace one conditional with a
    polymorphic dispatch. Not "restructure the auth subsystem".

4.  Execute one move at a time.

    Make the change, run the covering tests, confirm green, then commit that
    single move following whatever commit conventions the project documents,
    marked as a refactoring change. Only then start the next move.

    If the tests go red and the test itself was correct, revert to the last
    green state rather than adjusting the test.

5.  Watch for changes in behavior as you refactor.

    The signals are: a previously passing test now fails, or you feel the urge
    to fix a bug or add a small feature while you are in here. In every case,
    revert to the last green state and leave the behavior change as a separate
    task.

6.  Re-evaluate against the named quality.

    Re-read the result with the original target in mind and point at the
    improvement: one responsibility where there were three, fewer branches,
    fewer imports across the boundary, a function a reader can grasp without
    scrolling. If you cannot point at it, the refactor was speculative, so
    revert it.

## Rules

- A refactor MUST preserve externally observable behavior.

  The contract with reviewers and operators is that the tests pass before and
  after and the runtime behavior is identical. If you cannot promise that, what
  you are doing is not a refactor and MUST NOT be labeled as one.

- You MUST NOT bundle a refactor with a feature or a bug fix, and MUST NOT batch
  several moves into one commit.

  Mixed or oversized commits make it impossible to tell what changed behavior
  and what did not, and they remove the ability to roll back one move without
  losing the rest.

- You MUST NOT refactor code that has no tests and where you cannot quickly add
  characterization tests.

  Without a safety net you are guessing about behavior preservation, and nothing
  downstream can catch the mistake.

- You MUST improve one quality at a time.

  Improving cohesion, simplicity, and naming in the same pass produces a diff
  nobody can review. The others make good follow-ups.

- You SHOULD apply the deletion test before extracting or removing a module.

  Imagine the module deleted entirely. If complexity vanishes, it was a
  pass-through doing nothing the callers could not do inline, so remove it. If
  complexity reappears spread across the callers, it was earning its keep
  through locality, so keep it or deepen it — move more behavior behind the
  interface — rather than remove it. Run the test in reverse when tempted to
  extract something new: if deleting the proposed module from the imagined
  design would not re-spread complexity, the extraction is premature.

- You SHOULD NOT introduce an abstraction for a need that has not arrived.

  Wait for the second or third use case before extracting. One occurrence is
  just code.

- The diff SHOULD come out smaller than expected.

  A refactor that grows the codebase substantially is usually disguised feature
  work or premature abstraction, so treat a large positive diff as a signal to
  re-check the previous rules.

## Edge cases

- If a move would redraw module boundaries, change a public interface, or alter
  the data model, then this is a design change, not a refactor. Stop, keep
  whatever green moves you already committed, and report that the change needs
  to go through the project's design process first.

- If the refactor reveals a bug, then stop. Commit the green moves already made,
  then report the bug so it can be fixed as its own task. Do not fix it inside
  the refactor, however small it looks, because the fix would be invisible among
  the restructuring.

- If the target area is large legacy code with many problems at once, then pick
  one named quality for this session and sketch the remaining qualities as a
  sequence of later refactors. Attempting them all at once produces an
  unreviewable diff and loses the ability to revert selectively.

- If the refactor is pre-emptive, meant to make an upcoming feature easier, then
  do it only where that feature is concretely planned. Restructuring for
  hypothetical future work is speculative and usually guesses wrong.

## Examples

- A small, named refactor in three moves:

  ```plaintext
  Target quality: cohesion — OrderService does parsing, pricing, and
  persistence in one class.

  Move 1: extract OrderParser from OrderService.
    Pure extraction; OrderService delegates. All tests pass.

  Move 2: extract PriceCalculator from OrderService.
    Pure extraction; OrderService delegates. All tests pass.

  Move 3: rename OrderService to OrderRepository.
    The remaining responsibility is persistence; the name now says so.
    All tests pass.

  Result: three modules with one responsibility each, 210 lines down to
  three files of 60-80 lines, no test file touched.
  ```

- Recognizing a behavior change mid-refactor:

  ```plaintext
  While extracting OrderParser, the original code accepted negative
  quantities silently and the extracted version throws. That is a bug fix,
  not a refactor. Reverted the throw, kept the extraction, and reported the
  negative-quantity handling as a separate defect to be fixed on its own.
  ```
