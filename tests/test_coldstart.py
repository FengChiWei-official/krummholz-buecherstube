"""Cold start: every instruction a zero-context reader follows is real, and the entry
command works on a fresh copy."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from conftest import FIXTURE, REPO, run_vault
from vaultkit import cli, rules

SKILL = REPO / ".agent/skills/vault-ops/SKILL.md"
TRIAGE_CATEGORIES = ("root", "todo_stale", "halfdone", "unhooked", "genre", "dead_todo")
STATUS_FIELDS = {"version", "contract", "state_location", "rhythm", "git", "check",
                 "triage", "trunk", "next_moves", "exit_codes"}

# What a zero-context reader is told to read before acting (SKILL §Load order).
LOAD_DOCS = [REPO / "AGENTS.md", REPO / "README.md",
             REPO / "doctrine/Agent Contract.md", REPO / "doctrine/Vault Design.md",
             REPO / "doctrine/Vault Workflow.md", REPO / "doctrine/Vault Extension.md",
             SKILL]


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def code_regions(text: str) -> list:
    """Inline code spans plus fenced blocks — the parts that look like commands."""
    return (re.findall(r"`([^`\n]+)`", text)
            + re.findall(r"```[a-zA-Z]*\n(.*?)```", text, re.S))


def subcommands() -> set:
    """Subcommand names declared by build_parser (the CLI's public surface)."""
    return set(re.findall(r'add_parser\(\s*"([^"]+)"',
                          _text(REPO / "tools/vaultkit/cli.py")))


def zones() -> set:
    return set(cli.ZONES)


def topics() -> set:
    return set(cli.HELP_TOPICS)


def load_order() -> list:
    """Paths named by the numbered items of SKILL §Load order."""
    text = _text(SKILL)
    start = text.index("## Load order")
    end = text.find("\n## ", start + len("## Load order"))
    paths = []
    for line in text[start:end if end != -1 else len(text)].splitlines():
        if not re.match(r"^\d+\. ", line):
            continue
        for token in re.findall(r"`([^`]+)`", line):
            if "/" in token or token.endswith(".md"):
                paths.append(token)
                break
    return paths


def _copy_fixture(tmp_path: Path) -> Path:
    root = tmp_path / "vault"
    shutil.copytree(FIXTURE, root)
    return root


def _record_source(root: Path) -> None:
    """Clear the fixture's seeded G2 violation with a real `source:`."""
    path = root / "archives/material/No Source Lit.md"
    path.write_text(_text(path).replace("aliases: []", "source: spec\naliases: []"),
                    encoding="utf-8")


def _git(root: Path, *args: str):
    return subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True)


def _commit_all(root: Path) -> None:
    assert _git(root, "init", "-q").returncode == 0
    assert _git(root, "add", "-A").returncode == 0
    commit = _git(root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "cold")
    assert commit.returncode == 0, commit.stderr


# ---------------------------------------------------------------- documented surface


def test_load_path_files_exist():
    """CS1: the load order may not name a file that is not there."""
    paths = load_order()
    assert len(paths) >= 7, paths
    assert "doctrine/Formal Model.md" in paths, "the spec is a conditional read, not a ghost"
    missing = [p for p in paths if not (REPO / p).exists()]
    assert not missing, missing


def test_every_doctrine_file_is_registered():
    """CS5 / T11: a doctrine file outside the four registration points is invisible."""
    stems = sorted(p.stem for p in (REPO / "doctrine").glob("*.md"))
    agents = _text(REPO / "AGENTS.md")
    readme = _text(REPO / "README.md").replace("%20", " ")
    design = _text(REPO / "doctrine/Vault Design.md")
    skill = _text(SKILL)
    for stem in stems:
        rel = f"doctrine/{stem}.md"
        assert rel in agents, f"AGENTS.md §Source of truth does not register {rel}"
        assert rel in readme, f"README.md does not register {rel}"
        assert f"[[{stem}]]" in design or design.startswith(f"# {stem}"), \
            f"Vault Design does not register {stem}"
        assert rel in skill, f"SKILL §Load order does not register {rel}"


def test_documented_invocations_are_real():
    """CS2: a command the docs teach must exist, with the flags it is shown with."""
    command = re.compile(r"(?:python3|tools/py\.sh)\s+tools/vault\.py\s+([a-z][a-z0-9-]*)")
    zone_flag = re.compile(r"--zone\s+([a-z][a-z0-9-]*)")
    help_topic = re.compile(r"vault\.py\s+help\s+([a-z][a-z0-9-]*)")
    commands, zone_flags, help_topics = set(), set(), set()
    for path in LOAD_DOCS:
        for region in code_regions(_text(path)):
            commands |= set(command.findall(region))
            zone_flags |= set(zone_flag.findall(region))
            help_topics |= set(help_topic.findall(region))
    assert commands and zone_flags and help_topics, (commands, zone_flags, help_topics)
    assert commands <= subcommands(), f"unknown subcommand: {sorted(commands - subcommands())}"
    assert zone_flags <= zones(), f"unknown --zone value: {sorted(zone_flags - zones())}"
    assert help_topics <= topics(), f"unknown help topic: {sorted(help_topics - topics())}"


def test_documented_file_paths_exist():
    """CS6: a repo path written in backticks is a claim about the tree."""
    path_token = re.compile(
        r"^((?:doctrine|tools|template|tests|\.agent|a_sticker|library|archives|zzz_output)/"
        r"[^\s`]+\.(?:md|py|sh|toml|json))$")
    seen = set()
    for doc in LOAD_DOCS:
        for span in re.findall(r"`([^`\n]+)`", _text(doc)):
            token = span.strip().rstrip(".,;:)")
            if not path_token.match(token):
                continue
            if any(ch in token for ch in ("<", "*", "…", "%")):
                continue
            seen.add(token)
    assert len(seen) >= 15, sorted(seen)
    missing = sorted(t for t in seen if not (REPO / t).exists())
    assert not missing, f"documented paths that do not exist: {missing}"


# ---------------------------------------------------------------- bootstrap behaviour


def test_bootstrap_on_unversioned_copy(tmp_path):
    """CS3: no git, no history — the documented entry commands still behave."""
    root = _copy_fixture(tmp_path)

    status = run_vault(root, "status", "--json")
    assert status.returncode == 0, status.stderr
    assert json.loads(status.stdout)["git"]["available"] is False

    failing = run_vault(root, "check")
    assert failing.returncode == 1, failing.stdout
    for gate in ("G1", "G2", "G3"):
        assert f"## {gate}" in failing.stdout, failing.stdout

    _record_source(root)
    clean = run_vault(root, "check")
    assert clean.returncode == 0, clean.stdout

    helped = run_vault(root, "help", "rawindex")
    assert helped.returncode == 0 and "rawindex" in helped.stdout

    triaged = run_vault(root, "triage")
    assert triaged.returncode == 0
    for category in TRIAGE_CATEGORIES:
        assert f"# {category}:" in triaged.stdout, triaged.stdout

    # Documented behaviour: without a revision to diff against, docs-check returns 2.
    docs = run_vault(root, "docs-check")
    assert docs.returncode == 2, docs.stdout
    assert "cannot diff" in docs.stdout


def test_bootstrap_on_fresh_clone(tmp_path):
    """CS3: a clone with git but no extra state — status reports git, docs-check is 0."""
    root = _copy_fixture(tmp_path)
    _record_source(root)
    _commit_all(root)

    status = run_vault(root, "status", "--json")
    assert status.returncode == 0, status.stderr
    assert json.loads(status.stdout)["git"]["available"] is True

    docs = run_vault(root, "docs-check", "--against", "HEAD")
    assert docs.returncode == 0, docs.stdout
    assert "0 violations" in docs.stdout

    assert run_vault(root, "check").returncode == 0


def test_status_json_contract(tmp_path):
    """CS4: the payload a cold-start AI reads has a stable shape."""
    root = _copy_fixture(tmp_path)
    proc = run_vault(root, "status", "--json")
    assert proc.returncode == 0, proc.stderr
    data = json.loads(proc.stdout)

    assert STATUS_FIELDS <= set(data), sorted(STATUS_FIELDS - set(data))
    assert set(data["exit_codes"]) == {"0", "1", "2"}
    assert {item["id"] for item in data["check"]} == {r.id for r in rules.RULES if r.title}
    for item in data["check"]:
        assert item["tier"] and isinstance(item["count"], int), item

    invoked = set(re.findall(r"python3 tools/vault\.py\s+([a-z][a-z0-9-]*)",
                             " ".join(data["next_moves"])))
    assert invoked <= subcommands(), sorted(invoked - subcommands())
