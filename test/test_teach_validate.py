"""
Test suite for the teach skill's teach-validate.sh script.

Most tests start from a minimal valid skill, break one thing, and assert that
the matching check is the only one to fail.
"""

import shutil
import subprocess

import pytest
from conftest import REPO_ROOT

SCRIPT = REPO_ROOT / "skills/teach/scripts/teach-validate.sh"

SKILL = """\
---
name: review-docs
description: >-
  Review documents. Use when the user asks for a review.
compatibility: >-
  requires Bash (git diff, git log), Read
license: CC0-1.0
---

# Review docs

Review the documents.

## Parameters

Infer the inputs from the conversation, working directory, and environment.
Do not prompt the user. If a required input is missing or ambiguous, abort and
report what you need.

- **Scope (REQUIRED)** — The documents to review.

## Success criteria

- The report MUST list every finding.

## Step-by-step instructions

1. Read the documents.

## Rules

- You MUST NOT edit the documents.

## Examples

```sh
git diff
```
"""

README = """\
# Review docs

## Interactivity

None.

## How to invoke

Ask for a review.

## Recommended models

Any.
"""


class Skill:
    """A skill directory, and shorthand for editing and validating it."""

    def __init__(self, path, tools):
        self.path = path
        self.tools = tools
        path.mkdir()
        (path / "SKILL.md").write_text(SKILL)
        (path / "README.md").write_text(README)

    def edit(self, old, new, file="SKILL.md"):
        """Replace the only occurrence of some text in a file."""

        target = self.path / file
        content = target.read_text()
        assert content.count(old) == 1, f"{old!r} is not unique in {file}"
        target.write_text(content.replace(old, new))

    def append(self, text, file="SKILL.md"):
        with open(self.path / file, "a") as f:
            f.write(text)

    def add(self, name, content=""):
        target = self.path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)

    def validate(self):
        return validate(self.tools, self.path)

    def assert_passes(self):
        result = self.validate()
        assert result.returncode == 0, result.stderr
        assert "Validation PASSED." in result.stderr
        assert reports(result, "FAIL") == []
        return result

    def assert_fails(self, *reasons):
        """Assert that these are the only failures, in this order."""

        result = self.validate()
        failures = reports(result, "FAIL")
        assert result.returncode == 1
        assert "Validation FAILED." in result.stderr
        assert len(failures) == len(reasons), failures
        for failure, reason in zip(failures, reasons):
            assert reason in failure


def validate(tools, *args):
    return subprocess.run(
        ["bash", str(SCRIPT), *map(str, args)],
        env={"PATH": str(tools), "LC_ALL": "C.UTF-8"},
        capture_output=True,
        text=True,
    )


def reports(result, level):
    prefix = f"  [{level}] "
    return [
        line.removeprefix(prefix)
        for line in result.stderr.splitlines()
        if line.startswith(prefix)
    ]


@pytest.fixture
def tools(tmp_path):
    """
    A PATH directory with only the programs the script needs. Leaving out
    skills-ref makes the results the same whether or not it is installed.
    """

    path = tmp_path / "tools"
    path.mkdir()
    for name in "awk basename bash cat grep head sed sort tr".split():
        (path / name).symlink_to(shutil.which(name))
    return path


@pytest.fixture
def skill(tmp_path, tools):
    return Skill(tmp_path / "review-docs", tools)


class TestInvocation:
    @pytest.mark.parametrize("args", [(), ("",), ("a", "b")])
    def test_bad_usage(self, tools, args):
        result = validate(tools, *args)
        assert result.returncode == 1
        assert "Usage:" in result.stderr

    @pytest.mark.parametrize("flag", ["-h", "--help"])
    def test_help(self, tools, flag):
        result = validate(tools, flag)
        assert result.returncode == 0
        assert "Usage:" in result.stdout

    def test_missing_directory(self, tools, tmp_path):
        result = validate(tools, tmp_path / "nope")
        assert result.returncode == 1
        assert "not a directory" in result.stderr

    def test_missing_skill_file(self, tools, tmp_path):
        result = validate(tools, tmp_path)
        assert result.returncode == 1
        assert "SKILL.md not found" in result.stderr


class TestValidSkill:
    def test_passes_without_warnings(self, skill):
        assert reports(skill.assert_passes(), "WARN") == []

    def test_accepts_a_trailing_slash(self, skill, tools):
        assert validate(tools, f"{skill.path}/").returncode == 0

    def test_accepts_the_interactive_preamble(self, skill):
        skill.edit(
            "Do not prompt the user. If a required input is missing or ambiguous, "
            "abort and\nreport what you need.",
            "Ask the user if a required input is missing or ambiguous.",
        )
        skill.assert_passes()


class TestSkillsRef:
    def install(self, tools, status):
        stub = tools / "skills-ref"
        stub.write_text(f'#!/bin/sh\necho "stub: $*"\nexit {status}\n')
        stub.chmod(0o755)

    def test_is_skipped_when_not_installed(self, skill):
        assert "skipping canonical checks" in skill.assert_passes().stderr

    def test_runs_when_installed(self, skill, tools):
        self.install(tools, 0)
        assert f"stub: validate {skill.path}" in skill.assert_passes().stdout

    def test_failure_fails_validation(self, skill, tools):
        self.install(tools, 1)
        skill.assert_fails()


class TestFrontMatter:
    @pytest.mark.parametrize(
        "field, text",
        [
            (
                "description",
                "description: >-\n"
                "  Review documents. Use when the user asks for a review.\n",
            ),
            ("license", "license: CC0-1.0\n"),
            (
                "compatibility",
                "compatibility: >-\n  requires Bash (git diff, git log), Read\n",
            ),
        ],
    )
    def test_missing_field(self, skill, field, text):
        skill.edit(text, "")
        skill.assert_fails(f"missing '{field}'")

    def test_empty_field(self, skill):
        skill.edit("license: CC0-1.0", "license:")
        skill.assert_fails("missing 'license'")

    def test_ignores_fields_outside_the_opening_block(self, skill):
        skill.edit("license: CC0-1.0\n", "")
        skill.append("\n---\nlicense: CC0-1.0\n---\n")
        skill.assert_fails("missing 'license'")

    def test_name_must_match_the_directory(self, skill):
        skill.edit("name: review-docs", "name: review-code")
        skill.assert_fails("'review-code' must match directory 'review-docs'")

    @pytest.mark.parametrize(
        "name", ['"review-docs"', "'review-docs'", "review-docs # x"]
    )
    def test_name_may_be_quoted_or_commented(self, skill, name):
        skill.edit("name: review-docs", f"name: {name}")
        skill.assert_passes()

    def test_heading_mismatch_only_warns(self, skill):
        skill.edit("# Review docs", "# Review Docs")
        (warning,) = reports(skill.assert_passes(), "WARN")
        assert "H1 is 'Review Docs'; expected 'Review docs'" in warning

    def test_yaml_comment_is_not_the_heading(self, skill):
        skill.edit("name: review-docs", "# A comment.\nname: review-docs")
        assert reports(skill.assert_passes(), "WARN") == []

    @pytest.mark.parametrize(
        "value, unknown",
        [
            ("requires git, Read", "git"),
            ("requires Read and Bash (git) or Fetch", "Fetch"),
        ],
    )
    def test_unknown_tool_only_warns(self, skill, value, unknown):
        skill.edit("requires Bash (git diff, git log), Read", value)
        (warning,) = reports(skill.assert_passes(), "WARN")
        assert warning.endswith(f"non-tool value(s): {unknown}")


class TestStructure:
    @pytest.mark.parametrize("lines, passes", [(500, True), (501, False)])
    def test_line_limit(self, skill, lines, passes):
        # No final newline, so the last line must still be counted.
        used = SKILL.count("\n")
        skill.append("\n" * (lines - used - 1) + "End.")
        if passes:
            skill.assert_passes()
        else:
            skill.assert_fails("501 lines")

    @pytest.mark.parametrize("name", ["Parameters", "Success criteria"])
    def test_required_section(self, skill, name):
        head, _, rest = SKILL.partition(f"## {name}\n")
        _, _, tail = rest.partition("\n## ")
        (skill.path / "SKILL.md").write_text(f"{head}## {tail}")
        skill.assert_fails(f"Missing '## {name}'")

    def test_needs_steps_or_rules(self, skill):
        skill.edit("## Rules\n\n- You MUST NOT edit the documents.\n\n", "")
        skill.assert_passes()
        skill.edit("## Step-by-step instructions\n\n1. Read the documents.\n\n", "")
        skill.assert_fails("Missing both")

    def test_unknown_section(self, skill):
        skill.append("\n## Notes\n")
        skill.assert_fails("unrecognized section(s): Notes")

    def test_sections_out_of_order(self, skill):
        skill.append("\n## Edge cases\n\n- If x, then y.\n")
        skill.assert_fails("SKILL.md sections are out of order")

    def test_duplicate_section(self, skill):
        skill.append("\n## Examples\n")
        skill.assert_fails("SKILL.md sections are out of order")

    def test_output_section(self, skill):
        skill.append("\n## Output\n")
        skill.assert_fails("unrecognized section(s): Output", "Has an output section")

    def test_output_label(self, skill):
        skill.edit("Review the documents.\n", "**Output**: a report.\n")
        skill.assert_fails("Has an output section")

    def test_output_label_early_in_a_long_skill(self, skill):
        skill.edit("Review the documents.\n", "**Output**: a report.\n")
        skill.append(("x" * 1000 + "\n") * 300)
        skill.assert_fails("Has an output section")

    def test_bold_labels_after_parameters(self, skill):
        skill.edit("- You MUST NOT edit", "- **Edits** — You MUST NOT edit")
        skill.assert_fails("1 bold-lead bullet(s)")


class TestMarkdownParsing:
    """Fenced examples and author notes must not count as part of the skill."""

    def test_ignores_headings_in_fences(self, skill):
        skill.append("\n````md\n```sh\n## Notes\n```\n## More notes\n````\n")
        skill.assert_passes()

    def test_fenced_section_does_not_satisfy_a_requirement(self, skill):
        skill.edit("## Success criteria", "```md\n## Success criteria\n```")
        assert "Missing '## Success criteria' section" in reports(
            skill.validate(), "FAIL"
        )

    @pytest.mark.parametrize("note", ["<!-- ## Notes -->", "<!--\n## Notes\n-->"])
    def test_ignores_headings_in_comments(self, skill, note):
        skill.append(f"\n{note}\n")
        skill.assert_passes()

    def test_reads_on_after_a_comment(self, skill):
        skill.append("\n<!-- One. --> <!--\nTwo.\n-->\n\n## Notes\n")
        skill.assert_fails("unrecognized section(s): Notes")

    def test_comment_marker_in_a_code_span_is_text(self, skill):
        # Otherwise, everything after the marker would go unchecked.
        skill.edit("1. Read the documents.", "1. Look for `<!--` in the documents.")
        skill.append("\n## Notes\n")
        skill.assert_fails("unrecognized section(s): Notes")

    def test_code_span_may_contain_shorter_runs_of_backticks(self, skill):
        skill.edit("1. Read the documents.", "1. Look for `` ` <!-- `` in them.")
        skill.append("\n## Notes\n")
        skill.assert_fails("unrecognized section(s): Notes")

    @pytest.mark.parametrize("text", ["`code` <!--", "a stray ` <!--"])
    def test_comment_may_follow_backticks(self, skill, text):
        skill.append(f"\n{text}\n## Notes\n-->\n")
        skill.assert_passes()


class TestFenceLanguages:
    @pytest.mark.parametrize("file", ["SKILL.md", "README.md"])
    @pytest.mark.parametrize(
        "fence, problem",
        [
            ("```\nx\n```\n", "[missing language]"),
            ("```text\nx\n```\n", "text"),
            ("```sh\nx\n", "[unclosed fence]"),
            ("```sh\nx\n~~~\n", "[unclosed fence]"),
        ],
    )
    def test_invalid_fence(self, skill, file, fence, problem):
        skill.append(f"\n{fence}", file)
        skill.assert_fails(f"Invalid code fence(s) in {file}: {problem}")

    def test_accepts_indented_and_tilde_fences(self, skill):
        skill.append("\n   ```yaml\n   a: 1\n   ```\n\n~~~json\n{}\n~~~\n")
        skill.assert_passes()


class TestParameters:
    def test_preamble_must_match_the_template(self, skill):
        skill.edit("Do not prompt the user.", "Never prompt the user.")
        skill.assert_fails("must open with a preamble")

    def test_preamble_may_continue(self, skill):
        skill.edit("report what you need.", "report what you need. Be brief.")
        skill.assert_passes()

    @pytest.mark.parametrize(
        "label",
        [
            "**Scope** — The",
            "**Scope (MAYBE)** — The",
            "**Scope (REQUIRED)** - The",
            "Scope (REQUIRED) — The",
        ],
    )
    def test_malformed_label(self, skill, label):
        skill.edit("**Scope (REQUIRED)** — The", label)
        skill.assert_fails("Parameter must look like")

    def test_label_may_wrap(self, skill):
        skill.edit(
            "**Scope (REQUIRED)** — The", "**Scope of review\n  (OPTIONAL)** — The"
        )
        skill.assert_passes()


class TestRequirementLevels:
    @pytest.mark.parametrize("item", ["report MUST list", "You MUST NOT edit"])
    def test_every_item_needs_one(self, skill, item):
        skill.edit(item, item.replace("MUST", "must"))
        skill.assert_fails("Missing requirement level")

    def test_may_be_on_a_continuation_line(self, skill):
        skill.edit("- You MUST NOT edit", "- In every case, you\n  MUST NOT edit")
        skill.assert_passes()

    def test_is_not_borrowed_from_the_next_rule(self, skill):
        skill.edit("- You MUST NOT edit", "- Be kind.\n- You MUST NOT edit")
        skill.assert_fails("- Be kind.")

    def test_is_not_borrowed_from_a_subheading(self, skill):
        skill.edit(
            "- You MUST NOT edit", "- Be kind.\n\n### MUST\n\n- You MUST NOT edit"
        )
        skill.assert_fails("- Be kind.")

    def test_section_needs_a_bullet(self, skill):
        skill.edit("- You MUST NOT edit", "You MUST NOT edit")
        skill.assert_fails("## Rules needs at least one bullet")

    def test_keyword_in_steps_only_warns(self, skill):
        skill.edit("1. Read the", "1. You MUST read the")
        (warning,) = reports(skill.assert_passes(), "WARN")
        assert warning.startswith("1 line(s) of step-by-step")

    def test_quoted_keyword_in_steps_is_allowed(self, skill):
        skill.edit("1. Read the", "1. Look for `MUST` in the")
        assert reports(skill.assert_passes(), "WARN") == []


class TestBundledResources:
    @pytest.mark.parametrize(
        "path",
        [
            "scripts/review-docs-run.sh",
            "scripts/review-docs.sh",
            "references/review-docs/guide.md",
        ],
    )
    def test_accepts_a_namespaced_and_referenced_resource(self, skill, path):
        skill.add(path)
        skill.append(f"\nSee [it](./{path}).\n")
        skill.assert_passes()

    @pytest.mark.parametrize("name", ["run.sh", "review-docsrun.sh", "review.sh"])
    def test_name_must_be_namespaced(self, skill, name):
        skill.add(f"scripts/{name}")
        skill.append(f"\nRun `scripts/{name}`.\n")
        skill.assert_fails(f"scripts/{name} must use 'review-docs'")

    @pytest.mark.parametrize(
        "mention",
        [
            "review-docs-run.sh",
            "scripts/review-docs-run.sh.bak",
            "other-scripts/review-docs-run.sh",
        ],
    )
    def test_must_be_referenced_by_path(self, skill, mention):
        skill.add("scripts/review-docs-run.sh")
        skill.append(f"\nRun `{mention}`.\n")
        skill.assert_fails("scripts/review-docs-run.sh is not referenced")


class TestReadme:
    def test_is_required(self, skill):
        (skill.path / "README.md").unlink()
        skill.assert_fails("Missing sibling README.md")

    @pytest.mark.parametrize(
        "name", ["Interactivity", "How to invoke", "Recommended models"]
    )
    def test_required_section(self, skill, name):
        skill.edit(f"## {name}\n", "", "README.md")
        skill.assert_fails(f"README.md is missing '## {name}'")

    def test_unknown_section(self, skill):
        skill.append("\n## Notes\n", "README.md")
        skill.assert_fails("README.md has unrecognized section(s): Notes")

    def test_optional_section_in_order(self, skill):
        skill.edit("## Recommended", "## Examples\n\n## Recommended", "README.md")
        skill.assert_passes()

    def test_output_section_in_order(self, skill):
        skill.edit("## How to", "## Output\n\nA report.\n\n## How to", "README.md")
        skill.assert_passes()

    def test_optional_section_out_of_order(self, skill):
        skill.append("\n## Examples\n", "README.md")
        skill.assert_fails("README.md sections are out of order")
