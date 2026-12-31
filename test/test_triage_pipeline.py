"""
Tests for the scripts in `pipeline/triage/`, which surround the `triage` skill.

A stand-in for the `gh` CLI answers from files, and logs each request. Nothing
here contacts GitHub.
"""

import json
import re
import subprocess
import sys

import pytest

from conftest import REPO_ROOT

PIPELINE = REPO_ROOT / "pipeline/triage"
SKILL = REPO_ROOT / "skills/triage/SKILL.md"
URL = "https://github.com/o/r/issues/7"

GH = """\
#!/bin/sh
echo "$*" >> "$GH_DIR/calls"
[ ! -e "$GH_DIR/fail-$2" ] || { echo "no such thing" >&2; exit 1; }
case "$2" in
view) cat "$GH_DIR/issue" ;;
list) cat "$GH_DIR/list" ;;
comment) cat > "$GH_DIR/comment"; echo "https://github.com/o/r/issues/7#new" ;;
esac
"""


class Pipeline:
    def __init__(self, code, out, gh):
        self.code, self.out, self.gh = code, out, gh

    def run(self, script, *args, stdin=None):
        program = "sh" if script.endswith(".sh") else sys.executable
        return subprocess.run(
            [program, str(PIPELINE / script), *map(str, args)],
            cwd=self.code,
            input=stdin,
            capture_output=True,
            text=True,
        )

    def collect(self, *args):
        return self.run("collect.sh", *args, 7, self.out)

    def check(self, result):
        text = result if isinstance(result, str) else json.dumps(result)
        return self.run("check.py", self.out, "-", stdin=text)

    def checked(self, result):
        checked = self.check(result)
        assert checked.returncode == 0, checked.stderr
        return json.loads(checked.stdout)

    def render(self, result, *args):
        text = json.dumps(self.checked(result))
        return self.run("render.py", *args, "-", stdin=text)

    def apply(self, result, *args):
        text = json.dumps(self.checked(result))
        (self.gh / "calls").write_text("")
        return self.run("apply.py", *args, self.out, "-", stdin=text)

    def calls(self):
        """Return the requests that would change something."""

        lines = (self.gh / "calls").read_text().splitlines()
        return [line for line in lines if not line.startswith("issue view")]

    def posted(self):
        return (self.gh / "comment").read_text()

    def set_issue(self, **changes):
        issue = {
            "number": 7,
            "title": "Checkout fails",
            "body": "It returns a 500.",
            "state": "OPEN",
            "url": URL,
            "author": {"login": "sam"},
            "createdAt": "2026-12-01T00:00:00Z",
            "labels": [],
            "comments": [comment("1", "Since version 2.")],
        }
        (self.gh / "issue").write_text(json.dumps(issue | changes))


def comment(key, body, mine=False):
    return {
        "id": key,
        "author": {"login": "sam"},
        "authorAssociation": "NONE",
        "createdAt": "2026-12-02T00:00:00Z",
        "body": body,
        "url": f"{URL}#{key}",
        "viewerDidAuthor": mine,
    }


def labels(*names):
    return [{"name": name} for name in names]


@pytest.fixture
def pipeline(tmp_path, monkeypatch):
    """A codebase, and a collected issue about it."""

    code = tmp_path / "code"
    code.mkdir()
    (code / "orders.py").write_text("one\ncharge()\ntwice\ntwice\n")
    (tmp_path / "secret").write_text("password\n")

    gh = tmp_path / "gh"
    gh.mkdir()
    (gh / "gh").write_text(GH)
    (gh / "gh").chmod(0o755)
    known = [
        {"number": 7, "title": "Checkout fails", "body": "", "url": URL},
        {"number": 3, "title": "Card declined", "body": "x" * 600, "url": "u"},
    ]
    (gh / "list").write_text(json.dumps(known))
    monkeypatch.setenv("GH_DIR", str(gh))
    monkeypatch.setenv("PATH", str(gh), prepend=":")

    result = Pipeline(code, tmp_path / "out", gh)
    result.set_issue()
    collected = result.collect()
    assert collected.returncode == 0, collected.stderr
    return result


def triage(disposition="ready_for_agent", /, **changes):
    """Return valid instructions with the given disposition."""

    brief = {
        "problem": "Checkout returns a 500.",
        "reproduction": None,
        "cause": None,
        "expected_behavior": "It succeeds.",
        "acceptance_criteria": ["Checkout succeeds."],
        "likely_files": ["orders.py"],
        "out_of_scope": [],
        "human_reason": "SECRET" if disposition == "ready_for_human" else None,
    }
    question = {"question": "Which card?", "reason": "Only some fail."}
    return {
        "schema_version": 1,
        "status": "complete",
        "abort_reason": None,
        "summary": "Checkout fails.",
        "type": "bug",
        "severity": "high",
        "evidence": {"result": "supported", "explanation": "It can.", "locations": []},
        "disposition": disposition,
        "rationale": "The code supports it.",
        "duplicate_of": "#3" if disposition == "duplicate" else None,
        "questions": [question] if disposition == "needs_info" else [],
        "brief": brief if disposition.startswith("ready") else None,
        "separate_issues": [],
    } | changes


def aborted(**changes):
    return triage(
        "decline", status="aborted", abort_reason="No issue.", type=None, severity=None,
        disposition=None, rationale=None,
    ) | changes  # fmt: skip


DISPOSITIONS = ["ready_for_agent", "ready_for_human", "needs_info", "duplicate", "decline"]


class TestCollect:
    def test_deletes_earlier_instructions(self, pipeline):
        (pipeline.out / "instructions.json").write_text("{}")
        assert pipeline.collect().returncode == 0
        assert not (pipeline.out / "instructions.json").exists()

    def test_writes_the_issue(self, pipeline):
        text = (pipeline.out / "issue.md").read_text()
        assert text.startswith("# Checkout fails\n")
        assert "#7" in text and "It returns a 500." in text
        assert "### sam (NONE)" in text and "Since version 2." in text

    def test_lists_the_other_open_issues(self, pipeline):
        text = (pipeline.out / "known-issues.md").read_text()
        assert "## #3 Card declined" in text and "#7" not in text
        assert "x" * 500 + "…" in text and "x" * 501 not in text
        assert json.loads((pipeline.out / "known.json").read_text()) == [3]

    def test_can_skip_the_other_issues(self, pipeline):
        assert pipeline.collect("--known", 0).returncode == 0
        assert json.loads((pipeline.out / "known.json").read_text()) == []

    def test_accepts_an_issue_with_no_detail(self, pipeline):
        pipeline.set_issue(body="", comments=[], author=None)
        assert pipeline.collect().returncode == 0
        assert "(none)" in (pipeline.out / "issue.md").read_text()

    @pytest.mark.parametrize(
        ("change", "message"),
        [
            ({"state": "CLOSED"}, "not open"),
            ({"url": "https://github.com/o/r/pull/7"}, "pull request"),
        ],
    )
    def test_refuses(self, pipeline, change, message):
        pipeline.set_issue(**change)
        result = pipeline.collect()
        assert result.returncode == 1 and message in result.stderr

    def test_reports_a_failed_request(self, pipeline):
        (pipeline.gh / "fail-view").touch()
        result = pipeline.collect()
        assert result.returncode == 1 and "could not read issue 7" in result.stderr

    @pytest.mark.parametrize("args", [(), ("x", "out"), ("--known", "x", "7", "out")])
    def test_bad_usage(self, pipeline, args):
        assert pipeline.run("collect.sh", *args).returncode == 2


class TestCheck:
    def refusal(self, pipeline, result):
        checked = pipeline.check(result)
        assert checked.returncode == 1 and not checked.stdout
        return checked.stderr

    def evidence(self, line, quote, path="orders.py"):
        location = {"path": path, "line": line, "quote": quote}
        return triage(
            evidence={"result": "supported", "explanation": "x", "locations": [location]}
        )

    @pytest.mark.parametrize("disposition", DISPOSITIONS)
    def test_accepts_each_disposition(self, pipeline, disposition):
        assert pipeline.checked(triage(disposition))["disposition"] == disposition

    def test_accepts_an_aborted_triage(self, pipeline):
        assert pipeline.checked(aborted())["status"] == "aborted"

    def test_corrects_a_wrong_line(self, pipeline):
        checked = pipeline.checked(self.evidence(9, "  charge()"))
        assert checked["evidence"]["locations"][0]["line"] == 2

    @pytest.mark.parametrize(
        ("line", "quote", "path", "message"),
        [
            (1, "twice", "orders.py", "is on 3, 4"),
            (1, "made up", "orders.py", "not a line"),
            (1, " ", "orders.py", "blank"),
            (1, "x", "gone.py", "not a file in the codebase"),
            (1, "password", "../secret", "not a file in the codebase"),
        ],
    )
    def test_refuses_a_bad_location(self, pipeline, line, quote, path, message):
        assert message in self.refusal(pipeline, self.evidence(line, quote, path))

    def test_does_not_follow_links_out_of_the_codebase(self, pipeline):
        (pipeline.code / "link").symlink_to("../secret")
        response = self.evidence(1, "password", "link")
        assert "not a file in the codebase" in self.refusal(pipeline, response)

    @pytest.mark.parametrize("reference", ["#3", "3", "https://github.com/o/r/issues/3"])
    def test_resolves_a_duplicate(self, pipeline, reference):
        checked = pipeline.checked(triage("duplicate", duplicate_of=reference))
        assert checked["duplicate_number"] == 3

    @pytest.mark.parametrize(
        "reference", ["#7", "#99", "https://github.com/o/other/issues/3", "o/other#3"]
    )
    def test_refuses_an_unknown_duplicate(self, pipeline, reference):
        response = triage("duplicate", duplicate_of=reference)
        assert "not one of the known issues" in self.refusal(pipeline, response)

    def test_refuses_a_response_that_is_not_json(self, pipeline):
        assert "not valid JSON" in self.refusal(pipeline, "Here you go: {}")

    @pytest.mark.parametrize(
        ("disposition", "change", "message"),
        [
            ("decline", {"extra": 1}, "extra is not a known field"),
            ("decline", {"type": None}, "type: must not be null"),
            ("decline", {"disposition": None}, "disposition: must not be null"),
            ("decline", {"rationale": " "}, "rationale: must not be blank"),
            ("decline", {"abort_reason": "x"}, "abort_reason: must be null"),
            ("decline", {"type": "enhancement"}, "severity: must be null"),
            ("decline", {"duplicate_of": "#3"}, "must be empty unless duplicate"),
            ("decline", {"questions": triage("needs_info")["questions"]}, "needs_info"),
            ("decline", {"brief": triage()["brief"]}, "brief: must be empty"),
            ("duplicate", {"duplicate_of": None}, "must not be empty for duplicate"),
            ("needs_info", {"questions": []}, "must not be empty for needs_info"),
            ("ready_for_agent", {"brief": None}, "brief: must not be empty"),
        ],
    )
    def test_refuses_broken_rules(self, pipeline, disposition, change, message):
        assert message in self.refusal(pipeline, triage(disposition, **change))

    @pytest.mark.parametrize(
        ("disposition", "change", "message"),
        [
            ("ready_for_agent", {"acceptance_criteria": []}, "at least one"),
            ("ready_for_agent", {"human_reason": "x"}, "must be null"),
            ("ready_for_human", {"human_reason": None}, "needs a person"),
            ("ready_for_agent", {"likely_files": ["gone.py"]}, "not a file"),
        ],
    )
    def test_refuses_a_bad_brief(self, pipeline, disposition, change, message):
        response = triage(disposition)
        response["brief"] |= change
        assert message in self.refusal(pipeline, response)

    def test_refuses_an_aborted_triage_with_a_result(self, pipeline):
        assert "must be empty" in self.refusal(pipeline, aborted(disposition="decline"))
        assert "say why" in self.refusal(pipeline, aborted(abort_reason=None))


class TestRender:
    def test_renders_everything(self, pipeline):
        extra = {"title": "Add a logo", "type": "enhancement", "description": "Please."}
        output = pipeline.render(
            triage("ready_for_human", separate_issues=[extra])
        ).stdout
        assert output.startswith("# Ready for human\n")
        for text in ("Severity: High", "SECRET", "### Problem", "Add a logo"):
            assert text in output

    def test_renders_only_the_brief(self, pipeline):
        output = pipeline.render(triage(), "--brief").stdout
        assert output.startswith("## Problem\n") and "- `orders.py`" in output
        assert "Rationale" not in output and "## Cause" not in output

    def test_fails_if_there_is_no_brief(self, pipeline):
        result = pipeline.render(triage("decline"), "--brief")
        assert result.returncode == 1 and "no brief" in result.stderr

    def test_renders_an_aborted_triage(self, pipeline):
        assert "No issue." in pipeline.render(aborted()).stdout

    def test_refuses_unchecked_instructions(self, pipeline):
        result = pipeline.run("render.py", "-", stdin=json.dumps(triage()))
        assert result.returncode == 1


class TestApply:
    def test_labels_and_comments(self, pipeline):
        result = pipeline.apply(triage())
        assert result.returncode == 0, result.stderr
        assert result.stdout == f"{URL}#new\n"
        edit, post = pipeline.calls()
        assert edit == f"issue edit {URL} --add-label=BUG --add-label=severity: high"
        assert post.startswith(f"issue comment {URL}")
        assert "AI-generated" in pipeline.posted()
        assert "Checkout succeeds." in pipeline.posted()

    def test_replaces_only_the_labels_it_manages(self, pipeline):
        pipeline.set_issue(labels=labels("Behavior", "# duplicate", "EPIC", "bug"))
        pipeline.collect()
        assert pipeline.apply(triage()).returncode == 0
        edit = pipeline.calls()[0]
        assert edit.endswith("--remove-label=Behavior --remove-label=# duplicate")

    def test_uses_a_custom_label_map(self, pipeline):
        names = json.loads((PIPELINE / "labels.json").read_text())
        names["severity"] |= {"high": "P1", "low": "P3"}
        names["disposition"]["needs_info"] = "waiting"
        path = pipeline.out / "labels.json"
        path.write_text(json.dumps(names))
        pipeline.set_issue(labels=labels("P3"))
        pipeline.collect()

        pipeline.apply(triage("needs_info"), "--labels", path)
        assert pipeline.calls()[0].endswith(
            "--add-label=BUG --add-label=P1 --add-label=waiting --remove-label=P3"
        )
        # If the agent can't judge the severity, a person's choice stands.
        pipeline.apply(triage("needs_info", severity=None), "--labels", path)
        assert "P3" not in pipeline.calls()[0]

        del names["type"]["bug"]
        path.write_text(json.dumps(names))
        result = pipeline.apply(triage(), "--labels", path)
        assert result.returncode == 1 and "type must have the keys" in result.stderr

    @pytest.mark.parametrize(
        ("disposition", "expected"),
        [
            ("duplicate", "--duplicate-of=3"),
            ("decline", "--reason=not planned"),
            ("ready_for_agent", None),
        ],
    )
    def test_closes_only_when_asked(self, pipeline, disposition, expected):
        pipeline.apply(triage(disposition))
        assert not any("issue close" in call for call in pipeline.calls())
        pipeline.apply(triage(disposition), "--close")
        closed = [call for call in pipeline.calls() if "issue close" in call]
        assert closed == ([f"issue close {URL} {expected}"] if expected else [])

    def test_does_not_post_a_brief_meant_for_a_person(self, pipeline):
        result = pipeline.apply(triage("ready_for_human"))
        assert result.returncode == 0
        assert "SECRET" not in pipeline.posted()
        assert "Checkout returns a 500." not in pipeline.posted()

    def test_posts_the_questions(self, pipeline):
        pipeline.apply(triage("needs_info"))
        assert "1. Which card? Only some fail." in pipeline.posted()

    def test_does_not_notify_anyone(self, pipeline):
        pipeline.apply(triage("decline", rationale="Ask @sam, not `@Override`."))
        assert "@sam" not in pipeline.posted() and "`@Override`" in pipeline.posted()

    def test_finishes_an_interrupted_run(self, pipeline):
        (pipeline.gh / "fail-close").touch()
        assert pipeline.apply(triage("decline"), "--close").returncode == 1
        (pipeline.gh / "fail-close").unlink()

        before = json.loads((pipeline.out / "issue.json").read_text())["comments"]
        mine = comment("2", pipeline.posted().replace("\n", "\r\n"), mine=True)
        done = labels("BUG", "severity: high", "# won't fix")
        pipeline.set_issue(labels=done, comments=[*before, mine])
        result = pipeline.apply(triage("decline"), "--close")
        assert result.stdout == f"{URL}#2\n"
        assert pipeline.calls() == [f"issue close {URL} --reason=not planned"]

        pipeline.set_issue(labels=done, comments=[*before, mine], state="CLOSED")
        result = pipeline.apply(triage("decline"), "--close")
        assert result.returncode == 0 and pipeline.calls() == []

    @pytest.mark.parametrize(
        ("change", "message"),
        [
            ({"body": "Never mind."}, "body has changed"),
            ({"comments": []}, "edited or deleted"),
            ({"comments": [comment("1", "No, 3.")]}, "edited or deleted"),
            ({"state": "CLOSED"}, "no longer open"),
        ],
    )
    def test_refuses_if_the_issue_has_changed(self, pipeline, change, message):
        pipeline.set_issue(**change)
        result = pipeline.apply(triage())
        assert result.returncode == 1 and message in result.stderr
        assert pipeline.calls() == []

    def test_refuses_if_someone_copied_the_comment(self, pipeline):
        pipeline.apply(triage())
        before = json.loads((pipeline.out / "issue.json").read_text())["comments"]
        pipeline.set_issue(comments=[*before, comment("2", pipeline.posted())])
        result = pipeline.apply(triage())
        assert result.returncode == 1 and "new comment" in result.stderr

    def test_a_missing_label_stops_everything(self, pipeline):
        (pipeline.gh / "fail-edit").touch()
        result = pipeline.apply(triage())
        assert result.returncode == 1 and "no such thing" in result.stderr
        assert not (pipeline.gh / "comment").exists()

    def test_dry_run_does_not_contact_github(self, pipeline):
        result = pipeline.apply(triage("decline"), "--dry-run", "--close")
        assert result.returncode == 0, result.stderr
        assert "Add labels: BUG, severity: high, # won't fix" in result.stdout
        assert "Close: yes" in result.stdout and "supports it" in result.stdout
        assert (pipeline.gh / "calls").read_text() == ""

    def test_does_not_apply_an_aborted_triage(self, pipeline):
        result = pipeline.apply(aborted())
        assert result.returncode == 1 and "No issue." in result.stderr
        assert pipeline.calls() == []

    def test_bad_usage(self, pipeline):
        assert pipeline.run("apply.py", "--what").returncode == 2


def test_the_example_in_the_skill_is_valid(pipeline):
    example = json.loads(re.search(r"```json\n(.*?)```", SKILL.read_text(), re.S)[1])
    location = example["evidence"]["locations"][0]
    for path in {location["path"], *example["brief"]["likely_files"]}:
        file = pipeline.code / path
        file.parent.mkdir(exist_ok=True)
        file.write_text(location["quote"] + "\n")
    assert pipeline.checked(example)["evidence"]["locations"][0]["line"] == 1
