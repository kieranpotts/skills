# Resolve

Use the **`resolve`** skill to act on one review comment. Give the agent a file,
a line number or range, and the comment.

The agent changes the code in your local codebase, adds a test if the comment is
about incorrect behavior, and runs the tests that cover the change. It then
reports what it did, or why it couldn't resolve the comment.

The agent doesn't need Git, network access, or a code review system. It doesn't
fetch comments, reply to them, or commit anything. The comment can come from
anywhere, such as a pull request, another agent, or your own notes.

## Interactivity

**🤖 Non-interactive** — The agent never asks questions. If the comment is
ambiguous, or the code it describes is gone, the agent reports `aborted` with
the reason, and leaves your files as it found them.

## Output

**🔧 In place** — The agent edits the code in your working tree, and leaves the
changes uncommitted. Its response says what it changed and how it checked it.

## How to invoke

> Resolve this comment on src/orders.ts:42. "This accepts negative amounts.
> Return a 400 instead."

> Address this feedback on lines 10-20 of auth.py. The retry loop needs jitter.

The agent treats every comment as work to do. It doesn't question whether the
comment is right, so send it only the comments you want implemented.

Start with a clean working tree, because the agent doesn't check for uncommitted
changes. Send one comment at a time, and commit each change before you send the
next one. If two comments conflict, settle the conflict first, because the agent
sees only one of them.

If the agent can't run commands, it still makes the change, but reports that it
didn't run the tests. Run them yourself.

## Recommended models

A mid-tier coding model works well for most comments. Choose a stronger model
for a change that affects code in several files.

## Suggested workflows

The
[resolve pipeline](https://github.com/kieranpotts/skills/tree/latest/dev/pipeline/resolve)
has a script that lists the open review threads on a GitHub pull request, and
replies to and closes them afterwards. It isn't installed with the skill.

```mermaid
flowchart LR
  %% Node labels and classes.
  collect["⚙️<br/>Collect comments"]:::scripted
  curate["🧑<br/>Select comments to address"]:::anthropic
  resolve["🤖<br/>resolve"]:::agentic
  commit["⚙️<br/>Test, commit, and push"]:::scripted
  close["⚙️<br/>Reply and close thread"]:::scripted
  human["🧑<br/>Settle the comment"]:::anthropic

  %% Main workflow sequence.
  collect ==> curate
  curate == each comment ==> resolve
  resolve == resolved ==> commit
  commit ==> close
  resolve -- blocked --> human

  %% Class definitions.
  classDef agentic fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px
  classDef scripted fill:#e2e3e5,stroke:#4b5157,color:#383d41,stroke-width:1px
  classDef interactive fill:#cce5ff,stroke:#004085,color:#004085,stroke-width:2px,stroke-dasharray:6 3
  classDef anthropic fill:#d4edda,stroke:#155724,color:#155724,stroke-width:2px,stroke-dasharray:6 3
```

## Related skills

- [**`review`**](../review/) — Review a diff and return findings. Each finding
  that has a location can become a comment for the **`resolve`** skill.
