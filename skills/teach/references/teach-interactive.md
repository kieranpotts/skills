# Interactivity

Choose the mode for the skill you are writing. A conversation with the author
can produce a skill that runs unattended.

Use the matching preamble from the
[skill template](../assets/teach-template/skill-name/SKILL.template.md).
Describe the same policy in the readme's `Interactivity` section and use the
corresponding [diagram marker](./teach-workflow-diagrams.md).

## Interactive

Choose this mode if the agent may ask about requirements, explore alternatives
with the user, or wait for a decision or approval. Specify when to ask, what
the user needs to decide, and which work must wait for the answer.

For example, an agent reviewing a design might ask which failure modes the
team is willing to accept before recommending a trade-off.

## Non-interactive

Choose this mode if the agent can do the work without asking the user to
resolve requirements or make decisions. Give each optional input a default.
If a required input is missing or ambiguous, stop and report what's missing.
If an action requires approval the agent lacks, stop before that action.

Some skills allow one exception. After checking the conversation and local
environment, the agent may ask where an artifact lives or how to access it.
Use the template's explicit exception only when the workflow allows this.
Mention it in the readme. Omit it for fully unattended runs.

For example, the exception allows the agent to ask where the approved design
is stored. Asking which design to approve would make the skill interactive.

## Check the choice

Walk through the parameters, steps, and edge cases. For each prompt, check
that the preamble permits it. For each missing input, check that the agent
has a default, a permitted question, or a reason to stop.
