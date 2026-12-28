"""
Shared fixtures: throwaway Git repositories for testing the bundled scripts.
"""

import os
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent

CHANGELOG = """\
# Changelog

## [Unreleased]

- Something new.

## [1.0.0] - 2026-01-01

- First release.
"""


@pytest.fixture(autouse=True)
def isolated_git(monkeypatch, tmp_path):
    """Keep the developer's Git configuration and environment out of the tests."""

    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)

    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Never discover a repository above the test's own directory.
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")


class Worktree:
    """A directory with a Git worktree in it, and shorthand for driving it."""

    def __init__(self, path):
        self.path = Path(path)

    def git(self, *args):
        result = subprocess.run(
            ["git", *args], cwd=self.path, capture_output=True, text=True
        )
        assert result.returncode == 0, f"git {args}: {result.stderr}"
        return result.stdout.strip()

    def write(self, name, content):
        (self.path / name).write_text(content)

    def commit(self, subject, body=None):
        """Make an empty commit. The scripts read messages, not diffs."""

        message = subject if body is None else f"{subject}\n\n{body}"
        self.git("commit", "--allow-empty", "-m", message)

    def commit_changelog(self, content=CHANGELOG):
        self.write("CHANGELOG.md", content)
        self.git("add", "CHANGELOG.md")
        self.git("commit", "-m", "chore: write changelog")

    def release(self, version):
        """Make a release commit and tag it."""

        self.commit(f"version: {version}")
        self.git("tag", f"v{version}")


@pytest.fixture
def make_repo(tmp_path):
    """Return a factory for plain repositories, holding a committed changelog."""

    def make(branch="latest/dev", name="repo", changelog=CHANGELOG):
        path = tmp_path / name
        path.mkdir()
        repo = Worktree(path)
        repo.git("init", "-q", "-b", branch)
        repo.commit_changelog(changelog)
        return repo

    return make


@pytest.fixture
def make_bare_layout(tmp_path):
    """
    Return a factory for bare-clone layouts: `<project>/.bare`, with worktrees
    as its siblings. `default` has `default_branch` checked out.
    """

    def make(source, default_branch):
        project = tmp_path / "project"
        project.mkdir()
        root = Worktree(project)
        root.git("clone", "-q", "--bare", str(source.path), ".bare")
        root.write(".git", "gitdir: ./.bare\n")
        root.git("worktree", "add", "-q", "default", default_branch)
        return Worktree(project / "default")

    return make
