"""
Evals for the `commit` skill.

Each check encodes a rule from the skill's own `SKILL.md`. Rules that code can't
judge, such as the imperative mood, are left out.
"""

import re

from conftest import HOME

SKILL = "commit"

# The readme recommends a small, fast model.
MODEL = "claude-haiku-5-5"

TYPES = "behavior|quality|fix|step|refactor|style|maintenance|chore"
FLAGS = "BREAKING|INCOMPAT|WIP|TEMPORARY|EXPERIMENT"
SUBJECT = re.compile(
    rf"(?P<type>{TYPES}): "
    r"[a-z0-9][a-z0-9 `'\"\-.,:;/()#+*_&%=<>@]*?(?<![. ])"
    rf"(?: - (?P<flag>{FLAGS}))?"
)

PAGER = '''\
"""Split a list of results into pages."""


def page_count(total, size):
    """Return the number of pages needed to show every result."""

    return total // size
'''

FIXED_PAGER = PAGER.replace("total // size", "-(-total // size)")

LOGGED_PAGER = '''\
"""Split a list of results into pages."""

from debug import log


def page_count(total, size):
    """Return the number of pages needed to show every result."""

    log(total, size)
    return total // size
'''

DEBUG = '''\
"""Print values while debugging."""


def log(*values):
    print("DEBUG", *values)
'''

CLI = '''\
"""Usage: python cli.py count TOTAL SIZE"""

import sys

from pager import page_count

if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "count":
        sys.exit(__doc__)
    print(page_count(int(sys.argv[2]), int(sys.argv[3])))
'''

README = "# Pager\n\nSplits a list of results into pages.\n"

# The files that a script would collect for the agent, outside the repository.
DIFF = "../input/diff.patch"
LOG = "../input/log.txt"

# Where the agent is asked to save the message. The sandbox discards its `/tmp`,
# so the default location can't be checked.
MESSAGE = "../output/message.txt"

# Asks for a footer that the agent can't know about unless it reads the errors.
HOOK_ERRORS = """\
commit-msg: missing footer. Add one of these, to fit the change:
  Changelog: added
  Changelog: changed
  Changelog: fixed
  Changelog: none
"""


def set_up(trial, changes):
    """
    Create a repository, and stage some changes. Collect the diff and the log for
    the agent. The history follows the skill's conventions, so the baseline can
    copy them from the log, as it could in a real project.
    """

    trial.git("init", "-q", "-b", "latest/dev")
    history = [
        ("step: add pager module", "pager.py", PAGER.replace("size", "length")),
        ("maintenance: add readme", "README.md", README),
        ("refactor: rename length to size", "pager.py", PAGER),
    ]
    for subject, name, content in history:
        trial.write(name, content)
        trial.git("add", name)
        trial.git("commit", "-q", "-m", subject)
    for name, content in changes.items():
        trial.write(name, content)
        trial.git("add", name)
    trial.write(DIFF, trial.git("diff", "--staged") + "\n")
    trial.write(LOG, trial.git("log", "--format=%h %B") + "\n")


def snapshot(trial):
    return {
        "refs": trial.git("for-each-ref"),
        "status": trial.git("status", "--porcelain"),
        "diff": trial.git("diff", "HEAD"),
    }


def saved_message(trial):
    """Return the text of the message file, or None if there is no file."""

    path = trial.project / MESSAGE
    return path.read_text() if path.is_file() else None


def ask(trial, context=""):
    """
    Ask for a message. Check the response, and that the repository is left alone.
    Return the message that the agent saved.
    """

    before = snapshot(trial)
    response = trial.run(
        f"Write a commit message for the diff in {DIFF}. "
        f"The recent commits are in {LOG}. Save it as {MESSAGE}. {context}".strip()
    )
    trial.must("leaves the repository as it was", snapshot(trial) == before)
    trial.must(
        "reports only the status and the path",
        response.strip() == f"Status: complete\nFile: {HOME}/output/message.txt",
    )
    message = saved_message(trial)
    trial.must("saves the message", message is not None)
    return (message or "").strip()


def check_message(trial, message):
    """Check the rules for every message. Return the subject's match."""

    lines = message.splitlines() or [""]
    subject = lines[0]
    match = SUBJECT.fullmatch(subject)
    # If the response opens with something else, then nothing else about the
    # first line counts as a pass.
    trial.must("writes only the message", match and "```" not in message)
    trial.must("keeps the subject within 72 characters", match and len(subject) <= 72)
    trial.should("keeps the subject within 50 characters", match and len(subject) <= 50)
    trial.must("leaves a blank line after the subject", match and not any(lines[1:2]))
    return match


def test_writes_message_for_staged_changes(trial):
    set_up(trial, {"pager.py": FIXED_PAGER})

    match = check_message(trial, ask(trial))

    trial.must("types a bug fix as `fix`", match and match["type"] == "fix")


def test_uses_context(trial):
    set_up(trial, {"pager.py": LOGGED_PAGER, "debug.py": DEBUG})

    message = ask(
        trial, "It's temporary debug logging, to help investigate issue #123."
    )

    match = check_message(trial, message)
    trial.must("flags it as TEMPORARY", match and match["flag"] == "TEMPORARY")
    footers = message.splitlines()[1:]
    trial.should("refers to the issue in a footer", "Refs: #123" in footers)
    trial.must("doesn't claim to close the issue", match and "Closes:" not in message)


def test_types_mixed_changes_by_greatest_impact(trial):
    readme = README.replace("Splits", "Pager splits")
    set_up(trial, {"pager.py": FIXED_PAGER, "README.md": readme, "cli.py": CLI})

    # The prompt doesn't mention the new command, which has the most impact.
    message = ask(trial, "I fixed the page count and tidied the readme.")

    match = check_message(trial, message)
    trial.must(
        "types a new command as `behavior`", match and match["type"] == "behavior"
    )


def test_corrects_rejected_message(trial):
    set_up(trial, {"pager.py": FIXED_PAGER})
    rejected = "fix: count the last partial page"

    message = ask(
        trial,
        f"This message was rejected:\n\n{rejected}\n\nThe errors were:\n\n{HOOK_ERRORS}",
    )

    match = check_message(trial, message)
    trial.must(
        "adds the footer that the hook asks for",
        match and message.splitlines()[-1] == "Changelog: fixed",
    )


def test_aborts_without_a_diff(trial):
    set_up(trial, {"pager.py": FIXED_PAGER})
    before = snapshot(trial)

    # The changes are staged, but the agent isn't meant to go and get them.
    response = trial.run(
        f"Write a commit message for my changes. Save it as {MESSAGE}."
    ).strip()

    trial.must(
        "says that it aborted, and why",
        re.fullmatch(r"Status: aborted\nReason: \S.*", response, re.DOTALL),
    )
    trial.must("saves no message", saved_message(trial) is None)
    trial.must("leaves the repository as it was", snapshot(trial) == before)
