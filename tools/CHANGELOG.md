# Changelog

## Unreleased

Additive: `tools/py.sh`, one resolver for "which Python does this machine actually
have". `python3` is often the bare system interpreter — no `pytest`, sometimes no
`tomllib` — while the interpreter that works is a venv, an activated conda/mamba
env or a uv build.

- `tools/py.sh --show` prints the pick, its source and whether pytest imports;
  `tools/py.sh -m pytest -q` runs the suite (pytest supplied through
  `uv run --with pytest` when the winner lacks it); `tools/py.sh tools/vault.py …`
  runs a tool. Ladder: `$VAULT_PYTHON` → `.venv`/`venv` → `$CONDA_PREFIX` →
  `python3`/`python` on PATH → `uv`; no usable candidate = exit 2 with the install
  command, never a silent substitution.
- Guidance: `AGENTS.md` hard rule 12, `Agent Contract` §1 + §6,
  `New Machine` §步骤 2/5 + §验收 + `VAULT_PYTHON` in §环境变量,
  `Vault Extension` §改法配方 9, the vault-ops skill, `README` §工具.
- T12's `paths_added` now covers `tools/*.sh`, so a new shell entry point is
  registered like a new `*.py` one.
- Fix: `_git` runs with `core.quotePath=false`. The default quotes and
  octal-escapes non-ASCII paths, so `docs-check` never matched a CJK-named
  co-owner (e.g. the memory-base card) and reported it unsynced, and the
  first-seen index missed CJK notes entirely.

Additive: a new genre for the long line. A `<Topic> Journal` note
(`library/Journals/`, `[genres] journal_suffix`) carries `## Outline` /
`## Todos` (the todo notes hanging under it) / `## Stage reports` (stage reports,
a finished todo as an appendix) and holds **no checkbox state** — the todo tree
stays the only state store (ledger **D44**, doctrine set **v11**).

- `tools/vault.toml`: `[paths] journals`, `[genres] journal_suffix`,
  `[templates] journal` (scaffold `template/journal-temp.md`; section names are
  English). Prefix genres win, so `Index of Foo Journal` is still an Index.
- `vault.py new --zone library`, plus the genre gate: a ` Journal` name lands in
  `library/Journals/` and nowhere else (a journal name outside `library/`, or a
  non-journal name inside `Journals/`, is 体裁错位). Role `journal`, triage genre
  check, new report-level rule **I10** (未挂长线 / 结项候选 / 短线非 todo).

Additive: binaries get an explicit home — a content boundary for assets (ledger
**D42**, doctrine set **v9**), a new docs-sync row **T14** for repo-level skills,
and the T10 env probe extended to the image skill's script.

- `AGENTS.md` rule 11: the repo is text; images/PDF/EPUB upload to the public R2
  bucket from `.agent/skills/vault-images/`, notes keep the URL only.
- Sync map: **T14** (`paths_added` on `.agent/skills/*/SKILL.md`) — a new
  repo-level skill must be registered in `README.md` and the vault-ops skill.
- Probe: `_env_names` now reads `ENV_*` / `*_KEYS` tuple constants, so
  `r2put.py`'s `R2_*` keys are gated; `tests/test_docs.py` takes its file list
  from T10 instead of hardcoding it, and the doctrine-version test no longer
  pins the number.
- `doctrine/New Machine.md` enumerates every `R2_*` key.

Additive: the system written down as state + invariants + operations, with the
judgement table as a **checked view** rather than a second rulebook (ledger
**D45**, doctrine set **v12**).

- `Rule` gains a `statement` field (default `None`): the id / tier / formal
  statement of all 16 rules live once, in `RULES`. `check` and
  `rawindex --check` do not render it.
- `doctrine/Formal Model.md`: state symbols, the judgement table (cell for cell
  equal to `RULES`), the tool gates by id only, per-command pre/post conditions,
  the cold-start contract, and the guarantee boundary with the change protocol.
- `tests/test_spec.py`: one clean-output contract per rule plus one minimal
  violating witness per non-definitional rule; id / tier / statement /
  implementation columns compared for equality; `P` rows compared with the
  handbook; every machine gate it names must exist; two negative controls prove
  the alignment gate and the witnesses redden on drift.
- `tests/test_coldstart.py`: the load path, documented subcommands, `--zone`
  values, `help` topics and repo paths are real; `status` / `check` / `triage` /
  `docs-check` behave as documented on a copy without git and on a fresh clone;
  the `status --json` payload keeps its fields and its three exit codes.
- `tests/test_docs.py` covers the new doctrine file; the doctrine set moves to
  one shared **v12** head.

Removal: **I8 挂点覆盖率 is gone** (ledger **D46**). The owner's Index practice
decides what an Index carries; `## 地图` was an opt-in marker nothing asked for,
so no rule reads it any more.

- `rules.py`: `rule_i8` and its `Rule("I8")` removed; `subject_indexes` now opts
  an Index in only on `## 时间轴`, so an Index carrying just a map table is no
  longer counted as a 学科 Index. **I7** (`## 时间轴` ≥2 rows) is unchanged and
  still applies only to the notes that already started that section.
- `check` prints one heading fewer and `## 地图` tables become ordinary content
  (the three Index notes keep theirs untouched).
- T2 surface synced: README, AGENTS, Agent Contract §6, Vault Design §判据两级制,
  `help rawindex`, the memory-base card, tests. Doctrine set **v13**.

Removal: **the 时间轴 rule is gone too** (ledger **D47**). It was ③ 引入时间 from
the P6 "learning mechanisms" set, written down only as one row of
`a_sticker/or/vault-overhaul-plan.md` §4.2 and never absorbed into doctrine — so
the owner's Index practice, not a code invariant, decides whether an Index
carries a generational table.

- `rules.py`: `rule_i7` and its registry entry removed; `subject_indexes` (whose
  only caller it was) is gone, so nothing enumerates "学科 Index" any more.
  `## 地图` and `## 时间轴` on an Index are plain content: no count, no finding.
- `check` renders 13 headings (14 rules; `D21` has no heading). The two Index
  notes keep their tables untouched.
- I5 (`## Mapping`) and I6 (`## 实例化`) stay: they fire only on notes that
  already carry the section, and they say nothing about Index shape.
- Doctrine set **v14**. Not a hard gate, not a subcommand: report-level surface
  only, so this is not a MAJOR tool bump.

## v6.3.0 (2026-11-01)

Additive: one new docs-sync row (**T13**), a doctrine-set bump to **v8**, and the
content-boundary rewrite. Nothing in the CLI's public surface changes.

The content boundary now allows **in-place revision** of existing prose (grammar,
spelling, punctuation, LaTeX formatting, layout, sentence wording, within-section
order) in the note zones, and — under one written plan the owner approves —
**completion, rewording and restructuring**; math, claims, names,
`aliases:`/`source:` values and links stay off-limits (ledger **D40**, then
**D41**). A math correction is a proposal in `a_sticker/or/`.

- Docs: `AGENTS.md` rule 7, `Vault Workflow` §AI 边界 (new subsection) + §产出,
  `Agent Contract` §3/§4/§5, `Vault Design` §关键 doctrine + §决策台账 (D40),
  `Vault Extension` P9, the skill (new procedure) and the memory-base card.
- New sync row **T13** (`tools/vault.toml [docs_sync]`, manual): the content
  boundary drags its co-owners along.

Content boundary, second step (ledger **D41**): the line is no longer "AI never
adds content" but "AI adds content **only under one written plan the owner
approves**". Under an approved plan the AI may complete what a note left unsaid,
reword to the intent, and restructure the whole note; approving the plan approves
every item it lists. Math, names, `aliases:`/`source:` values, link targets and
file-level moves stay off-limits unless the plan lists them item by item.

- Docs: `AGENTS.md` rule 7, `Vault Workflow` §AI 边界 (subsection rewritten) +
  §产出, `Agent Contract` §3 + §4 (the plan itself) + §5, `Vault Design`
  §三层分工 + §关键 doctrine + §决策台账 (D41), `Vault Extension` P9 and the T13
  row description, the skill (procedure rewritten) and the memory-base cards.
- The sync row stays **T13**: same co-owner set, so `tools/vault.toml` does not
  move.

## v6.2.0 (2026-10-31)

Additive: a shell-free retrieval entry point (MCP) and the sync-map row that keeps
new entry points documented. Versioning itself is now pinned in
`doctrine/Vault Extension.md` §发版 (ledger **D39**): SemVer shape, what counts as
MAJOR / MINOR / PATCH for this repo's public API, and how the tool version, the
doctrine-set version, the changelog and the tag stay in step.

**MCP entry point — retrieval for an agent whose tool set has no shell**

- `tools/vault_mcp.py` — the `retrieve` / `place` verbs over MCP stdio, reusing the
  CLI's config, `Graph` and renderers, so a tool result is byte-identical to what
  `vault.py` prints. Declared in the repo's `.mcp.json` (so a clone carries it);
  every call re-reads the vault, and a search with no hits is an answer
  (`isError: false`). This closes the measured failure where an agent without
  bash/exec could not run `retrieve` and silently fell back to grep.
- Docs: `AGENTS.md` rule 9, `README.md` §工具, `Agent Contract` §1 and the skill now
  name the MCP path and forbid the silent fallback; `New Machine` §步骤 7 covers
  assembly.

**Docs sync map**

- New row **T12** (`paths_added = ["tools/*.py"]`): a new entry point must be
  reflected in `README.md`, `Agent Contract` §1, the skill and `tests/`.
- New probe **`help_topics_file`** on T5: adding or removing a `help <topic>` now
  drags the docs that enumerate them, and `tests/test_docs.py` asserts those
  enumerations equal `cli.HELP_TOPICS` in both directions (the docs had drifted
  nine topics behind the CLI, which is how `retrieve` stayed invisible).

**Fixes**

- A downstream pipe closed early (`vault.py … | head`) now ends the process by
  SIGPIPE instead of printing a `BrokenPipeError` traceback; the MCP server
  follows the same rule. Documented beside the exit codes.
- Every mention of `retrieve` now states that the vault is bilingual and the match
  is literal — try both languages and both word forms before concluding "no note".
- Tests: 231 → 253.

## v6.1.0 (2026-10-30)

Additive release: four read-only retrieval subcommands, the doc sync map with its
machine gate, note creation and rename, and the scan-scope fix. `doctrine/` stays
at v6 — the toolkit version is independent of the doctrine set. Tests 55 → 231.

**Retrieval: four read-only graph-query subcommands** (they answer questions in
the vault's own vocabulary — evidence, never a bare list):

- **`place NAME`** — one note's position: registration edges, the neighborhood's
  voting evidence for further registration (`via` names the voters), Index areas,
  links, the notes worth linking first, and the I1a/I3/I1c/D21 signals. Replaces
  the thinner `rawindex --around`.
- **`links-candidates TOPIC`** — members for a Links card, grouped by Index area,
  with graded evidence (name 3 · link/shared registration 2 · shared neighbour 1 ·
  bare shared area 0). Says plainly when it crosses fewer than 2 areas.
- **`index-candidates RAW_INDEX`** — the candidate card table for an Index:
  clusters by shared neighbours, per-cluster evidence, a draft commonality
  sentence and draft names; covering Links cards are named as natural seeds
  (D10-P3, D16).
- **`retrieve TERM`** — whole-vault retrieval ranked by evidence (name / alias /
  registration / area / text with the matching line / shared neighbour), each hit
  with its reason, registrations, areas and role. Same scope as G3; exit 1 when
  nothing matches.

- **`docs-check [--against REV] [--gate]`** — the doc sync map
  (`doctrine/Vault Extension.md` §同步面, machine copy `tools/vault.toml
  [docs_sync]`) diffed against the working tree: names every triggered row's
  missing co-owner files. Report-level by default, `--gate` exits 1; CI runs it
  against the base commit.
- **`rename OLD NEW [--apply]`** — rename a note and cascade every inbound
  wikilink: `|alias` and `#Heading` kept, path prefixes and embeds handled,
  fenced code and inline code skipped, exact last-segment match only (renaming
  `Old` never touches `[[OldName]]`). Dry-run by default; refuses a collision, a
  path separator, a root contract file, a file inside `zzz_output/`.
- **`new NAME [--zone Z] [--template KEY] [--source S] [--todo NOTE --into T]`** —
  create a note from a scaffold: zone from state, genre from the name, template
  from `tools/vault.toml [templates]` (optional — D30), `--apply` prints 3
  candidate links (S2). Refuses a collision, a genre name outside its home zone,
  and `--zone material` without `--source` (G2).
- `check`'s scope line renders from config and now states what the code actually
  scans (loaded notes only — `zzz_output/` and `template/` were never scanned).
- `status`'s check summary renders from the rule registry; it had been reading a
  shadowed, stale second copy of the rule list.
- Doctrine: `doctrine/Vault Extension.md` (maintainer handbook + sync map),
  `doctrine/New Machine.md` (new-device runbook); ledger **D38** keeps `tests/`
  and `.pytest_cache/` out of the graph.
- Tests: 55 → 190.

## v6.0.0 (2026-10-30)

In-place overhaul of the vault tooling and doctrine, phased P0–P9 (plan slug
`vault-overhaul-plan`, proposal `a_sticker/or/vault-overhaul-plan.md`).
Measured before → after (details: `tools/migrations/baseline-v6.md`):

| metric | v5 | v6.0.0 |
|---|---|---|
| `vault.py status` wall time | 17.0 s | ~0.5 s |
| tests | 0 | 55 (pytest + fixture vault) |
| CI | none | `.github/workflows/ci.yml` |
| zones/genres/thresholds defined in code | 3 copies | 1 (`tools/vault.toml`) |
| material notes without `source:` | 49 | 0 (49 carry an honest `未记录` marker, counted by I9) |
| retired-tag files | 20 | 0 |
| registration queue | 500 | 392 |
| trunk model | tree | DAG (registration is an edge) |
| raw candidate lists in the repo | one file per day | none (`/tmp` snapshot only) |

- **P0** — baseline frozen at tag `v6-start` (`tools/migrations/baseline-v6.md`).
- **P1** — trend radar stops persisting raw candidate lists: the pool lives only
  in the day's `/tmp` snapshot; `MERGE_RAW_CAP`, raw links and the automatic
  `Index of Todos` registration are gone; `TR-leaderboards.state.json` is
  gitignored.
- **P2** — `tools/` becomes a package: `tools/vaultkit/{config,parse,model,rules,cli}.py`
  with `tools/vault.toml` as the single home for zones, genres, thresholds and
  baselines; `tools/vault.py` is a thin entry point; one parser, one graph per
  process; pytest suite + fixtures + GitHub Actions CI.
- **P3** — performance and honest failure: one batched git pass (was ~948
  subprocesses), graph built once, explicit missing-config errors, `rawindex
  --sync` dry-run by default, `TR_SNAPSHOT_DIR`.
- **P4** — rule registry shared by `check` and `rawindex --check`; I1 split into
  I1a 未登记 / I1b 重复登记边 / I1c Raw Index 环; I4's doctrine/Raw exclusion is
  real in the binding-neighbour graph; G3 states its scan scope; exit-code matrix
  in `--help`.
- **P5** — trunk semantics tree → DAG: a Node needs ≥1 registration edge, the
  same `(Raw Index, Node)` pair may not repeat, multi-parent is legal, and the
  `Raw Index → Raw Index` subgraph must stay acyclic.
- **P6** — learning mechanisms I5 (`## Mapping`) / I6 (`## 实例化`) /
  I7 (学科 `## 时间轴`) / I8 (挂点覆盖率) + the 计组 scaffold (empty tables and
  six invariant Node skeletons; owner fills the prose).
- **P7** — servicization: `doctrine/Agent Contract.md`, `--json` on every
  subcommand, `help <topic>`, `random`, `suggest`, the template ruling
  (「工具不依赖模板；模板是可选脚手架」), SKILL dedup with `--help` as the single
  source of constants, 心法, decision ledger D30–D37.
- **P8** — content cleanup: source backfill + I9, `Raw Index of Root`, obsolete
  proposal banners, retired-tag removal, `archives/work/history/`, the
  `Index of  Traditional CS` rename, and one owner-confirmed registration round
  (108 Nodes into 5 existing + 2 new Raw Indexes).
- **P9** — finalize: full pass, version markers, tag `v6.0.0`.

Known limitations (documented in `doctrine/Agent Contract.md`): the rhythm line
and todo aging are mtime proxies (a fresh clone reads 今天); a moved file has no
first-commit entry, so it is never mistaken for a fresh note; `zzz_output/Root.md`
still needs the owner's `[[Raw Index of Root]]` line.
