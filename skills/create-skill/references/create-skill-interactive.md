# Interactivity

Choose a runtime mode for each agent skill before drafting its parameters. A
skill may be run either interactively or non-interactively.

- An **interactive** skill instructs the agent to prompt the user for
  decisions and answers. The skill should specify exactly what the agent is
  allowed to prompt for.

- A **non-interactive** skill instructs the agent to run unattended as best
  it can. Such skills define defaults for all optional inputs. If the agent
  cannot determine required inputs from the context or environment, the skill
  instructs the agent to stop with an error message as its output, rather than
  attempting to guess and move forward.

State the runtime mode in the preamble to the **Parameters** section, and also
in the readme's **Interactivity** section.

Check that all the steps and edge cases defined in the skill follow the
runtime policy correctly.
