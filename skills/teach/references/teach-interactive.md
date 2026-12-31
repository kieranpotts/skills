# Interactivity

Choose the mode for the skill you are writing: interactive or non-interactive.
Declare the mode in the preamble to the skill's `## Parameters` section.

Walk through the parameters, steps, and edge cases. For each prompt, check
that the preamble permits it. For each missing input, check that the agent
has a default, a permitted question, or a reason to abort.

## Interactive

Choose this mode if the agent may ask about requirements, explore alternatives
with the user, or wait for a decision or approval. Specify when to ask, what
the user needs to decide, and which work must wait for the answer.

For example, an agent reviewing a design might ask which failure modes the
team is willing to accept before recommending a trade-off.

## Non-interactive

Choose this mode if the agent can do the work without asking the user to
resolve requirements or make decisions.

Give each optional input a default. If a required input is missing or ambiguous,
abort and report what's missing. Don't make an exception for asking where to
find an artifact or how to access it. If an action requires approval the agent
lacks, abort before that action.

### Status

A script may decide what to do next from the agent's response, so the first line
is always the status.

```plaintext
Status: complete
<the report>
```

```plaintext
Status: aborted
Reason: <what stopped the agent, and what would unblock it>
```

- `complete` means that the agent met every success criterion. The result can
  still be bad news, such as a failed test or a gap in the requirements. Say so
  in the skill if that applies.

- `aborted` means anything else.

- Use only these two words. A caller should treat any other first line as
  `aborted`.

- Don't return JSON as the whole response, because the status line would make it
  invalid. Save the JSON to a file, and give its path on the line after the
  status.
