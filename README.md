# ✨ Skills [![skills.sh downloads](https://skills.sh/b/kieranpotts/skills)](https://skills.sh/kieranpotts/skills)

<!-- Agents MUST read `./AGENTS.md`. This document is primarily for humans. -->

**A collection of agentic workflow skills** — also known as rules or
instructions — covering universal phases of the software development lifecycle
— specifying, designing, planning, coding, etc. — plus supporting activities
like business discovery, issue triage, and session reflection.

This is no grab-bag of random skills. It's a cohesive collection, designed to be
composable into all sorts of agentic workflows. It's also intended to be
installed globally for reuse across multiple code repositories and software
projects.

The goal is predictable, consistent outcomes from any mainstream coding model —
regardless of the technology stack or business domain.

The skills focus on automating tasks that require judgment and inference — eg.
turning requirements into acceptance criteria, weighing design trade-offs, or
describing what a changeset means. They deliberately do not encode fixed
procedures, such as tagging a release or fast-forwarding a branch. Scripts
serve those better than agents: they are faster, cheaper, and fully
deterministic.

The skills in this collection are loosely coupled from one another, to support
their composability. But they can't just be dropped into any software project.
They encode strong opinions — many of them derived from the author's own
[technical standards](https://kieranpotts.com/standards) — and they assume that
a broader ecosystem of development tools and methods is in place. In particular,
the skills instruct agents to read from and write to stores of software
requirements, technical decisions, system designs, delivery plans, and so on.
These stores are expected to exist on the local filesystem, and they serve as
the persistence layers between discrete agentic steps in a workflow. An agent
working on an upstream task will write artifacts to one of these stores, which
a downstream agent will read as context for its own task.

The skills are not hard-wired to any particular implementation of these stores.
Each skill resolves its store from the context it is given or from the local
environment, then follows whatever conventions that store documents for itself.
A store may be a directory inside the code repository or a separate repository.

That said, the skills have been designed and tested against the following
template repositories, which serve as reference implementations of these
stores.

- [**📋 Software Requirements Specification (SRS)**](https://github.com/kieranpotts/specs) —
  Captures what the system does, in business terms.

- [**💬 Requests for Comments (RFC)**](https://github.com/kieranpotts/rfc) —
  Records how significant technical decisions were made, and why.

- [**📐 Design Docs**](https://github.com/kieranpotts/design) —
  Documents what the system looks like in production.

- [**🔍 Architecture Audits**](https://github.com/kieranpotts/audits) —
  Logs historical evaluations of the as-built system's structural integrity.

- [**🗺️ Delivery Plans**](https://github.com/kieranpotts/plans) —
  Tracks when, and in what order, the work gets done.

- [**⚠️ Risk Register**](https://github.com/kieranpotts/risks) —
  Records the inherent security and privacy risks the system carries.

These templates run every store on version control. That means requirements,
decisions, designs, audits, risks, plans, and code all coexist in the same
system. All the artifacts that are read and written by agents are branched,
committed, reviewed, and merged the same way. Auditability and rollback come
built in, for free.

> [!TIP]
> An `AGENTS.md` file is a great place to record where each store lives.
> Mainstream agent harnesses load `AGENTS.md` into context automatically, so
> every skill finds its stores without being told. See the
> [`AGENTS.md`](https://github.com/kieranpotts/template/blob/latest/dev/AGENTS.md)
> file in my template repository for an example.

The source files conform to the [Agent Skills](https://agentskills.io/)
standard — natively compatible with Claude Code, Pi, and other agents. The
[built-in installer](./run/install) transpiles the source files to GitHub
Copilot instructions (`.github/instructions/*.instructions.md`) and Cursor
rules (`.cursor/rules/*.mdc`). All other mainstream agent harnesses are supported
via Vercel's [skills.sh installer](https://github.com/vercel-labs/skills). See
the installation steps, below, for more details.

## 🧩 Skills

The skills in this collection span four categories.

- **➡️ Workflow skills** for agents running discrete phases of the software
  development lifecycle.

- **🔀 Version control skills** for writing commit messages and changelog
  entries.

- **📎 Auxiliary skills** for peripheral tasks like the proofreading of
  technical documentation.

- **🤖 Agentic workflow-optimization skills**, like agent handoff and session
  reflection.

Each skill operates in one of two possible modes.

- Most of the skills in this collection instruct the agent to run
  **non-interactively (🤖)**. The agent is told to discover for itself all the
  information it needs from its context and the environment. If it cannot
  determine what the task requires, it is instructed to stop with an error
  message. These skills are designed to be used in away-from-keyboard contexts.
  The one exception is that some of them may ask where an artifact lives, if
  neither the context nor the environment settles it.

- A small number of skills are necessarily **interactive (🤖🧑)**. Their value
  is in discovery and decision-making through collaboration with the user.
  These skills are NOT designed to be used in automated specs-to-code delivery
  pipelines, though they may serve as triggers for such workflows.

### ➡️ Workflow skills

| Skill                                     | Description                                                                                            | Mode |
|-------------------------------------------|--------------------------------------------------------------------------------------------------------|------|
| ✅ [**`audit`**](./skills/audit/)         | Evaluate the as-built static structure of a system for modularity, consistency, coupling, etc.         | 🤖   |
| ⭕ [**`code`**](./skills/code/)           | Write code, verified by tests, for one small increment.                                                | 🤖   |
| ⭕ [**`decide`**](./skills/decide/)       | Frame a technical decision as an RFC or ADR.                                                           | 🤖🧑 |
| ⭕ [**`design`**](./skills/design/)       | Explore architectural options and their trade-offs.                                                    | 🤖   |
| ⭕ [**`diagnose`**](./skills/diagnose/)   | Find the cause of unexpected behaviors and runtime issues.                                             | 🤖   |
| ⭕ [**`discover`**](./skills/discover/)   | Run a discovery workshop with the customer to elicit product requirements.                             | 🤖🧑 |
| ⭕ [**`elaborate`**](./skills/elaborate/) | Refine a proposed solution by interrogating the design docs.                                           | 🤖🧑 |
| ⭕ [**`fix`**](./skills/fix/)             | Fix anything broken whose cause is already known — failing builds, lints, type-checks, diagnosed bugs. | 🤖   |
| ⭕ [**`plan`**](./skills/plan/)           | Decompose delivery into small, stable increments.                                                      | 🤖   |
| ⭕ [**`probe`**](./skills/probe/)         | Run an interactive threat-modeling session. Record security risks.                                     | 🤖🧑 |
| ⭕ [**`refactor`**](./skills/refactor/)   | Iterate the design while maintaining stability through system testing.                                 | 🤖   |
| ⭕ [**`refine`**](./skills/refine/)       | Produce new business requirements in response to acceptance testing feedback.                          | 🤖🧑 |
| ⭕ [**`resolve`**](./skills/resolve/)     | Address open review comments. Mark them as resolved.                                                   | 🤖   |
| ⭕ [**`reverse`**](./skills/reverse/)     | Reverse engineer a legacy system and document its as-built architecture.                               | 🤖   |
| ⭕ [**`review`**](./skills/review/)       | Evaluate code for style conventions and pattern consistency.                                           | 🤖   |
| ⭕ [**`specify`**](./skills/specify/)     | Specify functional and non-functional requirements as testable acceptance criteria.                    | 🤖   |
| ⭕ [**`spike`**](./skills/spike/)         | Develop throwaway code to answer design questions.                                                     | 🤖   |
| ⭕ [**`test`**](./skills/test/)           | Check the evolving software for both functional correctness and runtime qualities.                     | 🤖   |
| ⭕ [**`triage`**](./skills/triage/)       | Verify that a reported bug or incident is real and reproducible.                                       | 🤖🧑 |
| ⭕ [**`validate`**](./skills/validate/)   | Ask, "did we build the right thing?"                                                                   | 🤖   |

### 🔀 Version control skills

| Skill                                     | Description                                   | Mode |
|-------------------------------------------|-----------------------------------------------|------|
| ⭕ [**`chronicle`**](./skills/chronicle/) | Keep the changelog's unreleased section true. | 🤖   |
| ⭕ [**`commit`**](./skills/commit/)       | Commit changes, with conventional messages.   | 🤖   |

### 📎 Auxiliary skills

| Skill                                   | Description                                                                       | Mode |
|-----------------------------------------|-----------------------------------------------------------------------------------|------|
| ⭕ [**`research`**](./skills/research/) | Gather external sources on a topic and produce a cited research report.           | 🤖   |
| ⭕ [**`proof`**](./skills/proof/)       | Proofread, then conservatively edit, text for spelling, grammar, and consistency. | 🤖   |

### 🤖 Agentic workflow-optimization skills

| Skill                                           | Description                                             | Mode |
|-------------------------------------------------|---------------------------------------------------------|------|
| ⭕ [**`handoff`**](./skills/handoff/)           | Compact a conversation for the next session to pick up. | 🤖   |
| ⭕ [**`reflect`**](./skills/reflect/)           | Distill durable lessons from the session into memory.   | 🤖🧑 |
| ✅ [**`create-skill`**](./skills/create-skill/) | Author a new skill, or improve an existing one.         | 🤖🧑 |

## ⌨️ Usage

The skills in this collection are designed around a one-to-one mapping between
agents and skills. The intention is for one agent session to run exactly one
skill as its single-shot prompt. The agent does the one job that skill
describes, reports its result, and stops. Job done.

None of the skills refer to other skills. Nor do any of the skills instruct
agents to hand off to sub-agents to run other skills.

This has implications for context management and workflow composition.

### 🪟 Context management

It is strongly RECOMMENDED that each skill be invoked in a fresh context window.
There are two reasons for this.

- **Contamination.** Skills like [**`review`**](./skills/review/),
  [**`audit`**](./skills/audit/), and [**`validate`**](./skills/validate/) are
  meant to interrogate work already done. If the agent still holds the
  conversation that produced that prior art, its behavior will be influenced by
  that background context. The agent will carry its own justifications forward,
  making it less effective in its intended adversarial role.

- **Lossy summarization.** Long-running sessions are subject to context
  summarization, which can drop important detail. Starting each skill in a
  fresh agent session can help to avoid the loss of important context.

### 🪡 Workflow composition

Although each skill is highly decoupled from all the others, the skills are
nonetheless connected through IO contracts. One agent's output is another
agent's input. That output/input is always a durable artifact persisted to an
external store — eg. a requirements spec, a design doc, or a delivery plan —
never state held in a conversation thread or context window. This decouples agents
both temporally and structurally. A downstream skill doesn't need to be loaded
into the same agent session as the upstream skill that produced its input.

This design allows these skills to be composed into all sorts of different
agentic workflows.

The flow diagram below represents one possible workflow composition. It shows
agentic steps (🤖) and traditional automation scripts (⚙️) being used in
combination. Almost the entire workflow runs in the background through a
[loop engineering](https://www.ibm.com/think/topics/loop-engineering) system.
Humans are only brought into the loop (🧑) where failure modes in the loop
cannot be fully handled by agents or scripts.

> [!NOTE]
> This workflow runs in the background as long as the locations of all the
> persistence stores between the steps are automatically loaded into each
> agent's context, eg. using `AGENTS.md`. Otherwise, an agent may pause to
> ask where a store lives.

**Key:** 🤖 agent, unattended (blue, solid border) · 🤖🧑 agent, interactive
(blue, dashed border) · 🧑 human (green, dashed border) · ⚙️ script (grey).

```mermaid
flowchart LR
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

The flow diagram below represents a more cautious workflow. A human gate (🧑)
follows each agentic step. Each agent persists its output — the
software spec, the design, the plan, the code — for a human to approve before
the next agent or pipeline (⚙️) picks it up. A rejected artifact is
returned to the agent that produced it for another pass, guided by the human's
feedback. This trades throughput for control, which suits high-risk changes or
teams still building trust in agentic workflows.

```mermaid
flowchart LR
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

### 🧭 Orchestration

Agentic workflows may themselves be orchestrated by a supervisor agent (🤖), a
script (⚙️), or a human (🧑) — or a combination of all three.

To allow for fully agentic workflows, in which no human checkpoints are needed
at all, most of the workflow skills are designed to run non-interactively (🤖),
without asking about the substance of their tasks. These skills instruct the
agents to take what they need from the context window and the environment. The
agents either complete their tasks autonomously, or they fail with a specific
account of what input is missing. Some of them may still ask where an artifact
lives, if neither the context nor the environment settles it.

But a small number of skills are interactive, and will prompt the user to make
decisions as the agent explores options to move forward. For example, the
[**`discover`**](./skills/discover/) skill asks questions to elicit product
requirements, while the [**`elaborate`**](./skills/elaborate/) skill
interrogates a proposed architectural design. These interactive skills (🤖🧑) are
intended to be invoked directly by humans.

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

## 📦 Installation

To use these skills, you need to install them in a format and location supported
by your agent harnesses. There are two ways to do this.

- Use Vercel's [skills.sh CLI](https://github.com/vercel-labs/skills).
- Use the [custom installer script](./run/install) included in this repository.

### skills.sh CLI

Change to the root directory of the project in which you want to install these
skills. Use Vercel's [skills CLI](https://www.skills.sh/) to download the skills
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

Re-run the `skills add` command periodically to pick up upstream changes.

Every mainstream agent harness is supported
— [see the list here](https://www.skills.sh/agent).

Whenever you install skills using this CLI, anonymous telemetry data is
collected. It feeds the leaderboards on the
[skills.sh website](https://www.skills.sh/), helping others to discover
popular skills. Set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1` to opt out.

### Custom installer

Since these skills are intended to be used globally across multiple code
repositories, it is RECOMMENDED to install them in the user's home directory
or in a workspace root, rather than in individual code repositories.

The skills.sh CLI installs into the current project unless you pass `-g`.
The custom [`./run/install`](./run/install) script installs the skills into the
user's home directory by default.

To use the custom installer, clone this repository anywhere on your machine,
then execute `./run/install` from its root.

<!-- TODO: Swap for `make` -->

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

Claude Code and Pi support the [Agent Skills](https://agentskills.io/) format,
which is the same one in which the source files are written. So, to target
these harnesses, the source files are simply copied verbatim into the paths
where the harnesses will auto-discover them. No transformations take place.

For Copilot and Cursor, the source files are transpiled to instructions
(`.github/instructions/*.instructions.md`) and rules (`.cursor/rules/*.mdc`)
respectively.

The `--agents` flag installs the skills into `.agents/skills/` — a vendor-neutral
location that a growing number of harnesses auto-discover (as of May 2026, the
list includes Pi, Copilot, Cursor, OpenCode, OpenAI Codex, and Gemini CLI, but
not Claude Code). The skills are installed in their native
[Agent Skills](https://agentskills.io/) format — no transpilation from the
source files. It is RECOMMENDED to use `--agents` on its own for a single
harness-agnostic install, but combine this with other flags to target other
harnesses that you know you will be using, to ensure consistent behavior
across all your agents.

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

By default, the source files are transpiled to artifacts understood by each
target agent harness, and it is those built artifacts that are copied into the
target installation directories. The installed skills are thereby decoupled from
the source skills in this repository. So you are free to modify the installed
skills, and to commit them to your own projects — make them your own!

> [!NOTE]
> Two things you might want to modify in the installed skill files are
> Cursor's `alwaysApply` setting and Copilot's `applyTo` setting. These are set
> to `true` and `"**"` respectively, which means the skills will always be
> in-scope in those agent harnesses. You might want to tune these settings so
> the skills are brought into context only under specific conditions.

If you pass the `--symlinks` parameter, instead of installing hard copies of
the skills, symlinks will be put into the target auto-discovery locations.
These symlinks will reference the built artifacts in this repository.

This offers a useful "dev mode" when iterating and evaluating these skills.
Changes made to the skills in this repository will be immediately detected by
new agent sessions, providing you with fast feedback on the effectiveness of
the changes.

Symlinked files don't port well between environments via version control, so
you should configure Git to ignore any symlinked skills you put inside your
local code repositories.

#### Uninstalling skills

You can also use the `--uninstall` flag, in combination with the other targeting
flags, to remove particular skills installed at particular locations.

For example, the parameters `--uninstall --claude --copilot --dir ~/dev/project`
will remove the skills for Claude and Copilot from a particular project.

The `--uninstall` option will delete only those skills that were installed by
the `./run/install` script in the first place. Skills installed by other tools
— including the skills.sh CLI — will be unharmed.

> [!TIP]
> Use `./run/install --help` for more guidance.

-----

Copyright © 2026-present Kieran Potts, [CC0 license](./LICENSE.txt)
