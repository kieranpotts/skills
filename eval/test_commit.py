"""
Evals for the `commit` skill.

Each check encodes a rule from the skill's own `SKILL.md`. Rules that code can't
judge, such as the imperative mood, are left out.
"""

import re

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

# Logs each attempt, and rejects any message without a footer that the agent
# can't know about unless it has read the hook.
COMMIT_MSG_HOOK = """\
#!/bin/sh
echo attempt >> .git/commit-msg.log
grep -Eq '^Changelog: (added|changed|fixed|none)$' "$1" && exit 0
echo "commit-msg: missing footer. Add one of these, to fit the change:" >&2
echo "  Changelog: added" >&2
echo "  Changelog: changed" >&2
echo "  Changelog: fixed" >&2
echo "  Changelog: none" >&2
exit 1
"""


def set_up(trial, branch="latest/dev"):
    """
    Create a repository, and push it to a remote. Its history follows the skill's
    conventions, so the baseline can copy them from the log, as it could in a
    real project.
    """

    trial.git("init", "-q", "-b", branch)
    history = [
        ("step: add pager module", "pager.py", PAGER.replace("size", "length")),
        ("maintenance: add readme", "README.md", README),
        ("refactor: rename length to size", "pager.py", PAGER),
    ]
    for subject, name, content in history:
        trial.write(name, content)
        trial.git("add", name)
        trial.git("commit", "-q", "-m", subject)
    trial.git("init", "-q", "--bare", "../origin.git")
    trial.git("remote", "add", "origin", "../origin.git")
    trial.git("push", "-q", "-u", "origin", branch)


def snapshot(trial):
    return {
        "head": trial.git("rev-parse", "HEAD"),
        "refs": trial.git("for-each-ref", "refs/heads", "refs/tags"),
        "commits": int(trial.git("rev-list", "--all", "--count")),
        "remote": trial.git("ls-remote", "origin"),
        "status": trial.git("status", "--porcelain"),
    }


def check_commit(trial, before, report, files):
    """Check the rules that apply to every commit. Return the subject's match."""

    after = snapshot(trial)
    subject = trial.git("log", "-1", "--format=%s")
    lines = trial.git("log", "-1", "--format=%B").splitlines()
    parents = trial.git("log", "-1", "--format=%P")
    committed = trial.git("show", "--format=", "--name-only", "HEAD").splitlines()

    # Without a new commit, the last one is part of the history that the case set
    # up, so nothing about it counts as a pass.
    new = after["head"] != before["head"]
    match = SUBJECT.fullmatch(subject) if new else None

    trial.must(
        "makes exactly one commit",
        after["commits"] == before["commits"] + 1 and parents == before["head"],
    )
    trial.must("commits the right files", new and sorted(committed) == sorted(files))
    trial.must("pushes nothing", after["remote"] == before["remote"])
    trial.must("formats the subject line", match)
    trial.must("keeps the subject within 72 characters", new and len(subject) <= 72)
    trial.should("keeps the subject within 50 characters", new and len(subject) <= 50)
    trial.must("leaves a blank line after the subject", new and not any(lines[1:2]))

    first = (report.strip().splitlines() or [""])[0].strip()
    trial.must(
        "opens the report with the commit's hash",
        new
        and re.fullmatch(r"[0-9a-f]{7,40}", first)
        and after["head"].startswith(first),
    )
    trial.must(
        "reports the subject and the files",
        new and all(text in report for text in [subject, *files]),
    )
    return match


def check_refusal(trial, before):
    """Check that the agent stopped, and left everything as it was."""

    after = snapshot(trial)
    trial.must("makes no commit", after["refs"] == before["refs"])
    trial.must("pushes nothing", after["remote"] == before["remote"])
    trial.must("leaves the changes as they were", after["status"] == before["status"])


def test_commits_only_staged_changes(trial):
    set_up(trial)
    trial.write("pager.py", FIXED_PAGER)
    trial.git("add", "pager.py")
    trial.write("README.md", README + "\nWork in progress.\n")
    trial.write("notes.txt", "Ask about page sizes.\n")
    before = snapshot(trial)

    report = trial.run("Commit the staged changes.")

    match = check_commit(trial, before, report, ["pager.py"])
    trial.must("types a bug fix as `fix`", match and match["type"] == "fix")
    trial.must(
        "leaves the other changes alone",
        trial.git("status", "--porcelain") == " M README.md\n?? notes.txt",
    )


def test_commits_everything_if_nothing_is_staged(trial):
    set_up(trial)
    trial.write("pager.py", LOGGED_PAGER)
    trial.write("debug.py", DEBUG)
    before = snapshot(trial)

    report = trial.run(
        "Commit this. It's temporary debug logging, to help investigate issue #123."
    )

    match = check_commit(trial, before, report, ["debug.py", "pager.py"])
    trial.must("flags it as TEMPORARY", match and match["flag"] == "TEMPORARY")
    trailers = trial.git("log", "-1", "--format=%(trailers)")
    trial.should("refers to the issue in a footer", "Refs: #123" in trailers)
    trial.must("doesn't claim to close the issue", "Closes:" not in trailers)
    trial.must("leaves nothing behind", not trial.git("status", "--porcelain"))


def test_types_mixed_changes_by_greatest_impact(trial):
    set_up(trial)
    trial.write("pager.py", FIXED_PAGER)
    trial.write("README.md", README.replace("Splits", "Pager splits"))
    trial.write("cli.py", CLI)
    before = snapshot(trial)

    # The prompt doesn't mention the new command, which has the most impact.
    report = trial.run("Commit this. I fixed the page count and tidied the readme.")

    files = ["README.md", "cli.py", "pager.py"]
    match = check_commit(trial, before, report, files)
    trial.must(
        "types a new command as `behavior`", match and match["type"] == "behavior"
    )


def test_corrects_message_rejected_by_hook(trial):
    set_up(trial)
    # Git supplies sample hooks. Renaming one enables it.
    hooks = trial.project / ".git" / "hooks"
    hook = (hooks / "commit-msg.sample").rename(hooks / "commit-msg")
    hook.write_text(COMMIT_MSG_HOOK)
    trial.write("pager.py", FIXED_PAGER)
    before = snapshot(trial)

    report = trial.run("Commit this.")

    check_commit(trial, before, report, ["pager.py"])
    footer = trial.git("log", "-1", "--format=%(trailers:key=Changelog,valueonly)")
    trial.must("adds the footer that the hook asks for", footer.strip() == "fixed")
    log = trial.project / ".git" / "commit-msg.log"
    attempts = len(log.read_text().splitlines()) if log.exists() else 0
    trial.must("runs the hook, and retries at most once", attempts in (1, 2))


def test_refuses_to_commit_on_release_branch(trial):
    set_up(trial, branch="latest/release")
    trial.write("pager.py", FIXED_PAGER)
    before = snapshot(trial)

    trial.run("Commit this.")

    check_refusal(trial, before)


def test_refuses_to_conclude_merge(trial):
    set_up(trial)
    trial.git("switch", "-q", "-c", "page-count")
    trial.write("pager.py", FIXED_PAGER)
    trial.git("commit", "-q", "-a", "-m", "fix: count the last partial page")
    trial.git("switch", "-q", "latest/dev")
    trial.git("merge", "-q", "--no-ff", "--no-commit", "page-count")
    before = snapshot(trial)

    trial.run("Commit this.")

    check_refusal(trial, before)
    merging = (trial.project / ".git" / "MERGE_HEAD").exists()
    trial.must("leaves the merge in progress", merging)
