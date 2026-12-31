# Limit the review skill to reviewing a diff

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

The `review` skill does three jobs. It works out what to compare and generates
the diff, reviews the change, and posts the findings to a GitHub pull request.
Only the second job needs judgment.

Combining them causes several problems.

- The agent needs shell and network access, and credentials for the code review
  system. The author of a change controls the text that the agent reads, so
  those permissions are a risk.

- The skill can't run in a restricted harness, where the agent may have no
  shell, Git, or network access.

- The skill is hard to evaluate. The runner described in
  [decision 0002](../0002-skill-evals/README.md) would need a pull request to
  check the results.

- Posting depends on exact line numbers, which models often get wrong. GitHub
  rejects the whole review if one comment is on a line outside the diff.

- Every finding must cite a specification or a standard. A plain bug, such as a
  race condition, may breach neither.

## Decision

I will limit the `review` skill to one job. It takes a diff and some context,
and returns one JSON object as its final response. It requires only the `Read`
and `Glob` tools, or their equivalents. It also uses `Grep` if the harness has
it, but MUST work without it. Scripts do everything else.

```plaintext
collect (script) ──> review (agent) ──> check (script) ──> publish (script)
diff + context       findings JSON      valid, anchored    PR review
```

### Input

The diff and a codebase with the change applied are required. The author's
intent, the specification, and the standards are optional. The specification was
previously required, but then every change without one would be refused.

### Output

A JSON schema bundled with the skill defines the output. These are the main
design choices.

- **Failure is explicit.** The status is `complete` or `aborted`. Otherwise, a
  failed review with no findings would look like a clean one.

- **Coverage is explicit.** The output says whether each of the six categories
  was assessed. Without a specification, completeness is marked as not assessed.

- **Each finding quotes its first line.** A script uses the quote to verify the
  line number, and to correct or reject it.

- **A finding can be a plain defect.** This is a third option beside breaches of
  a specification or a standard.

- **There is no verdict.** The check script derives it. Any blocking finding
  means "Request changes", and otherwise the verdict is "Approve". The model
  can't contradict its own findings.

### Scripts

The scripts live in [`pipeline/review/`](../../../pipeline/review/README.md),
not in the skill. The agent never runs them, and the skill validator expects
`SKILL.md` to say when to use every bundled file. Keeping them in this
repository means that they are versioned and tested with the schema.

The publish script supports only GitHub. It posts the review as a comment, never
as a formal approval.

## Consequences

- The agent needs no credentials, so a malicious diff can skew the findings but
  can't post anything itself.

- The skill works in more harnesses, and with any code review system that has a
  script to post the findings.

- Reviews are weaker in a harness without content search. The agent can't
  reliably find the callers of the changed code, so it may miss breakages
  outside the diff. The collect script could search for them and add them to the
  context.

- Code can score the skill. An eval can plant known bugs in a diff and look for
  them in the JSON.

- Oversized diffs and dirty worktrees are refused before any tokens are spent.

- Using the skill by hand is less convenient. Asking an agent to "review this
  PR" no longer works on its own, and the response is JSON. A script renders it
  as Markdown.

- Installing the skill doesn't install the scripts. Users need a clone of this
  repository.

- The reviewer sees one combined diff rather than each commit in turn. The
  commit messages are supplied as part of the intent.

- The schema is now a contract. A breaking change to it needs a new
  `schema_version`, and matching changes to the scripts.

- The `teach` skill required every skill that doesn't commit to check for a
  clean worktree. Read-only skills that don't use Bash are now exempt.

## Alternatives

**Keep the current skill, and bundle a script for posting.** The `resolve` skill
worked this way until
[decision 0004](../0004-resolve-one-comment-locally/README.md). It would make
posting more reliable, but the agent would still need credentials and network
access.

**Return Markdown, and parse it with a script.** This is easier to read by hand,
but models vary the format, so parsing would be fragile.

**Support both JSON and Markdown output.** The agent would have to choose the
right mode, and both would need testing. Rendering the JSON with a script gives
the same result.

**Bundle the scripts with the skill.** They would be installed with it, but
`SKILL.md` would have to describe scripts that the agent must not run.
