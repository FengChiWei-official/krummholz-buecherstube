"""Doc↔tool consistency: the checks that must never drift silently.

Machine version of `doctrine/Vault Extension.md` §自检 — they run in CI via
pytest, so a doc that contradicts `rules.py` or `vault.toml` fails the build
instead of waiting for someone to notice months later. The commit-level half of
the sync map is `vault.py docs-check`.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

import pytest

from conftest import REPO, run_vault
from vaultkit import cli, config, rules

# Files that carry a copy of the rule list / wording (the T2 sync row).
COMPLETE = (
    REPO / "README.md",
    REPO / "AGENTS.md",
    REPO / "doctrine/Vault Design.md",
    REPO / "doctrine/Agent Contract.md",
    REPO / "a_sticker/or/记忆底座-首批卡片.md",
)
RULE_DOCS = COMPLETE + (
    REPO / "doctrine/Vault Extension.md",
    REPO / "doctrine/Formal Model.md",
    REPO / "tools/vaultkit/cli.py",
)
DOCTRINE = tuple(sorted((REPO / "doctrine").glob("*.md")))
SKILL = REPO / ".agent/skills/vault-ops/SKILL.md"

TOKEN = re.compile(r"(?<![A-Za-z0-9_])([GI]\d+[a-c]?)(?![0-9A-Za-z_])")
RANGE = re.compile(r"(?<![A-Za-z0-9_])([GI]\d+[a-c]?)\s*[–—-]\s*([GI]\d+[a-c]?)(?![0-9A-Za-z_])")
# Threshold values live once, in tools/vault.toml. Docs may cite the *key* only.
THRESHOLD_COPY = re.compile(r"(^|[^0-9])90([^0-9]|$)|0\.97|(^|[^0-9])0\.9([^0-9]|$)")
SYNC_ROW_REF = re.compile(r"\bT\d+\b")


def prose(path: Path) -> str:
    """File text minus fenced code blocks (an example is not a claim)."""
    out, fence = [], None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            fence = None if fence else "```"
            continue
        if fence is None:
            out.append(line)
    return "\n".join(out)


def _named(path: Path) -> str:
    return path.name


@pytest.fixture()
def sync_cfg():
    return config.load(root=REPO)


# ---------------------------------------------------------------- doc content


@pytest.mark.parametrize("path", COMPLETE, ids=_named)
def test_every_rule_id_is_named_in_the_docs(path):
    """A rule that exists but is not written down anywhere is a hidden rule."""
    text = prose(path)
    missing = [r.id for r in rules.RULES if r.id not in text]
    assert not missing, f"{path.name} does not name {missing}"


@pytest.mark.parametrize("path", RULE_DOCS, ids=_named)
def test_docs_name_no_rule_id_that_does_not_exist(path):
    """Ghost ids (v5 leftovers like `I1`) are how a doc lies about the registry."""
    known = {r.id for r in rules.RULES}
    ghosts = sorted({t for t in TOKEN.findall(prose(path)) if t not in known})
    assert not ghosts, f"{path.name} names unknown rule ids: {ghosts}"


@pytest.mark.parametrize("path", RULE_DOCS, ids=_named)
def test_docs_write_no_rule_id_ranges(path):
    """`I1–I4` style ranges cannot be checked for membership and go stale first."""
    assert not RANGE.findall(prose(path)), f"{path.name} writes a rule-id range"


@pytest.mark.parametrize("path", sorted(set(RULE_DOCS) | set(DOCTRINE) | {SKILL}), ids=_named)
def test_docs_carry_no_threshold_value_copies(path):
    hits = [f"{i}: {ln.strip()}" for i, ln in enumerate(prose(path).splitlines(), 1)
            if THRESHOLD_COPY.search(ln)]
    assert not hits, f"{path.name} copies a threshold value: {hits}"


@pytest.mark.parametrize("path", sorted(set(RULE_DOCS) | set(DOCTRINE) | {SKILL}), ids=_named)
def test_docs_cite_fold_names_by_key_not_by_value(path, sync_cfg):
    """Zone names live in `tools/vault.toml [zones]`; docs must cite the keys."""
    names = [sync_cfg.zones["digit_fold"], sync_cfg.zones["cjk_fold"]]
    hits = [f"{i}: {ln.strip()}" for i, ln in enumerate(prose(path).splitlines(), 1)
            if any(name in ln for name in names)]
    assert not hits, f"{path.name} copies a zone name: {hits}"


# ---------------------------------------------------------------- release versioning

# `doctrine/Vault Extension.md` §发版 pins the norm (ledger D39); these are the
# parts a machine can check. SemVer 2.0.0 §2: X.Y.Z, no leading zeroes.
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
CHANGELOG = REPO / "tools/CHANGELOG.md"
RELEASED = re.compile(r"^## v(\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$", re.M)
DOCTRINE_VERSION = re.compile(r"^> 版本：(v\d+)（(\d{4}-\d{2}-\d{2})）。", re.M)


def _released_sections() -> list:
    return RELEASED.findall(CHANGELOG.read_text(encoding="utf-8"))


def test_the_tool_version_is_semver():
    assert SEMVER.match(cli.__version__), cli.__version__


def test_the_first_changelog_release_is_the_tool_version():
    """`__version__` is the *last released* version; unreleased work stays above it."""
    sections = _released_sections()
    assert sections, "tools/CHANGELOG.md has no `## vX.Y.Z (date)` section"
    assert sections[0][0] == cli.__version__


def test_the_changelog_lists_versions_newest_first():
    versions = [tuple(int(part) for part in version.split("."))
                for version, _ in _released_sections()]
    assert versions == sorted(versions, reverse=True), versions


def test_every_doctrine_file_shares_one_version():
    """A partial doctrine bump (four files at one version, one behind) is the drift."""
    versions = set()
    for path in DOCTRINE:
        header = DOCTRINE_VERSION.search(path.read_text(encoding="utf-8"))
        assert header, f"{path.name} has no `> 版本：vN（date）。` header"
        versions.add(header.group(1))
    assert len(versions) == 1, f"doctrine files disagree: {sorted(versions)}"


# ---------------------------------------------------------------- sync map


def _subcommands() -> set:
    """Subcommand names declared by build_parser (the CLI's public surface)."""
    return set(re.findall(r'add_parser\(\s*"([^"]+)"',
                          (REPO / "tools/vaultkit/cli.py").read_text(encoding="utf-8")))


# ---------------------------------------------------------------- teaching surface

# Subcommands allowed to have no `help <topic>`. `help` documents itself: bare
# `vault.py help` prints the module docstring, every topic and the exit codes.
HELP_EXEMPT = {"help"}

# Bare invocation per subcommand, for the fixture-vault smoke run. A new
# subcommand must be added here — that is the point of the equality assert.
BARE = {
    "check": (),
    "docs-check": (),
    "help": ("rawindex",),
    "index-candidates": ("Raw Index of Alpha",),
    "links-candidates": ("Node",),
    "new": ("Fresh Note",),
    "place": ("Node A",),
    "random": (),
    "rawindex": (),
    "rename": ("Node Zero", "Zero Two"),
    "retrieve": ("Node",),
    "status": (),
    "suggest": ("Node A",),
    "triage": (),
}


def test_every_subcommand_has_a_help_topic():
    """A feature nobody can look up is a feature nobody learns."""
    missing = sorted(_subcommands() - set(cli.HELP_TOPICS) - HELP_EXEMPT)
    assert not missing, f"no `help <topic>` and not exempt: {missing}"


def test_the_help_exemption_list_has_no_dead_entries():
    assert HELP_EXEMPT == _subcommands() - set(cli.HELP_TOPICS)


def test_every_subcommand_appears_in_the_skill():
    """The skill is what an AI actually loads — a command missing there is invisible."""
    skill = SKILL.read_text(encoding="utf-8")
    missing = sorted(c for c in _subcommands()
                     if not re.search(rf"vault\.py {re.escape(c)}\b", skill))
    assert not missing, f"not mentioned in {SKILL.name}: {missing}"


def test_every_subcommand_is_listed_in_the_bare_run_table():
    assert set(BARE) == _subcommands(), "add the new subcommand to BARE (and run it)"


# ---------------------------------------------------------------- help topics

# The docs enumerate the `help <topic>` list. That enumeration is a copy of
# `cli.HELP_TOPICS` — the single source — so it is checked instead of trusted:
# a stale copy is how `retrieve` stayed invisible to a cold-start AI (the docs
# listed 9 topics while the CLI had 15), and a topic nobody lists is a feature
# nobody looks up.
HELP_LIST_DOCS = (
    REPO / "README.md",
    REPO / "doctrine/Agent Contract.md",
    SKILL,
)
# Words that belong to the documenting sentence, not to the topic list.
HELP_LIST_NOISE = {"for", "inline", "help"}
HELP_WORD = re.compile(r"[a-z][a-z0-9-]*")


def _listed_help_topics(path: Path) -> set:
    """Topics enumerated by the line(s) that document the `help <topic>` list."""
    listed = set()
    for line in prose(path).splitlines():
        if "help <topic>" in line and " / " in line:
            listed |= set(HELP_WORD.findall(line.rsplit("help <topic>", 1)[1]))
    return listed - HELP_LIST_NOISE


@pytest.mark.parametrize("path", HELP_LIST_DOCS, ids=_named)
def test_help_topic_lists_match_the_cli(path):
    """The doc's enumeration must equal `cli.HELP_TOPICS` — in both directions."""
    listed = _listed_help_topics(path)
    assert listed == set(cli.HELP_TOPICS), (
        f"{path.name} lists {sorted(listed)}; "
        f"cli.HELP_TOPICS is {sorted(cli.HELP_TOPICS)}")


@pytest.fixture()
def git_vault(vault: Path) -> Path:
    """The fixture vault as a git repo — `docs-check` needs a revision to diff."""
    run = ["git", "-C", str(vault)]
    subprocess.run([*run, "init", "-q"], check=True, capture_output=True)
    subprocess.run([*run, "add", "-A"], check=True, capture_output=True)
    subprocess.run([*run, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-qm", "seed"], check=True, capture_output=True)
    return vault


@pytest.mark.parametrize("command", sorted(BARE))
def test_subcommand_runs_on_the_fixture(git_vault, command):
    """Smoke: every subcommand must actually run, not just parse."""
    proc = run_vault(git_vault, command, *BARE[command])
    assert proc.returncode in (0, 1), f"{command}: rc={proc.returncode}\n{proc.stdout}"
    assert "Traceback" not in proc.stderr, f"{command}: {proc.stderr}"


def test_env_vars_read_by_the_tools_are_documented_in_new_machine(sync_cfg):
    """Per-machine setup that is not written down is setup the next machine misses.

    The file list comes from T10 (`env_files`) — the same list `docs-check`
    watches — so adding a script there gates its keys without a second copy.
    """
    rule = next(r for r in sync_cfg.docs_sync if r["id"] == "T10")
    files = rule["env_files"]
    files = [files] if isinstance(files, str) else list(files)
    names = set()
    for rel in files:
        names |= cli._env_names((REPO / rel).read_text(encoding="utf-8"))
    assert names, "env extractor found nothing — the probe regex rotted"
    machine = (REPO / "doctrine/New Machine.md").read_text(encoding="utf-8")
    assert not sorted(n for n in names if n not in machine)


def test_env_probe_reads_key_tuples():
    """`ENV_KEYS` / `*_KEYS` tuples are env names; other tuples are not."""
    text = ('ENV_KEYS = ("A_ONE", "B_TWO")\n'
            'OPTIONAL_KEYS = ("C_THREE",)\n'
            'ROOT_ALLOWED = ("README.md",)\n')
    assert cli._env_names(text) == {"A_ONE", "B_TWO", "C_THREE"}


def test_env_var_change_fires_t10(sync_cfg):
    base = 'key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY")\n'
    out = _changed(sync_cfg, changed={"tools/trend_radar.py"},
                   texts={"tools/trend_radar.py": (base, base + 'k2 = os.environ.get("NEW_KEY")\n')})
    assert [f["id"] for f in out["findings"]] == ["T10"]
    assert out["findings"][0]["missing"] == ["doctrine/New Machine.md"]


def test_env_probe_ignores_unrelated_edits(sync_cfg):
    base = 'key = os.environ.get("SEMANTIC_SCHOLAR_API_KEY")\n'
    out = _changed(sync_cfg, changed={"tools/trend_radar.py"},
                   texts={"tools/trend_radar.py": (base, base + "# note\n")})
    assert out["findings"] == []


def test_sync_map_ids_match_the_handbook_table(sync_cfg):
    """`tools/vault.toml [docs_sync]` and the handbook table must not diverge."""
    table = prose(REPO / "doctrine/Vault Extension.md")
    table_ids = set(re.findall(r"^\|\s*(T\d+)\s*\|", table, re.M))
    assert table_ids == {r["id"] for r in sync_cfg.docs_sync}


def test_sync_map_paths_exist(sync_cfg):
    for rule in sync_cfg.docs_sync:
        targets = [*rule.get("sync", ()), *rule.get("paths", ())]
        for entry in targets:
            assert (REPO / entry.rstrip("/")).exists(), f"{rule['id']}: missing {entry}"


@pytest.mark.parametrize("path", DOCTRINE, ids=_named)
def test_doctrine_files_declare_version_and_sync_group(path, sync_cfg):
    text = path.read_text(encoding="utf-8")
    assert DOCTRINE_VERSION.search(text), f"{path.name} has no version header"
    match = re.search(r"^> 同步组：(.+)$", text, re.M)
    assert match, f"{path.name} has no 同步组 header line"
    known = {r["id"] for r in sync_cfg.docs_sync}
    for ref in SYNC_ROW_REF.findall(match.group(1)):
        assert ref in known, f"{path.name} references unknown sync row {ref}"


# ---------------------------------------------------------------- docs_sync core


def _changed(sync_cfg, *, changed=(), added=(), texts=None):
    return cli.collect_docs_sync(sync_cfg, changed=set(changed), added=set(added),
                                 texts=texts or {})


def test_rule_id_change_fires_t2_and_names_the_co_owners(sync_cfg):
    base = 'Rule("G1", "hard", "G1 root", fn)\n'
    out = _changed(sync_cfg, changed={"tools/vaultkit/rules.py"},
                   texts={"tools/vaultkit/rules.py": (base, base + 'Rule("Z9", "report", "Z9", fn)\n')})
    assert [f["id"] for f in out["findings"]] == ["T2"]
    assert "README.md" in out["findings"][0]["missing"]


def test_comment_only_rule_edit_fires_nothing(sync_cfg):
    """The gate must not go chronically red: an id set that did not change is quiet."""
    base = 'Rule("G1", "hard", "G1 root", fn)\n'
    out = _changed(sync_cfg, changed={"tools/vaultkit/rules.py"},
                   texts={"tools/vaultkit/rules.py": (base, "# a note\n" + base)})
    assert out["findings"] == []


def test_help_topic_change_fires_t5(sync_cfg):
    """A new `help <topic>` must drag the docs that enumerate them along."""
    base = 'HELP_TOPICS = {\n    "check": "check — two-tier",\n}\n'
    cur = 'HELP_TOPICS = {\n    "check": "check — two-tier",\n    "zzz": "zzz",\n}\n'
    out = _changed(sync_cfg, changed={"tools/vaultkit/cli.py"},
                   texts={"tools/vaultkit/cli.py": (base, cur)})
    assert [f["id"] for f in out["findings"]] == ["T5"]
    assert "README.md" in out["findings"][0]["missing"]


def test_help_topic_text_edit_fires_nothing(sync_cfg):
    """Rewording a topic's help text is not a topic-set change."""
    base = 'HELP_TOPICS = {\n    "check": "check — two-tier",\n}\n'
    cur = 'HELP_TOPICS = {\n    "check": "check — reworded",\n}\n'
    out = _changed(sync_cfg, changed={"tools/vaultkit/cli.py"},
                   texts={"tools/vaultkit/cli.py": (base, cur)})
    assert out["findings"] == []


def test_help_topics_probe_reads_the_real_cli():
    """The extractor must keep seeing cli.py's `HELP_TOPICS`: it is the source.

    A reformat of the dict that stops the probe from matching would silently
    disarm the T5 row, so the extractor is pinned to the live file.
    """
    text = (REPO / "tools/vaultkit/cli.py").read_text(encoding="utf-8")
    assert cli._help_topics_in(text) == set(cli.HELP_TOPICS)


def test_t2_is_satisfied_once_every_co_owner_moves(sync_cfg):
    base = 'Rule("G1", "hard", "G1 root", fn)\n'
    co_owners = {"tools/vaultkit/rules.py", "README.md", "AGENTS.md",
                 "doctrine/Agent Contract.md", "doctrine/Vault Design.md",
                 "tools/vaultkit/cli.py", "a_sticker/or/记忆底座-首批卡片.md",
                 ".agent/skills/vault-ops/SKILL.md", "tests/test_docs.py"}
    out = _changed(sync_cfg, changed=co_owners,
                   texts={"tools/vaultkit/rules.py": (base, base + 'Rule("Z9", "report", "Z9", fn)\n')})
    assert out["findings"] == []


def test_new_doctrine_file_fires_t11(sync_cfg):
    out = _changed(sync_cfg, added={"doctrine/Whatever.md"})
    assert [f["id"] for f in out["findings"]] == ["T11"]


def test_new_tool_entry_point_fires_t12(sync_cfg):
    """A new entry point is a surface a cold-start reader must be told about."""
    out = _changed(sync_cfg, added={"tools/vault_mcp.py"})
    assert [f["id"] for f in out["findings"]] == ["T12"]
    assert "README.md" in out["findings"][0]["missing"]


def test_new_repo_level_skill_fires_t14(sync_cfg):
    """A committed skill is a surface too: register it in README and the ops skill."""
    out = _changed(sync_cfg, added={".agent/skills/new-skill/SKILL.md"})
    assert [f["id"] for f in out["findings"]] == ["T14"]
    assert out["findings"][0]["missing"] == ["README.md",
                                             ".agent/skills/vault-ops/SKILL.md"]


def test_a_skill_script_is_not_a_new_skill(sync_cfg):
    """Only `SKILL.md` marks a skill; helper scripts inside one do not."""
    assert _changed(sync_cfg, added={".agent/skills/vault-images/helper.py"})["findings"] == []


def test_a_new_module_or_note_is_not_an_entry_point(sync_cfg):
    """Only a direct `tools/*.py` file counts; internal modules and notes do not."""
    assert _changed(sync_cfg, added={"tools/vaultkit/helper.py"})["findings"] == []
    assert _changed(sync_cfg, added={"library/A_fold/Fresh Note.md"})["findings"] == []


def test_editing_an_existing_doctrine_file_fires_nothing(sync_cfg):
    """T11 is about *new* files; edits are the semantic rows (manual, T9)."""
    assert _changed(sync_cfg, changed={"doctrine/Vault Design.md"})["findings"] == []


def test_rows_without_a_probe_are_reported_as_manual(sync_cfg):
    out = _changed(sync_cfg)
    assert out["findings"] == []
    assert {m["id"] for m in out["manual"]} == {"T3", "T6", "T7", "T8", "T9", "T13"}


def test_t1_never_produces_a_finding(sync_cfg):
    """tools/vault.toml is the single home — changing it requires no doc touch."""
    assert _changed(sync_cfg, changed={"tools/vault.toml"})["findings"] == []


# ---------------------------------------------------------------- docs-check CLI


def _git_repo(tmp_path: Path, rules_src: str) -> Path:
    root = tmp_path / "repo"
    (root / "tools" / "vaultkit").mkdir(parents=True)
    (root / "tools" / "vaultkit" / "rules.py").write_text(rules_src, encoding="utf-8")
    (root / "README.md").write_text("# readme\n", encoding="utf-8")
    run = ["git", "-C", str(root)]
    subprocess.run([*run, "init", "-q"], check=True, capture_output=True)
    subprocess.run([*run, "add", "-A"], check=True, capture_output=True)
    subprocess.run([*run, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-qm", "seed"], check=True, capture_output=True)
    return root


def test_docs_check_reports_by_default_and_gates_with_the_flag(tmp_path):
    root = _git_repo(tmp_path, 'Rule("G1", "hard", "G1 root", fn)\n')
    (root / "tools" / "vaultkit" / "rules.py").write_text(
        'Rule("G1", "hard", "G1 root", fn)\nRule("Z9", "report", "Z9 假", fn)\n',
        encoding="utf-8")

    proc = run_vault(root, "docs-check")
    assert proc.returncode == 0, "report-level by default: never blocks"
    assert "## T2 fired" in proc.stdout
    assert "  - README.md" in proc.stdout
    assert "report-level, exit 0" in proc.stdout

    proc = run_vault(root, "docs-check", "--gate")
    assert proc.returncode == 1
    assert "exit 1 (--gate)" in proc.stdout


def test_docs_check_is_quiet_on_a_synced_tree(tmp_path):
    root = _git_repo(tmp_path, 'Rule("G1", "hard", "G1 root", fn)\n')
    (root / "README.md").write_text("# readme\n\nupdated\n", encoding="utf-8")
    proc = run_vault(root, "docs-check", "--gate")
    assert proc.returncode == 0
    assert "OK — every triggered sync row carries its co-owners" in proc.stdout


def test_a_cjk_named_co_owner_counts_as_touched(tmp_path):
    """git quotes non-ASCII paths by default; the sync map compares plain ones."""
    root = _git_repo(tmp_path, 'Rule("G1", "hard", "G1 root", fn)\n')
    card = root / "a_sticker" / "or" / "记忆底座-首批卡片.md"
    card.parent.mkdir(parents=True)
    card.write_text("card\n", encoding="utf-8")
    run = ["git", "-C", str(root)]
    subprocess.run([*run, "add", "-A"], check=True, capture_output=True)
    subprocess.run([*run, "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-qm", "card"], check=True, capture_output=True)
    card.write_text("card, edited\n", encoding="utf-8")
    (root / "tools" / "vaultkit" / "rules.py").write_text(
        'Rule("G1", "hard", "G1 root", fn)\nRule("Z9", "report", "Z9 假", fn)\n',
        encoding="utf-8")

    proc = run_vault(root, "docs-check")
    missing = [ln for ln in proc.stdout.splitlines() if ln.startswith("  - ")]
    assert "  - README.md" in missing, proc.stdout
    assert not any("记忆底座" in ln for ln in missing), proc.stdout
