"""
Tests for the scripts in `pipeline/review/`, which surround the `review` skill.

A stand-in for the `gh` CLI answers from files, and logs each request. Nothing
here contacts GitHub.
"""

import json
import re
import subprocess
import sys

import pytest

from conftest import REPO_ROOT

PIPELINE = REPO_ROOT / "pipeline/review"
SKILL = REPO_ROOT / "skills/review/SKILL.md"
CATEGORIES = ["correctness", "design", "clarity", "tests", "security", "completeness"]

BEFORE = "".join(f"line {n}\n" for n in range(1, 41))
AFTER = (
    BEFORE.replace("line 5\n", "amount = body.amount\n")
    .replace("line 20\n", "")
    .replace("line 30\n", "retry()\nretry()\n")
)

GH = """\
#!/bin/sh
echo "$*" >> "$GH_DIR/calls"
case "$*" in
"pr view"*) cat "$GH_DIR/pr" ;;
"api graphql"*) cat "$GH_DIR/reviews" ;;
"api repos/"*)
  cat > "$GH_DIR/request"
  [ ! -e "$GH_DIR/reject" ] || { echo '{"message":"no"}'; echo "HTTP 422" >&2; exit 1; }
  echo "https://example.com/review/1"
  ;;
esac
"""


class Pipeline:
    def __init__(self, repo, out, gh):
        self.repo, self.out, self.gh = repo, out, gh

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
        return self.run("collect.sh", *(args or ("--base", "HEAD~1")), self.out)

    def check(self, review):
        text = review if isinstance(review, str) else json.dumps(review)
        return self.run("check.py", self.out, "-", stdin=text)

    def checked(self, review):
        result = self.check(review)
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)

    def publish(self, review, *args):
        text = json.dumps(self.checked(review))
        return self.run("publish.py", *args, self.out, "-", stdin=text)

    def head(self):
        return self.repo.git("rev-parse", "HEAD")

    def set_pr(self, **changes):
        details = {
            "title": "Take payment",
            "body": "Charges the customer.",
            "baseRefOid": self.repo.git("rev-parse", "HEAD~1"),
            "headRefOid": self.head(),
        }
        (self.gh / "pr").write_text(json.dumps(details | changes))

    def set_reviews(self, *nodes):
        lines = "".join(json.dumps(node) + "\n" for node in nodes)
        (self.gh / "reviews").write_text(lines)


@pytest.fixture
def pipeline(make_repo, tmp_path, monkeypatch):
    """A repository whose last commit is the change under review."""

    repo = make_repo()
    repo.write("orders.py", BEFORE)
    # Once deleted, this line looks like a header in the diff.
    repo.write("old name.py", BEFORE.replace("line 9\n", "-- line 9\n"))
    repo.write("gone.py", "goodbye\n")
    repo.write("other.py", "untouched\n")
    repo.git("add", ".")
    repo.git("commit", "-m", "step: before")
    repo.git("mv", "old name.py", "new name.py")
    repo.git("rm", "-q", "gone.py")
    repo.write("orders.py", AFTER)
    repo.write("new name.py", BEFORE)
    repo.git("add", ".")
    repo.git("commit", "-m", "behavior: take payment\n\nThe reason why.")

    gh = tmp_path / "gh"
    gh.mkdir()
    (gh / "gh").write_text(GH)
    (gh / "gh").chmod(0o755)
    monkeypatch.setenv("GH_DIR", str(gh))
    monkeypatch.setenv("PATH", str(gh), prepend=":")

    result = Pipeline(repo, tmp_path / "out", gh)
    result.set_pr()
    result.set_reviews()
    return result


def location(line, quote, path="orders.py", side="new", end=None):
    return {
        "path": path,
        "side": side,
        "start_line": line,
        "end_line": end or line,
        "quote": quote,
    }


def finding(where=None, **changes):
    return {
        "severity": "blocking",
        "category": "correctness",
        "title": "Negative amounts are accepted",
        "problem": "A value of -5 issues a refund.",
        "suggestion": "Reject it.",
        "location": where,
        "basis": {"type": "defect", "source": None, "quote": None},
    } | changes


def review(*findings, **changes):
    return {
        "schema_version": 1,
        "status": "complete",
        "abort_reason": None,
        "summary": "Takes payment.",
        "coverage": {name: {"assessed": True, "note": None} for name in CATEGORIES},
        "findings": list(findings),
    } | changes


def aborted():
    coverage = {name: {"assessed": False, "note": None} for name in CATEGORIES}
    return review(status="aborted", abort_reason="No diff.", summary="", coverage=coverage)


AMOUNT = "amount = body.amount"


class TestCollect:
    def test_deletes_earlier_findings(self, pipeline):
        assert pipeline.collect().returncode == 0
        (pipeline.out / "findings.json").write_text("{}")
        assert pipeline.collect().returncode == 0
        assert not (pipeline.out / "findings.json").exists()

    def test_collects_a_branch(self, pipeline):
        result = pipeline.collect()
        assert result.returncode == 0, result.stderr
        assert "+amount = body.amount" in (pipeline.out / "diff.patch").read_text()
        intent = (pipeline.out / "intent.md").read_text()
        assert "behavior: take payment" in intent and "The reason why." in intent
        assert "step: before" not in intent
        assert json.loads((pipeline.out / "meta.json").read_text()) == {
            "base": pipeline.repo.git("rev-parse", "HEAD~1"),
            "head": pipeline.head(),
            "pr": None,
        }

    def test_collects_a_pull_request(self, pipeline):
        result = pipeline.collect("--pr", "7")
        assert result.returncode == 0, result.stderr
        intent = (pipeline.out / "intent.md").read_text()
        assert "Take payment" in intent and "Charges the customer." in intent
        assert json.loads((pipeline.out / "meta.json").read_text())["pr"] == 7

    def test_starts_from_the_common_ancestor(self, pipeline):
        fork = pipeline.repo.git("rev-parse", "HEAD~1")
        pipeline.repo.git("checkout", "-q", "-b", "moved", fork)
        pipeline.repo.commit("step: moved on")
        pipeline.repo.git("checkout", "-q", "latest/dev")
        assert pipeline.collect("--base", "moved").returncode == 0
        assert json.loads((pipeline.out / "meta.json").read_text())["base"] == fork

    def test_ignores_git_configuration(self, pipeline):
        pipeline.collect()
        expected = (pipeline.out / "diff.patch").read_text()
        for name, value in {
            "diff.noprefix": "true",
            "diff.mnemonicPrefix": "true",
            "diff.context": "0",
            "diff.renames": "false",
            "diff.external": "false",
            "color.ui": "always",
        }.items():
            pipeline.repo.git("config", name, value)
        assert pipeline.collect().returncode == 0
        assert (pipeline.out / "diff.patch").read_text() == expected

    def test_refuses_a_dirty_worktree(self, pipeline):
        pipeline.repo.write("stray.txt", "x")
        result = pipeline.collect()
        assert result.returncode == 1 and "stray.txt" in result.stderr

    def test_refuses_the_wrong_head(self, pipeline):
        pipeline.set_pr(headRefOid="0" * 40)
        result = pipeline.collect("--pr", "7")
        assert result.returncode == 1 and "HEAD is" in result.stderr

    def test_refuses_an_unknown_base(self, pipeline):
        result = pipeline.collect("--base", "nowhere")
        assert result.returncode == 1 and "fetch it first" in result.stderr

    def test_refuses_an_empty_diff(self, pipeline):
        result = pipeline.collect("--base", "HEAD")
        assert result.returncode == 1 and "no changes" in result.stderr

    def test_refuses_a_large_diff(self, pipeline):
        result = pipeline.collect("--base", "HEAD~1", "--max-lines", "3")
        assert result.returncode == 1 and "limit is 3" in result.stderr

    def test_counts_changed_lines_only(self, pipeline):
        # Some versions of awk read "infinity" as a number.
        pipeline.repo.write("orders.py", AFTER + "infinity 999999\n")
        pipeline.repo.git("commit", "-qam", "step: add a line")
        result = pipeline.collect("--base", "HEAD~1", "--max-lines", "1")
        assert result.returncode == 0, result.stderr
        result = pipeline.collect("--base", "HEAD~1", "--max-lines", "0")
        assert "has 1 changed lines" in result.stderr

    def test_pathspecs_exclude_files(self, pipeline):
        result = pipeline.run(
            "collect.sh", "--base", "HEAD~1", pipeline.out, "--", ":!orders.py"
        )
        assert result.returncode == 0, result.stderr
        assert "orders.py" not in (pipeline.out / "diff.patch").read_text()

    def test_refuses_to_write_inside_the_worktree(self, pipeline):
        result = pipeline.run(
            "collect.sh", "--base", "HEAD~1", pipeline.repo.path / ".git/x"
        )
        assert result.returncode == 1 and "inside the worktree" in result.stderr

    @pytest.mark.parametrize(
        "args", [(), ("--pr", "x"), ("--pr", "1", "--base", "a"), ("--what",)]
    )
    def test_bad_usage(self, pipeline, args):
        assert pipeline.run("collect.sh", *args, pipeline.out).returncode == 2


class TestCheck:
    @pytest.fixture(autouse=True)
    def collected(self, pipeline):
        assert pipeline.collect().returncode == 0

    def where(self, pipeline, *args, **kwargs):
        checked = pipeline.checked(review(finding(location(*args, **kwargs))))
        return checked["findings"][0]["location"]

    def refusal(self, pipeline, response):
        result = pipeline.check(response)
        assert result.returncode == 1 and not result.stdout
        return result.stderr

    def test_keeps_a_correct_line(self, pipeline):
        where = self.where(pipeline, 5, AMOUNT)
        assert (where["start_line"], where["in_diff"]) == (5, True)

    def test_corrects_a_wrong_line(self, pipeline):
        where = self.where(pipeline, 12, f"  {AMOUNT} ", end=14)
        assert (where["start_line"], where["end_line"]) == (5, 7)

    def test_accepts_either_of_two_identical_lines(self, pipeline):
        assert self.where(pipeline, 30, "retry()")["start_line"] == 30

    def test_refuses_an_ambiguous_quote(self, pipeline):
        response = review(finding(location(3, "retry()")))
        assert "lines 29, 30" in self.refusal(pipeline, response)

    def test_refuses_a_quote_that_is_not_there(self, pipeline):
        response = review(finding(location(5, "made up")))
        assert "quote is not a line" in self.refusal(pipeline, response)

    def test_refuses_an_unknown_file(self, pipeline):
        response = review(finding(location(1, "x", path="../secret")))
        assert "does not exist" in self.refusal(pipeline, response)

    def test_locates_a_deleted_line(self, pipeline):
        where = self.where(pipeline, 21, "line 20", side="old")
        assert (where["start_line"], where["in_diff"]) == (20, True)

    def test_locates_a_deleted_file(self, pipeline):
        where = self.where(pipeline, 1, "goodbye", path="gone.py", side="old")
        assert where["in_diff"]

    @pytest.mark.parametrize("path", ["old name.py", "new name.py"])
    def test_locates_a_renamed_file(self, pipeline, path):
        where = self.where(pipeline, 9, "-- line 9", path=path, side="old")
        assert (where["path"], where["in_diff"]) == ("new name.py", True)

    def test_marks_a_line_outside_the_diff(self, pipeline):
        assert not self.where(pipeline, 14, "line 14")["in_diff"]
        assert not self.where(pipeline, 1, "untouched", path="other.py")["in_diff"]

    def test_ends_a_range_with_its_hunk(self, pipeline):
        assert self.where(pipeline, 5, AMOUNT, end=25)["end_line"] == 8

    def test_derives_the_verdict(self, pipeline):
        nit = finding(severity="nit")
        assert pipeline.checked(review())["verdict"] == "approve"
        assert pipeline.checked(review(nit))["verdict"] == "approve"
        assert pipeline.checked(review(nit, finding()))["verdict"] == "request_changes"
        assert pipeline.checked(aborted())["verdict"] is None

    def test_refuses_a_response_that_is_not_json(self, pipeline):
        assert "not valid JSON" in self.refusal(pipeline, "```json\n{}\n```")

    @pytest.mark.parametrize(
        ("change", "message"),
        [
            (lambda r: r.pop("summary"), "summary is missing"),
            (lambda r: r.update(verdict="approve"), "verdict is not a known field"),
            (lambda r: r.update(schema_version=2), "must be one of [1]"),
            (lambda r: r.update(schema_version=True), "must be integer"),
            (lambda r: r.update(summary=" "), "summary: must not be blank"),
            (lambda r: r.update(abort_reason="x"), "must be null"),
            (lambda r: r.update(status="aborted"), "can't have findings"),
            (lambda r: r["coverage"].pop("tests"), "tests is missing"),
            (lambda r: r["coverage"]["tests"].update(assessed=False), "say why"),
            (lambda r: r["findings"][0].update(severity="bad"), "must be one of"),
            (lambda r: r["findings"][0].update(suggestion=None), "only praise"),
            (lambda r: r["findings"][0].update(basis=None), "only praise"),
            (lambda r: r["findings"][0]["basis"].update(type="standard"), "source"),
            (lambda r: r["findings"][0]["location"].update(end_line=1), "before"),
            (lambda r: r["findings"][0]["location"].update(quote=" "), "blank"),
        ],
    )
    def test_refuses_invalid_findings(self, pipeline, change, message):
        response = review(finding(location(5, AMOUNT)))
        change(response)
        assert message in self.refusal(pipeline, response)

    def test_reports_every_problem(self, pipeline):
        response = review(finding(title=""), finding(problem=""))
        assert len(self.refusal(pipeline, response).splitlines()) == 2


class TestRender:
    def test_renders_every_finding(self, pipeline):
        pipeline.collect()
        basis = {"type": "standard", "source": "AGENTS.md", "quote": "Be kind."}
        response = review(
            finding(severity="nit", title="Second", basis=basis),
            finding(location(5, AMOUNT), title="First"),
        )
        text = json.dumps(pipeline.checked(response))
        output = pipeline.run("render.py", "-", stdin=text).stdout
        assert "**Request changes**" in output and "`orders.py:5`" in output
        assert output.index("[Blocking] **First**") < output.index("[Nit] **Second**")
        assert "Standard: AGENTS.md\n\n> Be kind." in output
        assert "- Correctness: 2 findings" in output

    def test_renders_an_aborted_review(self, pipeline):
        pipeline.collect()
        text = json.dumps(pipeline.checked(aborted()))
        output = pipeline.run("render.py", "-", stdin=text).stdout
        assert "Review aborted. No diff." in output

    def test_refuses_unchecked_findings(self, pipeline):
        result = pipeline.run("render.py", "-", stdin=json.dumps(review()))
        assert result.returncode == 1


class TestPublish:
    @pytest.fixture(autouse=True)
    def collected(self, pipeline):
        assert pipeline.collect("--pr", "7").returncode == 0

    def request(self, pipeline, *findings):
        result = pipeline.publish(review(*findings))
        assert result.returncode == 0, result.stderr
        assert result.stdout == "https://example.com/review/1\n"
        return json.loads((pipeline.gh / "request").read_text())

    def test_posts_one_review(self, pipeline):
        request = self.request(
            pipeline,
            finding(location(5, AMOUNT, end=6)),
            finding(location(20, "line 20", side="old"), severity="nit"),
            finding(location(14, "line 14"), title="Outside"),
            finding(location(5, AMOUNT), severity="praise", title="Tidy"),
            finding(title="Missing"),
        )
        assert request["event"] == "COMMENT"
        assert request["commit_id"] == pipeline.head()
        first, second = request["comments"]
        assert (first["path"], first["side"]) == ("orders.py", "RIGHT")
        assert (first["start_line"], first["line"]) == (5, 6)
        assert first["body"].startswith("[Blocking] ")
        assert (second["side"], second["line"]) == ("LEFT", 20)
        assert "start_line" not in second
        for title in ("Outside", "Tidy", "Missing"):
            assert title in request["body"]
        assert "Inline comments: 2." in request["body"]

    def test_does_not_notify_anyone(self, pipeline):
        body = self.request(pipeline, finding(problem="Ask @sam, not `@Override`."))["body"]
        assert "@sam" not in body and "`@Override`" in body

    def test_does_not_post_twice(self, pipeline):
        self.request(pipeline)
        posted = json.loads((pipeline.gh / "request").read_text())["body"]
        mine = {
            "url": "https://example.com/review/0",
            "body": posted,
            "viewerDidAuthor": True,
            "commit": {"oid": pipeline.head()},
        }

        # None of these is this account's review of this commit.
        copied = mine | {"viewerDidAuthor": False}
        stale = mine | {"commit": {"oid": "0" * 40}}
        manual = mine | {"body": "Looks fine."}
        pipeline.set_reviews(copied, stale, manual)
        self.request(pipeline)

        (pipeline.gh / "request").unlink()
        pipeline.set_reviews(copied, mine)
        result = pipeline.publish(review())
        assert result.stdout == "https://example.com/review/0\n"
        assert not (pipeline.gh / "request").exists()

    def test_dry_run_does_not_contact_github(self, pipeline):
        (pipeline.gh / "calls").unlink()
        result = pipeline.publish(review(finding()), "--dry-run")
        assert json.loads(result.stdout)["event"] == "COMMENT"
        assert not (pipeline.gh / "calls").exists()

    def test_does_not_post_an_aborted_review(self, pipeline):
        result = pipeline.publish(aborted())
        assert result.returncode == 1 and "No diff." in result.stderr
        assert not (pipeline.gh / "request").exists()

    def test_needs_a_pull_request(self, pipeline):
        pipeline.collect("--base", "HEAD~1")
        result = pipeline.publish(review())
        assert result.returncode == 1 and "not collected from" in result.stderr

    def test_reports_a_rejected_request(self, pipeline):
        (pipeline.gh / "reject").touch()
        result = pipeline.publish(review())
        assert result.returncode == 1
        assert "HTTP 422" in result.stderr and '"no"' in result.stderr


def test_the_example_in_the_skill_is_valid(pipeline):
    pipeline.collect()
    example = json.loads(re.search(r"```json\n(.*?)```", SKILL.read_text(), re.S)[1])
    # The example's file isn't in the test repository.
    example["findings"][0]["location"] = None
    assert pipeline.checked(example)["verdict"] == "request_changes"
