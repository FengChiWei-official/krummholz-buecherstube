---
name: vault-ops
description: "Krummholz vault operating procedures: note placement, trunk registration (rawindex), todo-hooking, health checks (two-tier invariants), cluster grouping, rhythm monitoring. Use when working in this Obsidian vault — filing, moving, renaming, triaging, or diagnosing vault structure."
---

# vault-ops

Operating procedures for the Krummholz Bücherstube vault. This skill holds **procedures only** — no doctrine, no constants. Doctrine lives in `doctrine/`; every threshold and path lives once, in `tools/vault.toml`.

## Load order

Read in this order before acting:

1. `AGENTS.md`
2. `README.md`
3. `doctrine/Agent Contract.md` — entry commands, what you may do directly, what needs owner approval, never-do list, self-verification, bootstrap checklist
4. `doctrine/Vault Design.md` — why the system works
5. `doctrine/Vault Workflow.md` — the 3 verbs + 1 loop, S1–S11, 心法
6. `doctrine/Vault Extension.md` — 改系统 / 改文档前读 §同步面（`doctrine/New Machine.md` 面向 owner 装配，不在 AI 载入序）
7. `.agent/skills/vault-images/SKILL.md` — only when a note needs a figure or a hosted file (assembly, upload, embed line)
8. `doctrine/Formal Model.md` — read only when changing a rule or auditing the spec; its tables are a checked view of rules.RULES (tests/test_spec.py).

Inline help: `python3 tools/vault.py help <topic>` for `retrieve` / `place` / `check` / `status` / `triage` / `rawindex` / `dag` / `links` / `links-candidates` / `index-candidates` / `random` / `suggest` / `rename` / `new` / `docs-check`.

**Interpreters: `tools/py.sh`, never a bare `python3` assumption.** The system `python3` is often the one *without* pytest (and sometimes without `tomllib`), while the usable one is a venv, an activated conda/mamba env or a uv build. `tools/py.sh --show` prints the pick, its source and whether pytest imports; `tools/py.sh -m pytest -q` runs the suite; `tools/py.sh tools/vault.py …` runs a tool. Missing pytest is *not* a finding about the codebase — it is a resolver question (AGENTS rule 12).

**Search first — `retrieve`, then `place`, before any `grep`/`glob`/`ls`.** "Does a note about X exist?" is a tool call: `retrieve X` searches the whole vault, ranked by the vault's own evidence, one why-line per hit. "Where does this note sit?" is `place NAME`. The vault is bilingual and the match is literal: query both the 中文 and the English form. Shell search is the fallback for what the tools do not load (`zzz_output/`, `template/`) — never the opening move: it returns volume without ranking and cannot report "no such note" in a way you can act on.

## Session entry

Run `python3 tools/vault.py status` first — rhythm line, git state, check summary, triage counts, trunk counts, numbered next moves (each with a copy-pasteable command). Owner decides, you execute. Repo state, not memory, decides what is possible.

- **First search is a tool call**: before any `grep`/`glob`/`ls`, ask the vault — `retrieve TERM` (does X exist? where?), `place NAME` (where does this note sit?). Shell search is only for what the tools do not load. The vault is bilingual: the match is literal, so query both the 中文 and the English form.
- **Cold start**: a fresh clone is fully operational — procedures here, tools in `tools/`, doctrine in `doctrine/`, no state outside git. `.obsidian/` is gitignored (per-machine only).
- **Resuming**: a dirty tree means likely mid-work. Cross-check the todo tree (`grep -rn -- '- \[ \] \[\[NAME' a_sticker/todos/`). Found → resume from the continuation note. Not found → ask the owner; a note with zero signals cannot be attributed by doctrine, never guess.
- **Signals vs content**: every finding is a signal, not a verdict. Content wins; report contradictions instead of forcing actions.

## Procedures

### New note (capture, S2/S5)

1. `python3 tools/vault.py new "<Name>"` — dry-run. Zone comes from **state** (root = the entry queue and the reversible default), genre from the **name**, scaffold from `tools/vault.toml [templates]` by genre (optional — D30, `--no-template` for plain markdown).
2. Unfinished work → hook it in the same call: `--todo "5–10 word continuation" --into "<owning todo note>"` (rule 5). A `--zone todos` note is registered in `Index of Todos.md` instead.
3. Owner confirms → add `--apply`. It then prints 3 candidate links (S2): pick one and write it into `## Related` with a why-line. The tool never links for you — links change meaning (Agent Contract §4).
4. `python3 tools/vault.py check`; `triage` lists whatever placement debt the new note created (root, unhooked, genre, zero-link).
5. Once it has at least one link, `python3 tools/vault.py place "<Name>"` says where it sits in the relation graph: registration edges, which Raw Index the neighbourhood votes for (with the voters named), and the notes worth linking next. Use it again whenever a note feels misplaced.

It refuses rather than leaving the vault in a state its gates would flag: an existing name (ambiguity), a genre name outside its home zone (体裁错位), `--zone material` without `--source` (G2), `--todo` without `--into`.

### Note needs an image or a hosted file (D42)

1. `python3 .agent/skills/vault-images/r2put.py check` — once per machine; `ok` means the credentials in `~/.config/krummholz/r2.env` are accepted.
2. `python3 .agent/skills/vault-images/r2put.py put PATH` — prints `uploaded|exists  <key>  (size)`, the public URL, and a ready embed line: `![](url)` for images, `[name](url)` for PDF/EPUB/`--any` files. Same bytes again → `exists`, no second PUT.
3. Paste that line into the note. The binary stays out of the repo (rule 11); the bucket is public, so upload only what the note needs.
4. Handing a large upload to a client without credentials: `... presign KEY --method PUT --expires 3600`, then `curl -X PUT --upload-file PATH "<url>"`.

### Note has zero outbound links (I3 / capture rule)

At capture time (S2): give 3 candidate links with a why-line each (`python3 tools/vault.py suggest NAME`), owner picks one, you insert it. The legacy zero-link inventory is never batch-fixed — I3 gives weekly increments only.

### Suspected half-done (A1)

`triage` lists them (created ≤ the half-done window + zero outbound links + no todo hook). Report; hook or finish — never bulk-guess.

### Todo aging (B1)

`triage` reports todo notes untouched longer than the stale window. Review, resolve, or archive into `a_sticker/todos/archived/` (exempt from the scan).

### Long line Journal ↔ short line todo (D44)

A `<Topic> Journal` (`library/Journals/`) is the long line, not a second state store: `## Outline` (the aim), `## Todos` (the todo notes hanging under it), `## Stage reports` (one section per stage, finished todos as appendix entries). No checkboxes, no status fields.

1. `python3 tools/vault.py new "<Topic> Journal" --zone library` — dry-run, then `--apply`: lands in `library/Journals/<Topic> Journal.md` with the `template/journal-temp.md` scaffold (`## Outline` / `## Todos` / `## Stage reports`). A ` Journal` name outside `library/`, or a non-journal name inside `Journals/`, is 体裁错位 (triage).
2. `## Todos` links one todo note per line (`- [[<Topic> Todo]]`). *Which* todos hang under a line is the owner's call — you offer candidates.
3. A todo is finished when every box is checked → `check` reports it as 结项候选 (I10) → the owner writes `- [[<Topic> Todo]] — 一句话结项` into the current stage's appendix, moves the note to `a_sticker/todos/archived/` (owner sign-off), and deletes the `## Todos` line.
4. The three I10 counts are the health line: 未挂长线 (todo with no long line) / 结项候选 (all boxes checked, still hanging) / 短线非 todo (`## Todos` links something that is not a todo note).

### Material extraction state (D21)

`rawindex --check` reports zero-outlink material = 未拆. A material note with outbound links to Nodes has been 拆过 — the links are the state, there is no status field.

### Building a Links card

A Links card is one concept seen from several angles. There are two kinds, both genres by name, both living in `library/Links/`:
  - **cross-area** `Links of*` — **must cross ≥2 Index areas** (I2);
  - **inner** `Inner Links of*` — **must stay inside exactly one Index area** (I2b).

1. `python3 tools/vault.py links-candidates "<topic>"` — seeds are notes whose name or alias contains the topic; members come grouped by Index area, each with its evidence (名字含 / 链到种子 / 同登记 / 同区域 / 共同邻居, the counterparts named). Structural notes (Raw Index / Index / Links / doctrine) are mediators, not members, and are excluded with a count.
2. If it reports fewer than 2 areas, the card is not a cross-area Links card yet — add members from the missing side first, or name it `Inner Links of X` and keep it inside one area.
3. Owner writes the card name and the commonality sentence (D16); the sentence must rest on the evidence printed in step 1.
4. Create it: `python3 tools/vault.py new "Links of X and Y" --zone library` (or `"Inner Links of X"` for the inner kind), then fill it from the member list. `Node↔Node` links inside the card change meaning → owner approval (Agent Contract §4).

### Building an Index (from a Raw Index and its Links)

An Index grows out of the trunk's *clusters*; the coarse Raw Index stays coarse (D10-P3).

1. `python3 tools/vault.py index-candidates "<Raw Index name>"` — the Raw Index's registered members clustered by shared neighbours (θ from `tools/vault.toml`), printed as `| 簇 | 成员 | 共同证据 | 共性句候选（草稿） | 建议 Index 名 |`. Members that are themselves Links cards are flagged: they are the natural seeds.
2. Fewer than 2 clusters → not an Index yet; let the Raw Index grow first. Never one Index per cluster.
3. Owner writes the name and the commonality sentence (D16) on the printed evidence, then creates it with `python3 tools/vault.py new "Index of …" --zone library` and links the cluster's members from it (`Index→Node` links change meaning → owner approval, Agent Contract §4).

### Finding things (whole-vault retrieval)

`retrieve` is the first resort, not a step before the real search: it is the only verb that ranks by the vault's own evidence and reports "no such note" honestly. `grep` appears below only because the tools do not load `zzz_output/`/`template/`.

1. `python3 tools/vault.py retrieve "<term>"` — ranked by the vault's own evidence: name hit, alias hit, registered by / inside a matching Raw Index or Index, text hit (with the line), shared neighbour. Each hit prints why, its registrations, its areas and its role. Scope = loaded notes; exit 1 when nothing matches. **The vault is bilingual (中文 / English) and the match is literal — nothing is translated or stemmed.** A Chinese query does not find an English-named note: try both forms (`可导性` / `可导` / `differentiability`) before concluding "no such note".
2. For a term that only lives in `zzz_output/` or `template/` (not loaded, so not searched), fall back to `grep -rn -- '<term>' .`.
3. Found a note and want its position? `place NAME`. Want raw material instead of a verdict? `random --scope library` (问箱, S9).
4. **No bash/exec in your tool set?** You cannot run `vault.py` — and silently answering from `grep` is the one thing this section forbids. Use the MCP server instead: the repo's `.mcp.json` declares `vault` = `python3 tools/vault_mcp.py`, exposing `retrieve` and `place` with the same config, the same graph and byte-identical output (assembly: `doctrine/New Machine.md` §步骤 7). If you have neither, say so and hand the owner the copy-pasteable command instead of answering from a fallback search.

### Note feels lost / can't find related

1. Backlinks (Obsidian).
2. `grep -rn -- '\[\[NAME' .`
3. `python3 tools/vault.py place NAME` — one note's position: registration edges, 归队提议 with the voters named, areas, links, and the notes worth linking first.
4. `python3 tools/vault.py retrieve "NAME"` — who else mentions it, and why.
5. `python3 tools/vault.py random --scope library` (问箱 material, S9)

### Renaming

Wikilinks resolve by note name, so a rename must cascade. The tool does it; the owner still signs off.

1. `python3 tools/vault.py rename "Old Name" "New Name"` — dry-run: prints the file pair, every inbound reference per file, and every refusal/warning. Nothing is written.
2. Read the warnings: a genre change (`node → raw` — the name decides the genre), a case-only twin, another note's `aliases:` already holding the new name, the old name in `whitelist_unresolved`, the old name inside the note's own `aliases:`.
3. Owner confirms → `python3 tools/vault.py rename "Old Name" "New Name" --apply`. It moves the file (`git mv` when available) and rewrites `[[Old]]`, `[[Old|alias]]`, `[[Old#Heading]]`, `![[Old]]`, `[[folder/Old]]`, `[[Old.md]]` — alias and heading untouched, fenced code and inline code spans skipped.
4. It re-scans and prints the remaining references; that number must be 0. Then `python3 tools/vault.py check`.

Refusals (exit 1): no such note, several files with that stem, a note already named NEW, a path separator in NEW, a root contract file (`README.md` / `AGENTS.md`), or a file inside `zzz_output/`. A `zzz_output/` file that merely *links* to OLD is reported as a warning and does not block: the tool never writes there, and G3 scans loaded notes only, so those links go stale silently — the owner fixes them by hand if they care.
Moving a file is NOT renaming: a move never breaks a link, so `git mv` alone is correct.

### Trunk workflow (rawindex) — the weekly core loop

1. `python3 tools/vault.py rawindex` — registration queue + L0 归队 proposals.
2. `python3 tools/vault.py rawindex --clusters` — L1 coarse components, L2 shared-neighbor clusters with binding evidence, L3 isolated points.
3. **Group clusters into coarse Raw Indexes** (D10-P3): AI proposes the grouping, owner confirms names and writes the commonality sentence (D16). Never one Raw Index per cluster.
4. Register: append `[[Node]]` lines to the Raw Index (structural, direct). `Node↔Node` and `Index→Node` links need owner approval.
5. `python3 tools/vault.py rawindex --check` — the report-level rules again, trunk-facing.
6. `python3 tools/vault.py rawindex --sync` — dry-run; `--apply` writes the trunk root member list.

### Revision under an approved plan (D41)

The default is that you do not add body prose. Under **one written plan the owner
approves**, you may go further — that plan is the only channel through which you
touch content.

1. Read the notes first; never rewrite text you have not read this session.
2. Write the plan first: which files, what changes in each, and why that reading
   matches the owner's intent. Then stop. Approving the plan approves every item
   it lists; without an approved plan only the language/layout pass is allowed.
3. With an approved plan you may: *complete what a note left unsaid* (omitted
   derivation steps, the missing middle reason, telegraphic prose, an ambiguous
   `it`, an empty `## Definition`); *reword to the intent* (sentences, paragraph
   order, terms, the Related why format); *restructure the note* (sections,
   heading levels, splitting or merging sections, inline math to display).
4. Still never, unless the plan lists them item by item: math symbols, constants,
   direction, quantifiers or hypotheses (a math correction is a proposal in
   `a_sticker/or/`); the note name, an `aliases:` value, a `source:` value, or a
   wikilink's target/direction; adding or removing links; creating, deleting,
   renaming or moving files.
5. Scope = notes: `library/`, root queue, `archives/work/`, `a_sticker/`.
   `archives/material/`, `doctrine/`, `zzz_output/`, `template/`, `tools/`,
   `tests/` are out.
6. Report every edit as before → after in your reply; `git diff` is the owner's
   review surface. Never commit.
7. Sweeps: only notes the owner named or the plan covers; a whole-vault sweep
   needs an explicit owner request.
8. A note the owner edits while you work wins: re-read before editing, never
   overwrite newer text with your own draft.

### Changing the system itself (rules, config, commands, doctrine)

1. Read `doctrine/Vault Extension.md` §同步面 — the trigger → co-owner table. Pick your row *before* editing.
2. Edit the code or doc.
3. `python3 tools/vault.py docs-check --against HEAD` — report-level; lists every triggered row whose co-owners did not move. `--gate` exits 1 (use it before committing).
4. `python3 tools/vault.py check` and `tools/py.sh -m pytest -q` — `tests/test_docs.py` holds the content checks that always gate (rule ids present and non-ghost, no id ranges, no threshold value copies, sync-map id parity, doctrine headers). `tools/py.sh --show` first if the interpreter is in doubt — never conclude "the suite cannot run" from a bare `python3`.
5. New doctrine file → also register it in the four places named by row T11.

### Registering a repo-level skill (T14)

A skill committed under `.agent/skills/<name>/` is **repo-level**: a new `SKILL.md` fires T14. Register it in `README.md` §工具 and here (Load order or a procedure pointer). Needs per-machine setup → `doctrine/New Machine.md`; its script reads environment variables → add the script to T10's `env_files` (the docs test then demands every key name in New Machine). Keep credentials and binaries out of the repo: `~/.config/krummholz/r2.env` (mode 600) is the model.

### Health audit

```bash
python3 tools/vault.py check     # hard gates (exit code) + report-level increments
python3 tools/vault.py triage    # placement debt + todo aging + half-done
python3 tools/vault.py status    # all of the above + rhythm line
```

## When unsure

Ask the owner — never guess attribution for signal-less notes. The default for drafts is the root queue (reversible) over `library/` (commitment).
