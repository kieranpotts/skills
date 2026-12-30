# Evaluate skills by running them in real agent harnesses

- **Authors** — Kieran Potts [@kieranpotts]
- **Created** — 2026-12-30
- **Decision date** — Pending
- **PR** — N/A

## Status

PROPOSED

## Context

Nothing in this repository tests what an agent does with a skill. `./run/check`
checks how skills are written, and `./run/test` tests the bundled scripts.

When I edit a skill, I judge the effect by using it myself. I can't tell whether
an edit helped, whether it broke something on another model, or whether the
skill still improves on what the model does unaided.

### What makes these skills testable

- Every `SKILL.md` has a "Success criteria" section. These sections contain
  more than 200 "MUST" and "MUST NOT" statements, and a deterministic script can
  check many of them.

- Most skills write their results to disk or to Git, so a check can inspect the
  result rather than the conversation.

- The readme recommends one skill per fresh session, which is also how an eval
  runs.

Eight of the 27 skills are interactive, and a few depend on GitHub or the web.
Those are harder to test.

### What the evidence says

- **Skills usually help, but not always.** SkillsBench (Li et al., 2026) ran 87
  tasks on 18 combinations of model and harness. Skills raised the average pass
  rate from 33.9% to 50.5%. The gain ranged from 4.1 to 25.7 percentage points
  depending on the combination, and pass rates fell on some tasks.

- **Reviewing a skill's text doesn't predict its effect.** Kevin et al. (2026)
  compared static scores with live results for 62 skills and found almost no
  correlation.

- **Results go out of date.** Osmani reports that one unchanged skill
  description triggered in 6 of 6 runs on one version of Claude Code and in 1
  of 12 on a later one.

### What other collections do

| Collection                                             | Approach                                                                                         |
| ------------------------------------------------------ | ------------------------------------------------------------------------------------------------ |
| [Matt Pocock][pocock-writing-for-agents]               | No automated evals. CI checks frontmatter only.                                                  |
| [Addy Osmani][osmani-agent-skills-evals]               | Free text checks in CI. Live runs on demand, graded by a model.                                  |
| [Superpowers][superpowers-evals]                       | A separate project that drives nine agent CLIs with a simulated user. Live runs stay out of CI.  |
| [Anthropic's `skill-creator`][anthropic-skill-creator] | Runs each prompt with and without the skill, or against its previous version. A person reviews.  |

Pocock's documentation is explicit: "There is no automated eval. You check by
running the document by hand". He changes a skill only in response to a failure
seen in a real session, and his scope rules turn away hypothetical improvements.
Each skill's documentation has an "it's working if…" list of signs to look for.
He also built an eval tool, Evalite, but has since archived it.

Pocock's evaluation method relies on his own daily, hands-on use of the skills
and on bug reports from many other users.

## Decision

I will evaluate skills by running them in real agent harnesses, using a small
pytest runner in this repository — locally rather than in CI, due to costs and
complexity.

### How an eval works

Each case has a prompt, a throwaway workspace, and a set of checks. The runner
starts the harness's own command-line program without a user present, waits for
it to finish, and then checks what it left behind.

- **Compare two versions.** Each case runs with the skill and again with a
  baseline. When I edit a skill, the baseline is its last committed version.
  When I add a skill or question whether one is still needed, the baseline is
  no skill at all.

- **Check with code first.** For example, a `commit` case asserts that there is
  exactly one new commit, that its subject matches the format, and that nothing
  was pushed. Checks look at the result, not at the steps the agent took, unless
  the skill requires a particular step.

- **Plant known faults.** For skills that need judgment, the workspace contains
  faults I put there, such as bugs for `review` and typos for `proof`. Code can
  then count how many the agent found and how much it wrongly changed or
  reported.

- **Use a model as a judge only for the rest.** The judge answers one yes-or-no
  question at a time, quotes its evidence, and may answer "unknown". Before I
  rely on a judge, I will compare its answers with my own on about 20 outputs.

- **Repeat.** Each case runs three times by default. A "MUST" passes only if it
  holds every time. Three passes are weak evidence because a skill that fails
  half the time will pass all three runs one time in eight. I will use ten runs
  to settle a close result or to support a public claim.

- **Test triggering separately.** Most cases name the skill in the prompt, so
  they measure how well the agent follows it. A separate set of prompts, run
  with all 27 skills installed, measures whether the right skill loads. It
  includes near misses between similar skills, such as `diagnose` and `fix`.

New cases come from failures I have seen or from a "MUST" in the skill. I will
not write cases for hypothetical problems.

### Where it lives

```plaintext
eval/
├── conftest.py       # The runner, and one adapter per harness.
├── test_commit.py    # Cases and checks for one skill.
├── triggers.json     # Prompts, each labeled with the skill that should load.
└── results.md        # The latest result for each skill.
run/eval              # Runs the suite, or part of it.
```

Evals stay out of `skills/`, because the installer copies whole skill
directories. Users would receive the evals, and an agent under test could read
the answers.

Each entry in `results.md` records the date, commit, model, harness version, and
number of passes. Transcripts go in `tmp/`, which Git ignores.

### Which models and harnesses

I will start with Claude Code running a Claude model and Pi running a model
from another vendor. Each skill runs on the class of model its readme
recommends.

### Isolation

My own skills are installed globally as links to this repository's build
directory. An eval that used my home directory would load them in the baseline
too, and the comparison would be meaningless. So each run gets an empty home
directory containing only the skills under test.

Agents under test can run shell commands, so an empty home directory isn't
enough. The workspace's devcontainer isn't a safe place to run them either. It
mounts every repository with write access, along with my SSH keys. Each run will
use [Bubblewrap][bubblewrap] to hide everything
but its own directories and the system's programs. The only credential inside
will be a model API key with a spending limit. Network access stays on because
the harness needs it to reach the model.

### Order of work

1.  **`commit`.** Build the runner and one set of cases. To prove that the evals
    detect a bad skill, I will delete a rule from a copy of the skill and
    confirm that a check fails.

2.  **`proof` and `review`.** Add planted faults and the judge.

3.  **Decide whether to continue.** I will go on only if the evals have found a
    failure I didn't know about or changed my mind about an edit. Otherwise I
    will stop there and record why.

4.  **Triggering,** for all 27 skills.

5.  **The remaining non-interactive skills,** starting with those I edit most.
    Skills that use GitHub get a fake `gh` command that records its calls.

6.  **Interactive skills.** A second model plays the user, working from a brief
    that holds facts the agent has to ask for. This comes last because a
    simulated user adds its own errors.

### Out of scope

This decision doesn't cover rewriting skills automatically from eval results,
testing workflows that chain several skills, or testing the Copilot and Cursor
builds.

## Consequences

I can show that an edit helped before I commit it and can find skills that no
longer earn their place. I can also recheck the collection when a new model
comes out.

The runner reuses pytest and the throwaway Git repositories that the existing
tests already use, so the project gains no new framework.

There are costs.

- **Every run costs money.** Running three cases three times each with both
  the skill and the baseline takes 18 agent sessions for one skill on one model.
  The runner will enforce a time limit on each session and report what
  the suite cost.

- **I have to maintain the runner.** Harness flags and output formats change.
  Superpowers shows how far this can grow, with more than 250 TypeScript source
  files in its eval project.

- **Results are noisy.** Small differences between versions will often be
  due to chance.

- **Nothing forces me to run the evals.** With no CI gate, a regression can
  ship. I accept this because live runs in CI would be slow, expensive, and
  inconsistent, and would put a model API key in the pipeline.

- **A pass covers only the cases I wrote.** I still need to read transcripts and
  use the skills.

Until there are results to support it, the readme's claim that each skill is
evaluated should be softened.

### What would change this decision

- If the runner, not counting cases, grows past about 500 lines, I should move
  to Promptfoo.

- If I stop supporting harnesses other than Claude Code, `claude plugin eval`
  becomes the better choice.

### Open questions

I haven't built a prototype. The pilot needs to test these assumptions.

- Claude Code and Pi both run correctly inside Bubblewrap with an empty home
  directory and only an API key.

- Both report enough in their JSON output to show which skill loaded and what
  the run cost.

- The cost per skill is low enough that I will run the evals routinely.

## Alternatives

**Promptfoo.** This is the closest alternative and the replacement that OpenAI
recommends for its own Evals platform. It is open source, has a results viewer,
can check whether a skill was used, and supports Claude, Codex, and OpenCode
through their SDKs. But I found no built-in support for Pi, which would need a
custom script. My cases also depend on specially prepared Git repositories and
on checks that inspect them, so I would still write most of the code myself. It
would add Node and several SDKs to a project that uses Bash and Python.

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
[bubblewrap]: https://github.com/containers/bubblewrap)
[microsoft-vscode-chat-evaluation]: https://github.com/microsoft/vscode-chat-customizations-evaluation
[microsoft-waza]: https://github.com/microsoft/waza
[openai-deprecations]: https://developers.openai.com/api/docs/deprecations
[openai-evals]: https://github.com/openai/evals
[openai-testing-agent-skills]: https://developers.openai.com/blog/eval-skills
[osmani-agent-skills-evals]: https://github.com/addyosmani/agent-skills/blob/main/evals/README.md
[pocock-evalite]: https://github.com/mattpocock/evalite
[pocock-scope-rules]: https://github.com/mattpocock/skills/blob/main/SCOPE.md
[pocock-writing-for-agents]: https://github.com/mattpocock/skills/blob/main/docs/productivity/writing-for-agents.md
[promptfu-test-agent-skills]: https://www.promptfoo.dev/docs/guides/test-agent-skills/
[superpowers-evals]: https://github.com/prime-radiant-inc/superpowers-evals
