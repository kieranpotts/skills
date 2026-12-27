---
name: validate
description: >-
  Judge working software against the originating user need rather than its
  acceptance criteria, and report prioritized gaps in the requirements
  specification. Use this skill when the user says something like "did we build
  the right thing?", "does the software fulfill its goals?", or "what gaps can
  you find in the requirements specification?". Do not use this skill to check
  whether the code satisfies its acceptance criteria — that is verification,
  not validation.
compatibility: >-
  requires Read, Write, Glob, Grep, Bash (running the software)
license: CC0-1.0
---

# Validate

<!-- 📝 DRAFT -->

Assess how well the software meets users' needs. Identify gaps between the
specification and what users likely wanted, then suggest improvements in
priority order. Leave the specification and code unchanged.

> [!IMPORTANT]
> Interpret capitalized requirement keywords as defined in IETF RFC 2119. See
> <https://www.ietf.org/rfc/rfc2119.txt>.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
You MUST NOT ask the user to clarify the task's requirements. If you can't
determine them, stop and report an error explaining what's missing.

- **Target codebase (REQUIRED)** — The codebase of the system under validation.
  If the current directory is in a Git worktree, use that worktree. Otherwise,
  identify the repository from the conversation, for example from a path the
  user mentioned. For a bare repository, use the specified worktree or, if none
  was specified, the `default` worktree. For a plain repository, use the
  current branch. The target MUST already exist locally. Do not clone it.

- **Requirements specification (REQUIRED)** — The specification under
  validation. Resolve where it lives from the last prompt, then from the
  session context, then from the local environment — a convention file, a
  workspace manifest, an existing directory of specifications. The store may be
  a directory inside the target codebase, or a separate local repository. For a
  separate repository with worktrees, use the specified worktree or fall back
  to `default`. For a plain repository, use the current branch. If the store
  does not exist on disk, stop and alert the user — do not clone it. Do not
  assume a filesystem path, a file name, or a document structure.

- **Statement of need (OPTIONAL)** — A preserved product requirements document,
  discovery report, or equivalent capturing the business requirements and user
  needs the system was commissioned to serve. Resolve it the same way. Where
  none survives, fall back to the specification's own outcome, goal, or
  success-measure sections.

- **Working software (OPTIONAL)** — A running instance, or instructions for
  standing one up, so the user's journey can be walked in practice. Default to
  the completed, tested increments in the target codebase.

- **Report store (OPTIONAL)** — Where the validation report is persisted, if it
  is to outlive this session. Resolve it the same way as the specification's
  store. Where nothing settles it, return the report to the caller instead of
  writing it anywhere.

## Success criteria

- The report MUST hold between five and ten findings, ordered by priority. A
  bounded list forces a judgment about what matters; an exhaustive wishlist
  defers that judgment to the reader.

- The report MUST cite the original statement of need. If no such statement
  survives, make its absence the first finding.

- Every finding MUST rest on cited evidence — an observed behavior, a
  measurement against a success metric, or a concrete step in the user's flow.
  A gap asserted as preference is not a finding.

- Every finding MUST carry a gap type (unmet need, wrong target, missing
  requirement, over-specification, or stale assumption), a suggested direction,
  and a change cost, so that whoever revises the specification can act on it
  without re-deriving the analysis.

- The report MUST state one of two verdicts explicitly, MEETS THE NEED or
  GAPS FOUND. An implied verdict does not count.

- If you locate a report store, you MUST write the report there using its
  documented conventions. Otherwise, you MUST return the full report to the
  caller.

- The working tree MUST be unchanged when the task ends, beyond the validation
  report itself where a report store resolved: no specification edits, no code
  edits, no commits, branches, issues, or pull requests.

## Step-by-step instructions

1.  Recover the original need, not just the acceptance criteria.

    Look first for the original statement of need. Next, check the
    specification's sections on outcomes, goals, or measures of success. Then
    consult the discovery record. If you find no statement of need, make that
    your first finding and reconstruct the need as best you can from the
    available evidence.

2.  Walk through the working software as a user trying to meet that need.

    Exercise the completed, tested increments end-to-end, pursuing the user's
    actual goal rather than the specified steps. For each outcome the
    specification claimed to serve, establish whether the software lets the
    user reach it in practice, whether the path is as direct as the need
    warrants, and whether it meets the stated success measure. Record what
    you observe as you go — the observations are the evidence.

3.  Classify the gaps between specification and need.

    Assign each gap one type — unmet need, wrong target, missing requirement,
    over-specification, or stale assumption — and tie it to the evidence
    gathered in step 2.

4.  Weigh the impact on the user's need against the cost of each change.

    Rank gaps by how much closing them serves the real need, weighed against
    how disruptive the specification change would be. "Leave it" is a valid
    finding where the fix costs more than the gap.

5.  Compose the report, using this structure:

    ```markdown
    # Validation report

    ## Summary
    <2–3 sentences: does the working software meet the users' need? Where
    is the largest gap between what was specified and what was wanted?>

    ## Verdict
    <One of: MEETS THE NEED (no specification change warranted) /
    GAPS FOUND (specification should evolve — see findings).>

    ## Findings (prioritized)

    ### 1. <Outcome / need>
    **Gap.** <Unmet need / wrong target / missing requirement /
    over-specification / stale assumption — one sentence.>
    **Evidence.** <Observed behavior, measurement, or flow step.>
    **Suggested direction.** <What the specification should say instead,
    for someone else to draft — or "leave it" with rationale.>
    **Change cost.** <Small / medium / large.>

    ### 2. <Outcome / need>
    ...
    ```

6.  Deliver the report and the verdict, then stop.

    Resolve the report store; if one resolves, write the report there, following
    whatever conventions it documents for itself. Otherwise return the report
    in full. Acting on the report belongs to whoever revises the specification.

## Rules

- You MUST judge the software against the need, not against the specification.

  The specification is the thing under suspicion here. Checking the software
  against its acceptance criteria only re-runs the acceptance tests, so a
  specification that is faithfully implemented and still wrong would pass.

- You MUST NOT change any specification artifact or any code, and MUST NOT
  draft the replacement wording as an edit.

  The output is a report of suggestions. Revising the requirements belongs to
  whoever acts on it; this skill's job ends at the suggestion.

- You MUST distinguish a specification gap from an implementation defect.

  Software that fails because the code does not meet a correct acceptance
  criterion is a defect, for testing and diagnosis to catch. Validation fires
  only where the criterion itself, faithfully implemented, fails the need.

- You MUST report MEETS THE NEED where the software genuinely serves the user,
  and MUST NOT manufacture gaps to justify the exercise.

  Validation is not obliged to find fault, and a fabricated gap costs a whole
  refinement cycle.

- You MUST NOT treat scope expansion as validation.

  A brand-new capability nobody asked for is a new requirement, not a gap
  against the original need. Note it as a follow-up outside the findings.

- You SHOULD state uncertainty rather than resolving it silently.

  Where the need has to be reconstructed rather than read, say so in the
  finding, so the reader can weigh it accordingly.

## Edge cases

- If no working instance of the software can be run, ie. the increments cannot
  be exercised for want of a deployment, local run, or credentials, then
  validate against the next-best evidence: acceptance test coverage, interface
  definitions, screenshots, or telemetry. Say plainly in the summary that the
  walkthrough was not possible, since findings drawn this way are weaker.

- If the specification and the statement of need contradict each other, then
  treat the contradiction itself as the first finding, classified as wrong
  target. Do not pick a side silently.
