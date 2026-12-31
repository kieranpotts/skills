"""
Tests for the scripts in `pipeline/commit/`, which surround the `commit` skill.
"""

import json
import re
import subprocess
import sys

import pytest

from conftest import REPO_ROOT

PIPELINE = REPO_ROOT / "pipeline/commit"
SKILL = REPO_ROOT / "skills/commit/SKILL.md"


class Pipeline:
    def __init__(self, repo, out):
        self.repo, self.out = repo, out

    def run(self, script, *args, stdin=None):
        program = "sh" if script.endswith(".sh") else sys.executable
        return subprocess.run(
            [program, str(PIPELINE / script), *map(str, args)],
            cwd=self.repo.path,
            input=stdin,
            capture_output=True,
            text=True,
        )

    def collect(self, *args):
        return self.run("collect.sh", *args, self.out)

    def respond(self, response, *args):
        return self.run("commit.py", *args, self.out, "-", stdin=response)

    def commit(self, message, *args):
        return self.respond(f"Status: complete\n\n{message}", *args)

    def read(self, name):
        return (self.out / name).read_text()

    def count(self):
        return int(self.repo.git("rev-list", "--all", "--count"))


@pytest.fixture
def pipeline(make_repo, tmp_path):
    """A repository with one staged change, one unstaged, and one untracked."""

    repo = make_repo()
    repo.write("staged.txt", "staged\n")
    repo.git("add", "staged.txt")
    repo.write("CHANGELOG.md", "unstaged\n")
    repo.write("untracked.txt", "untracked\n")
    return Pipeline(repo, tmp_path / "out")


@pytest.fixture
def collected(pipeline):
    result = pipeline.collect()
    assert result.returncode == 0, result.stderr
    return pipeline


def refused(result, reason):
    assert result.returncode == 1
    assert reason in result.stderr


class TestCollect:
    def test_collects_only_staged_changes(self, collected):
        diff = collected.read("diff.patch")
        assert "+staged" in diff
        assert "unstaged" not in diff and "untracked" not in diff
        assert "chore: write changelog" in collected.read("log.txt")

    def test_all_stages_everything(self, pipeline):
        assert pipeline.collect("--all").returncode == 0
        diff = pipeline.read("diff.patch")
        assert all(f"+{text}" in diff for text in ("staged", "unstaged", "untracked"))

    def test_all_covers_the_worktree_from_a_subdirectory(self, pipeline):
        subdirectory = pipeline.repo.path / "sub"
        subdirectory.mkdir()
        result = subprocess.run(
            ["sh", str(PIPELINE / "collect.sh"), "--all", str(pipeline.out)],
            cwd=subdirectory,
        )
        assert result.returncode == 0
        assert "+untracked" in pipeline.read("diff.patch")

    def test_records_the_state(self, collected):
        git = collected.repo.git
        assert json.loads(collected.read("state.json")) == {
            "branch": "latest/dev",
            "head": git("rev-parse", "HEAD"),
            "tree": git("write-tree"),
        }

    def test_limits_the_log(self, pipeline):
        pipeline.repo.git("commit", "-q", "-m", "chore: add file")
        pipeline.repo.git("add", "--all")
        assert pipeline.collect("--log", "1").returncode == 0
        assert "add file" in pipeline.read("log.txt")
        assert "write changelog" not in pipeline.read("log.txt")
        assert pipeline.collect("--log", "0").returncode == 0
        assert pipeline.read("log.txt") == ""

    def test_ignores_the_users_diff_settings(self, pipeline):
        pipeline.repo.git("config", "diff.noprefix", "true")
        pipeline.repo.git("config", "color.ui", "always")
        assert pipeline.collect().returncode == 0
        assert "diff --git a/staged.txt b/staged.txt" in pipeline.read("diff.patch")

    def test_refuses_if_nothing_is_staged(self, pipeline):
        pipeline.repo.git("reset", "-q")
        refused(pipeline.collect(), "nothing is staged")

    def test_refuses_a_detached_head(self, pipeline):
        pipeline.repo.git("checkout", "-q", "--detach")
        refused(pipeline.collect("--all"), "detached")

    @pytest.mark.parametrize("branch", ["release", "latest/test", "v1/ready"])
    def test_refuses_a_fast_forward_trunk_and_stages_nothing(self, pipeline, branch):
        pipeline.repo.git("switch", "-q", "-c", branch)
        before = pipeline.repo.git("status", "--porcelain")
        refused(pipeline.collect("--all"), "fast-forward")
        assert pipeline.repo.git("status", "--porcelain") == before

    def test_allows_a_branch_that_only_resembles_a_trunk(self, pipeline):
        pipeline.repo.git("switch", "-q", "-c", "fix/prerelease")
        assert pipeline.collect().returncode == 0

    def test_refuses_a_merge_in_progress(self, pipeline):
        git = pipeline.repo.git
        git("stash", "-q", "-u")
        git("switch", "-q", "-c", "other")
        pipeline.repo.commit("chore: do something")
        git("switch", "-q", "latest/dev")
        git("merge", "-q", "--no-ff", "--no-commit", "other")
        refused(pipeline.collect("--all"), "in progress")

    def test_refuses_output_inside_the_worktree(self, pipeline):
        result = pipeline.run("collect.sh", pipeline.repo.path / "out")
        refused(result, "inside the worktree")

    @pytest.mark.parametrize("args", [[], ["--log", "x", "o"], ["--no", "o"], ["a", "b"]])
    def test_rejects_bad_usage(self, pipeline, args):
        assert pipeline.run("collect.sh", *args).returncode == 2


class TestCommit:
    def test_commits_the_staged_changes_with_the_message(self, collected):
        before = collected.count()
        message = "behavior: add a file\n\nExplain why.\n# Not a comment.\n\nCloses: #1"
        result = collected.commit(message + "\n\n")
        assert result.returncode == 0, result.stderr
        git = collected.repo.git
        assert result.stdout.strip() == git("rev-parse", "HEAD")
        assert git("log", "-1", "--format=%B") == message
        assert git("show", "--format=", "--name-only") == "staged.txt"
        assert collected.count() == before + 1
        assert "?? untracked.txt" in git("status", "--porcelain")

    def test_makes_the_first_commit(self, pipeline):
        # This keeps the staged changes, unlike `git switch`.
        pipeline.repo.git("checkout", "-q", "--orphan", "new")
        assert pipeline.collect().returncode == 0
        assert pipeline.read("log.txt") == ""
        result = pipeline.commit("step: add first file")
        assert result.returncode == 0, result.stderr

    def test_dry_run_only_prints_the_message(self, collected):
        before = collected.count()
        result = collected.commit("chore: add file\n", "--dry-run")
        assert (result.returncode, result.stdout) == (0, "chore: add file\n")
        assert collected.count() == before

    def test_never_commits_an_aborted_response(self, collected):
        before = collected.count()
        response = "Status: aborted\nReason: the diff is empty"
        result = collected.respond(response)
        refused(result, "commit: the agent aborted: the diff is empty")
        assert collected.count() == before

    @pytest.mark.parametrize(
        "response",
        [
            "",
            "fix: count pages",
            "Status: done\n\nfix: count pages",
            "Here it is:\nStatus: complete\n\nfix: count pages",
        ],
    )
    def test_rejects_a_response_without_a_valid_status(self, collected, response):
        before = collected.count()
        result = collected.respond(response)
        assert result.returncode == 3
        assert "Status: complete" in result.stderr
        assert collected.count() == before

    @pytest.mark.parametrize(
        "message",
        [
            "",
            "Here is the message:\n\nfix: count pages",
            "```\nfix: count pages\n```",
            "feat: count pages",
            "version: 1.0.0",
            "fix(pager): count pages",
            "fix!: count pages",
            "fix: Count pages",
            "fix: count pages.",
            "fix: count pages. - WIP",
            "fix: count pages - URGENT",
            "fix: count pages — again",
            "fix: count pages\nand more",
            "fix: " + "a" * 68,
        ],
    )
    def test_rejects_a_malformed_message(self, collected, message):
        before = collected.count()
        result = collected.commit(message)
        assert result.returncode == 3
        assert result.stderr.startswith("commit: ")
        assert collected.count() == before

    def test_accepts_the_longest_subject(self, collected):
        assert collected.commit("fix: " + "a" * 67, "--dry-run").returncode == 0

    def test_accepts_the_examples_in_the_skill(self, collected):
        examples = SKILL.read_text().partition("## Examples")[2]
        subjects, message = re.findall(r"```plaintext\n(.*?)```", examples, re.DOTALL)
        for text in [*subjects.splitlines(), message]:
            result = collected.commit(text, "--dry-run")
            assert result.returncode == 0, (text, result.stderr)

    def test_accepts_every_type_and_flag_in_the_skill(self, collected):
        text = SKILL.read_text()
        rows = re.findall(r"^  \| (`.*?) +\|", text, re.MULTILINE)
        names = re.findall(r"`(\w+)`", " ".join(rows))
        assert len(names) == 16
        for name in names:
            subject = f"step: x - {name}" if name.isupper() else f"{name}: x"
            assert collected.commit(subject, "--dry-run").returncode == 0, subject

    def test_refuses_if_the_staged_changes_differ(self, collected):
        collected.repo.git("add", "untracked.txt")
        refused(collected.commit("chore: add file"), "tree")

    def test_refuses_if_the_branch_differs(self, collected):
        collected.repo.git("switch", "-q", "-c", "other")
        refused(collected.commit("chore: add file"), "branch")

    def test_refuses_a_second_run(self, collected):
        assert collected.commit("chore: add file").returncode == 0
        before = collected.count()
        refused(collected.commit("chore: add file"), "head")
        assert collected.count() == before

    def test_reports_a_hook_that_rejects_the_commit(self, collected):
        hook = collected.repo.path / ".git/hooks/commit-msg"
        hook.parent.mkdir(exist_ok=True)
        hook.write_text("#!/bin/sh\necho 'missing footer' >&2\nexit 1\n")
        hook.chmod(0o755)
        before = collected.count()
        result = collected.commit("chore: add file")
        refused(result, "missing footer")
        assert result.stdout == ""
        assert collected.count() == before
        assert "A  staged.txt" in collected.repo.git("status", "--porcelain")

    def test_rejects_bad_usage(self, collected):
        assert collected.run("commit.py").returncode == 2

    def test_fails_without_collected_files(self, pipeline):
        refused(pipeline.commit("chore: add file"), "state.json")
