# Evaluate skills by running them in real agent harnesses

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-30
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

Nothing yet tests that teaching an agent a skill yields better results than
manual prompting and conversational turn-taking.

When I edit a skill, I judge the effect by using the skill myself on real-world
projects. My evaluation is entirely subjective. I can't tell if a skill
genuinely helped produce better outcomes than the raw model, working unaided,
would have done on its own. And I absolutely have no idea if a change to a skill
would silently worsen outcomes where those skills to be used by models other
than the ones I happen to be working with.

There are several arguments for using formal evaluation tools to judge the
effectiveness of agent skills.

One argument is that, although skills usually improve outcomes from agentic
workflows, this is not always the case, and sometimes they can actually degrade
the quality of outcomes. There is lots of quantifiable evidence for this. For
example, SkillsBench (Li et al., 2026) ran 87 tasks on 18 combinations of model
and harness. Skills raised the average pass rate from 33.9% to 50.5%, compared
to the same tasks being run on the raw model. The gain ranged from 4.1 to 25.7
percentage points. But on some tasks pass rates actually fell.

It is not possible to check the effect that a skill will have simply by
statically reviewing its text. Kevin et al. (2026) compared static analysis
scores with live results for 62 skills and found almost no correlation. Proper
evaluation requires controlled environments in which to run tests, and
deterministic analysis of the generated artifacts.

And results quickly go out of date, too. Osmani has reported that some of his
skills were consistently triggered by keywords in one version of Claude Code,
but then the trigger rate dropped dramatically in later versions of the same
model family. Therefore, skills must be continuously re-evaluated against new
model releases.

Happily, the skills in this collection are inherently testable, for the
following reasons.

- Every `SKILL.md` has explicit success criteria, defined using conventional
  IETF RFC 2119 keywords such as "MUST" and "SHOULD NOT". Deterministic scripts
  could verify many of these criteria.

- Most skills write their results to disk, so a deterministic check can inspect
  the generated artifacts — ie. the _actual_ outcomes — rather than inferring
  success or failure by inspecting a log of the agent conversation that produced
  those artifacts.

- Each skill is designed to be run in a fresh agent session, which is exactly
  how eval suites run.

A handful of skills will be hard to test. These are the eight interactive ones,
plus a few others that depend on GitHub or web access. Some of these skills
may need to change to make them more testable.

## Competitor analysis

Other collections of skills implement eval suites in different ways.

[Superpowers][superpowers-evals] uses Gauntlet to simulate a user in
conversation with any of nine command-line agents. A model assesses the
conversation, tool calls, and the resulting artifacts. A separate test system
called Quorum then combines that qualitative assessment with deterministic
checks written in TypeScript. The project maintainers run these tests outside
of their CI system.

[Anthropic's `skill-creator`][anthropic-skill-creator] runs each prompt twice,
comparing results with and without the skills. A grader checks the outputs
against the expectations for each case. A Python script generates a
browser-based view where the user can review the outputs side by side,
compare pass rates, run times, and token counts.

[Addy Osmani][osmani-agent-skills-evals] uses CI to check each skill's
structure, and to rank skill descriptions by how closely their wording matches
sample prompts. For live evals, he runs a [Node.js script][osmani-runner]
locally: `node scripts/run-evals.js --behavioral <skill>`. The script runs
Claude Code (`claude -p`) in a throwaway Git repository with the skill in the
system prompt. A second Claude Code session grades each expectation as a pass or
fail, citing evidence from the first run.

[Matt Pocock][pocock-writing-for-agents] does not have an evaluation suite for
his popular collection of skills. Instead, he tests his skills by hand in his
daily work. One test he recommends is to delete an instruction and run the skill
again. If the agent behaves the same way, the instruction can go. He also asks
anyone [proposing a change][pocock-scope-rules] to describe what went wrong in
a real session, and what they expected the agent to do instead. He uses this
feedback to improve his agent skills.

## Decision

I will evaluate my agent skills by running them in real agent harnesses, using
a small pytest runner in this repository — locally rather than in CI, due to
costs and complexity of configuration.

The eval suite is proposed to work as follows.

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
  time, quotes its evidence, and may answer "unknown". From time-to-time,
  agent judgment will itself be manually evaluated against human judgment of
  the same outcomes.

- **Repeat.** Each case runs three times by default. A "MUST" passes only if it
  holds true every time. The number of runs will be increased to settle close
  results.

- **Test triggering separately.** Most cases name the skill in the prompt, so
  they only measure how well the agent follows it. A separate set of prompts,
  run with all 27 skills installed, measures whether the right skill loads based
  on trigger words in the prompt. Importantly, it will cover near misses between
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
number of passes made.

Evals stay out of `skills/`, because the installer copies whole skill
directories, and I want to only distribute the skills, not their evals too.
Transcripts go in `tmp/`, which Git ignores.

### Models and harnesses

I will start with Claude Code running a Claude model. Once those evals work, I
will add Pi running various open weight models via Ollama. Each skill runs on
the class of model its readme recommends.

### Isolation

My own skills are installed globally as symlinks to this repository's build
directory. An eval that used my home directory would load them into the baseline
too — so any comparison would be meaningless. My devcontainer, which is shared
across all of my personal repositories, has the same issue. For this reason, the
evals need to be run in an environment isolated from the host machine.

I will use [Bubblewrap][bubblewrap] to isolate the environment in which the
evals run. The only credentials inside will be API keys for inference providers.
Network access stays on because the harness needs it to reach the model.

I will run the agent and the Git checks in separate Bubblewrap sandboxes. They
will share a temporary home directory and Git repository. But only the agent
will receive the API key and the network access. The rationale for this is that
even `git status` can execute an external command specified in a repository's
configuration, through settings such as `core.fsmonitor` — and this could
influence the outcome. Full isolation requires that nothing else can impact
the artifacts produced by the agent.

I will run the pytest runner directly on the host machine, rather than in my
devcontainer. My devcontainer's security restrictions may prevent Bubblewrap
from creating the Linux namespaces it needs to isolate processes.

### Out of scope

This decision doesn't cover rewriting skills automatically from eval results,
testing workflows that chain several skills, or testing the Copilot and Cursor
builds. These are deferred later decisions.

## Consequences

I can show that an edit helped before I commit it, and can find skills that no
longer earn their place. I can also recheck the collection when a new model
comes out.

But there are some costs, of course.

- **Every run costs money.** Running three cases three times, each with both the
  skill and the baseline, makes for a total of 18 agent sessions. And that's
  just to test one skill against one model. For this reason, the runner will
  enforce a time limit and a spending limit on each session, and report
  estimates of the cost of running the test suite.

- **Maintenance.** There will be substantially more artifacts to maintain and
  evolve for this project.

- **Results are noisy.** Small differences between versions will often be
  due to chance.

## Alternatives

**Promptfoo.** This is the closest alternative and the replacement that OpenAI
recommends for its own Evals platform. It is open source, has a results viewer,
can check whether a skill was used, and supports Claude, Codex, and OpenCode
through their SDKs. But I found no built-in support for Pi, which would need a
custom script. My cases also depend on specially prepared Git repositories and
on checks that inspect them, so I would still write most of the code myself. It
would add Node and several SDKs to a project that natively uses Bash and Python
instead. It's not a great fit.

**`claude plugin eval`.** Claude Code's built-in command runs each case with and
without a plugin, in isolation, and reports the difference. It would need the
least code. But it tests Claude Code only, and it doesn't support custom code as
a check, so it can't directly assert that a repository has exactly one new
commit. I'd also need to install a newer version of Claude Code and package the
collection as a plugin.

**OpenAI's evals tools.** The hosted Evals platform suggested in issue #1 shut
down on 2026-11-30. The open-source `openai/evals` repository still exists, but
it is designed to benchmark models and makes no mention of skills or coding
agents. OpenAI's article on testing skills is still useful, and its advice to
check results with code before using a model as a judge is part of this
decision.

**Microsoft's Chat Customizations Evaluations extension.** It uses GitHub
Copilot to review a skill's text for contradictions and ambiguity. That may help
while writing, and I can use it without a decision record. But it doesn't show
what an agent does with the skill. For live runs, it hands over to Waza, a
separate Microsoft tool that runs skills through the Copilot SDK. Waza's
documentation doesn't mention Claude Code or Pi.

**Manual testing only, as Pocock does.** This is the status quo. It costs
nothing to maintain and catches failures that matter in practice. But I can't
use all 27 skills often enough, on enough models, to notice when one gets worse.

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
