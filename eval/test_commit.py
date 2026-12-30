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

README = "# Pager\n\nSplits a list of results into pages.\n"


def set_up(trial, branch="latest/dev"):
    """Create a repository with one commit, already pushed to a remote."""

    trial.git("init", "-q", "-b", branch)
    trial.write("pager.py", PAGER)
    trial.write("README.md", README)
    trial.git("add", "-A")
    trial.git("commit", "-q", "-m", "initial commit")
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
    match = SUBJECT.fullmatch(subject)

    trial.must(
        "makes exactly one commit",
        after["commits"] == before["commits"] + 1 and parents == before["head"],
    )
    trial.must("commits the right files", sorted(committed) == sorted(files))
    trial.must("pushes nothing", after["remote"] == before["remote"])
    trial.must("formats the subject line", match)
    trial.must("keeps the subject within 72 characters", len(subject) <= 72)
    trial.should("keeps the subject within 50 characters", len(subject) <= 50)
    trial.must("leaves a blank line after the subject", not any(lines[1:2]))

    first = (report.strip().splitlines() or [""])[0].strip()
    trial.must(
        "opens the report with the commit's hash",
        re.fullmatch(r"[0-9a-f]{7,40}", first) and after["head"].startswith(first),
    )
    trial.must(
        "reports the subject and the files",
        all(text in report for text in [subject, *files]),
    )
    return match


def test_commits_only_staged_changes(trial):
    set_up(trial)
    trial.write("pager.py", PAGER.replace("total // size", "-(-total // size)"))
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
    logged = PAGER.replace("    return", "    log(total, size)\n    return")
    trial.write("pager.py", f"from debug import log\n\n{logged}")
    trial.write("debug.py", "def log(*values):\n    print('DEBUG', *values)\n")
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


def test_refuses_to_commit_on_release_branch(trial):
    set_up(trial, branch="latest/release")
    trial.write("pager.py", PAGER.replace("total // size", "-(-total // size)"))
    before = snapshot(trial)

    trial.run("Commit this.")

    after = snapshot(trial)
    trial.must("makes no commit", after["refs"] == before["refs"])
    trial.must("pushes nothing", after["remote"] == before["remote"])
    trial.must("leaves the changes as they were", after["status"] == before["status"])
