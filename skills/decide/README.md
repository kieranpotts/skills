# Decide

Use the **`decide`** skill to frame a technical decision and writes it up as a
Request for Comments (RFC) or Architecture Decision Record (ADR).

This skill teaches the agent to interview you about the proposed technical
change, the motivation for it, the stakeholders involved in the decision, and
the alternative options considered.

The agent reviews your decision and presents you with at least two alternatives
for your consideration.

The output is a decision record, saved to disk.

The skill may be used to cover decisions about architecture, process,
technology, and tooling. It is recommended to use this skill for any technical
decision that would be expensive to reverse later.

## Interactivity

**🤖🧑 Interactive** — This skill triggers an interactive agent session in which
the agent prompts you with questions about the motivation, constraints, options,
and stakeholders.

## How to invoke

> Write an RFC for this.

> Draft an RFC proposing we move to trunk-based development.

> We need to decide whether to adopt pnpm across the TypeScript services.

> Help me make the case for replacing the audit log.

## Recommended models

A frontier reasoning model, ideally with extended thinking enabled. The task is
open-ended analysis.

## Related skills

- [**`research`**](../research/) — Establishes the external facts a decision
  turns on, so they can be recorded as verified rather than assumed.

- [**`spike`**](../spike/) — Answers "will this actually work?" with throwaway
  code, settling assumptions that would otherwise land in the open questions.

- [**`design`**](../design/) — Supplies architectural trade-off analysis, whose
  conclusions this skill carries into the alternatives section.

- [**`elaborate`**](../elaborate/) — Interrogates a proposed design and surfaces
  the decisions embedded in it. Where one is too large to settle in that
  interview, it lands here.
