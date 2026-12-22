# Formal Model

> 版本：v15（2026-12-22）。
> 同步组：本文件按 [[Vault Extension]] §同步面 T2（判据增删）/ T9（doctrine 语义）/ T11（新增 doctrine 文件）同步；判定表是 `tools/vaultkit/rules.py` 的受检视图，见证在 `tests/test_spec.py`。

## Definition

系统 = (状态空间, 不变量, 操作)：状态是笔记集合、链接、复选框、frontmatter 与配置；不变量是 `check` 的判据与工具/文档门禁；操作是 CLI 子命令的状态转移。

单一信源：判据的 id / tier / 形式陈述唯一源是 `tools/vaultkit/rules.py` 的 `RULES`（`Rule.statement`）；判据语义唯一源是各 `rule_*` 函数；配置唯一源是 `tools/vault.toml`；同步面唯一源是 `tools/vault.toml [docs_sync]` 与 [[Vault Extension]] §同步面。**本文件是这些源的受检视图，不是第二份定义**——`tests/test_spec.py` 逐格比对判定表与 `RULES`。

本规范只描述现有判据与命令：**不新增笔记库硬门**（`check` 仍恰 3 条硬门）、**不新增结构类别**（无新体裁 / 分区 / 状态字段）、**不增加人的维护面**（读它是条件动作，改判据时由工具侧同步陈述）。

用途：**回归契约**（每条判据有干净输出契约与一个违规见证）、**文档与代码对齐**（判定表与注册表逐格相等）、**变更影响面可见**（操作表写每个命令必须保持的不变量）、**新增判据有机器化的完成定义**。不用于证明谓词与实现在所有状态上等价——那需要把谓词做成实现。

## 状态

| 符号 | 含义 |
|---|---|
| `N` | 载入的笔记集合 |
| `r(n)` / `s(n)` | 笔记的相对路径 / 笔记名 |
| `L(n)` | 正文 wikilink 目标名的多重集（fenced code 与 inline code 不计） |
| `ρ(x)` | 名字解析（笔记名 / `aliases`）；`ρ(x)=⊥` = 未解析 |
| `E(n)` | `{ρ(x) : x∈L(n), ρ(x)≠⊥, ρ(x)≠n}` — 出链集合 |
| `g(n)` / `z(n)` | 体裁（由名字） / library 子区（由路径） |
| `V` / `W` / `X` / `K` | node / Raw Index / Index / Links 的笔记集合 |
| `K_inner` | `{k∈K : g(k)=links_inner}` — 名字前缀 `Inner Links` 的区域内 Links 卡 |
| `Reg` | `{(w,v)∈W×V : (w,v)∈E}` — 登记边 |
| `m(w,v)` | 同一 `(w,v)` 对在 `L(w)` 中出现的次数 |
| `Area(v)` | `{i∈X : (i,v)∈E}` — 该笔记落在哪些 Index 区域 |
| `M` / `S(n)` | material 笔记集合 / 它的 `source:` 值 |
| `T` / `J` | `a_sticker/todos/` 顶层 todo（`Index of Todos` 除外） / Journal 笔记 |
| `Hang` | `{(j,t) : t ∈ links(j,"Todos")}` — 挂在长线 `## Todos` 下的 todo |
| `open(n)` / `done(n)` | `- [ ]` / `- [x]` 的行数 |
| `H(n)` / `rows(n,k)` | 笔记的小节标题集合 / 某小节的表格数据行数 |
| `C` | 配置（`tools/vault.toml` 的 zones / genres / thresholds / paths / templates / docs_sync） |
| `RULES` / `TAB` | 判据表（含 `statement`） / 同步面行 |

## 不变量（图）

判定表逐格等于 `RULES`：`id` / `tier` / 谓词（`Rule.statement`）/ 实现（`rule_*`）。硬门失败 → exit 1；report 只给计数（两级制见 [[Vault Design]]）。

| id | tier | 谓词 | 实现 |
|---|---|---|---|
| G1 | hard | #{n∈RootMd : s(n)∉root_allowed} = 0 | rules.rule_g1 |
| G2 | hard | ∀m∈M : S(m) 非空 | rules.rule_g2 |
| G3 | hard | #{(n,x) : x∈L(n), ρ(x)=⊥, x∉Whitelist, ¬image(x)} = 0 | rules.rule_g3 |
| I1a | report | #(V ∖ {v : ∃w∈W, (w,v)∈Reg}) = 0 | rules.rule_i1a |
| I1b | report | ∀(w,v)∈W×V : m(w,v) ≤ 1 | rules.rule_i1b |
| I1c | report | (W, E∩(W×W)) 无环 | rules.rule_i1c |
| I2 | report | ∀k∈K : A(k)=⋃_{v∈E(k)∩V} Area(v); #A(k)=1 ⇒ 违规; #A(k)=0 ⇒ 提示 | rules.rule_i2 |
| I2b | report | ∀k∈K_inner : #A(k)≥2 ⇒ 违规; #A(k)=0 ⇒ 提示 | rules.rule_i2b |
| I3 | report | #{v∈V : E(v)=∅} | rules.rule_i3 |
| I9 | report | #{m∈M : S(m) 以 "未记录" 开头} | rules.rule_i9 |
| I10 | report | T_live∖Hang=∅ ∧ T_closed∩Hang=∅ ∧ Hang∖T=∅（`live(t)=¬(done(t)>0 ∧ open(t)=0)`） | rules.rule_i10 |
| D21 | report | {m∈M : E(m)=∅} | rules.rule_material |

## 不变量（工具与文档）

只列 id 与机器门，**不复述语义**：`P1`–`P9` 的定义在 [[Vault Extension]] §不可破坏的特性；`T` / `TH` / `TP` / `TR` / `TC` / `TT` 是同步面与文档门禁的指针；`CS` 是冷启动契约的门。

| id | 机器门 |
|---|---|
| P1 | `tests/test_spec.py::test_hard_gate_count` |
| P2 | `tests/test_spec.py::test_parser_is_single_module` |
| P3 | `tests/test_docs.py::test_docs_carry_no_threshold_value_copies`（文档侧；代码侧 manual） |
| P4 | `tests/test_cli.py::test_new_rule_renders_in_check_and_rawindex_check` |
| P5 | `tests/test_spec.py::test_exit_codes_are_the_fixed_set` |
| P6 | `tests/test_cli.py::test_sync_is_dry_run_without_apply` |
| P7 | manual |
| P8 | manual |
| P9 | manual |
| T | `tests/test_docs.py::test_sync_map_ids_match_the_handbook_table`、`tests/test_docs.py::test_sync_map_paths_exist` |
| TH | `tests/test_docs.py::test_every_doctrine_file_shares_one_version`、`tests/test_docs.py::test_doctrine_files_declare_version_and_sync_group` |
| TP | `tests/test_spec.py::test_every_template_key_resolves` |
| TR | `tests/test_docs.py::test_every_rule_id_is_named_in_the_docs` |
| TC | `tests/test_docs.py::test_docs_carry_no_threshold_value_copies`、`tests/test_docs.py::test_docs_cite_fold_names_by_key_not_by_value` |
| TT | `tests/test_docs.py::test_every_subcommand_has_a_help_topic`、`tests/test_docs.py::test_help_topic_lists_match_the_cli` |
| CS1 | `tests/test_coldstart.py::test_load_path_files_exist` |
| CS2 | `tests/test_coldstart.py::test_documented_invocations_are_real` |
| CS3 | `tests/test_coldstart.py::test_bootstrap_on_unversioned_copy`、`tests/test_coldstart.py::test_bootstrap_on_fresh_clone` |
| CS4 | `tests/test_coldstart.py::test_status_json_contract` |
| CS5 | `tests/test_coldstart.py::test_every_doctrine_file_is_registered` |
| CS6 | `tests/test_coldstart.py::test_documented_file_paths_exist` |

`P` 行 id 与手册的 `P` 行双向相等（`tests/test_spec.py::test_p_ids_match_the_handbook`）；阈值只写键名（如 `todo_stale_days`），不写数值；同步面只写机制，不复述 `T` 行内容——手册是唯一副本。

## 操作

每个命令的状态转移与它必须保持的不变量。改命令时先看这一行要求它保持什么。

| 操作 | 前置 | 后置 | 保持 |
|---|---|---|---|
| `new` | 名字不在 stems；体裁与分区相容；material ⇒ 真实 `source:` | 新文件落到目标路径；`--todo` 追加钩子行；`zone=todos` 追加登记行 | G2、G3；I1a / I3 计数可 +1（报告级） |
| `move` | 名字不变 | `ρ` 不变 ⇒ `E` 不变 | 全部图不变量 |
| `rename` | 唯一 stem；无路径分隔符；不是契约文件 / `zzz_output/`；NEW 未被 `aliases` 占用 | `L'(n)=L(n)[OLD↦NEW]`；文件改名；残留引用 0 | G3 计数不变；若 `g` / `z` 变化则按体裁错位重新检查 |
| todo 钩子 | 目标笔记在 todos 顶层 | 追加 `- [ ] [[NAME]] — note` | — |
| journal 结项 | todo 全勾且挂在 `## Todos` | 删 hang 边；笔记移到 `todos/archived/`；`## Stage reports` 加附录行 | I10 结项候选 −1 |
| `rawindex --sync` | — | 重写兜底 raw 的子 raw 列表 | I1a / I1b 不变；I1c 仍无环 |
| `check` / `triage` | — | 纯观察，不改状态 | 定义式 |

## 冷启动契约

zero-context 读者（人或 AI）在一份没有历史的全新副本上，按下面这些指令行动时，每条都真实存在、按文档发生。

- **入口**：`python3 tools/vault.py status --json`。承诺字段：`version`、`contract`、`state_location`、`rhythm`、`git`、`check`、`triage`、`trunk`、`next_moves`、`exit_codes`；`exit_codes` 的键恒为 `0` / `1` / `2`；`check` 列出注册表里每个带标题的判据及其 `tier` / `count`。
- **读路径**：`AGENTS.md` → `README.md` → `Agent Contract` → `Vault Design` → `Vault Workflow` → `Vault Extension` → `vault-images`；本文件**条件读**（改判据或审计模型时）。
- **保证（机证）**：读路径上的文件全部存在（CS1）；文档里的每条 `vault.py` 子命令、`--zone` 值、`help` 主题、带扩展名的仓库路径都真实存在（CS2 / CS6）；无 git 的副本上 `status` / `triage` / `check` / `help` 按文档退出码工作，`docs-check` 在无 git 时按文档报 exit 2（CS3）；新建 clone（有 git）上 `status` 显示 `git.available`、`docs-check --against HEAD` 为 0（CS3）；每份 doctrine 文件在 AGENTS / README / Design / SKILL 四处登记（CS5）。
- **不保证**：笔记内容的质量、owner 的意图、报告数字、网络与凭据（R2 / 趋势雷达）；硬门为绿只对「本仓库当前提交 + CI」成立，不对外部 vault 成立。

## 保证边界与变更协议

1. **不新增笔记库硬门**：`check` 仍恰 3 条硬门（G1/G2/G3）；本文件把每条判据写成谓词，但 `tier` 决定它是否阻断——`report` 永远是信号，不是裁决；CI 红只表示「工具行为偏离契约」，不是「笔记库违规」。
2. **机证（结构）**：判定表的 id / tier / 谓词 / 实现四列与 `RULES` 逐格相等（`test_spec_ids_match_rules`、`test_spec_tiers_match_rules`、`test_statements_match_registry`、`test_spec_functions_exist`）；`P` 行 id 与手册相等；每个机器门引用真实存在；模板键与 `template/*.md` 双向映射；同步面 id 与路径、doctrine 头、help 主题由 `tests/test_docs.py` 守。
3. **机证（行为）**：canonical 状态上每条规则的输出逐字相等；每条非定义式规则有一个最小改动见证，且该见证不触发干净输出。
4. **不证**：谓词与 `rule_*` 在所有可达状态上的等价（无模型检查器）；谓词改写但 `fn` 未变时，只有被见证覆盖的维度会红。
5. **变更协议（manual，P9 同级）**：改 `fn` 的语义 ⇒ 必须同时改 `statement` 与至少一个见证；增删规则 ⇒ 同时改判定表、见证与 `RULES`；改配置键 ⇒ 文档只改键名；改模板键 ⇒ 同一提交内改 `[templates]` 与 `template/`。
6. **门的位置**：`tools/py.sh -m pytest -q`（含 `tests/test_spec.py`、`tests/test_docs.py`）与 `tools/py.sh tools/vault.py docs-check --against HEAD --gate`（T1 / T2 / T5 / T9 / T11）。

## 见证

干净见证 = 一个同时满足全部不变量的 canonical vault，逐规则精确断言输出；违规见证 = 在该 vault 上做一处最小改动，断言目标规则的输出变化（且干净输出不含该标记）；见证集合与规则 id 集合由 `test_witness_coverage` 双向对齐，新增判据不补见证即红。

## Related

- [[Vault Design]]
- [[Vault Extension]]
- [[Agent Contract]]
- [[Index of Todos]]
