# Vault Design

> 版本：v15（2026-12-22）。本轮裁决 D30–D49 见本文件 §决策台账。
> 同步组：改本文件语义按 [[Vault Extension]] §同步面 T9（新 D 号 + 重新生成记忆底座卡）；本文件是 T2 / T4 / T6 / T7 / T8 / T11 的连带文件。

## Definition

这个 vault 的管理问题从来不是自律问题，是结构问题：物理布局是固定层级，而知识到达是联想的、无序的。解法不是更多自律，而是把「状态」从文件夹里拿出来，交给两个不同的承载者。

一句话：**人只写点和链；结构由两棵树承载，一棵防失散，一棵管理解；纪律由工具承载。**

三层分工：

- **人 = 内容**。自己的话，自己的思想。没有任何东西可以替代它。终端产出在 `zzz_output/`。
- **Obsidian = 媒介**。backlink、未解析链接面板、搜索——联想引擎。
- **omp (AI) = 结构与纪律**。检查、聚簇、登记、供材；可就地修订已有文字的语言与排版，并在**获批计划**下补全未讲清处、按本意重组语言、重构整篇（D41）。永远不是新声音——除非你批准它说话。

## 两棵树

```
Raw Index  主干   完整 / ≥1 登记边 / 登记   → 防 node 失散（DAG）
Index      语义树 部分 / 多重归属 / 区域    → 入口与稳定
Links      语义边 横跨 ≥2 个 Index 区域     → 理解的产物
Node       点     默认体裁（<A–Z>_fold）
```

| | 边 | 含义 | 能否用于语义聚类 |
|---|---|---|---|
| 主干 | `Raw Index → Node` | **登记**（"你在这儿"）；登记边为结构动作，AI 可直接追加 | **不能** |
| 语义树 | `Index → Node` | **理解**（"这些是一回事"） | 能 |
| 节点间 | `Node ↔ Node` | 你的判断 | 能（主力） |

关键 doctrine：

- **粗主干**（D10-P3）：粗粒度由 AI 归组簇维持——**一个粗 Raw Index 包含几个簇**；细结构（簇 + 共性）进 Index。主干不随簇数膨胀。
- **登记 ≠ 分类**：Raw Index 说「它在这」，不说「它是什么」。归属是登记不是判决，可改可争议；跨领域卡的**第二归属由 Index 承载**。
- **登记是边，不是父**（v6）：主干是 DAG 不是树。每个 Node **至少一条**登记边；同一 `(Raw Index, Node)` 对不得重复；一个 Node **可以**被多个 Raw Index 登记（多重登记合法）——唯一性在边，不在父。Node 的完整性判据是「有登记边」，不是「只有一个父」（I1a / I1b）。
- **环不变量**：`Raw Index → Raw Index` 子图必须无环（I1c）。主干允许一个 Raw Index 指向另一个（粗主干挂细主干），但不允许互相指回去。
- **主干不进语义**（D43）：`Raw Index` 只回答「它在哪张表上被登记过」，不构成语义层级；语义树只连 `Index` 与 `Node`，`library/Index/` 下不链任何 `Raw Index*`。`Raw Index of Everything` 不是根，是兜底表——收未归类的 Node 与子主干，child Raw Index 列表由 `rawindex --sync` 机械维护。主树入口 = `zzz_output/Root.md` → `Raw Index of Root` → topic indexes。
- **登记边规则**（D22）：Raw Index → Node 的登记边是结构动作，AI 可直接追加；`Node ↔ Node` 与 `Index → Node` 改变笔记意义，须 owner 批准。
- **短线 / 长线**（D44）：todo 树 = 短线（执行队列 + 勾选状态，登记在 `Index of Todos`）；`<Topic> Journal`（`library/Journals/`）= 长线（`## Outline` + `## Todos` 挂 todo + `## Stage reports` 收结项附录）。Journal 无勾选框、无状态字段——它不是第二个状态存储。结项 = 从 `## Todos` 移入当前阶段报告附录，笔记移入 `a_sticker/todos/archived/`。
- **出链 = 已拆**（D21）：材料被拆过的标记 = 它有指向所拆 Node 的出链；零出链材料 = 未拆。零新增状态字段。
- **内容边界**（D41）：默认不新增正文；**一次性计划审核**之下可补全未讲清处、按本意重组语言、重构整篇。仍然不许（计划未逐条列出的）：数学的符号/常量/方向/量词/前提、笔记名、`aliases:`/`source:` 的值、链接的目标与方向、文件级动作。范围与报告义务见 [[Vault Workflow]] §AI 边界。
- **资产边界**（D42）：仓库 = 纯文本，二进制不进 git；图与文件上传到公开 R2 桶（`.agent/skills/vault-images/`），笔记只存公开 URL——图 `![](url)`，其它 `[文件名](url)`。桶公开可读，只传笔记要用的内容；凭据在仓库外 `~/.config/krummholz/r2.env`（mode 600）。
- **结构涌现，不预设**：Index 是聚簇的输出，不是脚手架。先有簇（带共性），再有 Index。
- **人维护的会变之物才删；变化由 AI 承载的可以留**：状态字段人改 → 删；主干成员集虽每轮变但 AI 承载 → 留。

## 判据两级制（D20）

| 级别 | 判据 | 失败动作 |
|---|---|---|
| **硬门** | G1 root 排空；G2 `archives/material/` 每篇有 `source:`；G3 wikilink 新增悬空 | exit code 1，阻断提交 |
| **报告级** | I1a 未登记 / I1b 重复登记边 / I1c Raw Index 环 / I2 Links 跨域（同区域 = 违规，无区域 = 提示）/ I2b Inner Links 区域内（跨区域 = 违规，无区域 = 提示）/ I3 Node ≥1 出链 / I9 未记录 source / I10 短线未挂长线 / 结项候选 / D21 未拆材料 | 每周增量数字，不阻断 |

理由（CRITIQUE A5）：上线即 674 未登记、392 零出链——全部做成硬门 = 门常红 = 门失效。旧体系死于红灯常态。报告级给增量，让改善可见而不是让检查失败。

## 区域

```
README.md / AGENTS.md    入口与硬规则
doctrine/                 系统文档：本设计 · [[Vault Workflow]] · [[Agent Contract]] · [[Vault Extension]] · [[New Machine]] · [[Formal Model]]
library/
  <A–Z>_fold/             Node（默认体裁）
  Links/                   Links
  Index/                   Index（语义树）
  Raw/                     Raw Index（主干，永久）
  Journals/                Journal（长线：Outline / Todos / Stage reports）
archives/
  material/                外部材料（source: 必填，硬门）
  work/                    我的档案（AI 报告、调研、决策材料）
a_sticker/                 todos / or / new_terms / other
zzz_output/                终端产出（主树入口 Root.md）
tools/                     脚本
template/                  可选脚手架（键 → 文件映射在 tools/vault.toml [templates]；不参与扫描）
tests/                     测试与 fixture vault（不参与扫描，D38）
```

体裁判据：**名字 > 路径 > tag**。`Raw Index*` → Raw/；`Index of*` → Index/；`Links of*` → Links/；`-MOC` 与 `Index of*` 同属 Index/；`<Topic> Journal` → `library/Journals/`；其余 → fold。名字与路径冲突 = 搬家，不是改判。`a_sticker/todos/Index of Todos.md` 是 todo 树的登记册，不套 library 体裁规则。

## 字段

删：`tags` / `created` / `data-date` / `date`（全部退役——状态单点在 todo 树，体裁由名字+路径承载）。
留：`aliases`（wikilink 解析依赖）、`source`（material 的硬门）。
Node = 纯 markdown。**工具不依赖模板；模板是可选脚手架**（`template/`，脚手架保留原样，含 `aliases:`；键 → 文件映射在 `tools/vault.toml [templates]`）。「无固定小节」只约束**笔记**：笔记不要求填满模板的小节，而不是禁止模板存在固定小节。

## 为什么这套不会重演旧死因

旧体系三大死因与本设计的对位：

| 旧死因 | 复发路径 | 堵法 |
|---|---|---|
| 门常红 → 门失效 | 报告级判据若做成硬门 | 两级制：硬门只 3 条；其余给增量 |
| 状态漂移 | todo 树无 GC | triage 报 todo 老化；零出链信号加时间窗（时间窗 + 零挂钩 = 疑似半成品）——阈值单点在 `tools/vault.toml` |
| 周期流程停摆无告警 | 聚簇/问箱停了没人知道 | `status` 顶部节律行：上次整理/聚簇/问箱/产出 距今 N 天（git log + mtime 推导，零手工记录） |

## 决策台账

形制沿用 v5（`archives/work/PLAN.md` §0）：一条决策一行，含编号、议题、裁决、落地含义。v5 用到 D22，v6 从 D30 起。

| # | 议题 | 裁决（owner，2026-10-30） | 落地含义 |
|---|---|---|---|
| D30 | 模板 | **保留**，模板保留 `aliases:` | 模板文件不动；doctrine 措辞改为「工具不依赖模板；模板是可选脚手架」；「无固定小节」收窄为只约束笔记；清 12 处残留提示行 |
| D31 | `Raw Index of Root` | **留着** | 新建 `library/Raw/Raw Index of Root.md` 并登记 topic indexes；`zzz_output/Root.md` 的链随即成立 |
| D32 | 49 篇无 `source:` 材料 | **补默认 source** | 默认值须诚实（`source: 未记录（2026-10-30 补齐）`）；同时新增报告级计数器 I9；baseline 豁免表整体可弃 |
| D33 | `a_sticker/other/` 四份提案 | **保留，逐份标注已过时部分** | 不删除；用显式区块标注哪些段落已被 v5 / v6 取代 |
| D34 | 类型化边 | **不要** | 维持 v5 D1；「约定小节」方案成为正式路线 |
| D35 | 记忆底座（间隔重复） | **做** | 只喂规则卡 + 核心概念卡；Obsidian 间隔重复插件，per-machine（`.obsidian/` 已 gitignore）；deck 须切按文件夹模式，否则与「无 tag」冲突 |
| D36 | 原始清单 `TR-raw-D-*.md` | **不再保存** | 候选池只活在当日 `/tmp` 快照；滚动 raw 合并删除；索引不再挂 raw 链 |
| D37 | 主干模型 | **树 → DAG** | 登记是边不是父：≥1 条登记边，同一 `(Raw Index, Node)` 对不得重复，多重登记合法，`Raw Index → Raw Index` 必须无环（I1a/I1b/I1c） |
| D38 | 扫描范围 | **排除 `tests/` 与 `.pytest_cache/`** | 两者都在进图：`tests/fixtures/mini_vault/` 是一整套假 vault（17 篇），`.pytest_cache/README.md` 由跑测试生成。实测危害：`[[README]]` 解析到 `.pytest_cache/README.md`；`[[Fence Node]]`、`[[No Source Lit]]` 这类 fixture 专有名字**能解析** → G3 漏报；5 个 stem 重名让 `rename` 误判二义。落地：进 `tools/vault.toml [scan] skip_dirs`；stems 1312 → 1300、aliases 171 → 169、`resolvable()` 1482 → 1468；**Nodes / Raw / Links / doctrine 计数不变**（fixture 不在 `library/` 下，本来就不算 Node）；G3 范围行本就从配置渲染（`rules.g3_scope_note`）；`Agent Contract` §6 不再抄字面量 |
| D39 | 版本号规范 | **固定为 SemVer 骨架 + 两个独立版本** | 工具版本 = `tools/vaultkit/__init__.py` 的 `__version__`（唯一信源，`status --json` 读它），形如 `X.Y.Z` 无前导零；**公开 API**（升位判据的对象，SemVer §1 要求先声明）= 子命令名与旗标 / 退出码（P5）/ `--json` 字段 / `vault.toml` 键名（P3），输出措辞不在其中（它由测试钉住，P8）。MAJOR = 破坏（改名、退出码语义、判据语义、硬门、主干模型、笔记需迁移）；MINOR = 加性（新命令/旗标/判据/入口/探针/同步行）；PATCH = 修复与文案；不用 pre-release/build 元数据。doctrine 集**只有一个**版本（六份头必须一致），只在 doctrine 语义变化时动（T9 + 新 D 号），与工具版本号不必相等。未发版改动记在 `tools/CHANGELOG.md` 顶部 `## Unreleased`，`__version__` 保持上一个已发版 → 首个 `## v*` 段永远等于它。发版 = 升号 + CHANGELOG 段 + 三条命令全绿 + `release: v<版本>` 提交 + 标签 `v<版本>`（每版恰一标签；非版本标记另用形制）。机器门在 `tests/test_docs.py`：SemVer 形状、首个 `## v*` 段 == `__version__`、段头日期形制、段版本递减、doctrine 头一致。记忆底座卡不涉及版本号，无需重新生成 |
| D40 | 内容边界 | **禁新增、允就地修订** | AI 可就地修订既有正文的语言与排版（语法/拼写/标点/大小写/LaTeX 排版/版面/句内表达/小节内顺序）；范围=笔记区（`library/`、root 队列、`archives/work/`、`a_sticker/`）。不得增删知识内容；不得动数学与主张（数学修正进 `a_sticker/or/` 提案）；不得动笔记名/`aliases:`/`source:`/链接。每次修订逐条报 before→after，不提交；批量扫荡须 owner 要求。`aliases:` 增改升为 owner 批准项（Agent Contract §4）。新增正文仍只进 `a_sticker/or/`。落地：Workflow §AI 边界 新子节 + Agent Contract §3/§4/§5 + AGENTS 硬规则 7 + P9 + 新同步行 T13。 |
| D41 | 内容边界（升级） | **计划审核下可补全、可重组、可重构** | AI 在 owner 批准的一份计划之下可补全未讲清处（省略的推导步骤、中间理由、电报体、指代、空 `## Definition`）、按本意重组语言（重写句子、调段落顺序、统一术语与 why 格式）、重构整篇（重排小节、改标题层级、拆合小节、行内式提为显示式）。闸门 = 一次性计划审核（批准计划 = 批准它逐条列出的每一项）。仍然不许（除非计划逐条列出）：数学符号/常量/方向/量词/前提、笔记名、`aliases:`/`source:` 值、链接目标与方向、新增或删除链接、文件级动作（新建/删除/改名/搬家）。无获批计划时旧边界生效：新散文只进 `a_sticker/or/`。落地：Workflow §AI 边界 子节重写 + Agent Contract §3/§4/§5 + AGENTS 硬规则 7 + P9 + Vault Design §三层分工/§关键 doctrine + SKILL + 记忆底座卡；同步行仍用 T13（co-owner 集合不变）。 |
| D42 | 资产边界 | **二进制不进库，图/文件走公开 R2** | 图片、PDF/EPUB 上传到公开桶，笔记只存 URL；上传器 `.agent/skills/vault-images/r2put.py`（内容寻址 key、按 hash 去重、`presign` 让无凭据客户端直传）；桶公开可读，凭据在仓库外 `~/.config/krummholz/r2.env`（mode 600）。落地：AGENTS 硬规则 11 + Agent Contract §3/§5 + Workflow §AI 边界 + vault-ops 资产流程 + 记忆底座卡 + 新同步行 T14（仓库级 skill 登记）+ T10 探针纳入 skill 脚本的环境变量。 |
| D43 | 主干与语义的分界 | **主干不进语义；`Raw Index of Everything` 不再是根** | 语义树只连 `Index` 与 `Node`：删 `library/Index/` 下 10 处 `[[Raw Index*]]`（7 篇：Knowledge ×2、Computer Network、Data Structure ×2、Limit Properties Toolkits ×2、Limit Strategy、Math、Traditional CS）。主树入口 = `Root.md` → `Raw Index of Root` → topic indexes。Everything 降为兜底表；`tools/vault.toml [trunk] root_stem` **不动**，`rawindex --sync` 语义**不动**。落地：README §两棵树、Workflow §产出、Design §两棵树、本台账、记忆底座卡、上述 7 篇。 |
| D44 | 新体裁 `<Topic> Journal`（长线） | **做**：todo 是短线，Journal 是长线（`## Outline` + `## Todos` 挂点 + `## Stage reports` 结项报告）；Journal 无状态，结项 todo 进阶段报告附录并归档 | 落地：`[genres] journal_suffix` + `[paths] journals` + `[templates] journal`；`config.genre` / `cli.ZONES` / `_zone_target` / `_role_of` / triage 体裁检查；报告级判据 I10（未挂长线 / 结项候选 / 短线非 todo）；`template/journal-temp.md`（英文小节名）；doctrine 五份头 v11；`library/Journals/Growth Journal.md` 首篇；AGENTS 规则 2/4/5 + README §区域/§工具 + Workflow S11 + Contract §2/§6 + 记忆底座卡 + SKILL。 |
| D45 | 形式化 | **做**：状态 + 不变量 + 操作的形式规范；判据表是单一源，规范是受检视图，见证层对齐行为 | 落地：`Rule.statement`（`rules.py`，16 条）；`doctrine/Formal Model.md`（T11 四处注册）；doctrine 六份头 v12；`tests/test_spec.py`（干净/违规见证 + id/tier/陈述/实现绑定/见证覆盖 + P 行/机器门引用/模板双向）；`RULE_DOCS` 纳入 Formal Model；记忆底座卡 2 张；不改 `rule_*` 函数、不加依赖、不加子命令 |
| D46 | 挂点覆盖率判据 | **撤销**：Index 的现有实践为准——`## 地图` 与 `## 时间轴` 是 owner 自写的表，不是系统要求的形状；挂点覆盖率判据与它的 `## 地图` opt-in 标记删除，只留时间轴那条（仍在笔记自己开节时才生效） | 落地：删 `rule_i8` 与注册表里那条 Rule；`subject_indexes` 只认 `## 时间轴`，因此只带地图的 Index 不再是学科 Index；`check` 少一行；T2 同步面（README / AGENTS / Agent Contract §6 / 本节 / cli.py 的 `help rawindex` / 记忆底座卡 / tests）；doctrine 六份头 v13；三篇 Index 里的 `## 地图` 表原样保留，成为普通内容；不加硬门、不加子命令 |
| D47 | 时间轴判据 | **撤销**：它来自 P6「学习机制」的 ③ 引入时间，只写在 `a_sticker/or/vault-overhaul-plan.md` §4.2 的一行里，从未进入 doctrine；Index 的现有实践为准，删该判据与 `subject_indexes` | 落地：删 `rule_i7` 与注册表条目；判据表 14 条、`check` 13 个标题；T2 同步面（README / AGENTS / Agent Contract §6 / 本节 / cli.py 的 `help rawindex` / 记忆底座卡 / tests）；Formal Model 删该行与 `X_s` 符号；doctrine 六份头 v14；两篇 Index 的 `## 时间轴` 表原样保留，成为普通内容；两条学习机制判据不动（`## Mapping` / `## 实例化`，同源但不涉学科 Index 形状） |
| D48 | 判据清理 | **D21 进 `check`；绑定邻居判据降为定义；`## Mapping` / `## 实例化` 两条撤销** | D21 原先 `title=None`，`check` 直接跳过它，而 README / AGENTS / Agent Contract / 本文件 / 记忆底座卡 / `help check` 六处都说它会印——加 `title` 让它真被渲染。绑定邻居那条（`rule_i4`）恒返回一句常量、描述的是 `Graph.binding_neighbors()` 的定义，删判据、定义留在 `model.py` docstring 与 [[Formal Model]] §状态。`## Mapping` 那条（`rule_i5`）全库 0 篇、`## 实例化` 那条（`rule_i6`）只剩 2026-10-30 建库脚手架留下的 6 张空表，两者删除，那 6 个空小节同时清掉。`check` 标题 13 → 12。落地：T2 同步面（README / AGENTS / Agent Contract §6 / 本节 / `cli.py` help / 记忆底座卡 / tests）、[[Formal Model]] 删三行、doctrine 六份头 v15、不加硬门、不加子命令 |
| D49 | Links 两种 | **拆成跨领域（`Links of*`）与内部（`Inner Links of*`）两种体裁** | 实践证据：68 张 Links 卡里 15 张长期只落 1 个区域、被判 I2 违规；同区横向连接是真实用法，不是错误。落地：`[genres] inner_links_prefix`、`config.genre` 返回 `links_inner`（zone 仍是 `library/Links/`）、`_zone_target` 两个体裁共用 Links 模板；判据 I2 只管跨领域卡（必须横跨 ≥2 区域），新增报告级 I2b 管内部卡（必须落在 1 个区域，跨区 = 违规、无区 = 提示）；那 15 张卡改名 `Inner Links of …`（`vault.py rename` 级联入链）；落地 docs 走 T2 + SKILL + Workflow S3。加一条报告级判据 = MINOR，不加硬门 |

## Related

- [[Vault Workflow]]
- [[Agent Contract]]
- [[Index of Todos]]
