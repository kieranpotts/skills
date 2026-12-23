# Interactivity

Choose a mode before drafting the parameters. State it in the preamble to
`## Parameters` and in the README's `## Interactivity` section. Check that
the steps and edge cases follow the same policy.

- An interactive skill can pause for an answer. Choose this mode for an
  interview or when the user may need to clarify the scope. Explain which
  questions the agent may ask, even if most runs need no input.

- A non-interactive skill runs unattended, for example in continuous
  integration. Supply defaults for optional inputs. If a required input is
  missing, stop and report what is missing.

## When an action needs confirmation

If the project requires approval and the user hasn't given it, leave the
action pending. An interactive skill can ask for approval before proceeding.

A non-interactive skill must leave the protected state unchanged. Describe
the proposed action, the approval it needs, and any work that depends on it.
Continue only with independent work. If the action is necessary for success,
report the run as incomplete.

For example, if deleting a file needs confirmation, list the file and explain
why it appears obsolete. Leave it in place, even in an uncommitted worktree.
