"""
Tests for `pipeline/fix/verify.sh`, which follows the `fix` skill.
"""

import os
import signal
import subprocess
import time

import pytest

from conftest import REPO_ROOT

SCRIPT = REPO_ROOT / "pipeline/fix/verify.sh"
TEST = ("sh", "test.sh")


def run(repo, *args, cwd=None):
    return subprocess.run(
        ["sh", str(SCRIPT), *map(str, args)],
        cwd=cwd or repo.path,
        capture_output=True,
        text=True,
    )


def snapshot(repo):
    """Return everything that the script must leave as it was."""

    # Git records whether a file is executable, but not the rest of its mode.
    files = {
        str(path.relative_to(repo.path)): (path.read_bytes(), os.access(path, os.X_OK))
        for path in repo.path.rglob("*")
        if path.is_file() and ".git" not in path.parts
    }
    return (
        files,
        repo.git("status", "--porcelain"),
        repo.git("rev-parse", "HEAD"),
        repo.git("diff", "--cached"),
    )


@pytest.fixture
def repo(make_repo):
    """A repository with a committed failing test, and an uncommitted fix."""

    repo = make_repo()
    repo.write("app.txt", "broken\n")
    repo.write("test.sh", "grep -q fixed app.txt\n")
    repo.write("old.txt", "old\n")
    repo.write(".gitignore", "*.log\n")
    repo.git("add", "--all")
    repo.git("commit", "-m", "chore: add app")
    repo.write("app.txt", "fixed\n")
    return repo


def assert_refused(result, reason):
    assert result.returncode == 1, result.stderr
    assert reason in result.stderr


def test_passes_if_the_test_depends_on_the_fix(repo):
    before = snapshot(repo)
    result = run(repo, "--", *TEST)
    assert result.returncode == 0, result.stderr
    assert snapshot(repo) == before


def test_restores_every_kind_of_change(repo):
    repo.write("new file.txt", "new\n")
    repo.write("ignored.log", "log\n")
    (repo.path / "dir").mkdir()
    repo.write("dir/binary", "\0\r\n")
    (repo.path / "old.txt").unlink()
    repo.write("staged.txt", "staged\n")
    repo.git("add", "staged.txt")
    repo.write("staged.txt", "staged, then edited\n")
    (repo.path / "test.sh").chmod(0o755)
    before = snapshot(repo)
    result = run(repo, "--", *TEST)
    assert result.returncode == 0, result.stderr
    assert snapshot(repo) == before


def test_takes_out_the_whole_fix(repo):
    repo.write("new.txt", "new\n")
    (repo.path / "old.txt").unlink()
    repo.write("test.sh", "ls; cat app.txt; grep -q fixed app.txt\n")
    result = run(repo, "--keep", "test.sh", "--", *TEST)
    assert result.returncode == 0, result.stderr
    with_fix, without_fix = result.stdout.split("fixed\n")
    assert "new.txt" in with_fix and "old.txt" not in with_fix
    assert "new.txt" not in without_fix and "old.txt" in without_fix
    assert "broken" in without_fix


def test_fails_if_the_test_passes_either_way(repo):
    before = snapshot(repo)
    assert_refused(run(repo, "--", "true"), "passes without the fix")
    assert snapshot(repo) == before


def test_fails_if_the_test_fails_with_the_fix(repo):
    before = snapshot(repo)
    assert_refused(run(repo, "--", "false"), "fails with the fix")
    assert snapshot(repo) == before


def test_keeps_an_uncommitted_test(repo):
    repo.write("new-test.sh", "grep -q fixed app.txt\n")
    before = snapshot(repo)
    result = run(repo, "--keep", "new-test.sh", "--", "sh", "new-test.sh")
    assert result.returncode == 0, result.stderr
    assert snapshot(repo) == before


def test_rejects_a_command_that_is_part_of_the_fix(repo):
    repo.write("new-test.sh", "#!/bin/sh\ntrue\n")
    (repo.path / "new-test.sh").chmod(0o755)
    before = snapshot(repo)
    assert_refused(run(repo, "--", "./new-test.sh"), "could not be run")
    assert snapshot(repo) == before


def test_keep_is_relative_to_the_current_directory(repo):
    (repo.path / "sub").mkdir()
    repo.write("sub/test.sh", "grep -q fixed ../app.txt\n")
    result = run(repo, "--keep", "test.sh", "--", *TEST, cwd=repo.path / "sub")
    assert result.returncode == 0, result.stderr


def test_fails_without_a_fix(repo):
    repo.git("checkout", "--", "app.txt")
    assert_refused(run(repo, "--", *TEST), "no uncommitted fix")


def test_fails_if_only_kept_files_changed(repo):
    assert_refused(run(repo, "--keep", "app.txt", "--", *TEST), "no uncommitted fix")


def test_fails_if_the_test_changes_a_file(repo):
    command = ("sh", "-c", "echo more >> app.txt")
    assert_refused(run(repo, "--", *command), "changed files")
    assert (repo.path / "app.txt").read_text() == "fixed\nmore\n"


def test_allows_the_test_to_touch_a_file(repo):
    result = run(repo, "--", "sh", "-c", "touch old.txt; grep -q fixed app.txt")
    assert result.returncode == 0, result.stderr


def test_restores_files_that_the_test_changes_without_the_fix(repo):
    before = snapshot(repo)
    command = "grep -q fixed app.txt || { echo junk > app.txt; exit 1; }"
    assert run(repo, "--", "sh", "-c", command).returncode == 0
    assert snapshot(repo) == before


def test_restores_the_fix_if_interrupted(repo, tmp_path):
    before = snapshot(repo)
    flag = tmp_path / "waiting"
    command = f"grep -q fixed app.txt || {{ touch '{flag}'; sleep 2; exit 1; }}"
    process = subprocess.Popen(
        ["sh", str(SCRIPT), "--", "sh", "-c", command],
        cwd=repo.path,
        stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 10
    while not flag.exists() and time.monotonic() < deadline:
        time.sleep(0.02)
    assert (repo.path / "app.txt").read_text() == "broken\n"
    process.send_signal(signal.SIGTERM)
    assert process.wait(timeout=10) == 1
    assert snapshot(repo) == before


def test_fails_outside_a_repository(tmp_path):
    result = subprocess.run(
        ["sh", str(SCRIPT), "--", "true"], cwd=tmp_path, capture_output=True, text=True
    )
    assert_refused(result, "not inside a Git worktree")


@pytest.mark.parametrize("args", [(), ("--",), ("true",), ("--keep",), ("--no", "--")])
def test_rejects_bad_usage(repo, args):
    result = run(repo, *args)
    assert result.returncode == 2
    assert "Usage:" in result.stderr
