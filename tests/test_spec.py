"""Spec conformance: the registry is the single source; the model is its checked view."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from vaultkit import cli, config, model, rules

REPO = Path(__file__).resolve().parent.parent
SPEC = REPO / "doctrine/Formal Model.md"
HANDBOOK = REPO / "doctrine/Vault Extension.md"

# ---------------------------------------------------------------- canonical vault

# A minimal vault that satisfies every invariant at once: three Nodes in two
# Areas, two Raw Indexes registering them, one cross-area Links card, one
# long-line Journal hanging one live todo, one split material note.
FILES = {
    "library/Raw/Raw Index of Spec.md": "- [[Alpha]]\n- [[Beta]]\n",
    "library/Raw/Raw Index of Other.md": "- [[Gamma]]\n",
    "library/Index/Index of Spec.md": "- [[Alpha]]\n- [[Beta]]\n",
    "library/Index/Index of Other.md": "- [[Gamma]]\n",
    "library/Links/Links of Alpha and Gamma.md": "- [[Alpha]]\n- [[Gamma]]\n",
    "library/Links/Inner Links of Alpha and Beta.md": "- [[Alpha]]\n- [[Beta]]\n",
    "library/A_fold/Alpha.md": "Alpha body\n[[Beta]]\n",
    "library/B_fold/Beta.md": "Beta body\n[[Gamma]]\n",
    "library/G_fold/Gamma.md": "Gamma body\n[[Alpha]]\n",
    "library/Journals/Spec Journal.md":
        "## Outline\n\n## Todos\n\n- [[Spec Todo]]\n\n## Stage reports\n",
    "a_sticker/todos/Spec Todo.md": "- [ ] spec item\n",
    "archives/material/Spec Material.md":
        "---\nsource: spec\naliases:\n---\n\n[[Alpha]]\n",
}

# The clean contract: each rule's whole output on the canonical vault, verbatim.
# A rule whose behaviour changes without this list changing is a silent drift.
CLEAN = {
    "G1": [],
    "G2": [],
    "G3": [],
    "I1a": ["未登记: 0  (queue — see rawindex L0)"],
    "I1b": ["重复登记边: 0"],
    "I1c": ["Raw Index 环: 0  (登记边构成的子图无环 — 主干是 DAG,不是树)"],
    "I2": ["跨界 1 | 同区域 0(违规) | 无区域 0(提示)"],
    "I2b": ["区域内 1 | 跨区域 0(违规) | 无区域 0(提示)"],
    "I3": ["零出链: 0/3 (0%) — 捕获规则增量,不阻断 (B5)"],
    "I9": ["未记录 source 的材料: 0  (只报增量; 补真实出处后自然下降)"],
    "I10": ["未挂长线: 0 | 结项候选: 0 | 短线非 todo: 0"],
    "D21": ["未拆材料: 0/1  (零出链 = 未拆)"],
}


def _write(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _append(rel: str, extra: str):
    def mutate(vault: Path) -> None:
        path = vault / rel
        path.write_text(path.read_text(encoding="utf-8") + extra, encoding="utf-8")
    return mutate


def _overwrite(rel: str, text: str):
    def mutate(vault: Path) -> None:
        _write(vault, rel, text)
    return mutate


def _replace(rel: str, old: str, new: str):
    def mutate(vault: Path) -> None:
        path = vault / rel
        text = path.read_text(encoding="utf-8")
        assert old in text, f"{rel} lost {old!r}"
        path.write_text(text.replace(old, new), encoding="utf-8")
    return mutate


def _cycle(vault: Path) -> None:
    _append("library/Raw/Raw Index of Spec.md", "- [[Raw Index of Other]]\n")(vault)
    _append("library/Raw/Raw Index of Other.md", "- [[Raw Index of Spec]]\n")(vault)


# (case id, one minimal mutation, the line that must appear — and must not be clean)
CASES = [
    ("G1", _overwrite("Loose.md", "# Loose\n"),
     "Loose.md: file me (root is the entry queue)"),
    ("G2", _overwrite("archives/material/No Source.md", "body\n"),
     "archives/material/No Source.md: no real source:"),
    ("G3", _append("library/A_fold/Alpha.md", "[[Ghost]]\n"),
     "library/A_fold/Alpha.md:3: unresolved [[Ghost]]"),
    ("I1a", _overwrite("library/N_fold/New Node.md", "body\n[[Alpha]]\n"),
     "未登记: 1  (queue — see rawindex L0)"),
    ("I1b", _append("library/Raw/Raw Index of Spec.md", "- [[Alpha]]\n"),
     "重复边: Raw Index of Spec -> Alpha ×2"),
    ("I1c", _cycle, "Raw Index 环: 2 个 Raw Index 落在环上"),
    ("I2", _overwrite("library/Links/Links of Alpha and Gamma.md",
                      "- [[Alpha]]\n- [[Beta]]\n"),
     "同区域(违规): Links of Alpha and Gamma (2 成员)"),
    ("I3", _overwrite("library/G_fold/Gamma.md", "Gamma body\n"),
     "零出链: 1/3 (33%)"),
    ("I2b", _overwrite("library/Links/Inner Links of Alpha and Beta.md",
                       "- [[Alpha]]\n- [[Gamma]]\n"),
     "跨区域(违规): Inner Links of Alpha and Beta (2 成员, 2 区域)"),
    ("I9", _replace("archives/material/Spec Material.md", "source: spec",
                    "source: 未记录（spec）"),
     "未记录 source 的材料: 1  (只报增量; 补真实出处后自然下降)"),
    ("I10-unhung", _overwrite("a_sticker/todos/Unhung Todo.md", "- [ ] x\n"),
     "未挂长线: 1 | 结项候选: 0 | 短线非 todo: 0"),
    ("I10-closed", _overwrite("a_sticker/todos/Spec Todo.md", "- [x] spec item\n"),
     "结项候选: Spec Todo (全部勾完, 该进阶段报告)"),
    ("I10-foreign",
     _replace("library/Journals/Spec Journal.md", "- [[Spec Todo]]\n",
              "- [[Spec Todo]]\n- [[Alpha]]\n"),
     "短线非 todo: Alpha"),
    ("D21", _overwrite("archives/material/Spec Material.md",
                       "---\nsource: spec\naliases:\n---\n"),
     "未拆材料: 1/1  (零出链 = 未拆)"),
]

def build_spec_vault(root: Path) -> Path:
    for rel, text in FILES.items():
        _write(root, rel, text)
    return root


@pytest.fixture()
def canonical_vault(tmp_path) -> tuple:
    cfg = config.load(root=build_spec_vault(tmp_path / "spec_vault"))
    return cfg, model.build(cfg)


# ---------------------------------------------------------------- registry lookups


def rule_by_id(rule_id: str):
    for rule in rules.RULES:
        if rule.id == rule_id:
            return rule
    raise AssertionError(f"no rule {rule_id!r} in rules.RULES")


def rule_output(pair, rule_id: str) -> list:
    cfg, graph = pair
    return rule_by_id(rule_id).fn(rules.Context(cfg=cfg, graph=graph))


GRAPH_SECTION = "## 不变量（图）"
RULE_ROW = re.compile(r"^\| (G\d+|I\d+[a-c]?|D21) \|")


def _graph_rows() -> dict:
    """{rule id: cells} for the judgement table of the spec's graph section."""
    text = SPEC.read_text(encoding="utf-8")
    start = text.index(GRAPH_SECTION)
    end = text.find("\n## ", start + len(GRAPH_SECTION))
    rows = {}
    for line in text[start:end if end != -1 else len(text)].splitlines():
        if RULE_ROW.match(line):
            cells = line.split("|")
            rows[cells[1].strip()] = cells
    return rows


def doc_statements() -> dict:
    return {rule_id: cells[3].strip() for rule_id, cells in _graph_rows().items()}


def registry_statements() -> dict:
    return {rule.id: rule.statement for rule in rules.RULES}


# ---------------------------------------------------------------- clean witnesses


@pytest.mark.parametrize("rule_id", list(CLEAN))
def test_clean_state_satisfies_every_rule(canonical_vault, rule_id):
    """The canonical vault is the baseline contract: exact output, not "no findings"."""
    assert rule_output(canonical_vault, rule_id) == CLEAN[rule_id]


def test_canonical_vault_passes_hard_gates(canonical_vault):
    assert [rule_output(canonical_vault, gate) for gate in ("G1", "G2", "G3")] == [[], [], []]


# ---------------------------------------------------------------- violating witnesses


@pytest.mark.parametrize("case_id, mutate, marker", CASES, ids=[c[0] for c in CASES])
def test_violating_witness_fires(tmp_path, case_id, mutate, marker):
    """One minimal change must move exactly the rule it targets — and not stay quiet."""
    vault = build_spec_vault(tmp_path / "case_vault")
    mutate(vault)
    cfg = config.load(root=vault)
    pair = (cfg, model.build(cfg))
    out = "\n".join(rule_output(pair, case_id.split("-")[0]))
    clean = "\n".join(CLEAN[case_id.split("-")[0]])
    assert marker in out, out
    assert marker not in clean, f"{case_id}: marker is already in the clean contract"


def test_witness_coverage():
    """Every rule carries a clean expectation and a witness that fires it."""
    ids = {rule.id for rule in rules.RULES}
    assert set(CLEAN) == ids, "add the new rule to CLEAN"
    assert {case_id.split("-")[0] for case_id, _, _ in CASES} == ids, \
        "add a witness for the new rule"


# ---------------------------------------------------------------- view vs registry


def test_spec_ids_match_rules():
    assert set(_graph_rows()) == {rule.id for rule in rules.RULES}


def test_spec_tiers_match_rules():
    doc = {rule_id: cells[2].strip() for rule_id, cells in _graph_rows().items()}
    assert doc == {rule.id: rule.tier for rule in rules.RULES}


def test_statements_match_registry():
    """The judgement table is the checked view: cell for cell, not "mentions"."""
    assert doc_statements() == registry_statements()
    assert all(rule.statement for rule in rules.RULES), "a rule without a statement"


def test_spec_functions_exist():
    for rule_id, cells in _graph_rows().items():
        target = cells[4].strip()
        assert target.startswith("rules."), f"{rule_id}: {target!r}"
        fn = getattr(rules, target[len("rules."):], None)
        assert fn is not None, f"{rule_id}: no {target} in rules.py"
        assert rule_by_id(rule_id).fn is fn, f"{rule_id}: table names the wrong function"


def test_gate_detects_statement_drift(monkeypatch):
    """Negative control: the alignment gate must redden when a statement moves."""
    monkeypatch.setattr(rules, "RULES",
                        [rule._replace(statement=f"{rule.statement} ") for rule in rules.RULES])
    assert doc_statements() != registry_statements()


def test_gate_detects_behavior_drift(monkeypatch, canonical_vault):
    """Negative control: the clean contract must redden when a rule's behaviour moves."""

    def drifted(ctx):
        return ["零出链: 99/99 (100%) — 捕获规则增量,不阻断 (B5)"]

    monkeypatch.setattr(rules, "RULES",
                        [rule._replace(fn=drifted) if rule.id == "I3" else rule
                         for rule in rules.RULES])
    assert rule_output(canonical_vault, "I3") != CLEAN["I3"]


def test_p_ids_match_the_handbook():
    """The spec only points at machine gates; the handbook owns what `P` means."""
    pattern = re.compile(r"^\| (P\d+) \|", re.M)
    assert set(pattern.findall(SPEC.read_text(encoding="utf-8"))) == \
        set(pattern.findall(HANDBOOK.read_text(encoding="utf-8")))


def test_spec_names_existing_machine_checks():
    """A gate name in the spec that does not exist is a promise nobody keeps."""
    refs = re.findall(r"`(tests/[\w/]+\.py)::(\w+)`", SPEC.read_text(encoding="utf-8"))
    assert len(refs) >= 8, refs
    for rel, name in refs:
        path = REPO / rel
        assert path.exists(), f"{rel} does not exist"
        assert re.search(rf"^def {name}\(", path.read_text(encoding="utf-8"), re.M), \
            f"{rel} has no test {name}"


# ---------------------------------------------------------------- tool-side gates


def test_hard_gate_count():
    """P1: exactly three blocking rules — the gate must not go chronically red."""
    assert sum(1 for rule in rules.RULES if rule.tier == "hard") == 3


def test_parser_is_single_module():
    """P2: one parser. A second extractor is how two link sets start disagreeing."""
    pattern = re.compile(r"_WIKILINK_RE|def parse_frontmatter|def extract_links|_FENCE_RE")
    hits = {path.name for path in (REPO / "tools/vaultkit").glob("*.py")
            if pattern.search(path.read_text(encoding="utf-8"))}
    assert hits == {"parse.py"}, hits


def test_exit_codes_are_the_fixed_set():
    """P5: 0 / 1 / 2, never reused for another meaning."""
    assert set(cli.EXIT_CODES) == {"0", "1", "2"}


def test_every_template_key_resolves():
    """P…: `[templates]` and `template/` are a bijection — a key must land on a file."""
    cfg = config.load(root=REPO)
    template_dir = REPO / cfg.paths["template"]
    assert cfg.templates, "no [templates] in the config"
    for key, name in cfg.templates.items():
        assert (template_dir / name).exists(), f"{key} -> missing {name}"
    assert set(cfg.templates.values()) == {p.name for p in template_dir.glob("*.md")}


def test_rule_statement_field_defaults():
    """`statement` is additive: existing keyword-free constructions keep working."""
    rule = rules.Rule("Z9", "report", "Z9", lambda ctx: [])
    assert rule.statement is None
    assert rule.short is None and rule.note is None
