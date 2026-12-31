# Diagnose

Use the **`diagnose`** skill to find the cause of a bug or performance
regression.

The agent reproduces the problem before proposing possible causes. It then
tests each explanation against the evidence until it can show what went wrong
and why.

## Interactivity

**🤖 Non-interactive** — If the agent can't establish a reliable way to
reproduce and check the failure, it aborts and explains what's missing. It also
aborts if it can't find where the project records diagnoses.

The agent's response starts with `Status: complete` or `Status: aborted`.

## Output

**📚 Store** — The agent writes the diagnosis to the place where the project
records them, with the cause and a suggested fix.

It also adds a failing regression test to the codebase, where possible.
Otherwise, the diagnosis explains how to verify the fix. The agent leaves its
changes uncommitted.

## How to invoke

> Diagnose this.

> Debug this failure.

> Something is broken / throwing / failing — find out why.

> This got slower — find out why.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes.

> [!TIP]
> If something used to work, a script can find the commit that broke it, with no
> agent involved. Write a command that exits with 0 if the behavior is correct
> and 1 if it isn't, then let Git search the history. For example, if `v1.4.0`
> was the last good version:
>
> ```sh
> git bisect start HEAD v1.4.0
> git bisect run /tmp/check.sh
> git bisect reset
> ```
>
> Keep the check outside the repository, because Git checks out a different
> commit for each run. Give the commit that it finds to the agent along with the
> bug report. The commit shows where the bug appeared, but not always why.

## Recommended models

Choose a strong reasoning model that can rank competing explanations and design
tests to rule them out.

## Suggested workflows

Use this for a reported failure whose cause is unclear. Once the agent has
established the cause, pass the diagnosis to **`fix`**.

```mermaid
flowchart LR
  %% Node labels and classes.
  triage["🤖<br/>triage"]:::agentic
  diagnose["🤖<br/>diagnose"]:::agentic
  fix["🤖<br/>fix"]:::agentic

  %% Main workflow sequence.
  triage == unexplained failure ==> diagnose
  diagnose == cause confirmed ==> fix

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`triage`**](../triage/) — Use this skill to check a bug report against the
  code, and decide what to do with it, before anyone spends time on it.

- [**`fix`**](../fix/) — Use this skill to apply a remedy, once the
  **`diagnose`** step has confirmed the cause.
