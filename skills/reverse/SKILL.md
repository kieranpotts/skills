---
name: reverse
description: >-
  Recover the as-built architecture of a legacy software system and document it
  in the project's design docs. Use when the user asks to reverse engineer an
  unfamiliar codebase, reconstruct missing architecture diagrams, map how an
  existing system works, or bring outdated design docs in line with the code.
  Do not use for a design proposal, an architecture audit, or a migration plan.
compatibility: >-
  requires Read, Glob, Grep, Write, Edit, Bash (git rev-parse, git status,
  git diff, project tests and documentation checks)
license: CC0-1.0
---

# Reverse

<!-- 📝 DRAFT -->

Reverse engineer the system from its implementation. Document the architecture
so maintainers can see how the parts fit together, how they run, and what
happens when someone uses the system.

> [!IMPORTANT]
> Interpret capitalized requirement keywords as defined in IETF RFC 2119. See
> <https://www.ietf.org/rfc/rfc2119.txt>.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, abort and
report what you need.

- **Target codebase (REQUIRED)** — The codebase to reverse engineer. If the
  current directory is in a Git worktree, use that worktree. Otherwise,
  identify the repository from the conversation, for example from a path the
  user mentioned. For a bare repository, use the specified worktree or, if none
  was specified, the `default` worktree. For a plain repository, use the
  current branch. The target MUST already exist locally. Do not clone it.

- **Design documentation store (REQUIRED)** — Where to write the architectural
  artifacts. Resolve it from the user's prompt, then the session context, then
  the local environment, eg. a workspace manifest or existing design docs. The
  store may be a directory inside the target codebase or a separate local
  repository. For a separate repository with worktrees, use the specified
  worktree or fall back to `default`. For a plain repository, use the current
  branch. If the store is ambiguous or does not exist on disk, abort and explain
  which location needs clarifying. Do not clone it or assume a path, file name,
  or document structure.

- **Scope (OPTIONAL)** — A subsystem, workflow, or architectural question.
  Default to an overview of the whole system for a new maintainer.

## Success criteria

- The design docs MUST show the boundary of the system or subsystem in scope,
  each component's responsibilities, and how components interact with one
  another, external systems, and persistent data.

- A reader MUST be able to trace at least one representative scenario from its
  trigger through each participating component to the observable outcome or the
  point where the evidence ends.

- Each significant component and relationship MUST be traceable to specific
  evidence at the revision examined. The artifacts MUST distinguish what the
  implementation permits, what was observed at runtime, and what was inferred.

- The views MUST use consistent names and agree on the direction and meaning
  of each interaction. Links between the artifacts MUST resolve.

- The report MUST identify the revision examined, what you covered, which
  artifacts you wrote, which checks you ran, and any questions the evidence
  leaves open.

## Step-by-step instructions

1.  Establish the baseline.

    Locate the codebase and the documentation store. Read the store's
    conventions, templates, indexes, and existing views. Check which version and
    environment the documentation describes.

    Record the codebase revision with `git rev-parse HEAD`. Look for release
    records tying a build and configuration to a deployment before describing
    production.

2.  Decide what the reader needs to know.

    Turn the scope into questions. For each, identify the architectural view
    that would answer it and the evidence needed to construct that view. For
    example, to find out which processes can change an account balance, start
    with the stored balance and trace its writers back to their entry points.

    Sketch the expected components and interactions from existing diagrams,
    operator instructions, and domain terms. Treat these as hypotheses. Where
    there is no documentation, start with the externally visible operations.

3.  Extract facts from the implementation.

    Inventory entry points, build targets, and deployment units before
    drilling into individual modules. Include scheduled jobs, message
    consumers, database triggers, and administrative utilities. Separate
    shipped code from tests, examples, and obsolete build variants.

    For each significant dependency, note the source, the relationship, the
    destination, and the evidence for it. Cite paths and symbols or line
    ranges. Distinguish an import from a call, a publication from a
    subscription, and a read from a write. Check a sample of any generated
    dependency graph against the source before relying on it.

    Trace shared data in both directions. Compare schemas, migrations, and
    record layouts with the queries, file operations, and validation code.
    Identify constraints enforced only by applications and any other writers
    that bypass them. Check for handoffs through files and tables even when
    there are no calls between programs.

4.  Trace representative scenarios.

    Pick a common operation that crosses important boundaries. Follow it
    forward from its trigger and backward from its result. Record any gap
    where the paths fail to meet. Track the data exchanged, state changes,
    transaction boundaries, and asynchronous work. Trace a failure or retry
    where it changes the outcome.

    Resolve indirect calls through registrations, configuration, and build
    profiles. Compare the path with available traces or logs. Record the
    build, environment, and scenario each observation covers. If an existing
    isolated local test can settle a question, run it. To locate a feature
    in a noisy trace, compare otherwise similar runs with and without the
    feature and check the differences in the code.

5.  Reconstruct the architecture.

    Group implementation elements by responsibility. Check the grouping
    against build boundaries, public interfaces, and the scenarios. Map both
    ends of each dependency to these groups. Combine like relationships
    between the same components, retaining the supporting source locations.
    Keep shared modules visible where they serve several processes.

    Compare the resulting relationships with the sketch from step 2, one
    kind of relationship at a time. Use the reflexion model technique.

    - For relationships present in both models, verify that the direction
      and meaning agree.

    - Investigate unexpected relationships. Check both endpoints and the
      mapping from code to components before adding them to a view.

    - For expected relationships with no supporting evidence, check for
      unmapped code, alternative configurations, and gaps in trace coverage.

    Revise the mapping and repeat the comparison until each discrepancy is
    explained or you can name the evidence needed to resolve it.

6.  Write or update the architectural artifacts.

    Follow the store's formats, notation, and lifecycle. Update existing
    artifacts in place. Give each fact one home and link to it from the
    other views. Use the store's glossary where available. Update the
    navigation so a reader can find every new artifact.

    Show users, external systems, and the boundary in scope, preferably in
    a context diagram. Map components to source modules and build outputs.
    Show which processes run them, how they communicate, what data they
    read and write, and where they are deployed. Identify the technologies
    and versions that affect these interactions. Describe shared mechanisms,
    such as persistence and error handling, once across the system.

    Illustrate each scenario with a sequence diagram or walkthrough using
    the same participants. Give each diagram a scope, explain its notation,
    and label arrows with their purpose and direction. Identify the protocol
    or data contract where known.

    Anchor the views to the revision examined. Cite the evidence alongside
    the claims it supports. Mark inferences and explain what supports them.
    Leave unknowns explicit where the evidence is inconclusive.

7.  Check the reconstruction and report back.

    Walk the scenarios using only the artifacts. Check each hop against the
    source. Work back from the inventory to find omitted participants and
    unexplained paths. Resolve conflicting labels, broken links, and
    unsupported claims. Run the store's available local documentation checks,
    correct failures, and repeat.

    Review `git diff`, `git status --short`, and any new files against the
    baseline. Open the final response with the scope and revision. Link to
    the artifacts, summarize what they establish, and list checks run or
    skipped. Name any gaps, conflicting evidence, and what would settle
    each question.

## Rules

- You MUST limit edits to descriptive architecture documentation. You MUST NOT
  change the software, commit, or publish.

- You MUST describe the current system in the present tense. Leave judgments
  about its quality, proposed changes, and decisions about its future out of
  the artifacts. You MUST NOT invent a rationale for a design choice.

- You MUST NOT present a configured deployment as a verified production
  deployment, or infer that a path is unreachable because one run missed it.

- You MUST use only local evidence and authorized, isolated tests with
  disposable data. You MUST NOT contact live systems or include credentials,
  personal data, or raw production payloads in the artifacts or report.

- You MUST NOT stage any change, including your own.

- You MUST abort if any Git working tree you read from or write to isn't clean.
  Check each working tree you identify before you make your first edit to any
  files within in. Run `git status --porcelain --untracked-files=normal` in each
  working tree. Any output means the working tree has staged, unstaged, or
  untracked changes. Report those paths and abort. You MUST NOT stash, stage,
  commit, or discard anything to get past this check. This check applies only
  only to the parts of a filesystem that fall within a Git repository.

## Edge cases

- If the system is too large to trace exhaustively, then map the whole
  boundary first. Sample scenarios across distinct entry points and data
  stores. State what was sampled and which parts remain unexplored.

- If runtime evidence is unavailable, then trace the implementation
  statically and mark the inferred behavior and unresolved bindings.

- If a dependency crosses into a system whose implementation is unavailable,
  then document the visible contract and stop the trace at that boundary.

- If a change requires confirmation, then leave it for review. Describe the
  proposed change and the approval needed in the report.

- If the store describes production and the deployment cannot be verified,
  then use the store's draft mechanism for the version examined. If the store
  permits no such draft, leave the affected production claims untouched and
  report the proposed corrections and missing evidence.
