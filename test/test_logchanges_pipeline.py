"""
Tests for the scripts in `pipeline/logchanges/`, which surround the `logchanges`
skill.
"""

import json
import subprocess

import pytest
from conftest import CHANGELOG, REPO_ROOT, Worktree

PIPELINE = REPO_ROOT / "pipeline/logchanges"

OK = 0
REFUSED = 1
USAGE = 2


def run(cwd, script, *args):
    return subprocess.run(
        ["sh", str(PIPELINE / script), *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


@pytest.fixture
def out(tmp_path):
    return tmp_path / "out"


@pytest.fixture
def collect(out):
    """Run `collect.sh`, expecting success. Return its metadata and the log."""

    def collect(repo, *args):
        result = run(repo.path, "collect.sh", *args, out)
        assert result.returncode == OK, result.stderr
        meta = json.loads((out / "meta.json").read_text())
        return meta, (out / "log.txt").read_text().splitlines()

    return collect


@pytest.fixture
def assert_collect_refused(out):
    """Run `collect.sh`, expecting a refusal that writes nothing."""

    def check(cwd, reason, *args):
        assert_refused(run(cwd, "collect.sh", *args, out), reason)
        assert not out.exists()

    return check


def subjects(lines):
    """Drop the abbreviated hash from each printed commit."""

    return [line.split(" ", 1)[1] for line in lines if line]


def assert_refused(result, reason):
    assert result.returncode == REFUSED, (result.stdout, result.stderr)
    assert reason in result.stderr
    assert result.stdout == ""


def changelog_for(version):
    return CHANGELOG.replace("1.0.0", version)


class TestUsage:
    @pytest.mark.parametrize(
        "script, args",
        [
            ("collect.sh", ()),
            ("collect.sh", ("--unknown", "out")),
            ("collect.sh", ("--pipeline",)),
            ("collect.sh", ("--pipeline", "v1")),
            ("collect.sh", ("a", "b")),
            ("check.sh", ()),
            ("check.sh", ("a", "b")),
        ],
    )
    def test_bad_usage(self, tmp_path, script, args):
        result = run(tmp_path, script, *args)
        assert result.returncode == USAGE
        assert "Usage:" in result.stderr


class TestCollectBaseline:
    def test_lists_commits_since_the_last_release_newest_first(
        self, make_repo, collect
    ):
        repo = make_repo()
        repo.release("1.0.0")
        repo.commit("behavior: add export", "It writes CSV.")
        repo.commit("fix: escape apostrophes")

        fields, lines = collect(repo)

        assert fields == {
            "trunk_worktree": str(repo.path),
            "pipeline": "latest",
            "baseline": "v1.0.0",
            "fetched": False,
        }
        assert lines[0].endswith(" fix: escape apostrophes")
        assert [line for line in lines if line][1].endswith(" behavior: add export")
        assert "It writes CSV." in lines
        assert not any("version: 1.0.0" in line for line in lines)

    def test_no_commits_since_the_release(self, make_repo, collect):
        repo = make_repo()
        repo.release("1.0.0")
        fields, lines = collect(repo)
        assert fields["baseline"] == "v1.0.0"
        assert lines == []

    def test_no_release_yet_lists_the_whole_history(self, make_repo, collect):
        repo = make_repo(changelog="# Changelog\n\n## [Unreleased]\n")
        repo.commit("behavior: add export")
        fields, lines = collect(repo)
        assert fields["baseline"] is None
        assert subjects(lines) == ["behavior: add export", "chore: write changelog"]

    def test_uses_the_most_recent_release(self, make_repo, collect):
        repo = make_repo(changelog=changelog_for("1.1.0"))
        repo.release("1.0.0")
        repo.release("1.1.0")
        repo.commit("fix: one")
        fields, lines = collect(repo)
        assert fields["baseline"] == "v1.1.0"
        assert subjects(lines) == ["fix: one"]

    def test_ignores_prereleases_and_other_tags(self, make_repo, collect):
        repo = make_repo()
        repo.release("1.0.0")
        repo.commit("fix: one")
        repo.git("tag", "v1.1.0-rc.1")
        repo.git("tag", "nightly")
        assert collect(repo)[0]["baseline"] == "v1.0.0"

    def test_ignores_releases_outside_the_trunk_history(self, make_repo, collect):
        repo = make_repo()
        repo.release("1.0.0")
        repo.git("switch", "-q", "-c", "elsewhere")
        repo.release("9.0.0")
        repo.git("switch", "-q", "latest/dev")
        assert collect(repo)[0]["baseline"] == "v1.0.0"

    def test_excludes_merge_commits(self, make_repo, collect):
        repo = make_repo()
        repo.release("1.0.0")
        repo.git("switch", "-q", "-c", "topic")
        repo.commit("fix: on topic")
        repo.git("switch", "-q", "latest/dev")
        repo.git("merge", "-q", "--no-ff", "-m", "merge: topic", "topic")
        assert subjects(collect(repo)[1]) == ["fix: on topic"]

    def test_version_series_ignores_other_series(self, make_repo, collect):
        repo = make_repo("v1/dev")
        repo.release("1.0.0")
        repo.release("10.0.0")
        repo.release("2.0.0")
        fields, _ = collect(repo)
        assert (fields["pipeline"], fields["baseline"]) == ("v1", "v1.0.0")

    def test_minor_version_series(self, make_repo, collect):
        repo = make_repo("v2.4-LTS/dev", changelog=changelog_for("2.4.1"))
        repo.release("2.4.1")
        repo.release("2.5.0")
        assert collect(repo)[0]["baseline"] == "v2.4.1"


class TestCollectChangelog:
    def test_refuses_a_release_with_no_tag(self, make_repo, assert_collect_refused):
        repo = make_repo()
        assert_collect_refused(repo.path, "there is no tag v1.0.0")

    def test_refuses_a_release_outside_the_version_series(
        self, make_repo, assert_collect_refused
    ):
        repo = make_repo("v1/dev", changelog=changelog_for("2.0.0"))
        repo.release("2.0.0")
        assert_collect_refused(
            repo.path, "outside the pipeline's version series '1'"
        )

    def test_refuses_a_missing_changelog(self, make_repo, assert_collect_refused):
        repo = make_repo()
        repo.git("rm", "-q", "CHANGELOG.md")
        repo.git("commit", "-m", "chore: drop changelog")
        assert_collect_refused(repo.path, "no CHANGELOG.md")


class TestCollectPipeline:
    def test_unnamed_pipeline(self, make_repo, collect):
        repo = make_repo("dev")
        repo.release("1.0.0")
        assert collect(repo)[0]["pipeline"] == ""

    def test_option_overrides_the_current_branch(self, make_repo, tmp_path, collect):
        repo = make_repo()
        repo.release("1.0.0")
        repo.git("worktree", "add", "-q", "-b", "v1/dev", str(tmp_path / "v1 dev"))
        fields, _ = collect(repo, "--pipeline", "v1")
        assert fields["pipeline"] == "v1"
        assert fields["trunk_worktree"] == str(tmp_path / "v1 dev")

    def test_finds_the_trunk_from_a_topic_worktree(self, make_repo, tmp_path, collect):
        repo = make_repo()
        repo.release("1.0.0")
        topic = tmp_path / "topic"
        repo.git("worktree", "add", "-q", "-b", "latest/topic", str(topic))
        fields, _ = collect(Worktree(topic))
        assert fields["trunk_worktree"] == str(repo.path)

    def test_refuses_a_missing_trunk(self, make_repo, assert_collect_refused):
        repo = make_repo("main")
        assert_collect_refused(repo.path, "trunk 'dev' does not exist")

    def test_refuses_outside_a_repository(self, tmp_path, assert_collect_refused):
        assert_collect_refused(tmp_path, "not inside a Git repository")


class TestCollectTrunkWorktree:
    @pytest.fixture
    def source(self, make_repo):
        source = make_repo(name="source")
        source.release("1.0.0")
        source.commit("fix: one")
        source.git("branch", "latest/topic")
        return source

    def test_creates_the_worktree_in_a_bare_layout(
        self, source, make_bare_layout, collect
    ):
        topic = make_bare_layout(source, "latest/topic")
        expected = topic.path.parent / "latest-dev"

        fields, lines = collect(topic)

        assert fields["trunk_worktree"] == str(expected)
        assert fields["fetched"] is True
        assert Worktree(expected).git("branch", "--show-current") == "latest/dev"
        assert topic.git("branch", "--show-current") == "latest/topic"
        assert subjects(lines) == ["fix: one"]

    def test_creates_the_worktree_from_a_remote_only_trunk(
        self, source, make_bare_layout, collect
    ):
        topic = make_bare_layout(source, "latest/topic")
        topic.git(
            "config", "remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*"
        )
        topic.git("fetch", "-q", "origin")
        topic.git("branch", "-D", "latest/dev")
        fields, _ = collect(topic)
        assert fields["trunk_worktree"] == str(topic.path.parent / "latest-dev")

    def test_detached_head_uses_the_default_worktree(
        self, source, make_bare_layout, collect
    ):
        default = make_bare_layout(source, "latest/dev")
        other = default.path.parent / "other"
        default.git("worktree", "add", "-q", "--detach", str(other))
        fields, _ = collect(Worktree(other))
        assert fields["trunk_worktree"] == str(default.path)

    def test_refuses_to_replace_an_existing_directory(
        self, source, make_bare_layout, assert_collect_refused
    ):
        topic = make_bare_layout(source, "latest/topic")
        blocker = topic.path.parent / "latest-dev"
        blocker.mkdir()
        (blocker / "keep.txt").write_text("mine")
        assert_collect_refused(topic.path, "git worktree add refused")
        assert (blocker / "keep.txt").read_text() == "mine"

    def test_refuses_to_create_one_in_a_plain_repository(
        self, source, assert_collect_refused
    ):
        source.git("switch", "-q", "latest/topic")
        assert_collect_refused(source.path, "not a bare-clone layout")

    def test_refuses_when_the_fetch_fails(
        self, source, tmp_path, assert_collect_refused
    ):
        source.git("remote", "add", "origin", str(tmp_path / "missing"))
        assert_collect_refused(source.path, "git fetch failed")


class TestCollectCleanliness:
    REASON = "uncommitted work or an operation in progress"

    @pytest.fixture
    def repo(self, make_repo):
        repo = make_repo()
        repo.release("1.0.0")
        return repo

    @pytest.mark.parametrize("name", ["CHANGELOG.md", "untracked.txt"])
    def test_refuses_uncommitted_work(self, repo, name, assert_collect_refused):
        repo.write(name, "edited")
        assert_collect_refused(repo.path, self.REASON)

    def test_refuses_a_merge_in_progress(self, repo, assert_collect_refused):
        repo.git("switch", "-q", "-c", "topic")
        repo.commit("fix: one")
        repo.git("switch", "-q", "latest/dev")
        repo.git("merge", "--no-ff", "--no-commit", "topic")
        assert repo.git("status", "--porcelain") == ""
        assert_collect_refused(repo.path, self.REASON)

    def test_refuses_a_cherry_pick_in_progress(self, repo, assert_collect_refused):
        # An empty pick stops for the user, and leaves the worktree clean.
        repo.git("switch", "-q", "-c", "topic")
        repo.write("a.txt", "a")
        repo.git("add", "a.txt")
        repo.git("commit", "-m", "fix: one")
        repo.git("switch", "-q", "latest/dev")
        repo.write("a.txt", "a")
        repo.git("add", "a.txt")
        repo.git("commit", "-m", "fix: same")
        subprocess.run(
            ["git", "cherry-pick", "topic"], cwd=repo.path, capture_output=True
        )
        repo.git("rev-parse", "--verify", "CHERRY_PICK_HEAD")
        assert repo.git("status", "--porcelain") == ""
        assert_collect_refused(repo.path, self.REASON)

    def test_refuses_a_revert_in_progress(self, repo, assert_collect_refused):
        # Resolve a conflicted revert by keeping HEAD's version of the file.
        for content in ("one\n", "two\n", "three\n"):
            repo.write("a.txt", content)
            repo.git("add", "a.txt")
            repo.git("commit", "-m", "fix: edit a")
        subprocess.run(["git", "revert", "HEAD~1"], cwd=repo.path, capture_output=True)
        repo.git("checkout", "-q", "HEAD", "--", "a.txt")
        repo.git("rev-parse", "--verify", "REVERT_HEAD")
        assert repo.git("status", "--porcelain") == ""
        assert_collect_refused(repo.path, self.REASON)

    def test_refuses_output_inside_the_worktree(self, repo):
        result = run(repo.path, "collect.sh", repo.path / "out")
        assert_refused(result, "inside the trunk's worktree")

    def test_accepts_the_worktree_once_the_operation_ends(self, repo, collect):
        repo.git("switch", "-q", "-c", "topic")
        repo.commit("fix: one")
        repo.git("switch", "-q", "latest/dev")
        repo.git("merge", "--no-ff", "--no-commit", "topic")
        repo.git("merge", "--abort")
        collect(repo)


class TestCheck:
    @pytest.fixture
    def repo(self, make_repo):
        return make_repo()

    def assert_ok(self, repo):
        result = run(repo.path, "check.sh", repo.path)
        assert (result.returncode, result.stdout) == (OK, "ok\n"), result.stderr

    def test_passes_with_no_changes(self, repo):
        self.assert_ok(repo)

    def test_passes_when_only_unreleased_changed(self, repo):
        repo.write("CHANGELOG.md", CHANGELOG.replace("Something", "Something else"))
        self.assert_ok(repo)

    def test_passes_when_unreleased_is_added(self, make_repo):
        old = CHANGELOG.replace("## [Unreleased]\n\n- Something new.\n\n", "")
        assert "Unreleased" not in old
        repo = make_repo(name="other", changelog=old)
        repo.write("CHANGELOG.md", CHANGELOG)
        self.assert_ok(repo)

    @pytest.mark.parametrize(
        "old, new",
        [
            ("First release.", "Initial release."),
            ("2026-01-01", "2026-01-02"),
            ("- First release.\n", ""),
            ("- First release.\n", "- First release.\n\n## [0.9.0]\n"),
        ],
    )
    def test_refuses_a_changed_released_section(self, repo, old, new):
        repo.write("CHANGELOG.md", CHANGELOG.replace(old, new))
        assert_refused(run(repo.path, "check.sh", repo.path), "released section")

    def test_refuses_a_lost_final_newline(self, repo):
        repo.write("CHANGELOG.md", CHANGELOG.rstrip("\n"))
        assert_refused(run(repo.path, "check.sh", repo.path), "released section")

    def test_refuses_a_staged_changelog(self, repo):
        repo.write("CHANGELOG.md", CHANGELOG.replace("new", "newer"))
        repo.git("add", "CHANGELOG.md")
        assert_refused(run(repo.path, "check.sh", repo.path), "beyond CHANGELOG.md")

    def test_refuses_other_changes(self, repo):
        repo.write("other.txt", "x")
        assert_refused(run(repo.path, "check.sh", repo.path), "beyond CHANGELOG.md")

    def test_refuses_a_missing_directory(self, tmp_path):
        assert_refused(run(tmp_path, "check.sh", tmp_path / "nope"), "no such directory")

    def test_refuses_a_directory_outside_a_repository(self, tmp_path):
        assert_refused(run(tmp_path, "check.sh", tmp_path), "cannot read the Git status")

    def test_refuses_when_no_changelog_is_committed(self, repo):
        repo.git("rm", "-q", "CHANGELOG.md")
        repo.git("commit", "-m", "chore: drop changelog")
        assert_refused(run(repo.path, "check.sh", repo.path), "no CHANGELOG.md")
