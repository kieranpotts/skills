---
name: create-skill
description: >-
  Create or revise a reusable agent skill. Use when the user asks to write,
  add, revise, or improve a skill, or to turn an existing workflow into a
  reusable skill.
compatibility: >-
  requires Read, Write, Edit, Glob, Grep, WebFetch,
  Bash (create-skill-validate.sh)
license: CC0-1.0
---

# Create skill

Write a skill that an agent can follow independently. Include rules,
instructions, and success criteria. Write a readme that helps
people decide when and how to ask an agent to use the skill.

Interpret capitalized requirement keywords as defined in IETF RFC 2119.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Ask the user if a required input is missing or ambiguous.

- **Task (REQUIRED)** — Identify the workflow to capture in a new skill or the
  existing skill to revise. Define the skill's scope and what the agent should
  produce.

- **Triggers (REQUIRED)** — Identify the situations and user requests that
  should prompt an agent to use the skill.

- **Target project (OPTIONAL)** — Use the project the user names. It must
  already exist locally. If the user doesn't name a project, use the Git
  repository or worktree that contains the current working directory. Work
  on the current branch even if there are uncommitted changes. If you can't
  identify a target project, ask the user whether to install the skill in
  `$HOME/.agents/skills/<skill-name>/`.

## Success criteria

- The skill directory MUST be self-contained. It MUST include a `SKILL.md`,
  `README.md`, and all resources needed to follow the skill's instructions.

- Each bundled resource MUST be reachable from `SKILL.md`. The agent MUST be
  able to tell when and how to use it.

- The readme's examples, interactivity, and outcomes MUST agree with the
  skill's instructions.

- The validator MUST exit without error.

## Step-by-step instructions

1. Locate the skill. If revising an existing skill, read the existing
   `SKILL.md`, readme, and bundled files. For a new skill, check the project's
   conventions and look for directories containing other skills. If the
   project has no convention, use `.agents/skills/` at the project root.

2. Before writing anything, apply the test under "Skill or script" below.
   If every step is procedural, stop and explain why the task calls for a
   script. If only some steps are procedural, plan to bundle them in a script.

3. Define the task, triggers, inputs, and expected result. Check similar
   skills for overlap and consult relevant tool documentation where needed.
   Decide whether the agent can finish without asking the user for input.

4. Draft or revise `<skills-dir>/<skill-name>/SKILL.md` using the
   [skill template](./assets/create-skill-template/skill-name/SKILL.md).
   Replace `skill-name` in paths and links. Remove author notes, unused
   sections, and sample files that the skill does not need.
   For a revision, review the whole workflow for consistency with the change.

5. Add only the scripts, references, and assets the skill needs. Check their
   names for collisions. Link each resource where the agent needs it or in
   the appropriate section at the end of the skill.

6. Write the sibling `README.md` using the
   [readme template](./assets/create-skill-template/skill-name/README.md).
   Give examples of requests a user could try. Explain what the agent might
   ask, what it will change, and which class of model suits the task.

7. Check for indexes such as manifests, readme tables, or navigation files.
   Add or update the skill in each relevant index. For each Mermaid workflow
   diagram in a readme or index, check the node markers and styles against
   the [diagram conventions](./references/create-skill-workflow-diagrams.md).
   When a skill changes mode, update every diagram that includes it.

8. Walk through a readme example from request to result. Check that the agent
   can resolve each input, follow each step, and verify the outcome. Remove
   repetition and fill in any missing decisions.

9. Run the validator. Set `author_dir` to the directory containing these
   instructions and `skill_dir` to the directory you just wrote or revised.

   ```sh
   "$author_dir/scripts/create-skill-validate.sh" "$skill_dir"
   ```

   Fix failures and rerun the validator. Review warnings. If `skills-ref` is
   installed, the script also runs `skills-ref validate`. Report any skipped
   checks along with the result.

## Rules

### Skill or script

- You MUST use a script when all three conditions hold.

  1. The task takes machine-readable inputs such as refs, files, configuration,
     or API responses. It requires no interpretation of user intent,
     conversation, or code.

  2. Each input has one correct output that a machine can verify.

  3. The script can handle every failure by printing an explanation and
     exiting with a nonzero status.

- You MUST use a skill when any step requires interpretation, such as
  inferring intent, choosing among valid options, writing for an audience,
  or judging what code means.

- For a mixed task, you MUST bundle the deterministic part in `scripts/` and
  keep only the steps that need interpretation in the skill. If the main
  output requires judgment, as with prose or a code fix, let the skill
  guide the work and call the script to gather facts. If the main goal is
  to change state, as with a tag or a merge, let the script run the workflow
  and pass the agent's decision to it as an argument.

- You SHOULD revisit this test if the skill dictates every command and the
  agent can only decide whether to stop, if every success criterion is a
  shell check, or if several skills repeat the same steps verbatim.

### Scope

- Changes MUST stay within the target skill directory and its existing
  indexes. Leave application code, build configuration, and dependencies
  untouched.

- Each skill MUST do one job. Its instructions MUST work independently and
  MUST NOT name or invoke other skills, even within a family of skills.
  Describe the next stage by purpose if readers need that context. A readme
  MAY link to related skills for human readers.

- New names MUST use kebab-case and SHOULD start with a verb. Prefer a single
  verb such as `deploy` or add a noun for clarity, as in `create-skill`.
  Revisions MUST preserve the existing name and directory.

- You MAY draw on similar skills for domain knowledge. You MUST adapt the
  method to the target project and write the instructions in your own words.

### Front matter

- Every `SKILL.md` MUST open with YAML front matter containing `name`,
  `description`, `compatibility`, and `license`. The name MUST match the
  directory. For new skills, the license SHOULD default to `CC0-1.0` unless
  the user specifies another license.

- The description MUST start with a sentence stating the task. The second
  sentence MUST begin with "Use" and give concrete triggers. A third sentence
  MAY exclude a likely false match.

  ```yaml
  description: >-
    Extract tables from PDF files. Use when the user asks to convert
    a PDF table to CSV. Skip scanned pages that require OCR.
  ```

- The `compatibility` field MUST start with `requires` and list the tools
  the instructions use. Choose from `Agent`, `Bash`, `Edit`, `Glob`, `Grep`,
  `Read`, `WebFetch`, `WebSearch`, and `Write`. Put shell commands in
  parentheses after `Bash`, as in `requires Read, Bash (git diff)`.

- Declare `Agent` only when the workflow depends on subagents. In that case,
  a step MUST say when to launch them, a rule MUST govern their use, and the
  readme MUST explain why the extra work is necessary.

### Structure and wording

- The body MUST start with a level 1 heading derived from the skill name.
  Replace hyphens with spaces and use sentence case. Preserve acronyms and
  conventional spelling. Follow the heading with one to three sentences
  telling the agent what to do.

- Both files MUST follow their templates' level 2 headings and section order.
  Omit optional sections that add no useful information. Use level 3 headings
  to group long sets of rules.

- `## Parameters` MUST start with the template preamble for the chosen mode.
  Give each input its own bullet, even for a single input. Use the form
  `- **Scope (REQUIRED)** — Description.` Explain how to resolve each input
  and give a default for each optional input.

- `## Success criteria` MUST follow the parameters. List distinct, observable
  outcomes, including deterministic checks where possible. Keep the output
  description here. Each criterion MUST add information beyond the rules.

- Include `## Step-by-step instructions` for a sequence of actions and
  `## Rules` for constraints that apply throughout. At least one of these
  sections MUST appear.

- Each rule and success criterion MUST include a requirement keyword.
  Steps SHOULD use direct commands without keywords. Explain conditions
  plainly, as in "Skip the fetch if there is no remote."

<!--
Distinguish between rules and success criteria. A rule constrains the work. For
example, "The review MUST leave the source files unchanged." A criterion
describes a result. For example, "The report MUST include a result for every
file in scope."
-->

- `## Edge cases` MAY cover unusual situations. Each bullet MUST follow
  the form "If …, then …" and include any further guidance for that case.
  Surprising facts an agent needs before acting MUST stay in `SKILL.md`.
  For example, state up front if a query includes deleted records by default.

- `## Examples` MAY show representative inputs and expected outputs.
  Use `## Assets` for static resources such as templates and `## References`
  for supporting material. Each entry MUST explain when to use the file.

- The readme MUST include `Interactivity`, `How to invoke`, `Outcomes`, and
  `Recommended models`. Any workflow diagram MUST use the shared markers and
  styles, and mark an agent step as interactive only if talking to the user is
  part of the job. Asking only where an artifact lives does not count.

- Prose SHOULD wrap at 80 characters. Keep links, code spans, emphasis, and
  table rows intact. Fold long YAML values with `>-`. In the skill body,
  reserve bold for parameter labels. Use one term for each concept.

### Projects and artifacts

- Each repository parameter MUST explain how to find its own checkout.
  Follow the target project example in the template. Repositories MUST
  already exist locally. If a named repository is missing, stop and tell
  the user. Never clone, download, or copy it. Fetching into an existing
  repository is allowed. Use the conversation and working directory to
  identify the project. Do not search for convention files to select it.

- A skill that creates worktrees or relies on a bare clone MUST require
  `<project>/.bare` with sibling worktrees such as `<project>/default`.
  Stop if the layout differs. Create new worktrees beside the existing ones.

- Inputs that can be inferred from a branch, such as a delivery pipeline,
  SHOULD be optional. Use the target branch first. If it cannot supply the
  value, try the branch checked out in the `default` worktree.

- Reusable skills MUST discover where the project keeps artifacts such as
  requirements, decisions, and audit reports. Resolve the project first.
  Then check the conversation, local conventions, manifests, and existing
  directories for the artifact location. Ask only if the skill is interactive.
  If a required location remains unknown, stop and report what is missing.

- An artifact store MUST be a local directory or repository. Follow its
  conventions for filenames, formats, templates, and lifecycle. A project
  skill MAY specify its own project's layout directly. It MUST still discover
  locations and services outside that project.

### Detail and supporting files

- `SKILL.md` MUST fit within 500 lines, including front matter and blank lines.
  Move detailed background into `references/`, reusable templates into
  `assets/`, and repeated operations into `scripts/`.

- Supporting files MUST use names unique to the skill. For a directory of
  related files, link the entry point and explain how to use the group.
  References in the skill's `## References` section MUST be local. Summarize
  essential external guidance in the bundle.

- Instructions SHOULD teach a reusable method. Give a default approach and
  explain when to depart from it. Specify exact commands and ordering when
  mistakes are costly. Explain the reason for non-obvious constraints.

- For dependent steps, you SHOULD provide a checklist. For batch or
  destructive operations, you SHOULD have the agent prepare and validate a
  plan before acting. Validation errors MUST identify what needs fixing.

## Edge cases

- If a new skill's name is already in use, then clarify whether the user wants
  to revise that skill or create a separate one before writing to the directory.

## Examples

A skill with no supporting files needs only two documents.

```plaintext
deploy/
├── SKILL.md
└── README.md
```

A skill that validates an API definition might also need a script and a guide.

```plaintext
validate-api/
├── SKILL.md
├── README.md
├── scripts/
│   └── validate-api-check.sh
└── references/
    └── validate-api-errors.md
```

## References

- [Requirement levels](./references/create-skill-requirements-levels.md) — Read
  this when assigning requirement levels to parameters, rules, and criteria.

- [Markdown conventions](./references/create-skill-markdown.md) — Read this
  before editing Markdown.

- [Diagram conventions](./references/create-skill-workflow-diagrams.md) — Read
  this when adding or editing Mermaid diagrams to explain to humans how agent
  skills fit into wider agentic workflows.

- [Interactivity](./references/create-skill-interactive.md) — Read this when
  choosing a runtime mode for an agent — interactive or non-interactive.

- [Resource names](./references/create-skill-collision-safety.md) — Read this
  before adding scripts, references, or assets.
