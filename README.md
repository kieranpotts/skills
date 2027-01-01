# ✨ Skills [![skills.sh downloads](https://skills.sh/b/kieranpotts/skills)](https://skills.sh/kieranpotts/skills)

<!-- Agents MUST read `./AGENTS.md`. This document is primarily for humans. -->

**A collection of agent skills** — also known as rules or instructions — for
bringing structure and consistency to AI-assisted software development.

The skills cover the whole software development lifecycle, from specification
and design, via planning and coding, to refinement and validation of the
product. They also cover peripheral activities such as business discovery and
session reflection.

Mix and match the skills to compose the agentic workflows that fit the way you
work. Install them once, globally, and reuse them across repositories and
projects, regardless of technology stack or business domain. Each skill is
designed to deliver predictable, consistent outcomes across mainstream coding
models.

The source files conform to the [Agent Skills](https://agentskills.io/)
standard, which is natively compatible with Claude Code, Codex, OpenCode, Pi,
and [numerous other agent harnesses](https://agentskills.io/clients). A built-in
installer transpiles the source files to GitHub Copilot instructions
(`.github/instructions/*.instructions.md`) and Cursor rules
(`.cursor/rules/*.mdc`). Other mainstream agent harnesses are supported via
Vercel's [skills.sh installer](https://github.com/vercel-labs/skills). See the
installation steps below for details.

## The skills

The following skills are included in this collection.

| Skill                                    | Description                                                                        | Mode | Output |
|------------------------------------------|------------------------------------------------------------------------------------|------|--------|
| [**`audit`**](./skills/audit/)           | Evaluate the as-built static structure of a system.                                | 🤖   | 📚     |
| [**`code`**](./skills/code/)             | Write code and tests for one small increment.                                      | 🤖   | 🔧     |
| [**`commit`**](./skills/commit/)         | Write a conventional commit message for a diff.                                    | 🤖   | 📄     |
| [**`decide`**](./skills/decide/)         | Make a technical decision and capture it as an RFC or ADR.                         | 🤖🧑 | 📚     |
| [**`design`**](./skills/design/)         | Explore architectural options and their trade-offs.                                | 🤖   | 📚     |
| [**`diagnose`**](./skills/diagnose/)     | Find the cause of unexpected behaviors and runtime issues.                         | 🤖   | 📚     |
| [**`discover`**](./skills/discover/)     | Run a discovery workshop with the customer to elicit product requirements.         | 🤖🧑 | 📚     |
| [**`elaborate`**](./skills/elaborate/)   | Refine a proposed solution by examining the design documents.                      | 🤖🧑 | 📚     |
| [**`fix`**](./skills/fix/)               | Fix build failures, lint errors, type errors, and other bugs with known causes.    | 🤖   | 🔧     |
| [**`handoff`**](./skills/handoff/)       | Summarize a conversation for handover to the next agent session.                   | 🤖   | 📄     |
| [**`logchanges`**](./skills/logchanges/) | Revise "unreleased" changelog entries to reflect recent changes.                   | 🤖   | 🔧     |
| [**`plan`**](./skills/plan/)             | Decompose delivery into small, stable increments.                                  | 🤖   | 📚     |
| [**`probe`**](./skills/probe/)           | Run an interactive threat-modeling session. Record security risks.                 | 🤖🧑 | 📚     |
| [**`proof`**](./skills/proof/)           | Make light edits to documentation to improve spelling, grammar, and consistency.   | 🤖   | 🔧     |
| [**`refactor`**](./skills/refactor/)     | Make one small improvement to the internal design of a system.                     | 🤖   | 🔧     |
| [**`refine`**](./skills/refine/)         | Produce new business requirements in response to acceptance testing feedback.      | 🤖🧑 | 📚     |
| [**`reflect`**](./skills/reflect/)       | Distill durable lessons from an agent session into memory.                         | 🤖🧑 | 📚     |
| [**`research`**](./skills/research/)     | Gather external sources on a topic and produce a cited research report.            | 🤖   | 📚     |
| [**`resolve`**](./skills/resolve/)       | Change the code to resolve one review comment.                                     | 🤖   | 🔧     |
| [**`reverse`**](./skills/reverse/)       | Reverse engineer a legacy system and document its as-built architecture.           | 🤖   | 📚     |
| [**`review`**](./skills/review/)         | Review a diff for defects and breaches of its specification and standards.         | 🤖   | 📄     |
| [**`specify`**](./skills/specify/)       | Specify functional and non-functional requirements as acceptance criteria.         | 🤖   | 📚     |
| [**`spike`**](./skills/spike/)           | Develop throwaway code to answer design questions.                                 | 🤖   | 📚     |
| [**`teach`**](./skills/teach/)           | Create a new agent skill or improve an existing one.                               | 🤖🧑 | 🔧     |
| [**`test`**](./skills/test/)             | Check the evolving software for both functional correctness and runtime qualities. | 🤖   | 📚     |
| [**`triage`**](./skills/triage/)         | Assess a reported issue or incident, and decide what should happen to it next.     | 🤖   | 📄     |
| [**`validate`**](./skills/validate/)     | Ask, "Did we build the right thing?"                                               | 🤖   | 📚     |

**Legend**

- 🤖 — Non-interactive
- 🤖🧑 — Interactive
- 📚 — Writes to a store, where the project keeps one kind of artifact
- 🔧 — Edits files in the workspace in place
- 📄 — Writes one or more temporary files

See [Interactivity](#interactivity) and [Artifacts](#artifacts).

## Usage

### Context management

It is RECOMMENDED to use use each skill as a **single-shot prompt** in a fresh
agent session to complete exactly one narrowly defined development task.

Each skill in this collection has a **single responsibility** for one discrete
task in the software development lifecycle. And each is designed to be done in
a single step by one agent.

For example, the [**`review`**](./skills/review/) skill simply reviews a diff.
It doesn't fetch the change, post comments to a code review system, or commit
anything. This makes each skill easy to test on its own, and easier to compose
into all sorts of workflows.

The skills are **loosely coupled** to each other. No skill in this collection
references any other skill, and no skill instructs an agent to delegate another
skill to a subagent. Instead, each skill simply instructs one agent to fulfill
one task, write something to disk as the outcome, and then terminate its
session.

The next agent in a workflow, taught another skill, picks up from what was
written to disk, with no prior context of how those artifacts were produced.

This design has a number of advantages.

- **Shorter sessions** — Limiting each session to one task can reduce costs and
  improve the quality of the agent's work. Even after accounting for the cost of
  rereading input artifacts, the agent may use fewer tokens overall, because it
  has less conversation history to process on each turn. It's also easier for
  agents to stay focused on the task at hand, without the distraction of
  abandoned approaches or outdated tool output contaminating the context.
  Shorter sessions are less likely to need compacting, too, so there's less risk
  of losing important details.

- **Independent review** — Skills like [**`review`**](./skills/review/),
  [**`audit`**](./skills/audit/), and [**`validate`**](./skills/validate/) teach
  agents to critique existing code and other artifacts. An agent that starts
  with a fresh session can independently judge the work on its merits. Without
  the conversation that produced it, the agent is less likely to defend earlier
  decisions and overlook problems.

- **Opportunities for evaluation** — Every handoff is a chance to check the
  output of one step before the next step builds on it. For example, a human
  or another agent can check a generated requirements specification for missing
  requirements, and an automated test suite can check that the generated code
  meets those requirements.

### Restricted environments

The skills are designed to work in highly restrictive agent harnesses, where
there may be no network access, and not even Git. Each skill should need only
the tools that its task depends on. Scripts can do the rest outside the agent's
environment, such as fetching inputs and delivering outputs.

For example, the [**`commit`**](./skills/commit/),
[**`triage`**](./skills/triage/), and [**`review`**](./skills/review/) skills
need only to read and search files, and to write one. The
[**`logchanges`**](./skills/logchanges/) skill edits one instead. Scripts in
[`pipeline/`](./pipeline/) collect their inputs and deliver their outputs.

No skill uses Git. If a skill needs a diff or a log, the caller supplies it.

Some skills need more than access to files. Those that build, run, or test
software need a shell. A few, such as [**`research`**](./skills/research/),
depend on network access.

The `compatibility` field at the top of each `SKILL.md` lists the tools that the
skill requires.

### Roles

Every skill suggests a role for the agent, in an optional `role` key under
`metadata` at the top of the `SKILL.md`. For example, the
[**`review`**](./skills/review/) skill has the following.

```yaml
metadata:
  role: code-reviewer
```

The Agent Skills standard allows any keys under `metadata`. It could be used by
an agent harness to automatically switch models and thinking levels to something
appropriate for the skill. See my `role-switcher` extension for the Pi coding
agent harness as an example:
<https://github.com/kieranpotts/harness/tree/HEAD/src/extensions/role-switcher>.

### Clean working trees

No skill commits its work, and no skill checks for uncommitted changes. Start
each skill with a clean working tree. Otherwise, the agent's edits are mixed
with yours, and are harder to review or undo.

When skills run in sequence on the same repository, commit each one's output
before you start the next. In an automated workflow, have a script do the check:

```sh
changes=$(git status --porcelain) && [ -z "$changes" ] || exit 1
```

### Workflow composition and orchestration

Because of their loose coupling, the skills can be composed into all sorts of
interesting workflows.

Workflows may consist of a mix of interactive human-agent steps (🤖🧑), pure
agentic steps (🤖), manual steps (🧑), and classical automation through regular
scripting (⚙️).

The following example represents a workflow consisting of a linear pipeline
of autonomous agents, with automated quality gates, and humans brought into the
loop only to handle unresolved failure modes.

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

These skills do not, on their own, represent a complete software development
lifecycle. Rather, the skills in this collection focus on tasks that require
judgment and inference, such as turning vague requirements into measurable
acceptance criteria, or weighing trade-offs between a number of alternative
solution designs. Generally, these skills do not cover fixed procedures such as
triggering a build, running a test suite, tagging a release, or fast-forwarding
a branch. These parts of a development workflow are better automated through
conventional scripting.

So it is expected that these skills would be used to drive agentic steps within
wider workflows that also consist of deterministic and humans steps.

All sorts of workflows are possible. The workflow shown in the previous diagram
could run almost entirely in the background through a **loop engineering**
system, or you could have a supervisor agent orchestrate the whole thing. The
workflow shown in the next diagram is more cautious. Here, a human (🧑) gates
each step. Each agent (🤖) saves its output to disk for approval, before the
next agent or script (⚙️) uses it. This trades throughput for control, which
suits high-risk changes or teams that are still building trust in their agentic
workflows.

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

### Interactivity

Each skill runs in one of two modes.

- Most skills run **non-interactively (🤖)**. The agent gathers the information
  it needs from its context and environment. If it can't find the artifacts or
  knowledge it needs to complete the task, it aborts and reports what's missing.
  These skills are suitable for use in unattended — "away-from-keyboard" or
  "specs-to-code" — workflows.

  The first line of the agent's response is always `Status: complete` or
  `Status: aborted`, so a script can tell a success from a failure. `complete`
  means that the agent did its job, even if the result is bad news, such as a
  failed test. Treat a missing or different status as `aborted`.

- A small number of skills are **interactive (🤖🧑)**. These skills instruct
  agents to make decisions in collaboration with the user. For example, the
  [**`discover`**](./skills/discover/) skill runs an interactive discovery
  workshop with the user, acting as the customer, with the goal of soliciting
  product requirements.

The interactive skills are intended to be invoked directly by humans, rather
than be integrated into automated delivery pipelines. Nonetheless, the
interactive skills, which mostly sit upstream in the software development
lifecycle, may be used as triggers for such pipelines. In the following example,
the artifacts produced by an agent invoking the
[**`discover`**](./skills/discover/) skill serve as the input to subsequent
agents in an automated pipeline. Optionally, the
[**`elaborate`**](./skills/elaborate/) skill could be used to interrogate a
proposed design before passing it on to a agent to [**`plan`**](./skills/plan/)
the delivery of the proposed solution.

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

### Artifacts

The outcome of every skill is written to disk, rather than left in the agent's
conversation output. The agent's response says what it wrote, and where. Each
skill does this in one of three ways, which its readme describes under "Output".

- **📚 Store** — Most skills write to a store, which is wherever a project keeps
  one kind of artifact, such as its specifications or decision records. It can
  be a directory in the codebase, or a separate repository.

- **🔧 In place** — Some skills edit files in the workspace, such as code,
  tests, or a changelog.

- **📄 Temporary file** — The [**`commit`**](./skills/commit/),
  [**`handoff`**](./skills/handoff/), [**`review`**](./skills/review/), and
  [**`triage`**](./skills/triage/) skills write disposable files. You can name
  the path. Otherwise, they go in the system's temporary directory.

The symbol shows each skill's main outcome. For example,
[**`diagnose`**](./skills/diagnose/) writes a diagnosis to a store, and also
leaves a failing test in the codebase.

A script can pick up a temporary file, and post it to a code review system or an
issue tracker, or make the commit. See the
[review pipeline](./pipeline/review/README.md), the
[triage pipeline](./pipeline/triage/README.md), and the
[commit pipeline](./pipeline/commit/README.md).

These **artifacts** are the input and output contracts between
single-responsibility agents in a workflow. For example, the
[**`discover`**](./skills/discover/) skill outputs an informal
product requirements document (PRDs) that becomes the input to the
[**`specify`**](./skills/specify/) skill. The **`specify`** skill turns a PRD
into a more formal software requirements specification (SRS), consisting of
verifiable acceptance criteria. In turn, the SRS becomes input to the
[**`design`**](./skills/design/) skill, and so on.

The skills instruct agents to read and write to stores of product ideas,
software requirements, technical decisions, system designs, delivery plans,
application source code, and so on. Although none of the skills are hardwired
to a particular implementation of the required stores, the following template
repository serve as reference implementations.

Crucially, all of these repositories keep artifacts under version control on
the local filesystem. This means that product ideas, requirement specifications,
architectural design, decision records, code audits, risk registers, and
milestones and release plans all coexist on the same system as the code and
configuration of the software under development. So an agent can read, write,
branch, commit, review, and merge every artifact in essentially the same way.
And the auditing and roll-back are built-in to the version control substrate.

- [**💡 Product Ideas**][kieranpotts-ideas] — Records what to build next, and
  why, as product requirements documents (PRDs).

- [**📋 Software Requirements Specification (SRS)**][kieranpotts-specs] —
  Captures what the system does, in business terms.

- [**💬 Requests for Comments (RFC)**][kieranpotts-rfc] — Records how
  significant technical decisions were made, and why.

- [**📐 Design Docs**][kieranpotts-design] — Documents what the system looks
  like in production.

- [**🔍 Architecture Audits**][kieranpotts-audits] — Logs historical evaluations
  of the as-built system's structural integrity.

- [**🗺️ Delivery Plans**][kieranpotts-plans] — Tracks when, and in what order,
  the work gets done.

- [**⚠️ Risk Register**][kieranpotts-risks] — Records the inherent security and
  privacy risks the system carries.

> [!TIP]
> The skills teach agents to find the relevant stores on the local filesystem.
> It is RECOMMENDED to use an `AGENTS.md` file to instruct agents where to find
> the artifacts they need. Mainstream agent harnesses load `AGENTS.md` into
> context automatically.

At each seam in a workflow, a durable artifact serves as the output of one
step and the input to the next. This keeps the skills loosely coupled and
has several advantages.

- **Composable workflows** — You can combine skills in any order that makes
  sense for the task, as long as each step has the inputs it needs. For
  example, if you already have an SRS, you can start with
  [**`design`**](./skills/design/).

- **Parallelization** — Agents can run in separate sessions at different times,
  or at the same time in parallel. (Git worktrees are widely used to support
  the parallelization of agents working on the same codebase.)

- **Resume-ability** — You can rerun a failed step from its saved inputs, or
  resume a workflow days later.

- **Substitution** — A human or a script can take over any step, as long as it
  produces the same artifact.

- **Model choice** — Each step can use a different model or effort level, such
  as a stronger model for [**`design`**](./skills/design/), or a different model
  for [**`review`**](./skills/review/) than the one that wrote the
  [**`code`**](./skills/code/).

- **Testability** — A skill with defined inputs and outputs can be more easily
  evaluated on its own terms.

## Installation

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

The CLI installs the latest release from the default `latest/release` branch.
Rerun the `skills add` command periodically to pick up new releases.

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
release on the `latest/release` branch. To get later releases, run `git pull`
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
> in scope in those agent harnesses. You might want to tune these settings so
> the skills are brought into context only under specific conditions.

With `--symlinks`, the installer places symbolic links in each harness's
discovery paths. The links point to the built artifacts in this repository.

This offers a useful "dev mode" when iterating on and evaluating these skills.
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

[kieranpotts-audits]: https://github.com/kieranpotts/audits
[kieranpotts-design]: https://github.com/kieranpotts/design
[kieranpotts-ideas]: https://github.com/kieranpotts/ideas
[kieranpotts-plans]: https://github.com/kieranpotts/plans
[kieranpotts-rfc]: https://github.com/kieranpotts/rfc
[kieranpotts-risks]: https://github.com/kieranpotts/risks
[kieranpotts-specs]: https://github.com/kieranpotts/specs
