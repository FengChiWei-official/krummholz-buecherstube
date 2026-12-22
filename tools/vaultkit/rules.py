"""Rule registry: one definition per invariant, rendered by every command.

`check` and `rawindex --check` both render from `RULES`, so a rule's numbers
exist once. Adding a rule = appending one `Rule`.

Fields:
    id     short stable id (G1, I1a, …)
    tier   "hard"   — any finding fails the gate (exit 1)
           "report" — never blocks; findings printed, nothing when clean
           "info"   — never blocks; prints "OK — no violations" when clean
    title  heading used by `check` (None = not rendered there)
    fn     ctx -> list[str] findings; the first line is the summary
    short  heading used by `rawindex --check` (None = not rendered there)
    note   optional ctx -> str line printed under the `check` heading
    statement  形式陈述（Formal Model 的判定表逐格等于它）
"""

from __future__ import annotations

import collections
import re
from collections import namedtuple
from dataclasses import dataclass

from . import parse

Rule = namedtuple("Rule", "id tier title fn short note statement",
                  defaults=(None, None, None))


@dataclass(frozen=True)
class Context:
    """Everything a rule may read: the config and the one shared graph."""

    cfg: object
    graph: object

    def rel(self, path):
        return self.graph.rel(path)

    @property
    def material_prefix(self) -> str:
        return self.cfg.paths["archives_material"] + "/"

    def materials(self) -> list:
        return [p for p in self.graph.notes
                if self.rel(p).startswith(self.material_prefix) and p.suffix == ".md"]


# ---------------------------------------------------------------- hard gates


def rule_g1(ctx: Context) -> list:
    """G1: root is the entry queue — only the allowed files live there."""
    cfg = ctx.cfg
    return [f"{p.name}: file me (root is the entry queue)"
            for p in cfg.root.glob("*.md") if p.name not in cfg.root_allowed]


def _unsourced_materials(ctx: Context) -> list:
    out = []
    for p, text in ctx.graph.notes.items():
        if not ctx.rel(p).startswith(ctx.material_prefix):
            continue
        source = parse.parse_frontmatter(text).get("source", "")
        if not source or str(source).strip() in ("", '""', "''"):
            out.append(p)
    return out


def rule_g2(ctx: Context) -> list:
    """G2: every archives/material/ note carries a real `source:`."""
    return [f"{ctx.rel(p)}: no real source:" for p in _unsourced_materials(ctx)]


def rule_g3(ctx: Context) -> list:
    """G3: no NEW unresolved wikilinks (dangling links are allowed as hooks)."""
    g, cfg = ctx.graph, ctx.cfg
    known = g.resolvable()
    out = []
    for p, text in g.notes.items():
        for target, line_no in parse.extract_wikilinks(text):
            if target in known or target in cfg.whitelist_unresolved:
                continue
            if parse.is_image_embed(target):
                continue
            out.append(f"{ctx.rel(p)}:{line_no}: unresolved [[{target}]]")
    return out


def g3_scope_note(ctx: Context) -> str:
    """G3 iterates `graph.notes`, i.e. LOADED notes — say exactly that.

    It is tempting to describe the scope as "every *.md except skip_dirs", but
    the loop is over loaded notes, so `notes_extra_skip_dirs` is invisible to G3
    too. A stale link in `zzz_output/` or `template/` is therefore NOT a gate
    failure, and the note must not imply otherwise.
    """
    skip = "、".join(sorted(ctx.cfg.skip_dirs))
    extra = "、".join(sorted(ctx.cfg.notes_skip_dirs - ctx.cfg.skip_dirs))
    return (f"扫描范围: 载入的笔记（除 {skip} 之外的全部 *.md，且不载入 {extra}）——"
            f"{extra} 里的悬空链接看不见，但其笔记名仍可作为链接目标解析。"
            f"白名单: {ctx.cfg.source.name} 配置的 whitelist_unresolved"
            f"（当前 {len(ctx.cfg.whitelist_unresolved)} 条）")


# ---------------------------------------------------------------- report level


def rule_i1a(ctx: Context) -> list:
    """I1a: Nodes with no registration edge at all (the queue)."""
    return [f"未登记: {len(ctx.graph.unregistered())}  (queue — see rawindex L0)"]


def i1b_note(ctx: Context) -> str:
    surface = ("登记面 = Raw Index 笔记内的全部 [[Node]] 链接（含正文提及）；"
               "重复 = 同一 (Raw Index, Node) 对出现两次以上")
    if ctx.graph.config.trunk_model == "dag":
        return surface + "。唯一性在边不在父：Node 可被多个 Raw Index 登记（DAG）"
    return surface + "；tree 模型下每个 Node 只允许一个父"


def rule_i1b(ctx: Context) -> list:
    """I1b: registration edges repeated, plus multi-parent under the tree model."""
    g = ctx.graph
    violations = g.registration_violations()
    dupes = violations["duplicate_edges"]
    lines = [f"重复登记边: {len(dupes)}"]
    if g.config.trunk_model == "tree":
        multi = violations["multi_parent"]
        lines[0] = f"{lines[0]}   多重登记: {len(multi)}"
        for stem, raws in sorted(multi.items())[:8]:
            lines.append(f"多重登记: {stem} -> {raws}")
    for raw, node, count in dupes[:8]:
        lines.append(f"重复边: {raw.stem} -> {node.stem} ×{count}")
    return lines


def rule_i1c(ctx: Context) -> list:
    """I1c: the Raw Index → Raw Index subgraph must stay acyclic (DAG invariant)."""
    core = ctx.graph.raw_index_cycle_core()
    if not core:
        return ["Raw Index 环: 0  (登记边构成的子图无环 — 主干是 DAG,不是树)"]
    lines = [f"Raw Index 环: {len(core)} 个 Raw Index 落在环上"]
    for raw in core[:8]:
        lines.append(f"环上: {raw.stem}")
    return lines


LINKS_INNER = "links_inner"


def _links_areas(ctx: Context) -> list:
    """(note, member count, {Index areas}) for every Links note in the vault."""
    g = ctx.graph
    area = g.area
    out = []
    for note in g.linksn:
        members = [q for q in g.out[note] if q in area]
        out.append((note, len(members),
                    set().union(*[area[q] for q in members]) if members else set()))
    return out


def rule_i2(ctx: Context) -> list:
    """I2: a cross-area Links card must span ≥2 Index areas (same-area = violation)."""
    cross = intra = noarea = 0
    lines = []
    for note, members, areas in _links_areas(ctx):
        if ctx.cfg.genre(note.stem) == LINKS_INNER:
            continue
        if len(areas) >= 2:
            cross += 1
        elif areas:
            intra += 1
            lines.append(f"同区域(违规): {note.stem} ({members} 成员)")
        else:
            noarea += 1
    return [f"跨界 {cross} | 同区域 {intra}(违规) | 无区域 {noarea}(提示)"] + lines


def rule_i2b(ctx: Context) -> list:
    """I2b: an inner Links card stays inside one Index area (crossing = violation)."""
    inside = crossed = noarea = 0
    lines = []
    for note, members, areas in _links_areas(ctx):
        if ctx.cfg.genre(note.stem) != LINKS_INNER:
            continue
        if len(areas) == 1:
            inside += 1
        elif areas:
            crossed += 1
            lines.append(f"跨区域(违规): {note.stem} ({members} 成员, {len(areas)} 区域)")
        else:
            noarea += 1
    return [f"区域内 {inside} | 跨区域 {crossed}(违规) | 无区域 {noarea}(提示)"] + lines


def rule_i3(ctx: Context) -> list:
    """I3: every Node should have ≥1 outbound link (capture rule, incremental)."""
    g = ctx.graph
    zero = g.zero_outlink()
    pct = len(zero) * 100 // max(1, len(g.nodes))
    return [f"零出链: {len(zero)}/{len(g.nodes)} ({pct}%) — 捕获规则增量,不阻断 (B5)"]


def rule_material(ctx: Context) -> list:
    """D21: material outbound links mean the note has been extracted (拆) from."""
    materials = ctx.materials()
    unsplit = [p for p in materials if not ctx.graph.out[p]]
    lines = [f"未拆材料: {len(unsplit)}/{len(materials)}  (零出链 = 未拆)"]
    lines += [ctx.rel(p) for p in unsplit[:8]]
    return lines


UNRECORDED_SOURCE = "未记录"


def rule_i9(ctx: Context) -> list:
    """I9: material notes whose `source:` is the honest '未记录' placeholder.

    Increment-only counter (D32): the 2026-10-30 backfill gave 49 notes an
    explicit 'origin not recorded' marker instead of a fabricated source. The
    number only falls as the owner records real origins — it never blocks.
    """
    count = 0
    for p, text in ctx.graph.notes.items():
        if not ctx.rel(p).startswith(ctx.material_prefix):
            continue
        if str(parse.parse_frontmatter(text).get("source", "")).startswith(UNRECORDED_SOURCE):
            count += 1
    return [f"未记录 source 的材料: {count}  (只报增量; 补真实出处后自然下降)"]


def rule_i10(ctx: Context) -> list:
    """I10: 短线 todo 挂在长线 Journal 下；全勾的 todo 是结项候选。"""
    g = ctx.graph
    journals_dir = ctx.cfg.under("journals")
    todos_dir = ctx.cfg.todos_dir
    todo_notes = {p for p in g.notes
                  if p.parent == todos_dir and p.suffix == ".md"
                  and p.stem != "Index of Todos"}
    hanging = set()
    for p in g.notes:
        if p.parent != journals_dir or p.suffix != ".md":
            continue
        for link in parse.section_links(g.notes[p], "Todos"):
            target = g.resolve(link.target)
            if target is not None:
                hanging.add(target)

    def live(p):
        text = g.notes[p]
        checked = len(re.findall(r"^\s*-\s*\[x\]", text, re.M | re.I))
        open_items = len(re.findall(r"^\s*-\s*\[\s\]", text, re.M))
        return not (checked and not open_items)

    unhung = sorted((p for p in todo_notes if live(p) and p not in hanging),
                    key=lambda p: p.stem)
    closed = sorted((p for p in todo_notes if not live(p) and p in hanging),
                    key=lambda p: p.stem)
    foreign = sorted((p for p in hanging if p not in todo_notes), key=lambda p: p.stem)
    lines = [f"未挂长线: {len(unhung)} | 结项候选: {len(closed)} | 短线非 todo: {len(foreign)}"]
    lines += [f"未挂长线: {p.stem}" for p in unhung[:8]]
    lines += [f"结项候选: {p.stem} (全部勾完, 该进阶段报告)" for p in closed[:8]]
    lines += [f"短线非 todo: {p.stem}" for p in foreign[:8]]
    return lines


RULES = [
    Rule("G1", "hard", "G1 root drained (hard gate)", rule_g1,
         statement="#{n∈RootMd : s(n)∉root_allowed} = 0"),
    Rule("G2", "hard", "G2 archives/material/ has real source (hard gate)", rule_g2,
         statement="∀m∈M : S(m) 非空"),
    Rule("G3", "hard", "G3 wikilink integrity — NEW unresolved only (hard gate)", rule_g3,
         note=g3_scope_note,
         statement="#{(n,x) : x∈L(n), ρ(x)=⊥, x∉Whitelist, ¬image(x)} = 0"),
    Rule("I1a", "report", "I1a 未登记 Nodes (report: weekly increment)", rule_i1a,
         short="I1a 每个 Node 至少登记在一个 Raw Index",
         statement="#(V ∖ {v : ∃w∈W, (w,v)∈Reg}) = 0"),
    Rule("I1b", "report", "I1b 重复登记边 (report)", rule_i1b,
         short="I1b 重复登记边（同一 (Raw Index, Node) 出现两次）", note=i1b_note,
         statement="∀(w,v)∈W×V : m(w,v) ≤ 1"),
    Rule("I1c", "report", "I1c Raw Index 环 (report)", rule_i1c,
         short="I1c Raw Index 子图无环",
         statement="(W, E∩(W×W)) 无环"),
    Rule("I2", "report", "I2 Links 跨区域 — 同区域=违规 无区域=提示 (report)", rule_i2,
         short="I2 Links 必须横跨 >=2 个 Index 区域",
         statement="∀k∈K : A(k)=⋃_{v∈E(k)∩V} Area(v); #A(k)=1 ⇒ 违规; #A(k)=0 ⇒ 提示"),
    Rule("I2b", "report", "I2b Inner Links 区域内部 — 跨区域=违规 无区域=提示 (report)",
         rule_i2b, short="I2b Inner Links 必须落在 1 个 Index 区域内",
         statement="∀k∈K_inner : #A(k)≥2 ⇒ 违规; #A(k)=0 ⇒ 提示"),
    Rule("I3", "report", "I3 Node ≥1 出链 (report: weekly increment)", rule_i3,
         short="I3 Node 必须 >=1 条出链（捕获规则）",
         statement="#{v∈V : E(v)=∅}"),
    Rule("I9", "report", "I9 未记录 source 的材料 (report: 只报增量)", rule_i9,
         statement="#{m∈M : S(m) 以 \"未记录\" 开头}"),
    Rule("I10", "report", "I10 短线 todo 挂长线 Journal (report: 长短线分工)", rule_i10,
         short="I10 短线 todo 挂在长线 Journal 的 ## Todos 下",
         statement="T_live∖Hang=∅ ∧ T_closed∩Hang=∅ ∧ Hang∖T=∅"
                   "（`live(t)=¬(done(t)>0 ∧ open(t)=0)`）"),
    Rule("D21", "report", "D21 未拆材料 (report: 只报增量)", rule_material,
         short="材料 出链=已拆 (D21)",
         statement="{m∈M : E(m)=∅}"),
]
