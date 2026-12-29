# ✨ Skills [![skills.sh downloads](https://skills.sh/b/kieranpotts/skills)](https://skills.sh/kieranpotts/skills)

<!-- Agents MUST read `./AGENTS.md`. This document is primarily for humans. -->

**A collection of agent skills** — also known as rules or instructions —
covering the whole software development lifecycle, from specification and
design, via planning and coding, to refinement and validation of the product.
The skills also cover peripheral activities such as business discovery and
session reflection.

You can compose these skills into all sorts of agentic workflows, and install
them globally for reuse across multiple repositories and projects. The skills
are designed to be agnostic of technology stack or business domain. The goal is
predictable, consistent outcomes from any mainstream coding agent.

The source files conform to the [Agent Skills](https://agentskills.io/)
standard, which is natively compatible with Claude Code, Codex, OpenCode, Pi,
and [numerous other agent harnesses](https://agentskills.io/clients). A built-in
installer transpiles the source files to GitHub Copilot instructions
(`.github/instructions/*.instructions.md`) and Cursor rules
(`.cursor/rules/*.mdc`). Other mainstream agent harnesses are supported via
Vercel's [skills.sh installer](https://github.com/vercel-labs/skills). See the
installation steps, below, for details.

## 🧩 Skills

The following skills are included in this collection.

| Skill                                    | Description                                                                                            | Mode |
|------------------------------------------|--------------------------------------------------------------------------------------------------------|------|
| [**`audit`**](./skills/audit/)           | Evaluate the as-built static structure of a system for modularity, consistency, coupling, etc.         | 🤖   |
| [**`code`**](./skills/code/)             | Write and test the code for one small increment.                                                       | 🤖   |
| [**`commit`**](./skills/commit/)         | Commit changes with conventional messages.                                                             | 🤖   |
| [**`decide`**](./skills/decide/)         | Frame a technical decision as an RFC or ADR.                                                           | 🤖🧑 |
| [**`design`**](./skills/design/)         | Explore architectural options and their trade-offs.                                                    | 🤖   |
| [**`diagnose`**](./skills/diagnose/)     | Find the cause of unexpected behaviors and runtime issues.                                             | 🤖   |
| [**`discover`**](./skills/discover/)     | Run a discovery workshop with the customer to elicit product requirements.                             | 🤖🧑 |
| [**`elaborate`**](./skills/elaborate/)   | Refine a proposed solution by examining the design documents.                                          | 🤖🧑 |
| [**`fix`**](./skills/fix/)               | Fix build failures, lint errors, type errors, and other bugs with known causes.                        | 🤖   |
| [**`handoff`**](./skills/handoff/)       | Summarize a conversation for the next session.                                                         | 🤖   |
| [**`logchanges`**](./skills/logchanges/) | Keep unreleased changelog entries accurate.                                                            | 🤖   |
| [**`plan`**](./skills/plan/)             | Decompose delivery into small, stable increments.                                                      | 🤖   |
| [**`probe`**](./skills/probe/)           | Run an interactive threat-modeling session. Record security risks.                                     | 🤖🧑 |
| [**`proof`**](./skills/proof/)           | Make light edits to improve spelling, grammar, and consistency.                                        | 🤖   |
| [**`refactor`**](./skills/refactor/)     | Iterate the design while maintaining stability through system testing.                                 | 🤖   |
| [**`refine`**](./skills/refine/)         | Produce new business requirements in response to acceptance testing feedback.                          | 🤖🧑 |
| [**`reflect`**](./skills/reflect/)       | Distill durable lessons from the session into memory.                                                  | 🤖🧑 |
| [**`research`**](./skills/research/)     | Gather external sources on a topic and produce a cited research report.                                | 🤖   |
| [**`resolve`**](./skills/resolve/)       | Address open review comments. Mark them as resolved.                                                   | 🤖   |
| [**`reverse`**](./skills/reverse/)       | Reverse engineer a legacy system and document its as-built architecture.                               | 🤖   |
| [**`review`**](./skills/review/)         | Evaluate code for style conventions and pattern consistency.                                           | 🤖   |
| [**`specify`**](./skills/specify/)       | Specify functional and non-functional requirements as testable acceptance criteria.                    | 🤖   |
| [**`spike`**](./skills/spike/)           | Develop throwaway code to answer design questions.                                                     | 🤖   |
| [**`teach`**](./skills/teach/)           | Create a skill or improve an existing one.                                                             | 🤖🧑 |
| [**`test`**](./skills/test/)             | Check the evolving software for both functional correctness and runtime qualities.                     | 🤖   |
| [**`triage`**](./skills/triage/)         | Verify that a reported bug or incident is real and reproducible.                                       | 🤖🧑 |
| [**`validate`**](./skills/validate/)     | Ask, "Did we build the right thing?"                                                                   | 🤖   |

## ⌨️ Usage

### 🔄 Interactivity

Each skill runs in one of two modes.

- Most skills run **non-interactively (🤖)**. The agent gathers the information
  it needs from its context and environment. If it can't find the artifacts or
  knowledge it needs to complete the task, it stops and reports what's missing.
  These skills are suitable for use in unattended ("away-from-keyboard" or
  "specs-to-code") workflows.

- A small number of skills are necessarily **interactive (🤖🧑)**. Their value
  is in discovery and decision-making through collaboration with the user.
  For example, the [**`discover`**](./skills/discover/) skill runs an
  interactive discovery workshop with the user, acting as the customer, with
  the goal of soliciting requirements.

### 🪟 Context management

Each skill in this collection has a **single responsibility** for one discrete
task in the software development lifecycle, designed to be completed by one
agent. The idea is to use each skill as a **single-shot prompt** to complete
exactly one task in a fresh agent session.

The skills are **loosely coupled**. No skill in this collection refers to
another skill, or instructs an agent to delegate another skill to a subagent.
Each skill instructs an agent to fulfil one task, then write something to disk,
and stop. The next agent, taught another skill, picks up from what was written
to disk, with no prior context of how those artifacts were produced.

This design has a number of advantages for **context management**.

- **Contamination** — Skills like [**`review`**](./skills/review/),
  [**`audit`**](./skills/audit/), and [**`validate`**](./skills/validate/) are
  designed to critique existing code and other artifacts. If the agent retains
  the conversation that produced those artifacts in the first place, it may
  defend its earlier decisions and overlook problems.

- **Lossy summarization** — Summarizing a long session can lose important
  details. Starting each skill in a fresh session reduces that risk.

- **Focus** — A long session accumulates abandoned approaches, stale file
  contents, and old tool output, which can distract the agent or be mistaken for
  current facts. A fresh session loads only what the task at hand needs.

- **Efficiency** — Every turn reprocesses what is already in the context, so
  leftover history costs time and tokens. A fresh session removes all that
  noisy context — though with the trade-off that the agent has to read all its
  input artifacts again.

- **Explicit handoffs** — The next agent knows only what was written to disk, so
  gaps in a specification or design are exposed rather than silently filled from
  conversation memory. Humans can review and correct those artifacts between
  steps.

### 🪡 Workflow composition

You can compose these skills into many different workflows. Those workflows may
consist of a mix of interactive human-agent steps (🤖🧑), pure agentic steps
(🤖), manual steps (🧑), and classical automation through regular scripting
(⚙️).

The following example represents a workflow consisting of a linear pipeline
of autonomous agents, with automated quality gates, and humans brought into the
loop only to handle unresolved failure modes. Almost the entire workflow could
run in the background through a **loop engineering** system.

```mermaid
flowchart TB
  specify["🤖<br/>specify"]:::agentic
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  code["🤖<br/>code"]:::agentic
  build["⚙️<br/>build"]:::scripted
  test["⚙️<br/>run tests"]:::scripted
  review["🤖<br/>review"]:::agentic
  resolve["🤖<br/>resolve"]:::agentic
  deploy["⚙️<br/>deploy"]:::scripted
  human["🧑<br/>review"]:::anthropic

  specify ==> design
  design ==> plan
  plan ==> code
  code ==> build
  build == pass ==> test
  test == pass ==> review
  review == pass ==> deploy
  resolve == pass ==> deploy
  human == pass ==> deploy

  build -- fail --> code
  test -- fail --> code
  review -- fail --> resolve
  resolve -- fail --> human

  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

The skills in this collection focus on the tasks that require judgment and
inference, such as turning vague requirements into measurable acceptance
criteria or weighing trade-offs between a number of alternative solution
designs. In general, the skills do not cover fixed procedures such as running
a build, running tests, tagging a release, or fast-forwarding a branch. These
parts of a workflow are better implemented through conventional scripting.
Therefore, the skills do not, on their own, represent a complete software
development lifecycle. To build one, you need to combine them with your own
scripts, automated pipelines, and manual steps.

The next diagram shows a more cautious workflow. A human (🧑) reviews each
agent's work. Each agent (🤖) saves its output to disk, for approval before the
next agent or script (⚙️) uses it. This trades throughput for control, which
suits high-risk changes or teams still building trust in agentic workflows.

```mermaid
flowchart TB
  specify["🤖<br/>specify"]:::agentic
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  code["🤖<br/>code"]:::agentic
  deploy["⚙️<br/>deploy"]:::scripted
  gate1["🧑<br/>approve"]:::anthropic
  gate2["🧑<br/>approve"]:::anthropic
  gate3["🧑<br/>approve"]:::anthropic
  gate4["🧑<br/>review"]:::anthropic

  specify ==> gate1
  gate1 == pass ==> design
  design ==> gate2
  gate2 == pass ==> plan
  plan ==> gate3
  gate3 == pass ==> code
  code ==> gate4
  gate4 == pass ==> deploy

  gate1 -- fail --> specify
  gate2 -- fail --> design
  gate3 -- fail --> plan
  gate4 -- fail --> code

  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

To achieve this level of workflow composition, in which each discrete task is
done in an isolated agent session with no context carried over from prior
sessions, it is necessary for each skill to write its output to a persistent
store, from which later steps can read.

The outcome of every skill is something written to disk. Those persisted
artifacts become input to subsequent agent sessions.

Thus, the skills are connected not through direct calls to each other, but
through input and output contracts. One agent session's output, persisted to
disk, becomes another's input. It means that agents need never rely on shared
conversation history or a shared context window. This lets agents run
independently, in separate sessions and at different times.

Composing workflows in this way has further advantages.

- **Restartability** — You can rerun a failed step from its saved inputs, or
  resume a workflow days later.

- **Model choice** — Each step can use a different model or effort level, such
  as a stronger model for [**`design`**](./skills/design/), or a different model
  for [**`review`**](./skills/review/) than the one that wrote the
  [**`code`**](./skills/code/).

- **Testability** — A skill with defined inputs and outputs can be more easily
  evaluated on its own terms.

- **Parallelism** — Independent tasks can run at the same time, for example in
  separate Git worktrees.

- **Substitution** — A human or a script can take over any step, as long as it
  produces the same artifact.

### 🧭 Orchestration

A supervisor agent (🤖), a script (⚙️), a human (🧑), or a combination of all
three can orchestrate a workflow.

Most of the skills can run without human checkpoints. They run non-interactively
(🤖), without asking any questions. Agents gather what they need from the
context window and environment. The agents either complete their tasks
autonomously, or they fail with a specific account of what input is missing.

A few skills are interactive. The agent asks the user to make decisions as it
explores options. For example, the [**`discover`**](./skills/discover/)
skill asks questions to elicit product requirements, while the
[**`elaborate`**](./skills/elaborate/) skill interrogates a proposed
architectural design. These interactive skills (🤖🧑) are intended to be invoked
directly by humans.

Interactive skills are not meant to be used away-from-keyboard, and therefore
they can't be incorporated into highly automated specs-to-code workflows
through loop engineering. However, these skills may be used as triggers for
such workflows, sitting upstream in the software development lifecycle.

```mermaid
flowchart LR
  specify["🤖<br/>specify"]:::agentic
  design["🤖<br/>design"]:::agentic
  plan["🤖<br/>plan"]:::agentic
  code["🤖<br/>code"]:::agentic

  discover["🤖🧑<br/>discover"]:::interactive
  elaborate["🤖🧑<br/>elaborate"]:::interactive

  specify ==> design
  design ==> plan
  plan ==> code

  discover <-.-> specify
  design <-.-> elaborate

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

### 🧱 Configuration

The loose coupling and composability of the skills requires projects to be
configured with the necessary external stores where agents read and write. For
example, many skills instruct agents to read from and write to stores of product
ideas, software requirements, technical decisions, system designs, delivery
plans, and so on. The skills expect these stores to exist on the local
filesystem. Each agent saves its work in a store so the next agent can use it as
context.

> [!TIP]
> An `AGENTS.md` file is a great place to record where each store lives.
> Mainstream agent harnesses load `AGENTS.md` into context automatically, so
> every skill finds its stores without being told. See the
> [`AGENTS.md`](https://github.com/kieranpotts/template/blob/latest/dev/AGENTS.md)
> file in my template repository for an example.

The skills are not hard-wired to any particular implementation of these stores.
Each skill locates its store using the supplied context or local environment,
then follows the store's documented conventions. A store may be a directory
inside the code repository or a separate repository.

The following template repositories serve as reference implementations of the
stores. I designed and tested the skills against these templates.

- [**💡 Product Ideas**](https://github.com/kieranpotts/ideas) — Records what to
  build next, and why, as product requirements documents (PRDs).

- [**📋 Software Requirements Specification (SRS)**](https://github.com/kieranpotts/specs)
  — Captures what the system does, in business terms.

- [**💬 Requests for Comments (RFC)**](https://github.com/kieranpotts/rfc) —
  Records how significant technical decisions were made, and why.

- [**📐 Design Docs**](https://github.com/kieranpotts/design) — Documents what
  the system looks like in production.

- [**🔍 Architecture Audits**](https://github.com/kieranpotts/audits) — Logs
  historical evaluations of the as-built system's structural integrity.

- [**🗺️ Delivery Plans**](https://github.com/kieranpotts/plans) — Tracks when,
  and in what order, the work gets done.

- [**⚠️ Risk Register**](https://github.com/kieranpotts/risks) — Records the
  inherent security and privacy risks the system carries.

These templates keep every store under version control. That means ideas,
requirements, decisions, designs, audits, risks, plans, and code all coexist in
the same system. You can branch, commit, review, and merge every artifact an
agent reads or writes in the same way. The version history lets you audit and
roll back changes.

## 📦 Installation

To use these skills, you need to install them in a format and location supported
by your agent harnesses. There are two ways to do this.

- Use Vercel's [skills.sh CLI](https://github.com/vercel-labs/skills).
- Use the [custom installer script](./run/install) included in this repository.

### skills.sh CLI

Change to the root of the project where you want to install the skills. Use
Vercel's [skills CLI](https://www.skills.sh/) to download the skills
directly from GitHub and install them in the paths supported by your target
agent harnesses, relative to the current working directory.

```sh
# Use an interactive picker to choose which skills to install.
npx skills add kieranpotts/skills

# Install all skills from this repository.
npx skills add kieranpotts/skills --all

# Install one specific skill.
npx skills add kieranpotts/skills --skill commit

# Target a specific agent harness.
npx skills add kieranpotts/skills -a claude-code

# Install at the user level, rather than into the current project.
npx skills add kieranpotts/skills -g

# Preview available skills without installing them.
npx skills add kieranpotts/skills --list
```

The CLI installs the latest release, from the default `latest/release` branch.
Re-run the `skills add` command periodically to pick up new releases.

Every mainstream agent harness is supported
— [see the list here](https://www.skills.sh/agent).

Each time you install skills, the CLI collects anonymous telemetry for the
leaderboards on the [skills.sh website](https://www.skills.sh/). These help
others discover popular skills. Set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1`
to opt out.

### Custom installer

For reuse across repositories, installation in your home directory or workspace
root is RECOMMENDED.

The skills.sh CLI installs into the current project unless you pass `-g`.
The custom [`./run/install`](./run/install) script installs the skills into the
user's home directory by default.

To use the custom installer, clone this repository anywhere on your machine,
then execute `./run/install` from its root. A new clone checks out the latest
release, on the `latest/release` branch. To get later releases, run `git pull`
and then run the installer again.

```sh
# Claude only, installed in the user's home directory.
./run/install --claude

# Pi only, installed at the user level.
./run/install --pi

# Install into the harness-agnostic ~/.agents/skills location.
./run/install --agents

# Target all supported harnesses, installed at the user level.
./run/install --all

# The standard path, plus Claude's proprietary `.claude/skills` path.
./run/install --agents --claude

# Claude and Cursor, installed into cwd.
./run/install --claude --cursor --dir .

# All harnesses, into a project in another directory.
./run/install --all --dir ~/dev/my-project

# All harnesses, installed as user-level symlinks.
./run/install --all --symlinks

# Remove Claude's user-level install.
./run/install --uninstall --claude

# Remove Pi's install from a particular project.
./run/install --uninstall --pi --dir ~/dev/my-project

# Print usage docs.
./run/install --help
```

At least one harness flag is required: `--claude`, `--pi`, `--copilot`,
`--cursor`, and/or `--agents`. Alternatively, use `--all` to install the skills
into multiple locations, so that every supported agent harness will
auto-discover them.

Claude Code and Pi support the source files' native
[Agent Skills](https://agentskills.io/) format. The installer copies the files
unchanged to locations these harnesses discover automatically.

For Copilot and Cursor, the source files are transpiled to instructions
(`.github/instructions/*.instructions.md`) and rules (`.cursor/rules/*.mdc`)
respectively.

The `--agents` flag installs the skills into `.agents/skills/` — a
vendor-neutral location that a growing number of harnesses auto-discover (as of
May 2026, the list includes Pi, Copilot, Cursor, OpenCode, OpenAI Codex, and
Gemini CLI, but not Claude Code). The skills are installed in their native
[Agent Skills](https://agentskills.io/) format — no transpilation from the
source files. It is RECOMMENDED to use `--agents` on its own for a single
harness-agnostic install, but combine this with other flags to target other
harnesses that you know you will be using, to ensure consistent behavior across
all your agents.

By default, the custom installer will place the skills in a subdirectory of
your home directory. But not all agent harnesses auto-detect skills installed
in the user's home directory. As of May 2026, Claude Code and Pi do, but Copilot
and Cursor do not. However, you can configure most agent harnesses to detect
skills at specific paths. So, if you install the skills globally, you should
review your harness configurations to ensure the skills are discoverable.

#### Per-project installation

By default, the custom installer will place the skills in a subdirectory of your
home directory. For example, the Copilot skills will be installed at
`$HOME/.github/instructions/<skill-name>.instructions.md`.

Pass the `--dir` parameter to install into a specific project instead. For
example, `--dir ~/dev/my-project` will install the Copilot skills at
`$HOME/dev/my-project/.github/instructions/<skill-name>.instructions.md`.

#### Dev mode (symlinks)

By default, the installer builds artifacts for each target harness and copies
them to the installation directories. These copies are independent of the
source files in this repository. You can modify the installed skills and commit
them to your own projects.

> [!NOTE]
> Two things you might want to modify in the installed skill files are
> Cursor's `alwaysApply` setting and Copilot's `applyTo` setting. These are set
> to `true` and `"**"` respectively, which means the skills will always be
> in-scope in those agent harnesses. You might want to tune these settings so
> the skills are brought into context only under specific conditions.

With `--symlinks`, the installer places symbolic links in each harness's
discovery paths. The links point to the built artifacts in this repository.

This offers a useful "dev mode" when iterating and evaluating these skills.
Changes made to the skills in this repository will be immediately detected by
new agent sessions, providing you with fast feedback on the effectiveness of
the changes. Check out the `latest/dev` branch first, because `latest/release`
does not accept commits.

Symlinked files don't port well between environments via version control, so
you should configure Git to ignore any symlinked skills you put inside your
local code repositories.

#### Uninstalling skills

Combine `--uninstall` with the targeting flags to remove skills from selected
locations.

For example, the parameters `--uninstall --claude --copilot --dir ~/dev/project`
will remove the skills for Claude and Copilot from a particular project.

The `--uninstall` option removes only skills installed by `./run/install`. It
leaves skills installed by other tools, including the skills.sh CLI, intact.

> [!TIP]
> Use `./run/install --help` for more guidance.

-----

Copyright © 2026-present Kieran Potts, [CC0 license](./LICENSE.txt)
