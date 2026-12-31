# Limit the triage skill to assessing one issue

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-31
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

The `triage` skill does several jobs. It finds issues in a tracker, helps the
maintainer choose one, tries to reproduce it, and recommends a classification.
Once the maintainer agrees, it applies labels, posts comments, closes issues,
and records rejected ideas. Only assessing the issue needs judgment.

Combining them causes similar problems to those described in
[decision 0003](../0003-review-as-pure-function/README.md).

- The agent needs a shell, network access, and credentials that can write to the
  issue tracker. On a public project, anyone can file an issue, and so control
  text that the agent reads.

- Reproducing a bug means running commands that are based on that text.

- The skill can't run in a restricted harness, where the agent may have no
  shell, Git, or network access.

- The skill waits for the maintainer's approval, so it can't run unattended.

- Much of the skill is about discovering trackers and label names, which differ
  between projects.

## Decision

I will limit the `triage` skill to one job. It takes the details of one issue or
incident, and returns one JSON object as its final response. It requires only
the `Read` and `Glob` tools, or their equivalents. It also uses content search
if the harness has it, but MUST work without it. It never asks questions.

```plaintext
collect ──> triage ──> check ──> approve ──> apply
(script)    (agent)   (script)  (person)   (script)
```

### Input

Only the text of the issue is required. The codebase, a list of known issues,
and the project's scope decisions are optional. The agent can't look anything up
in a tracker, so it finds duplicates only among the known issues it is given.

### Output

A JSON schema bundled with the skill defines the output. These are the main
design choices.

- **Failure is explicit.** The status is `complete` or `aborted`, as for
  `review`. An issue that lacks detail is still a complete triage. Its
  disposition is `needs_info`.

- **The vocabulary is fixed.** There are four types, four severities, and five
  dispositions. The caller maps them to the project's own labels.

- **There is no "needs triage" disposition.** That is the state of an issue
  before the skill runs.

- **Duplicates are separate from declined issues.** Both were `wontfix`, but the
  caller handles them differently.

- **Incidents and severity are new.** The skill previously covered only bugs and
  enhancements, and didn't judge their impact.

- **Evidence replaces reproduction.** The agent says whether the code supports
  or contradicts the report, and quotes the relevant lines. It MUST NOT claim to
  have reproduced the problem.

- **The brief says whether the cause is known.** The caller can use this to
  decide whether a bug needs a diagnosis first.

### Scripts

The scripts live in [`pipeline/triage/`](../../../pipeline/triage/README.md),
not in the skill, for the reasons given in decision 0003. They support only
GitHub. These are the main design choices.

- **Labels are configurable.** A JSON file maps the skill's vocabulary to the
  project's labels.

- **Closing an issue is opt-in.** The apply script closes nothing unless it is
  told to.

- **Changed issues are refused.** If someone edits the issue or comments on it
  after it was collected, the instructions may be out-of-date.

- **Briefs for people aren't posted.** The issue may describe a vulnerability,
  and the schema has no separate field for that.

The schema validator, which the review pipeline also uses, moves to
`pipeline/shared.py`.

## Consequences

- The agent needs no credentials, so a malicious issue can skew the instructions
  but can't change the tracker.

- A malicious issue could still influence the agent that receives the brief. The
  skill tells the agent to write the brief in its own words, but that isn't a
  guarantee. A person should check the brief first.

- The skill works in more harnesses, and with any issue tracker.

- The skill can run unattended, on every new issue. The maintainer approves the
  result instead of taking part in the session.

- Code can score the skill. An eval needs only the text of an issue, a codebase,
  and the expected disposition.

- Bugs are no longer reproduced during triage. Some reports that don't hold up
  will be found later, during diagnosis.

- Using the skill by hand is less convenient. Asking an agent to "triage issue
  42" or "work the issue queue" no longer works on its own, and the response is
  JSON.

- Closing inactive issues, and recording rejected ideas, are now up to the
  caller.

- The schema is now a contract. A breaking change to it needs a new
  `schema_version`, and matching changes to the scripts.

- Installing the skill doesn't install the scripts. Users need a clone of this
  repository.

## Alternatives

**Keep the current skill.** It is more convenient by hand, but the agent would
still need credentials, a shell, and network access.

**Write the result to a file.** The agent has access to the filesystem, but the
caller would have to choose a path and check that the file was written. The
caller can save the response itself, as it does for `review`.

**Accept the project's label names as input.** The output could then be applied
without a mapping. But projects don't always have a label for each disposition,
and the schema couldn't list the allowed values.

**Return the commands or API calls to run.** This would tie the skill to one
tracker, and the caller would be running commands that an untrusted issue could
have influenced.
