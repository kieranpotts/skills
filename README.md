# ✨ Skills [![skills.sh downloads](https://skills.sh/b/kieranpotts/skills)](https://skills.sh/kieranpotts/skills)

<!-- Agents MUST read `./AGENTS.md`. This document is primarily for humans. -->

**A collection of agentic workflow skills** — also known as rules or
instructions — covering the software development lifecycle, from specification
and design to planning and coding. The skills also cover supporting activities
such as business discovery, issue triage, and session reflection.

You can combine these skills into different agentic workflows and install them
globally for reuse across repositories and projects.

The goal is predictable, consistent outcomes from any mainstream coding model —
regardless of the technology stack or business domain.

The skills automate tasks that require judgment and inference, such as
turning requirements into acceptance criteria, weighing design trade-offs, or
describing what a changeset means. They leave fixed procedures, such as tagging
a release or fast-forwarding a branch, to scripts. Scripts are faster, cheaper,
and fully deterministic.

Loose coupling makes the skills easy to combine, but using them in a project
takes some preparation. The skills reflect strong opinions about development
tools and methods, many drawn from the author's
[technical standards](https://kieranpotts.com/standards). In particular,
the skills instruct agents to read from and write to stores of software
requirements, technical decisions, system designs, delivery plans, and so on.
The skills expect these stores to exist on the local filesystem. Each agent
saves its work in a store so the next agent can use it as context.

The skills are not hard-wired to any particular implementation of these stores.
Each skill locates its store using the supplied context or local environment,
then follows the store's documented conventions. A store may be a directory
inside the code repository or a separate repository.

The following template repositories serve as reference implementations of the
stores. I designed and tested the skills against these templates.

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

These templates keep every store under version control. That means requirements,
decisions, designs, audits, risks, plans, and code all coexist in the same
system. You can branch, commit, review, and merge every artifact an agent reads
or writes in the same way. The version history lets you audit and roll back
changes.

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
the installation steps below for details.

## 🧩 Skills

The skills in this collection span four categories.

- **➡️ Workflow skills** for agents running discrete phases of the software
  development lifecycle.

- **🔀 Version control skills** for writing commit messages and changelog
  entries.

- **📎 Auxiliary skills** for tasks such as proofreading technical
  documentation.

- **🤖 Agentic workflow-optimization skills**, like agent handoff and session
  reflection.

Each skill runs in one of two modes.

- Most skills run **non-interactively (🤖)**. The agent gathers the information
  it needs from its context and environment. If it can't determine what the
  task requires, it stops with an error message. These skills are designed for
  unattended use. Some skills make one exception. They may ask where an artifact
  lives if they can't determine its location.

- A small number of skills are necessarily **interactive (🤖🧑)**. Their value
  is in discovery and decision-making through collaboration with the user.
  These skills are NOT designed to be used in automated specs-to-code delivery
  pipelines, though they may serve as triggers for such workflows.

### ➡️ Workflow skills

| Skill                                  | Description                                                                                            | Mode |
|----------------------------------------|--------------------------------------------------------------------------------------------------------|------|
| [**`audit`**](./skills/audit/)         | Evaluate the as-built static structure of a system for modularity, consistency, coupling, etc.         | 🤖   |
| [**`code`**](./skills/code/)           | Write and test the code for one small increment.                                                       | 🤖   |
| [**`decide`**](./skills/decide/)       | Frame a technical decision as an RFC or ADR.                                                           | 🤖🧑 |
| [**`design`**](./skills/design/)       | Explore architectural options and their trade-offs.                                                    | 🤖   |
| [**`diagnose`**](./skills/diagnose/)   | Find the cause of unexpected behaviors and runtime issues.                                             | 🤖   |
| [**`discover`**](./skills/discover/)   | Run a discovery workshop with the customer to elicit product requirements.                             | 🤖🧑 |
| [**`elaborate`**](./skills/elaborate/) | Refine a proposed solution by examining the design documents.                                          | 🤖🧑 |
| [**`fix`**](./skills/fix/)             | Fix build failures, lint errors, type errors, and other bugs with known causes.                        | 🤖   |
| [**`plan`**](./skills/plan/)           | Decompose delivery into small, stable increments.                                                      | 🤖   |
| [**`probe`**](./skills/probe/)         | Run an interactive threat-modeling session. Record security risks.                                     | 🤖🧑 |
| [**`refactor`**](./skills/refactor/)   | Iterate the design while maintaining stability through system testing.                                 | 🤖   |
| [**`refine`**](./skills/refine/)       | Produce new business requirements in response to acceptance testing feedback.                          | 🤖🧑 |
| [**`resolve`**](./skills/resolve/)     | Address open review comments. Mark them as resolved.                                                   | 🤖   |
| [**`reverse`**](./skills/reverse/)     | Reverse engineer a legacy system and document its as-built architecture.                               | 🤖   |
| [**`review`**](./skills/review/)       | Evaluate code for style conventions and pattern consistency.                                           | 🤖   |
| [**`specify`**](./skills/specify/)     | Specify functional and non-functional requirements as testable acceptance criteria.                    | 🤖   |
| [**`spike`**](./skills/spike/)         | Develop throwaway code to answer design questions.                                                     | 🤖   |
| [**`test`**](./skills/test/)           | Check the evolving software for both functional correctness and runtime qualities.                     | 🤖   |
| [**`triage`**](./skills/triage/)       | Verify that a reported bug or incident is real and reproducible.                                       | 🤖🧑 |
| [**`validate`**](./skills/validate/)   | Ask, "Did we build the right thing?"                                                                   | 🤖   |

### 🔀 Version control skills

| Skill                                  | Description                                   | Mode |
|----------------------------------------|-----------------------------------------------|------|
| [**`chronicle`**](./skills/chronicle/) | Keep unreleased changelog entries accurate.   | 🤖   |
| [**`commit`**](./skills/commit/)       | Commit changes with conventional messages.    | 🤖   |

### 📎 Auxiliary skills

| Skill                                | Description                                                                       | Mode |
|--------------------------------------|-----------------------------------------------------------------------------------|------|
| [**`research`**](./skills/research/) | Gather external sources on a topic and produce a cited research report.           | 🤖   |
| [**`proof`**](./skills/proof/)       | Make light edits to improve spelling, grammar, and consistency.                   | 🤖   |

### 🤖 Agentic workflow-optimization skills

| Skill                                        | Description                                             | Mode |
|----------------------------------------------|---------------------------------------------------------|------|
| [**`handoff`**](./skills/handoff/)           | Summarize a conversation for the next session.          | 🤖   |
| [**`reflect`**](./skills/reflect/)           | Distill durable lessons from the session into memory.   | 🤖🧑 |
| [**`teach`**](./skills/teach/)               | Create a skill or improve an existing one.              | 🤖🧑 |

## ⌨️ Usage

Each agent session is designed to run exactly one skill as a single prompt. The
agent completes the task, reports the result, and stops.

No skill refers to another skill or instructs an agent to delegate another
skill to a subagent.

This has implications for context management and workflow composition.

### 🪟 Context management

Starting each skill in a fresh context window is strongly RECOMMENDED.
There are two reasons for this.

- **Contamination.** Skills like [**`review`**](./skills/review/),
  [**`audit`**](./skills/audit/), and [**`validate`**](./skills/validate/) are
  designed to examine completed work critically. If the agent retains the
  conversation that produced the work, it may defend its earlier decisions and
  overlook problems.

- **Lossy summarization.** Summarizing a long session can lose important
  details. Starting each skill in a fresh session reduces that risk.

### 🪡 Workflow composition

Skills connect through input and output contracts. One agent's output becomes
another's input. Agents always exchange durable artifacts, such as
requirements, design documents, or delivery plans, through an external store.
They never rely on shared conversation history or a shared context window. This
lets agents run independently, in separate sessions and at different times.

You can combine the skills into many different workflows.

The first diagram shows a workflow that combines agents (🤖) and automation
scripts (⚙️). Almost the entire workflow runs in the background through a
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

The next diagram shows a more cautious workflow. A human (🧑) reviews each
agent's work. Each agent saves its output — the specification, design, plan, or
code — for approval before the next agent or pipeline (⚙️) uses it. If the
reviewer rejects an artifact, the agent that produced it revises it using the
reviewer's feedback. This trades throughput for control, which suits high-risk
changes or teams still building trust in agentic workflows.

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

A supervisor agent (🤖), a script (⚙️), a human (🧑), or a combination of all
three can orchestrate a workflow.

Most workflow skills can run without human checkpoints. They run
non-interactively (🤖), without asking about the substance of their tasks.
Agents gather what they need from the context window and environment. The
agents either complete their tasks autonomously, or they fail with a specific
account of what input is missing. Some of them may still ask where an artifact
lives, if neither the context nor the environment settles it.

A few skills are interactive. The agent asks the user to make decisions as it
explores the options. For example, the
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

Claude Code and Pi support the source files' native
[Agent Skills](https://agentskills.io/) format. The installer copies the files
unchanged to locations these harnesses discover automatically.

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
