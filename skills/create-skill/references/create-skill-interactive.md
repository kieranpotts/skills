# Interactivity

Choose a runtime mode for each agent skill before drafting its parameters. A
skill can run interactively or non-interactively.

- An **interactive** skill instructs the agent to prompt the user for
  decisions and answers. Specify exactly what the agent may ask.

- A **non-interactive** skill instructs the agent to run unattended as best
  it can. Such skills define defaults for all optional inputs. If the agent
  cannot determine a required input from the context or environment, instruct
  it to stop and report the error. It should never guess.

State the runtime mode in the preamble to the **Parameters** section, and also
in the readme's **Interactivity** section.

Check that every step and edge case follows the chosen runtime policy.
