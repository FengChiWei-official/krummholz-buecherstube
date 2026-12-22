# Agent Rules for This Vault

Read this first, then the source-of-truth files it points to. Do not improvise doctrine.

## Source of truth

- `README.md` — zones, two trees, minimal memory set.
- `doctrine/Agent Contract.md` — AI handover contract: entry commands, direct vs owner-approval actions, never-do list, self-verification, bootstrap checklist.
- `doctrine/Vault Design.md` — why the system works, the two trees, two-tier invariants.
- `doctrine/Vault Workflow.md` — 3 verbs + 1 loop, scenarios S1–S11, 心法, AI boundary.
- `doctrine/Vault Extension.md` — 维护者手册：不可破坏的特性、改法配方、**文档同步面**（改一处要同步哪几处）。
- `doctrine/New Machine.md` — 新设备复现清单：仓库里有 vs 每机各异、插件与设置、验收。
- `doctrine/Formal Model.md` — 形式规范：状态 / 不变量 / 操作；判定表是 `tools/vaultkit/rules.py` 的受检视图（`tests/test_spec.py` 逐格对齐）。
- `.agent/skills/vault-ops/SKILL.md` — operational procedures (load order, common problems → exact steps).
- `tools/vault.toml` — the single definition of zones, genres, thresholds and paths; `python3 tools/vault.py help <topic>` for inline help.
- `tools/py.sh` — the vault's Python: `--show` names the interpreter this machine actually has (venv / conda / uv / PATH), `-m pytest -q` runs the suite. Use it instead of assuming `python3`.

## Hard rules

1. **Wikilinks resolve by note name, not path.** Moving a file never breaks a link; renaming one requires updating every `[[Old Name]]` inbound link — `python3 tools/vault.py rename OLD NEW` does the cascade (dry-run; refuses a name collision, a path separator, a root contract file and a file inside `zzz_output/`). Grep before renaming by hand.
2. **Zones by state:** external material → `archives/material/`, own archives → `archives/work/`, stable own-voice knowledge → `library/`, drafts → root (entry queue, drained by `triage`), long lines (outline + stage reports) → `library/Journals/`. Root is the entry queue: new captures land there (Obsidian default) and are drained by `triage`; only `README.md` and `AGENTS.md` stay permanently. `python3 tools/vault.py new NAME --zone Z` creates a note this way (zone from state, genre from the name, `archives/material/` refuses without `--source`).
3. **Two trees (doctrine):** Raw Index = trunk (complete, ≥1 registration edge, coarse: one coarse Raw Index holds several clusters, AI-grouped); Index = emergent semantic tree; Links = one concept seen from several angles — cross-area (`Links of*`, spans ≥2 Index areas) or inner (`Inner Links of*`, inside one area); Node = default genre in `<A–Z>_fold/`. Registration is an edge, not a parent: the same `(Raw Index, Node)` pair may not repeat, a Node may carry several registration edges, and `Raw Index → Raw Index` must stay acyclic (I1a/I1b/I1c). Registration edge (Raw Index → Node) is a structural action, AI may append directly; `Node↔Node` and `Index→Node` links change meaning — owner approval required. `python3 tools/vault.py place NAME` reads a note's position out of the graph (registration edges, 归队提议 with the voters named, areas, links).
4. **No required templates, no status frontmatter.** Notes are plain markdown — the tools never depend on a template, and `template/` holds optional scaffolds only (notes are not required to fill any template section). Fields kept: `aliases` (wikilink resolution), `source` (mandatory for `archives/material/` — hard gate). Genre by name: `Raw Index*` → `library/Raw/`, `Index of*` → `library/Index/`, `Links of*` → `library/Links/`, `Inner Links of*` → `library/Links/` (internal kind), `<Topic> Journal` → `library/Journals/`, else fold.
5. **State lives only in the todo tree** (`a_sticker/todos/`). Unfinished work must have a `- [ ] [[NAME]]` hook + 5–10 word continuation note. `status/*`, `topic/*`, `attr/*` tags are retired — do not reintroduce them. A `Journal` note carries no checkbox state.
6. **Don't touch** `zzz_output/` contents (owner's terminal output — human-only; links and git-state may be checked/diagnosed) or `.obsidian/`. `zzz_output/Root.md` is the main-tree entry (主树): `Root.md` → `Raw Index of Root` → topic indexes.
7. One note, one idea. Prefer short definitions; link instead of inlining. By default AI does not *add* own-voice body prose — new AI prose belongs in `a_sticker/or/` — but **under one written plan the owner approves** it may complete what a note left unsaid, reword to the intent, and restructure the whole note (see `doctrine/Vault Workflow.md` §AI 边界, D41). Even then, unless the plan lists them item by item: no math (symbols, constants, direction, quantifiers, hypotheses), no claims, no note names, no `aliases:`/`source:` values, no wikilink targets, no file-level moves. Scope = notes (`library/`, root queue, `archives/work/`, `a_sticker/`); `archives/material/`, `doctrine/`, `zzz_output/`, `template/`, `tools/`, `tests/` are out. Report every edit; never commit.
8. No commits or pushes unless the owner asks. Deletions and renames need the owner's sign-off.
9. **找东西先走工具**：整库检索 = `python3 tools/vault.py retrieve TERM`（按证据强度排序，每条带理由），一篇的位置 = `python3 tools/vault.py place NAME`；`grep`/`glob`/`ls` 只在这两个工具报无命中之后用（它们只覆盖工具不载入的 `zzz_output/`、`template/`）。**本库中英双语，匹配是字面的、不翻译**：中文词落空就换英文词/词根再查（反之亦然），别把一次落空当成"没有这篇"。若你的工具集没有 bash/exec：用 MCP 版（`python3 tools/vault_mcp.py` 的 `retrieve` / `place`，同一配置与同一渲染），不要静默退到 grep。然后：`python3 tools/vault.py check` 在提交结构改动前跑；任何 rename/move 之前先 `grep -rn -- '\[\[Old Name'`。Procedures: `.agent/skills/vault-ops/SKILL.md`; handover contract: `doctrine/Agent Contract.md`; inline help: `python3 tools/vault.py help <topic>`.
10. **改文档或工具文案前**，先读 `doctrine/Vault Extension.md` §同步面——它列了「改一处要同步哪几处」；文档与 `check` 的报告级输出互相矛盾就是漂移。机器门：`python3 tools/vault.py docs-check --gate`（默认报告级；`tests/test_docs.py` 在 CI 里强制内容一致性）。

11. **仓库是纯文本，资产走 URL**：图片、PDF、EPUB 等二进制**不进 git**。它们上传到公开 R2 桶（`.agent/skills/vault-images/r2put.py`，装配与用法见同目录 `SKILL.md`），笔记只存公开 URL——图用 `![](url)`，其它用 `[文件名](url)`。桶是公开的：只传笔记要用的内容，不传私人材料。凭据在仓库外 `~/.config/krummholz/r2.env`（mode 600），不进库、不进同步盘。

12. **跑 Python 用 `tools/py.sh`，不要假定 `python3` 就是能用的那个**：真解释器常常是 venv / conda env / uv 托管版本，而 `python3` 往往是没有 pytest 的系统解释器（甚至低于 3.11，没有 `tomllib`）。`tools/py.sh --show` 打印解析到的解释器与来源；`tools/py.sh -m pytest -q` 跑测试（解析到的解释器缺 pytest 时自动走 `uv run --with pytest`）；`tools/py.sh tools/vault.py check` 跑工具。顺序：`$VAULT_PYTHON` → `.venv` → `$CONDA_PREFIX` → PATH 上的 `python3`/`python` → uv；全都不行就 exit 2 并给出安装命令——**不猜、不静默换解释器、不把「没有 pytest」当成「测试跑不了」**。

## Invariants (two-tier)

- **Hard gates** (exit 1, block commit): G1 root drained; G2 every `archives/material/` note has real `source:`; G3 no NEW unresolved wikilinks (baseline whitelist in `tools/whitelist_unresolved.txt`).
- **Report-level** (weekly increments, never block): I1a 未登记 / I1b 重复登记边 / I1c Raw Index 环 / I2 Links cross-area (same-area = violation, no-area = hint) / I2b Inner Links inside one area (crossing = violation) / I3 Node ≥1 outbound link / I9 un-recorded material source / I10 短线 todo 未挂长线 / 结项候选 / D21 未拆材料.
- Every rule is one entry in `tools/vaultkit/rules.py`; every threshold lives once in `tools/vault.toml`. Never hardcode either in a doc.
