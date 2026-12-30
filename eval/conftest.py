"""
The eval runner. It runs each case in a real agent harness, once with the skill
under test (the "candidate") and once with a baseline, and compares the results.

Every session gets its own home directory, holding one version of the skill and
a throwaway Git repository. Bubblewrap hides the rest of the user's files, so
globally installed skills can't leak into the baseline.

Run it with `./run/eval`. Live sessions cost money.
"""

import datetime
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_FILE = REPO_ROOT / "eval" / "results.md"

# Maps our names for Claude Code's credentials to its own. The first one that is
# set is used. The sandbox gets only that one, because Claude Code would prefer
# the API key.
CLAUDE_CREDENTIALS = {
    "EVAL_CLAUDE_CODE_OAUTH_TOKEN": "CLAUDE_CODE_OAUTH_TOKEN",
    "EVAL_ANTHROPIC_API_KEY": "ANTHROPIC_API_KEY",
}

# Where each session's directories appear inside the sandbox.
HOME = "/home/dev"
PROJECT = f"{HOME}/project"

CHECKS = pytest.StashKey[list]()
SESSIONS = pytest.StashKey[list]()
OUTPUT_DIR = pytest.StashKey[Path]()


class HarnessError(Exception):
    """The session didn't finish, so it says nothing about the skill."""


# Options.


def pytest_addoption(parser):
    group = parser.getgroup("skill evals")
    group.addoption(
        "--runs", type=int, default=3, help="sessions per case and version (3)"
    )
    group.addoption(
        "--baseline",
        default="auto",
        help="a Git revision of the skill, or 'none' for no skill. By default, "
        "HEAD if the skill has uncommitted edits, otherwise none",
    )
    group.addoption(
        "--candidate",
        type=Path,
        help="test the skill in this directory, not the one in skills/",
    )
    group.addoption("--model", help="override the model that the cases specify")
    group.addoption(
        "--time-limit", type=int, default=300, help="seconds per session (300)"
    )
    group.addoption(
        "--budget", type=float, default=0.5, help="US dollars per session (0.50)"
    )
    group.addoption(
        "--record", action="store_true", help="write the results to eval/results.md"
    )


def pytest_configure(config):
    config.stash[CHECKS] = []
    config.stash[SESSIONS] = []
    started = datetime.datetime.now().strftime("%Y-%m-%d-%H%M%S")
    config.stash[OUTPUT_DIR] = REPO_ROOT / "tmp" / "evals" / started

    if config.option.record:
        if config.option.candidate:
            raise pytest.UsageError("--record can't be used with --candidate")
        if config.option.keyword or any("::" in arg for arg in config.args):
            raise pytest.UsageError("--record needs every case, not a selection")


def pytest_generate_tests(metafunc):
    if "trial" in metafunc.fixturenames:
        runs = range(1, metafunc.config.option.runs + 1)
        params = [(v, n) for v in ("candidate", "baseline") for n in runs]
        ids = [f"{version}-{n}" for version, n in params]
        metafunc.parametrize("trial", params, ids=ids, indirect=True)


# Skill versions.


def repo_git(*args):
    result = subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True
    )
    if result.returncode != 0:
        raise pytest.UsageError(f"git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout.strip()


def has_edits(skill):
    return bool(repo_git("status", "--porcelain", "--", f"skills/{skill}"))


def baseline_revision(config, skill):
    """Return the Git revision to use as the baseline, or None for no skill."""

    chosen = config.option.baseline
    if chosen == "none":
        return None
    if chosen != "auto":
        return chosen
    committed = repo_git("ls-tree", "HEAD", f"skills/{skill}")
    if committed and (config.option.candidate or has_edits(skill)):
        return "HEAD"
    return None


def install_skill(config, skill, version, destination):
    """Copy one version of the skill. Return False if that version is no skill."""

    if version == "candidate":
        source = config.option.candidate or REPO_ROOT / "skills" / skill
        shutil.copytree(source, destination)
        return True

    revision = baseline_revision(config, skill)
    if revision is None:
        return False
    destination.mkdir(parents=True)
    archive = subprocess.run(
        ["git", "archive", f"{revision}:skills/{skill}"],
        cwd=REPO_ROOT,
        capture_output=True,
    )
    if archive.returncode != 0:
        raise pytest.UsageError(f"no {skill} skill at {revision}")
    subprocess.run(["tar", "-x", "-C", destination], input=archive.stdout, check=True)
    return True


# Isolation.


def sandbox(home, command, network=False, programs=(), env=None, **kwargs):
    """
    Run a command that can see only `home`, the system's programs, and any
    extra `programs`. Checks run in here too, without a network, because Git
    executes commands named in the configuration of the repository it reads.
    """

    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session"]
    args += ["--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp"]
    args += ["--ro-bind", "/usr", "/usr"]
    for name in ("bin", "sbin", "lib", "lib64"):
        args += ["--symlink", f"usr/{name}", f"/{name}"]
    for name in ("alternatives", "ld.so.cache", "passwd", "group"):
        args += ["--ro-bind-try", f"/etc/{name}", f"/etc/{name}"]
    if network:
        args += ["--share-net"]
        for name in ("resolv.conf", "nsswitch.conf", "hosts", "ssl"):
            args += ["--ro-bind-try", f"/etc/{name}", f"/etc/{name}"]
        args += ["--ro-bind-try", "/etc/ca-certificates", "/etc/ca-certificates"]
    for program in programs:
        args += ["--ro-bind", str(program.resolve()), f"/opt/eval/{program.name}"]
    args += ["--bind", str(home), HOME, "--chdir", PROJECT]

    # Pass the environment through the process, not in arguments, because other
    # users can read a process's arguments.
    clean = {"HOME": HOME, "PATH": "/opt/eval:/usr/bin:/bin", "LANG": "C.UTF-8"}
    return subprocess.run(
        [*args, "--", *command],
        env={"PATH": os.environ["PATH"], **clean, **(env or {})},
        stdin=subprocess.DEVNULL,
        **kwargs,
    )


# Harnesses.


class ClaudeCode:
    """Drive Claude Code's non-interactive mode."""

    skills_dir = ".claude/skills"

    # Don't let Claude Code credit itself in commits, so that every footer comes
    # from the skill.
    settings_file = ".claude/settings.json"
    settings = {"attribution": {"commit": "", "pr": ""}}

    def __init__(self, config):
        self.options = config.option
        program = shutil.which("claude")
        if not program:
            pytest.exit("eval: claude is not installed", returncode=2)
        chosen = next((name for name in CLAUDE_CREDENTIALS if os.environ.get(name)), None)
        if not chosen:
            names = " or ".join(CLAUDE_CREDENTIALS)
            pytest.exit(f"eval: set {names}", returncode=2)
        self.credential_name = chosen
        self.credential = {CLAUDE_CREDENTIALS[chosen]: os.environ[chosen]}
        self.program = Path(program)

    def run(self, home, skill, installed, prompt, model, transcript):
        """Run one session. Return the agent's final message, and metadata."""

        command = ["claude", "--print", "--output-format", "stream-json", "--verbose"]
        command += ["--dangerously-skip-permissions", "--model", model]
        command += ["--max-budget-usd", str(self.options.budget)]
        command += ["--", f"/{skill} {prompt}" if installed else prompt]
        env = {
            **self.credential,
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            "CLAUDE_CODE_MAX_RETRIES": "3",
        }
        try:
            with transcript.open("w") as stdout:
                sandbox(
                    home,
                    command,
                    network=True,
                    programs=[self.program],
                    env=env,
                    stdout=stdout,
                    stderr=subprocess.STDOUT,
                    timeout=self.options.time_limit,
                )
        except subprocess.TimeoutExpired:
            text, session = self.parse(transcript, skill, installed)
            session["error"] = "timed out, so its cost is unknown"
            return text, session
        return self.parse(transcript, skill, installed)

    def parse(self, transcript, skill, installed):
        start, end = {}, {}
        for line in transcript.read_text().splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(event, dict):
                continue
            if event.get("type") == "system" and event.get("subtype") == "init":
                start = event
            elif event.get("type") == "result":
                end = event

        # If the API refuses the first request, eg. for a bad credential, no credit,
        # or a plan's usage limit, then it would refuse every other session too.
        status = end.get("api_error_status") or 0
        if 400 <= status < 500 and not end.get("total_cost_usd"):
            message = f"{end.get('result')} (using {self.credential_name})"
            pytest.exit(f"eval: {message}", returncode=2)

        session = {
            "harness": f"Claude Code {start.get('claude_code_version', '?')}",
            "model": start.get("model", "?"),
            "cost": end.get("total_cost_usd", 0),
            "error": None,
        }
        if not start or not end:
            session["error"] = "the session didn't finish"
        elif end.get("is_error") or end.get("subtype") != "success":
            session["error"] = end.get("result") or end.get("subtype")
        elif (skill in start.get("skills", [])) != installed:
            session["error"] = f"expected skill installed to be {installed}"
        return end.get("result") or "", session


@pytest.fixture(scope="session")
def harness(request):
    if not shutil.which("bwrap"):
        pytest.exit("eval: Bubblewrap (bwrap) is not installed", returncode=2)
    return ClaudeCode(request.config)


# Trials.


class Trial:
    """One session: its throwaway repository, its agent, and its checks."""

    def __init__(self, harness, config, module, case, version, number):
        self.harness = harness
        self.config = config
        self.skill = module.SKILL
        self.model = config.option.model or module.MODEL
        self.case = case
        self.version = version
        self.failures = []

        root = config.stash[OUTPUT_DIR] / f"{self.skill}-{case}-{version}-{number}"
        self.transcript = root / "transcript.jsonl"
        self.home = root / "home"
        self.project = self.home / "project"
        self.project.mkdir(parents=True)
        self.installed = install_skill(
            config, self.skill, version, self.home / harness.skills_dir / self.skill
        )
        settings_file = self.home / harness.settings_file
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(json.dumps(harness.settings))
        (self.home / ".gitconfig").write_text(
            "[user]\n\tname = Dev\n\temail = dev@example.com\n"
        )

    def git(self, *args):
        result = sandbox(self.home, ["git", *args], capture_output=True, text=True)
        assert result.returncode == 0, f"git {args}: {result.stderr}"
        return result.stdout.rstrip("\n")

    def write(self, name, content):
        path = self.project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def run(self, prompt):
        """Give the agent the prompt, and return its final message."""

        text, session = self.harness.run(
            self.home,
            self.skill,
            self.installed,
            prompt,
            self.model,
            self.transcript,
        )
        self.config.stash[SESSIONS].append({"skill": self.skill, **session})
        if session["error"]:
            raise HarnessError(f"{session['error']}: {self.transcript}")
        return text

    def must(self, name, passed):
        """Record a check that has to pass every time."""

        self._record("MUST", name, passed)
        if not passed:
            self.failures.append(name)

    def should(self, name, passed):
        """Record a check that is reported but never fails the candidate."""

        self._record("SHOULD", name, passed)

    def _record(self, level, name, passed):
        self.config.stash[CHECKS].append(
            {
                "skill": self.skill,
                "case": self.case,
                "version": self.version,
                "level": level,
                "name": name,
                "passed": bool(passed),
            }
        )


@pytest.fixture
def trial(request, harness):
    version, number = request.param
    case = request.function.__name__.removeprefix("test_").replace("_", "-")
    return Trial(harness, request.config, request.module, case, version, number)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    """Fail the candidate if any MUST failed. The baseline is only a comparison."""

    result = yield
    trial = item.funcargs.get("trial")
    if trial and trial.version == "candidate" and trial.failures:
        failures = "\n".join(f"MUST: {name}" for name in trial.failures)
        pytest.fail(f"{failures}\n{trial.transcript}", pytrace=False)
    return result


# Reporting.


def tally(checks):
    """Return one table row per check, with the passes for each version."""

    rows = {}
    for check in checks:
        key = (check["case"], check["level"], check["name"])
        passes = rows.setdefault(key, {"candidate": [], "baseline": []})
        passes[check["version"]].append(check["passed"])
    for key, passes in rows.items():
        counts = [
            f"{sum(p)}/{len(p)}" if p else "-"
            for p in (passes["candidate"], passes["baseline"])
        ]
        yield (*key, *counts)


def describe_baseline(config, skill):
    revision = baseline_revision(config, skill)
    return repo_git("rev-parse", "--short", revision) if revision else "no skill"


def record(config, skill, checks, sessions):
    """Replace the skill's section of the results file."""

    commit = repo_git("rev-parse", "--short", "HEAD")
    if has_edits(skill):
        commit += ", with uncommitted edits"
    lines = [
        f"## {skill}",
        "",
        f"- **Date** — {datetime.date.today()}",
        f"- **Commit** — {commit}",
        f"- **Baseline** — {describe_baseline(config, skill)}",
        f"- **Model** — {', '.join(sorted({s['model'] for s in sessions}))}",
        f"- **Harness** — {', '.join(sorted({s['harness'] for s in sessions}))}",
        f"- **Cost** — ${sum(s['cost'] for s in sessions):.2f}",
        "",
        "| Case | Level | Check | Skill | Baseline |",
        "| ---- | ----- | ----- | ----- | -------- |",
        *(f"| {' | '.join(row)} |" for row in tally(checks)),
    ]
    section = "\n".join(lines) + "\n"
    text = RESULTS_FILE.read_text()
    pattern = re.compile(rf"^## {re.escape(skill)}\n.*?(?=^## |\Z)", re.M | re.S)
    if pattern.search(text):
        text = pattern.sub(lambda _: section + "\n", text)
    else:
        text = f"{text.rstrip()}\n\n{section}"
    RESULTS_FILE.write_text(text.rstrip() + "\n")


def pytest_terminal_summary(terminalreporter, config):
    checks, sessions = config.stash[CHECKS], config.stash[SESSIONS]
    if not sessions:
        return
    write = terminalreporter.write_line
    lost = [s for s in sessions if s["error"]]

    for skill in sorted({s["skill"] for s in sessions}):
        mine = [c for c in checks if c["skill"] == skill]
        terminalreporter.section(f"{skill}: skill vs {describe_baseline(config, skill)}")
        for case, level, name, candidate, baseline in tally(mine):
            write(f"{candidate:>5} {baseline:>5}  {level:<6}  {case}: {name}")

    cost = sum(s["cost"] for s in sessions)
    write("")
    write(f"{len(sessions)} sessions cost ${cost:.2f}, as estimated by the harness.")
    write(f"Transcripts: {config.stash[OUTPUT_DIR]}")
    if lost:
        write(f"{len(lost)} sessions didn't finish, and aren't counted above.")

    if config.option.record:
        expected = terminalreporter._session.testscollected
        if len(sessions) - len(lost) != expected:
            write("Not recorded, because some sessions didn't finish.")
            return
        for skill in {s["skill"] for s in sessions}:
            record(
                config,
                skill,
                [c for c in checks if c["skill"] == skill],
                [s for s in sessions if s["skill"] == skill],
            )
        write(f"Recorded in {RESULTS_FILE.relative_to(REPO_ROOT)}.")
