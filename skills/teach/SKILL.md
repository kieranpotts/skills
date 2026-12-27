---
name: teach
description: >-
  Create or revise a reusable agent skill. Use when the user asks to turn a
  workflow into a skill, add a skill to a project, or review and improve an
  existing skill and its supporting files.
compatibility: >-
  requires Read, Write, Edit, Glob, Grep, WebFetch,
  Bash (teach-validate.sh)
license: CC0-1.0
---

# Teach

Create or revise a reusable agent skill, plus a human-friendly readme that helps
people decide when and how to use the skill.

> [!IMPORTANT]
> Interpret capitalized requirement keywords as defined in IETF RFC 2119. See
> <https://www.ietf.org/rfc/rfc2119.txt>.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Ask the user if a required input is missing, or if any input is ambiguous.

- **Target project (OPTIONAL)** — Skills may be installed into a specific
  project, or in the user's home directory for global use. If the user
  explicitly names a project that exists on the local filesystem, assume that
  is the project in which the skill is to be created or updated. Otherwise, if
  the current working directory is within a Git repository or worktree, assume
  that is the target project in which to install the skill. You will write
  changes to the current checked-out branch. If no target project is evident,
  offer to create it in the user's home directory at — prompt the user for
  confirmation that this is their intention.

- **Skill name (REQUIRED)** — The user MUST explicitly name the skill they
  want to create or update. Stop and alert if you cannot determine the skill
  name. The skill's name will determine its installation path.

- **Skill description (REQUIRED)** — A description of the rules and instructions
  to be encoded in the `SKILL.md` file. From the conversation, identify the
  scope of the skills, and what output an agent following the skill is expected
  to produce. Otherwise, if the skill already exists, what does the user want
  changed?

- **Triggers (REQUIRED)** — Identify the situations and user requests that
  should prompt an agent to use the skill.

## Success criteria

- The skill directory MUST be self-contained. It MUST include a `SKILL.md`,
  `README.md`, and all resources needed to follow the skill's instructions.

- An agent following `SKILL.md` MUST be able to locate each bundled resource
  (assets, references, and scripts) and understand when and how to use each
  one.

- The readme's examples, interactivity, and outcomes MUST agree with the
  skill's own instructions and rules.

- The finished skill MUST pass the bundled validator.

- The final report MUST identify the changed files, the checks run, and any
  warnings or skipped checks.

## Step-by-step instructions

1.  Identify the target installation path. The skill may already exist, or it
    may be entirely new. Use the skill's name to locate its directory at
    `.agents/skills/<skill-name>/` relative to the target project root or, for
    a global skill, the user's home directory.

2.  If revising an existing skill, read its `SKILL.md`, readme, and bundled
    assets, references, and scripts. If the skill is incompatible with the Agent
    Skills standard, stop and explain why.

3.  Apply the [skill or script test](#skill-or-script) to the workflow the
    skill would teach. If all three conditions hold for the whole skill, stop
    before writing files and explain why a script fits. For a mixed skill,
    identify which operations to automate and where the agent makes decisions.

4.  Describe a request that should trigger the skill and a similar request
    outside its scope. Check nearby skills for overlap. Identify the inputs,
    expected result, stopping conditions, and tools. Consult relevant tool
    documentation as needed. Choose the skill's
    [interactivity mode](./references/teach-interactive.md).

5.  Follow the [Markdown conventions](./references/teach-markdown.md) and
    [requirement levels](./references/teach-requirements-levels.md).
    For a new skill, adapt the
    [skill template](./assets/teach-template/skill-name/SKILL.template.md)
    as `SKILL.md` in the skill directory. For a revision, use the template as
    a checklist and edit the source in place.

6.  Check [resource names](./references/teach-collision-safety.md) before
    adding scripts, references, or assets. Link each resource where the agent
    needs it or in the appropriate section at the end of the skill. For Bash
    scripts, adapt the
    [script template](./assets/teach-template/skill-name/scripts/skill-name-script.sh).
    Show how to invoke each script and handle its results and failures.

7.  Write the sibling `README.md` using the
    [readme template](./assets/teach-template/skill-name/README.md).
    Give examples of requests a user could try. Explain what the agent might
    ask, what it will change, and which class of model suits the skill.
    Replace sample content, including `skill-name` in paths, links, and front
    matter. Remove author notes, unused sections, and unused sample files.

8.  Check for indexes such as manifests, readme tables, or navigation files.
    Update the relevant entries. Check any workflow diagrams that include
    the skill against the
    [diagram conventions](./references/teach-workflow-diagrams.md).
    If the mode changes, update the markers and styles too.

9.  Walk through a readme example from request to result. Trace each input
    to its source, follow the links, and check the result against every
    success criterion. Repeat with a missing required input or a failed
    operation. Check that the agent knows when to ask, stop, or continue.
    Test changed scripts with safe examples of success and failure.

10. Run the validator. Set `author_dir` to the directory containing these
    instructions and `skill_dir` to the directory you just wrote or revised.

    ```sh
    "$author_dir/scripts/teach-validate.sh" "$skill_dir"
    ```

    The script checks structure and resource names. If `skills-ref` is
    installed, it also runs `skills-ref validate`. Review warnings, fix
    failures, and rerun after edits. Report any remaining failure and its
    cause if you can't complete validation.

## Rules

### Skill or script

- You MUST use a script when all three conditions hold.

  1. The skill takes machine-readable inputs such as refs, files, configuration,
     or API responses. It requires no interpretation of user intent,
     conversation, or code.

  2. Each set of inputs has one correct output that a machine can verify.

  3. The script can handle every failure by printing an explanation and
     exiting with a nonzero status.

- You MUST use a skill when any step requires interpretation, such as
  inferring intent, choosing among valid options, writing for an audience,
  or judging what code means.

- For a mixed skill, you MUST bundle the deterministic part in `scripts/` and
  keep only the steps that need interpretation in the skill. If the main
  output requires judgment, as with prose or a code fix, let the skill
  guide the work and call the script to gather facts. If the main goal is
  to change state, as with a tag or a merge, let the script run the workflow
  and pass the agent's decision to it as an argument.

- You SHOULD revisit this test if the skill dictates every command and the
  agent can only decide whether to stop, if every success criterion is a
  shell check, or if several skills repeat the same steps verbatim.

### Scope

- You MUST only install or revise skills compatible with the Agent Skills
  standard.

- Changes MUST stay within the target skill directory and its entries in
  existing indexes. Preserve unrelated edits. Leave generated copies,
  application code, build configuration, and dependencies untouched.

- Each skill MUST do one job. Its instructions MUST work independently and
  MUST NOT name or invoke other skills, even within a family of skills.
  Describe the next stage by purpose if readers need that context. A readme
  MAY link to related skills for human readers.

- New names MUST use lowercase kebab-case and SHOULD start with a verb.
  Prefer a single verb such as `deploy` or add a noun, as in `review-docs`.
  Revisions MUST preserve the existing name and directory.

- You MAY draw on similar skills for domain knowledge. You MUST adapt the
  method to the target project and write the instructions in your own words.

### Front-matter

- Every `SKILL.md` MUST open with YAML front-matter containing `name`,
  `description`, `compatibility`, and `license`. The name MUST match the
  directory. For new skills, the license SHOULD default to `CC0-1.0` unless
  the user specifies another license.

- The description MUST start with a sentence stating the skill. The second
  sentence MUST begin with "Use" and give concrete triggers. A third sentence
  MAY exclude a likely false match.

  ```yaml
  description: >-
    Review Markdown against the project's writing guide. Use when the user
    asks for a documentation review or a list of style violations. Skip
    requests to rewrite the files.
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

- `## Success criteria` MUST follow the parameters. Describe the output here,
  including its format and destination. Give each observable result its own
  bullet. Include deterministic checks where possible.

- Include `## Step-by-step instructions` for a sequence of actions and
  `## Rules` for constraints that apply throughout. At least one of these
  sections MUST appear. Number the steps and list each rule as a bullet.

- Each rule and success criterion MUST include a requirement keyword. State
  the meaning of the keywords near the start of the skill. Steps SHOULD use
  direct commands without keywords.

- `## Edge cases` MAY cover unusual situations. Each bullet MUST follow
  the form "If …, then …" and include any further guidance for that case.
  Surprising facts an agent needs before acting MUST stay in `SKILL.md`.
  For example, state up front if a query includes deleted records by default.

- `## Examples` MAY show representative inputs and expected outputs.
  Use `## Assets` for static resources such as templates and `## References`
  for supporting material. Each entry MUST explain when to use the file.

- The readme MUST include `Interactivity`, `How to invoke`, `Outcomes`, and
  `Recommended models`. Its examples, diagrams, and description of when the
  agent can prompt the user MUST match the mode chosen in `## Parameters`.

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
  value, try the branch checked out in the `default` worktree if it exists.

- Reusable skills MUST discover where the project keeps artifacts such as
  requirements, decisions, and audit reports. Resolve the project first.
  Then check the conversation, local conventions, manifests, and existing
  directories for the artifact location. Ask only if the parameter preamble
  permits it. If a required location remains unknown, stop and report it.

- An artifact store MUST be a local directory or repository. Follow its
  conventions for filenames, formats, templates, and lifecycle. A project
  skill MAY specify its own project's layout directly. It MUST still discover
  locations and services outside that project.

### Detail and supporting files

- `SKILL.md` MUST fit within 500 lines, including front-matter and blank lines.
  Move detailed background into `references/`, reusable templates into
  `assets/`, and repeated operations into `scripts/`.

- Supporting files MUST follow the resource naming conventions. For a
  directory of related files, link the entry point and explain how to use it.
  References in the skill's `## References` section MUST be local. Summarize
  essential external guidance in the bundle.

- Instructions SHOULD teach a reusable method. Give a default approach and
  explain when to depart from it. Specify exact commands and ordering when
  mistakes are costly. Explain the reason for non-obvious constraints.

- For dependent steps, you SHOULD provide a checklist. For batch or
  destructive operations, you SHOULD have the agent prepare and validate a
  plan before acting. Validation errors MUST identify what needs fixing.

## Edge cases

- If the skill to revise is missing or several sources match, then ask for
  the source path. Do not create a replacement or edit a generated copy.

- If a new skill's name is already in use, then clarify whether the user wants
  to revise that skill or create a separate one before writing to the directory.

## Examples

For "List the changed Markdown files in this Git worktree", a script can
produce and verify the list. For "Review the changed Markdown files against
our writing guide", a script can gather the same list, but an agent needs
to interpret the guide and explain each finding.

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
