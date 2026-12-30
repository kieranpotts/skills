# Evaluate skills by running them in real agent harnesses

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-30
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

I have no tests to show whether teaching an agent a skill yields better results
than manual prompting and conversational turn-taking.

When I edit a skill, I judge the effect by using it on real projects. That
judgment is subjective. I can't tell whether the model would have done as well
on its own or whether the change made things worse for models I don't use.

There are several reasons to evaluate skills more formally.

Skills can hurt performance. SkillsBench (Li et al., 2026) ran 87 tasks on 18
combinations of model and harness. Adding skills raised the average pass rate
from 33.9% to 50.5%. Gains ranged from 4.1 to 25.7 percentage points. But on
some tasks, pass rates fell.

Reviewing a skill's text alone can't predict its effect. Kevin et al. (2026)
compared static analysis scores with live results for 62 skills and found
almost no correlation. Proper evaluation requires controlled test environments
and deterministic checks on the generated artifacts.

Results also go out of date quickly. Osmani reported that keywords consistently
triggered some of his skills in one version of Claude Code, but trigger rates
fell sharply in later versions of the same model family. Skills need to be
re-evaluated with each new model release.

Most skills in this collection are easy to test.

- Every `SKILL.md` has explicit success criteria, defined using conventional
  IETF RFC 2119 keywords such as "MUST" and "SHOULD NOT". Deterministic scripts
  could verify many of these criteria.

- Most skills write their results to disk, so scripts can check the artifacts
  directly without having to infer success from a conversation log.

- Each skill is designed to run in a fresh agent session, just as it would
  in an eval suite.

The eight interactive skills and a few others that depend on GitHub or web
access will be harder to test. I may need to adapt some of them for testing.

## Competitor analysis

Other collections of skills implement eval suites in different ways.

[Superpowers][superpowers-evals] uses Gauntlet to simulate a user in
conversation with any of nine command-line agents. A model assesses the
conversation, tool calls, and resulting artifacts. Quorum combines that
assessment with deterministic checks written in TypeScript. The maintainers
run these tests outside CI.

[Anthropic's `skill-creator`][anthropic-skill-creator] runs each prompt twice,
once with the skill and once without it. A grader checks the outputs against
each case's expectations. A Python script generates a browser view where users
can review outputs side by side and compare pass rates, run times, and token
counts.

[Addy Osmani][osmani-agent-skills-evals] uses CI to check each skill's
structure and rank skill descriptions by how closely their wording matches
sample prompts. For live evals, he runs a [Node.js script][osmani-runner]
locally with `node scripts/run-evals.js --behavioral <skill>`. The script runs
Claude Code (`claude -p`) in a throwaway Git repository with the skill in the
system prompt. A second Claude Code session grades each expectation as a pass or
fail, citing evidence from the first run.

[Matt Pocock][pocock-writing-for-agents] does not have an evaluation suite for
his popular collection of skills. Instead, he tests his skills by hand in his
daily work. One test he recommends is to delete an instruction and run the skill
again. If the agent behaves the same way, the instruction can go. He also asks
anyone [proposing a change][pocock-scope-rules] to describe what went wrong in
a real session and what they expected the agent to do instead. He uses this
feedback to improve his agent skills.

## Decision

I will evaluate my skills in real agent harnesses using a small pytest runner
in this repository. I'll run it locally to avoid the cost and complexity of
setting up CI for live evals.

### Definitions

A **test case** is a repeatable scenario for evaluating a skill. It defines the
prompt to give the agent, the initial state of the workspace, and the checks
that determine whether the agent succeeded.

Each **run** is one attempt at one case. The runner sets up a fresh, throwaway
workspace, passes the prompt to the harness's command-line program, and checks
the results when the program finishes.

### Design

The eval suite will be designed around the following principles.

- **Compare two versions.** Each case runs with the skill and again with a
  baseline. When I edit a skill, the baseline is its last committed version.
  When I add a skill or question whether one is still needed, the baseline is
  no skill at all.

- **Check with code first.** For example, a `commit` case asserts that there is
  exactly one new commit, that its subject line matches the expected format, and
  that nothing was pushed. Checks look at the result, not at the steps the agent
  took — unless the skill requires a particular step.

- **Plant known faults.** For skills that need judgment, the workspace contains
  deliberate faults, such as bugs for `review` and typos for `proof`. Code can
  then count how many the agent found and how much it wrongly changed or
  reported.

- **Use a model as a judge.** The judge answers one yes-or-no question at a
  time, quotes its evidence, and may answer "unknown". I'll occasionally
  compare the judge's assessments with human judgments of the same outcomes.

- **Repeat.** Each case runs three times by default. A "MUST" passes only if it
  holds every time. I'll increase the number of runs for close results.

- **Test triggering separately.** Most cases name the skill in the prompt, so
  they only measure how well the agent follows it. A separate set of prompts,
  run with all 27 skills installed, measures whether the right skill loads based
  on trigger words in the prompt. These prompts include near misses between
  similar skills, such as `diagnose` and `fix`.

The eval suite will consist of the following components.

```plaintext
eval/
├── conftest.py       # The runner, and one adapter per harness.
├── test_commit.py    # Cases and checks for one skill.
├── triggers.json     # Prompts, each labeled with the skill that should load.
└── results.md        # The latest result for each skill.
run/eval              # Runs the suite, or part of it.
```

Each entry in `results.md` records the date, commit, model, harness version, and
number of passes.

Evals stay outside `skills/` because the installer copies whole skill
directories and I want to exclude evals from the distribution.
Transcripts go in `tmp/`, which Git ignores.

### Models and harnesses

I will start with Claude Code running a Claude model. Once those evals work, I
will add Pi running various open-weight models via Ollama. Each skill runs on
the class of model its readme recommends.

### Isolation

My own skills are installed globally as symlinks to this repository's build
directory. An eval that used my home directory would load them into the baseline
too — so any comparison would be meaningless. My devcontainer, which is shared
across all of my personal repositories, has the same issue. For this reason, the
evals need to be run in an environment isolated from the host machine.

I will use [Bubblewrap][bubblewrap] to isolate the environment in which the
evals run. The only credentials inside will be those for inference providers.
Network access stays on because the harness needs it to reach the model.

Claude Code can use either a Claude subscription token or an API key. The token
avoids paying for API credit, but it lasts for a year and has no spending limit
of its own. The agent can read whichever one it's given, so I'll use an API key
with a spending limit for any evals that read content I don't control.

I will run the agent and the Git checks in separate Bubblewrap sandboxes. They
will share a temporary home directory and Git repository. Only the agent will
have the credential and network access. Even `git status` can run an external
command specified in the repository's configuration through settings such as
`core.fsmonitor`. Such a command could affect the results. The checks must leave
the agent's artifacts untouched.

I will run the pytest runner directly on the host machine, rather than in my
devcontainer. My devcontainer's security restrictions may prevent Bubblewrap
from creating the Linux namespaces it needs to isolate processes.

### Out of scope

This decision doesn't cover rewriting skills automatically from eval results,
testing workflows that chain several skills, or testing the Copilot and Cursor
builds. I'll decide on these separately.

## Consequences

I can show that an edit helped before I commit it, and can find skills that no
longer earn their place. I can also recheck the collection when a new model
comes out.

The main costs and limitations are as follows.

- **Every run costs money or uses up my plan's limits.** Running three cases
  three times each with both the skill and the baseline takes 18 agent sessions
  for one skill on one model. The runner will enforce time and spending limits
  per session and estimate the cost of running the suite.

- **Maintenance.** I'll have more test cases, checks, and harness adapters to
  maintain.

- **Results are noisy.** Small differences between versions will often be
  due to chance.

## Alternatives

**Promptfoo.** I found no built-in support for Pi. I'd still need custom code
to set up and check Git repositories, plus Node and several SDKs.

**`claude plugin eval`.** It only tests Claude Code and doesn't support custom
checks, such as counting new commits.

**OpenAI's evals tools.** The hosted Evals platform shut down on 2026-11-30.
The open-source `openai/evals` project focuses on model benchmarks and makes
no mention of skills or coding agents.

**Microsoft's Chat Customizations Evaluations extension.** It reviews skill
text and delegates live runs to Waza, whose documentation doesn't mention
Claude Code or Pi.

**Manual testing only, as Pocock does.** I can't use all 27 skills often enough
across enough models to catch regressions reliably.

## References

- Agent Skills,
  [_Evaluating skill output quality_][agent-skills-evaluating] and
  [_Optimizing skill descriptions_][agent-skills-optimizing].

- Anthropic,
  [_Test plugins with evals_][anthropic-claude-code-plugin-evals].

- Grace et al. (2026),
  [_Demystifying Evals for AI Agents_][anthropic-demystifying-evals],
  Anthropic.

- Kevin et al. (2026),
  [_Evaluating Skills, Not Just Agents_][arxiv-evaluating-skills2026],
  arXiv preprint.

- Li et al. (2026),
  [_SkillsBench: Benchmarking How Well Agent Skills Work_][arxiv-skillsbench],
  arXiv preprint.

- Microsoft,
  [VS Code Chat Customizations Evaluations][microsoft-vscode-chat-evaluation]
  and [Waza][microsoft-waza].

- OpenAI, [_Deprecations_][openai-deprecations],
  [_Testing Agent Skills Systematically with Evals_][openai-testing-agent-skills],
  and [`openai/evals`][openai-evals].

- Osmani,
  [_Skill Evals_][osmani-agent-skills-evals].

- Pocock, [`writing-for-agents` documentation][pocock-writing-for-agents],
  [scope rules][pocock-scope-rules], and
  [Evalite's deprecation notice][pocock-evalite].

- Promptfoo,
  [_Test agent skills_][promptfu-test-agent-skills].

[agent-skills-evaluating]: https://agentskills.io/skill-creation/evaluating-skills
[agent-skills-optimizing]: https://agentskills.io/skill-creation/optimizing-descriptions
[anthropic-skill-creator]: https://github.com/anthropics/skills/tree/main/skills/skill-creator
[anthropic-claude-code-plugin-evals]: https://code.claude.com/docs/en/plugin-evals
[anthropic-demystifying-evals]: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
[arxiv-evaluating-skills2026]: https://arxiv.org/abs/2608.20614
[arxiv-skillsbench]: https://arxiv.org/abs/2602.12670
[bubblewrap]: https://github.com/containers/bubblewrap
[microsoft-vscode-chat-evaluation]: https://github.com/microsoft/vscode-chat-customizations-evaluation
[microsoft-waza]: https://github.com/microsoft/waza
[openai-deprecations]: https://developers.openai.com/api/docs/deprecations
[openai-evals]: https://github.com/openai/evals
[openai-testing-agent-skills]: https://developers.openai.com/blog/eval-skills
[osmani-agent-skills-evals]: https://github.com/addyosmani/agent-skills/blob/main/evals/README.md
[osmani-runner]: https://github.com/addyosmani/agent-skills/blob/main/scripts/run-evals.js
[pocock-evalite]: https://github.com/mattpocock/evalite
[pocock-scope-rules]: https://github.com/mattpocock/skills/blob/main/SCOPE.md
[pocock-writing-for-agents]: https://github.com/mattpocock/skills/blob/main/docs/productivity/writing-for-agents.md
[promptfu-test-agent-skills]: https://www.promptfoo.dev/docs/guides/test-agent-skills/
[superpowers-evals]: https://github.com/prime-radiant-inc/superpowers-evals
