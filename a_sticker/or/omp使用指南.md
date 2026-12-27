# omp 使用指南
> 适用于本机 `omp 18.18.6`（`omp --version` 实测）。权威命令/键位以自省为准：`/hotkeys`、`/help`、`omp --help`、`omp config list`。
> 怎么用：第一次读 §0–§2（约 10 分钟）；按意图查 §3；坏了查 §5；用某模式查 §6；命令/键位查 §7。
> 写法见 [[新工具指南-通用写法]]

## 0. 定位与最小可用闭环

定位：omp 是终端编码 agent 会话——模型读写文件/跑命令，TUI 管会话、模式、子代理、审批、上下文。

目的：用终端编码 agent 完成读写文件/跑命令的任务，同时不被默认行为、状态丢失或卡死拖住。成就判据：不查文档也能跑通 §0 六步闭环；卡住/坏了能从 §5 找到出口。

这份指南要消解的失控点：默认会替我做什么（§2）、哪些动作会丢状态 / 不可逆（§1）、卡住或坏了怎么退（§5）。

最小闭环（6 步）：

1. 在项目目录运行 `omp` 或 `omp "任务"`。
2. 看输出与工具折叠：`Ctrl+O` 展开/收起，`Ctrl+Shift+O` 显示/隐藏工具活动。
3. 运行中发消息：`Enter` = steer（立刻进入当前回合，改方向/打断当前步骤）；`Ctrl+Enter`/`Ctrl+Q` = follow-up（排到本回合结束后再发）；`Alt+Up`/`Shift+Up` 取回排队消息；`Esc` 中断当前回合。
4. 失败回合用 `F5` 或 `Alt+R` 重试上一个失败的助手回合。
5. `Ctrl+C` 清空未发送草稿（再按 `Up` 可取回）。
6. 连按两次 `Ctrl+C` 退出。

学习路径（按时间投入）：5 分钟＝§0 闭环；30 分钟＝§0–§2；按需＝§3（意图入口）/§6（模式与功能）/§7（参考表）。

一句判据：照 §0 六步能完成一次「启动 → 中断 → 退出」闭环。

## 1. 状态与可逆性（先看这个）

**1.1 状态表**

| 状态 | 存哪 | 说明 |
|---|---|---|
| 会话 JSONL | `~/.omp/agent/sessions/<encoded-cwd>/<timestamp>_<sessionId>.jsonl` | 每个会话一个文件 |
| 会话树 | 同会话 JSONL 内（`parentId`） | 分支、回退都在同一文件内移动叶节点 |
| artifacts | `local://`、`artifact://`、`agent://`、`history://` | 会话内产物与历史引用 |
| 全局配置 | `~/.omp/agent/config.yml` | 用户级设置 |
| 项目配置 | `<cwd>/.omp/config.yml` | 项目级覆盖 |
| 键位 | `~/.omp/agent/keybindings.yml` | action id → 组合键 |
| 审批缓存 | `approval-cache.db`（`/forget-approvals` 清） | `always-ask-cached` 记住的跨会话授权 |
| todo 与 plan 文件 | plan 默认可存 `.omp/plans/` | 会话工作状态 |

**1.2 四个清/换命令**

| 命令 | 丢什么 | 保留什么 | 恢复/替代 |
|---|---|---|---|
| `/clear` | 清当前上下文，追加 `reset_boundary` | 会话文件、标题、旧记录（旧记录仍在文件） | 旧记录仍在同一文件；要全新会话用 `/new` |
| `/fresh` | 只重置 provider 流状态 | 可见对话与上下文 | 保留对话，无需恢复；流卡时用 |
| `/new` | 换一个全新会话（当前会话不再活动） | 旧会话文件仍在，可 `/resume` | `/resume` 回到旧会话 |
| `/delete` | 删除当前会话 JSONL + artifacts（**不可逆**） | 无（当前会话数据被删） | 不可逆；要保留用 `/new` 或 `/fork` |

**1.3 分支导航**

| 动作 | 范围 | 结果 | 怎么回去 |
|---|---|---|---|
| `/tree` | 当前会话文件内 | 树导航，移动叶节点，不新建会话文件 | 在树选择器选目标节点；`Esc`/`Ctrl+C` 关闭 |
| `/branch`（别名 `/rewind`） | 当前会话文件内 | 回退到较早的用户消息，旧路径保留为分支 | 用 `/tree` 或在 `/branch` 选择器回到旧路径 |
| `/fork` | 新会话文件 | 复制整个会话到新文件 | `/resume` 回到原会话 |
| `/resume` | 会话文件切换 | 恢复指定会话（id、`@claude`、`@codex`） | 再 `/resume` 切回 |
| `/fork`（可选 pane / window / tab） | 新终端进程 | 在 pane/window/tab 开子进程 | 关掉子进程回到原会话 |

选中规则：树选择器里选中 `user` 消息，叶节点移到它的父节点，原文本和图片作为草稿回填到（为空的）编辑器——改完重提即从该点开新分支；选中过去的 `ask` 工具结果，重开原表单重新作答，新答案成为兄弟分支。

空编辑器连按 `Esc` 的动作由 `doubleEscapeAction` 决定：`rewind`（默认，打开完整转录回退选择器）/ `tree`（打开树选择器）/ `none`。

**1.4 不可逆动作清单**

- `/delete`：删当前会话 JSONL + artifacts，**不可逆**；要保留用 `/new` 或 `/fork`。
- `loop.mode: reset`：每轮开新会话再提交；vibe 模式下禁用（每轮切走上下文）。
- vibe 激活时拒绝 `new`/`delete`/`fork`/`move`/`wt`/`handoff`/`loop-reset`（见 §6.4）。

一句判据：能说出 /clear、/fresh、/new、/delete 各丢什么。

## 2. 默认值与边界

**2.1 审批**

默认模式是 **`yolo`**（全部自动批准）。切换：`--approval-mode always-ask | always-ask-cached | write | yolo`，或写进配置 `tools.approvalMode`。

| 模式 | 自动批准 | 询问 |
|---|---|---|
| `always-ask` | read | write, exec |
| `always-ask-cached` | 无目标的 read、已授权文件/目录 | 首次读取文件、write、exec |
| `write` | read, write | exec |
| `yolo`（默认） | 全部 | 无 |

审批提示出现时：

- 空编辑器：方向键选项，`Enter` 确认高亮项（默认 Approve）；`Ctrl+Enter`/`Ctrl+Q` 直接批准本次调用；`Esc` 拒绝；`Ctrl+O` 展开提示里的完整命令/路径详情。
- 编辑器里有草稿：直接发消息会把挂起的审批全部拒绝并用你的消息 steer 回合。
- 写文件/执行命令类工具可用 remember 授权并选择「跨会话记住」；`/forget-approvals` 清空 `always-ask-cached` 记住的所有文件/目录授权。
- `tools.restrictedFolders` 里的操作一律需批准。

**2.2 默认值表**

| 配置键 | 默认 | 含义 |
|---|---|---|
| `tools.approvalMode` | **`yolo`** | 全部自动批准 |
| `loop.mode` | **`prompt`** | 迭代之间把提示词作为 follow-up 重新提交 |
| `goal.enabled` | **`true`** | 目标模式可用 |
| `goal.statusInFooter` | **`true`** | 状态栏显示目标指示和 token 预算 |
| `goal.continuationModes` | **`["interactive"]`** | 目标 `active` 时自动继续的模式（可加 `rpc`） |
| `loop.conditionTimeoutMs` | **`30000`** | `--until`/`--while` 命令超时（0 = 无限） |
| `doubleEscapeAction` | **`rewind`** | 空编辑器连按 `Esc`：`rewind` / `tree` / `none` |
| `branchSummary.enabled` | **`false`** | 分支切换时是否提示总结 |
| Vim 编辑模式 | **关** | 输入 Vim 模式默认关闭（`tui.vimMode`） |
| `display.pinnedAgents` | **`collapsed`** | 子代理跳转列表：`collapsed` / `full` / `off` |
| `cycleOrder` | **`[smol, default, slow]`** | 角色模型循环顺序 |

**2.3 模式互斥表**

| 模式 | 开关 | 开启后行为 | 互斥/边界 |
|---|---|---|---|
| plan | `Alt+Shift+P`、`/plan [prompt]`、`--plan-yolo` | 只读规划，审阅计划后再执行 | 与 goal 互斥（plan 显示 "blocked by goal mode"）；与 vibe 互斥 |
| goal | `/goal <objective>`、`--goal`、`/guided-goal` | 持久自主目标；`active` 时回合结束后自动继续 | 与 plan 互斥；与 vibe 互斥 |
| loop | `/loop …` | 每回合 yield 后自动重新提交下一条提示词 | 与 `/vibe` 互斥（提示先退出 vibe） |
| vibe | `/vibe` | director 模式：主会话只剩 `read` + todo + worker 控制工具 | 与 plan/goal 互斥；期间 `loop.mode: reset` 禁用，拒绝 `new`/`delete`/`fork`/`move`/`wt`/`handoff`/`loop-reset` |

**2.4 成本/时间边界**

- `--warn-cost`：成本提醒；`--max-cost <amount>`：成本上限（触发时以退出码 `3` 结束、不打印回答）；`--max-time <duration>`：运行时间上限。
- `-p` 单发默认在回答后杀掉本回合启动的后台任务；`--wait-async` 才等待后台任务结果并在同一会话继续回合。

一句判据：能说出默认审批模式（yolo）与 plan/goal/vibe/loop 的互斥关系。

## 3. 按意图找入口（决策表）

| 意图 | 入口 | 后果/注意 |
|---|---|---|
| 先规划再动手 | `Alt+Shift+P` / `/plan [prompt]`；审阅 `/plan-review` | 规划阶段只读，审阅计划后再执行 |
| 一条命令走完规划→执行 | `omp --plan-yolo`（可配 `--plan-yolo-into <模型或角色>`） | 默认 `smol` 角色；只读规划 → 自动批准 → 交给执行模型 |
| 长期目标自动推进 | `/goal <objective>`、`omp --goal "..."`、`/guided-goal` | 默认只在 `interactive` 继续；abort 后需 `/goal resume` |
| 重复提示直到条件满足 | `/loop 20 --until 'bun test' fix the failing tests` | 命令成功即停；与 `/vibe` 互斥 |
| 主对话旁支问一句 | `/btw <question>`；`Alt+I` 注入回答 | 不进主转录；`Alt+I` 需 `btw.inject` 开 |
| 并行/盯子代理 | `orchestrate`、`workflowz`、`/vibe`、Agent Hub（`Alt+A` / `Ctrl+S` / 连按 `←`） | `/vibe` 与 plan/goal 互斥；`/hub` 落 Activity 区 |
| 把旁支工作丢后台 | `/tan <work>` | 后台完整 agent 跑 |
| 暂停一切 | `/pause` | 冻结主、子代理、advisor；`Esc`/`Enter`/空格/`Ctrl+C` 恢复（`Ctrl+C` 不中止 agent） |
| 换模型/档位/服务档 | `Ctrl+P` / `Shift+Ctrl+P`、`Alt+P`、`Alt+M`、`/switch`、`Shift+Tab`、`Ctrl+T`、`/effort`、`/fast`、`/slow`、`/model`、`/modelpreset` | `Alt+P`/`/switch` 仅本会话；聚焦子代理时只改该子代理 |
| 规划模型交接 | `/prewalk` | 规划模型在首次 edit/write 时把活交给 fast 模型 |
| 上下文太长 | `/context`、`/compact`、`/shake`、`/handoff` | `/shake` 机械丢弃，不调用模型；`/handoff` 压成交接文档并原地压缩 |
| 回退到某条消息 | `/tree`、`/branch`（别名 `/rewind`）、空编辑器连按 `Esc` | 文件内导航不新建会话；选中 `user` 回填草稿 |
| 会话恢复/导出/分享 | `/resume`、`omp --restore`、`omp -r`、`/export`、`/dump`、`/share`、`/rename` | `--restore` 用于崩溃/被杀后继续未完成回合和子代理；分享会裁剪大内容 |
| 代码审查 | `/review`、`/annotate` | 大 diff 自动拆多个 reviewer；`/annotate` 先加批注再交模型 |
| 自动化/脚本 | `omp -p`、`--mode json`、`--wait-async`、`--max-time`、`--max-cost` | 单发默认杀后台任务；`--max-cost` 触发退出码 3、不打印回答 |
| 崩溃恢复 | `omp --restore [id]`、`/restart`、`F5` / `Alt+R`、`/retry` | `/restart` 重载并保留会话，中断回合交 `--restore` 继续 |
| 改设置/键位 | `/settings`、`omp config …`、`~/.omp/agent/keybindings.yml` | 运行时旗标覆盖一切；改键 action id → 组合键 |

一句判据：换一个意图，能在表里找到一行入口。

## 4. 任务剧本（真实流程）

**4.1 修 bug 日常闭环**

1. 在项目目录运行 `omp "修复 xxx 的失败测试"`（或直接 `omp` 进入后再输入）。
2. 工具输出默认折叠：`Ctrl+O` 展开/收起，`Ctrl+Shift+O` 显示/隐藏工具活动。
3. 运行中 `Enter` = steer；`Ctrl+Enter`/`Ctrl+Q` = follow-up 排队；`Alt+Up`/`Shift+Up` 取回排队消息；`Esc` 中断。
4. 审批提示：空编辑器 `Enter` 确认 / `Ctrl+Enter`/`Ctrl+Q` 直接批准 / `Esc` 拒绝 / `Ctrl+O` 展开详情；有草稿时发消息 = 拒绝待审批并 steer（默认 `yolo`，见 §2.1）。
5. 失败回合 `F5` 或 `Alt+R` 重试。

**4.2 规划→执行**

1. `Alt+Shift+P` 或 `/plan [prompt]` 进入 plan 模式（只读规划）。
2. 审阅计划；`/plan-review` 重开最近一次审阅浮层。
3. 确认后执行；想一键走完「只读规划 → 自动批准 → 交给执行模型」用 `omp --plan-yolo`（可配 `--plan-yolo-into`，默认 `smol` 角色）。

**4.3 跑到测试通过**

1. `/loop 20 --until 'bun test' fix the failing tests`（最多 20 次，`bun test` 成功即停）。
2. 循环中 `Esc` 挂起进行中的循环（暂停，不关模式）。
3. 再输 `/loop` 关闭模式；到达次数/时长上限自动关闭。条件命令与默认超时见 §6.3。

**4.4 并行与盯子代理**

1. 提示词加 `orchestrate`（并行拆解分派）或 `workflowz`（多子代理确定性工作流）；或用 `/vibe` 进入 director 模式（`fast`=sonic/@smol、`good`=task，director 用 `vibe_*` 工具指挥，见 §6.4）。
2. `Alt+A` 或 `Ctrl+S`（或空编辑器连按 `←`、`/hub`）打开 Agent Hub；`1` 看 Agent 名单、`2` 看 Activity 日志。
3. `Enter` 聚焦子代理后可直接 steer；`Alt+P`/`/switch`/`/model`/`Alt+M`/`Ctrl+P`/`Shift+Tab`/`/effort` 只作用于该子代理。
4. 名单里 `r` 复活 parked/aborted agent，`x` 中止并杀掉运行中的 agent。
5. `/jobs` 看异步后台任务快照，`/jobs kill <id>` 或 `/jobs kill all` 取消；空编辑器 `Esc` 或连按 `←` 返回主会话（不中断子代理）。

**4.5 长会话**

1. `/context` 查看上下文占用。
2. 选一种压缩：`/compact`、`/shake`、`/handoff`；自动压缩在回合成功后、上下文超阈值时自动发生（语法见 §6.8）。
3. 回退某点：`/tree` 或 `/branch`（别名 `/rewind`；空编辑器连按 `Esc` 由 `doubleEscapeAction` 决定，默认 `rewind`）；选中 `user` 消息回填草稿，选中 `ask` 结果重开表单（见 §6.7）。
4. 崩溃/被杀后用 `omp --restore`；provider 流卡用 `/fresh`（保留可见对话）。

**4.6 旁支提问与审查**

1. `/btw <question>` 对当前转录（或聚焦的子代理）问独立问题，不进主转录；裸 `/btw` 打开历史。
2. 回答完成后：`c` 复制、`f` 追问、`b` 提升为聊天分支；`Alt+I` 把带 `<inject>` 的回答发送到主会话（需 `btw.inject` 开）。按键全表见 §6.5。
3. 审查：`/review`（可传路径、ref、`#N`/`!N` 或额外指示；大 diff 自动拆多个 reviewer）。
4. 批注：`/annotate` 先给 diff 或文本加批注再交模型；浮层 `a` 加行注记、`A` 加整文件注记、`e` 编辑、`u` 撤销。

## 5. 失败与恢复

| 症状 | 动作 |
|---|---|
| 跑偏/卡住 | `Esc` 中断当前回合；子代理聚焦时 `Esc`/连按 `←` 只返回主会话，不中断该子代理 |
| 失败回合 | `F5` 或 `Alt+R` 重试上一个失败的助手回合；`/retry` |
| 终端显示坏 | `Alt+L` 重置终端显示 |
| 上下文满 | `/compact`、`/shake`、`/context` |
| 崩溃/被杀 | `omp --restore` 继续未完成的回合和子代理；`/restart` 进程内重载并保留会话 |
| provider 流卡 | `/fresh`（只重置 provider 流状态，保留可见对话） |
| goal 被 abort | 活动目标暂停，`/goal resume` 恢复 |
| loop 条件超时/不满足 | 自动关闭循环；检查 `--until`/`--while` 命令与 `loop.conditionTimeoutMs`（默认 30000，0 = 无限） |
| 审批挂起想拒绝并说明 | 有草稿时直接发消息 = 拒绝挂起审批并 steer；空编辑器 `Esc` 拒绝 |
| 模式互斥卡住 | 退出当前模式：`/goal drop`、`/vibe`、`Alt+Shift+P` |
| 撤销记住的授权 | `/forget-approvals` 清空 `always-ask-cached` 记住的文件/目录授权 |
| 后台任务没收尾 | `/jobs` 看异步后台任务；`/jobs kill <id>` 或 `/jobs kill all` 取消 |

一句判据：故障时不查文档也能在表里找到下一步。

## 6. 模式与功能完整说明

### 6.1 plan 模式

- `Alt+Shift+P` 切换 plan 模式（`app.plan.toggle`）；`/plan [prompt]` 同效（可带首条提示词）。
- 规划阶段只读，审阅计划后再执行；`/plan-review` 重开最近一次计划的审阅浮层（plan 模式内）。
- 一条命令自动走完「只读规划 → 自动批准 → 交给执行模型」：`omp --plan-yolo`（可配 `--plan-yolo-into <模型或角色>`，默认 `smol` 角色）。
- 与 goal 模式互斥（plan 显示 "blocked by goal mode"）；与 vibe 互斥（见 §2.3）。

### 6.2 goal 模式

`/goal <objective>` 开启目标模式（本会话的持久自主目标），并把隐藏的 `goal` 工具加入工具集。需 `goal.enabled`（默认 `true`）。

| 命令 | 作用 |
|---|---|
| `/goal <objective>` 或 `/goal set <objective>` | 设置或替换目标 |
| `/goal show` | 查看当前目标详情与预算 |
| `/goal pause` | 暂停当前目标（恢复进入目标前的工具集） |
| `/goal resume` | 恢复暂停的目标 |
| `/goal drop` | 丢弃当前目标并恢复工具集 |
| `/goal budget` | 调整 token 预算（`<N>` 为数字，`off` 取消） |
| `/guided-goal [rough objective]` | 让 agent 在对话里先访谈你，再建立目标模式 |
| `omp --goal "..."` | 新交互式会话直接进入目标模式（要求 `goal.enabled`，不能与位置提示词、`--resume`/`--continue`/`--fork` 等混用） |

- 目标处于 `active` 时，回合结束后可自动继续（隐藏的 goal-continuation 消息）；默认只在 `interactive` 模式继续，`goal.continuationModes` 可加 `rpc`。
- 中断/abort 会暂停活动目标；之后需 `/goal resume` 才继续。
- 与 plan 模式互斥（plan 显示 "blocked by goal mode"，vibe 同理）。
- `goal.statusInFooter`（默认开）在状态栏显示目标指示和 token 预算。

### 6.3 loop 模式

```text
/loop [count|duration] [--while '<cmd>' | --until '<cmd>'] [prompt]
```

- 开/关切换：开启后**你发的下一条提示词**在每次回合 yield 后自动重新提交。
- 例子：`/loop 10`（10 次）、`/loop 10m`（10 分钟）、`/loop 20 --until 'bun test' fix the failing tests`（最多 20 次，条件命令成功即停）。
- `--until '<cmd>'`：命令成功（退出码 0）即满足并停止循环；`--while '<cmd>'`：命令不再成立时停止。二者只能用一个；命令需带引号，默认超时 30 秒（`loop.conditionTimeoutMs`，0 = 无限）。
- `Esc` 挂起进行中的循环（暂停，不关模式）；再输 `/loop` 关闭。
- 到达次数/时长上限自动关闭。
- 迭代之间做什么由 `loop.mode` 决定：`prompt`（默认，把提示词作为 follow-up 重新提交）/ `compact`（压缩上下文再提交）/ `reset`（开新会话再提交；vibe 模式下禁用）。
- 与 `/vibe` 互斥（会提示先退出 vibe）。

### 6.4 vibe 模式

- `/vibe` 进入 director 模式：主会话只剩 `read` + todo + worker 控制工具。
- worker 两档：`fast`=sonic（默认 `@smol`）、`good`=task。
- director 用五个 `vibe_*` 工具指挥：`vibe_spawn`、`vibe_send`、`vibe_wait`、`vibe_kill`、`vibe_list`。
- 再输 `/vibe` 退出。
- 与 plan/goal 互斥，期间 `loop.mode: reset` 禁用，并拒绝 `new`/`delete`/`fork`/`move`/`wt`/`handoff`/`loop-reset`（见 §2.3）。

### 6.5 /btw 旁支提问

`/btw <question>`：对当前转录（或当前聚焦的子代理转录）问一个**不进主转录**的独立问题；与主会话使用同一模型和上下文（含正在流式输出的部分）。裸 `/btw` 打开历史，最新一条选中。

| 键 | 动作 |
|---|---|
| `Esc` | 运行中取消请求（保留已收到的部分回答，标 `Cancelled`）；再按关闭面板；历史里先取消选中话题，再关闭 |
| `c` | 复制完成的内联回答，或选中话题的最新非空回答 |
| `f` | 结束后直接开该话题的追问输入（主编辑器须为空且聚焦）；历史里同 `Enter` |
| `b` | 把完成的单轮回答提升为聊天分支（需原会话/叶未变且主会话空闲） |
| `Up` / `Down` | 历史里选择话题 |
| `Tab` / `Right` / `Left` | 历史里切到详情 / 聚焦详情 / 返回列表 |
| `PageUp` / `PageDown` / `Home` / `End` | 详情滚动 |
| `Alt+I` | 把带 `<inject>…</inject>` 块的回答发送到主会话（需 `btw.inject` 开，默认在 `/settings` → Interaction → "/btw Steering Inject"）；运行中 = steer，空闲 = 新回合 |

历史按话题存在会话 artifact 的 `btw-history/` 下，可随会话恢复；追问追加在同一话题；不参与普通导出/分享。

### 6.6 子代理与 Agent Hub

打开方式：`Alt+A`（`app.agents.hub`）；`Ctrl+S`（旧键 `app.session.observe`）；空编辑器连按 `←`；或 `/hub`（别名 `/subagents`，直接落在 Activity 区）。

**Agent Hub 名单视图（按 `1`）**

| 键 | 动作 |
|---|---|
| `j`/`k`、`↑`/`↓`、滚轮 | 选择 agent |
| `Enter` / 点击 | 打开该 agent（聚焦后主 TUI 变成它的会话） |
| `t` | 切换平铺 / 父子树视图 |
| `/` | 按 id 或显示名过滤 |
| `Tab` | 窄终端下切换 roster / inspector |
| `PageUp`/`PageDown` | 滚动 inspector |
| `1` / `2` | Agents 区 / Activity 日志区 |
| `r` | 复活 parked 或已杀（aborted）的 agent（磁盘有转录，带全历史回来） |
| `x` | 必要时中止运行中的回合，杀掉并释放该 agent |
| `Esc` | 先清过滤，再关 inspector / Hub |

- 每行显示状态（`running`/`idle`/`parked`/`aborted`）、模型角色与解析模型、任务/当前活动、成本、请求数、工具调用数、token。
- inspector（宽屏在右侧）含当前工具与参数、最近意图、重试状态、上下文占用、父子血缘、输出/patch 路径、隔离 worktree 分支信息。
- advisor 转录行只读：可看、不可发消息/复活/杀。

**Activity 日志（按 `2`）**：`f` 在 All/Errors/Responses/Tools 间切换过滤，`s` 在「全部 / 选中 agent / 其子树」间切换范围，`/` 搜索，`Space` 切换是否跟随最新条目；`Enter` 打开该条对应的 agent 转录。

**聚焦某个子代理后**：`Enter` 或点击即聚焦（parked/killed 会先复活）。之后：

1. 看实时转录和工具活动；
2. 输入消息按 `Enter`：运行中 = steer，空闲 = 开新回合；
3. `Alt+P` / `/switch` / `/model` / `Alt+M` / `Ctrl+P` / `Shift+Tab` / `/effort` 改模型或思考档位——只作用于该子代理，主会话不变；
4. 空编辑器按 `Esc` 或连按 `←` 回到主会话（**不会**中断该子代理）。

其他：

- 编辑器上方的 `Subagents` 跳转列表列出所有存活子代理；`display.pinnedAgents`: `collapsed`（默认）/`full`/`off`；`display.subagentLivePreview: true` 在每行下显示当前工具调用；开 `tui.mouse` 可直接点击卡片/行聚焦（开启后终端文本选择要用 Shift+drag）。
- `/jobs` 看异步后台任务快照，`/jobs kill <id>` 或 `/jobs kill all` 取消；`/usage` 看 token 用量；`/stats` 开本地统计面板；`/trace` 把本会话 trace 放进 stats 面板。
- `/agents` 是**另一个**东西：agent 定义/设置中心（启用禁用、模型覆盖、prewalk、advisor 选择），不是实时名单。
- 并行与 director：提示词加 `orchestrate` 要求并行拆解分派；`workflowz` 要求用 `eval` 内核的 `agent()`/`wait()`/`workpool()` 做确定性多子代理工作流。
- `/tan <work>`：把一段旁支工作交给后台完整 agent 跑。
- `/pause`：冻结所有 agent（主、子代理、advisor）直到恢复；`Esc`、`Enter`、空格或 `Ctrl+C` 恢复（`Ctrl+C` 不会中止 agent）。
- `/vibe` 见 §6.4（director 模式，与 plan/goal 互斥）。

### 6.7 /tree 与 /branch

- `/tree`：打开会话内树导航（单文件内移动叶节点，不新建会话文件）。
- `/branch`（别名 `/rewind`）：回退到较早的用户消息，旧路径保留为分支。
- 空编辑器连按 `Esc` 的动作由 `doubleEscapeAction` 决定：`rewind`（默认，打开完整转录回退选择器）/ `tree`（打开树选择器）/ `none`。

树选择器按键：

| 键 | 动作 |
|---|---|
| `↑`/`↓` | 移动选择（循环） |
| `Alt+Up`/`Alt+Down` | 跳到上/下一个 user 或 assistant 回合 |
| `PageUp`/`PageDown` 或 `←`/`→` | 翻页 |
| `Home`/`End` | 第一/最后一项 |
| `Enter` | 选中节点 |
| `Shift+Enter` | 总结并切换（不弹摘要选项） |
| `Shift+L` | 编辑/清除标签（搜索为空时） |
| `Ctrl+O` / `Ctrl+Shift+O` | 前/后循环过滤器 |
| `Alt+D`/`Alt+T`/`Alt+U`/`Alt+L`/`Alt+A` | 直跳 default / no-tools / user-only / labeled-only / all 过滤器 |
| `Esc` / `Ctrl+C` | 清搜索后关闭 / 关闭 |

- 选中 `user` 消息：叶节点移到它的父节点，原文本和图片作为草稿回填到（为空的）编辑器——改完重提即从该点开新分支。
- 选中过去的 `ask` 工具结果：重开原表单让你重新作答，新答案成为兄弟分支。
- `branchSummary.enabled`（默认 `false`）控制是否提示总结；`/tree` 与 `/branch` 是文件内导航，`/fork` 复制整个会话到新文件，`/resume` 换文件。

### 6.8 上下文管理

- `/context`：查看当前上下文（系统提示、工具定义、消息的 token 估算）。
- `/compact [soft|remote|snapcompact] [focus]`：手动压缩上下文（可指定方法/侧重）。
- `/shake [elide|images|thinking]`：机械丢弃重内容（工具结果/大块、图片、thinking 块），不调用模型。
- `/handoff [focus]`：把较早历史改写成交接文档并原地压缩。
- 自动压缩在回合成功后、上下文超阈值时自动发生；溢出和截断也会触发恢复。
- 清空/换会话的命令见 §1.2（`/clear`、`/fresh`、`/new`、`/delete`）。

### 6.9 会话操作与导出分享

- 恢复：`/resume [id|@claude|@codex]` 或启动参数 `-r`；`omp --continue` 走终端面包屑 / 最近会话。
- 选择器里 `Alt+K` 固定会话、`Alt+Shift+K` 取消固定；`Tab` 在「当前目录」与「所有项目」间切换。
- `/fork [pane|window|tab]`：复制整个会话到新文件，或在 pane/window/tab 开子进程。
- `/export [--themes] [path]`：导出整个会话为 HTML（`--themes` 嵌入当前 TUI 主题）。
- `/dump [all]`：复制当前 LLM 请求快照到剪贴板（`/dump all` 打包所有子代理转录 zip）。
- `/share`：端到端加密分享（快照有体积上限，会依次裁剪图片、长字符串、旧条目）。
- `/rename [title]` 重命名会话；`/pin [id]`、`/unpin [id]` 固定/取消固定。
- `/restart`：进程内重载并保留会话（会把被中断的回合交给 `--restore` 继续）。
- `/move <path>` 移动会话、`/wt <branch>` 迁入新 worktree、`/add-dir` / `/remove-dir` / `/dirs` 管理工作区目录。

### 6.10 脚本与无头模式

```sh
omp -p "总结最近一次 commit 的改动"
echo "review this diff" | omp -p
omp -p --mode json "列出 src/ 里所有 TODO" > todos.json
omp -p --wait-async --max-time 2h "后台跑集成测试并修复失败"
omp -p --print-thoughts "解释这次重构的推理"
```

- 打印模式是单发：回答完就退出并杀掉本回合启动的后台任务；加 `--wait-async` 会等后台任务结果并在同一会话继续回合。
- `--max-cost` 触发时以退出码 `3` 结束、不打印回答；`--max-time` 限制运行时间。
- 其他输出模式：`--mode text | json | rpc | rpc-ui | acp`。

### 6.11 设置与自定义

- 查看/修改设置：会话内 `/settings`，或 shell 里 `omp config list`、`omp config get <key>`、`omp config set <key> <value>`、`omp config reset <key>`、`omp config path`。
- 配置文件：全局 `~/.omp/agent/config.yml`；项目 `<cwd>/.omp/config.yml`；一次性叠加 `--config <file>`。环境变量覆盖设置、运行时旗标覆盖一切。
- 改键：`~/.omp/agent/keybindings.yml`（action id → 组合键，或数组；空数组禁用）：

```yaml
app.model.cycleForward: Ctrl+P
app.model.selectTemporary: Alt+P
app.plan.toggle: Alt+Shift+P
app.stt.pushToTalk: []
```

- 模型角色（`default`、`smol`、`slow`、`vision`、`plan`、`commit`、`task`、`advisor`…）在配置 `modelRoles` 里设，或在 `/model` 的 Roles 视图里改；`/modelpreset save|switch` 保存/切换命名预设。
- Vim 编辑模式默认关闭：`/settings` → Interaction → Input → Vim Editing Mode 打开，或 `tui.vimMode: true`。

## 7. 附录：参考表

### 7.1 启动与 CLI 旗标

| 场景 / 旗标 | 用法 |
|---|---|
| 交互式会话 | `omp` |
| 带初始提示启动 | `omp "列出 src 下的 .ts 文件"` |
| 附加文件/图片到首条消息 | `omp @prompt.md @image.png "这是什么"` |
| 一次性的非交互运行（打印最后回答后退出） | `omp -p "总结上次 commit"` |
| 继续上一个会话 | `omp -c` / `omp --continue` |
| 恢复指定会话或打开选择器 | `omp -r <id前缀或路径>`；`omp -r` 不带值开 picker |
| 崩溃/被杀后继续未完成的回合和子代理 | `omp --restore [id]` |
| 从某会话分叉出新会话 | `omp --fork <id或路径>` |
| 用独立 profile（认证、会话、设置、缓存隔离） | `omp --profile work`（可配 `--alias omp-work`） |
| 指定模型 / 思考档位 | `omp --model opus --thinking high` |
| 指定工作目录 / 追加工作区 | `omp --cwd <dir> --add-dir <dir>` |
| 不落盘（临时会话） | `omp --no-session` |
| 新交互式会话直接进入目标模式 | `omp --goal "..."`（不能与位置提示词、`-c`/`-r`/`--fork` 等混用） |
| 只读规划 → 自动批准 → 执行 | `omp --plan-yolo`（可配 `--plan-yolo-into <模型或角色>`，默认 `smol`） |
| 审批模式 / 全部自动批准 | `omp --approval-mode <mode>`（见 §2.1）；`omp --yolo` / `--auto-approve` |
| 叠加配置文件 | `omp --config <file>` |
| 运行时间上限 | `omp --max-time 30m` |
| 成本上限 | `omp --max-cost <amount>`（触发时退出码 3，不打印回答） |
| 等待后台任务结果 | `omp -p --wait-async ...` |
| 输出模式 | `omp -p --mode json`（可选 text / json / rpc / rpc-ui / acp） |
| 子命令帮助 | `omp --help`、`omp <command> --help` |

### 7.2 斜杠命令索引

完整命令表以会话内 `/` 自动补全与 `/help` 为准；本表只索引正文提到的。

| 命令 | 一句话 |
|---|---|
| `/add-dir` | 追加工作区目录 |
| `/agents` | agent 定义/设置中心（不是实时名单） |
| `/annotate` | 先给 diff 或文本加批注再交给模型 |
| `/branch` | 回退到较早的用户消息，旧路径保留为分支 |
| `/btw` | 对当前转录开不进主转录的旁支提问 |
| `/clear` | 清当前上下文，旧记录仍在会话文件 |
| `/compact` | 手动压缩上下文（可指定方法/侧重） |
| `/context` | 查看当前上下文的 token 估算 |
| `/delete` | 删除当前会话 JSONL + artifacts（不可逆） |
| `/dirs` | 查看/管理工作区目录 |
| `/dump` | 复制当前 LLM 请求快照到剪贴板 |
| `/effort` | 显示或设置思考档位 |
| `/export` | 导出整个会话为 HTML |
| `/fast` | 切换 fast 服务档 |
| `/forget-approvals` | 清空 `always-ask-cached` 记住的授权 |
| `/fork` | 复制整个会话到新文件，或开子进程 |
| `/fresh` | 只重置 provider 流状态，保留可见对话 |
| `/goal` | 目标模式（设置/查看/暂停/恢复/丢弃/预算） |
| `/guided-goal` | 先访谈再建立目标模式 |
| `/handoff` | 把较早历史改写成交接文档并原地压缩 |
| `/hub` | 打开 Agent Hub（别名 `/subagents`，落 Activity 区） |
| `/jobs` | 查看/取消异步后台任务 |
| `/loop` | 循环模式（开关、次数/时长、条件命令） |
| `/model` | 打开模型选择器（含 Roles 视图） |
| `/modelpreset` | 保存/切换命名模型预设 |
| `/move` | 移动会话到新路径 |
| `/new` | 换一个全新会话（旧会话可恢复） |
| `/pause` | 冻结所有 agent 直到恢复 |
| `/pin` | 固定会话 |
| `/plan` | 切换 plan 模式（可带首条提示词） |
| `/plan-review` | 重开最近一次计划的审阅浮层 |
| `/prewalk` | 配置/取消 prewalk（规划模型在首次 edit/write 时交接） |
| `/remove-dir` | 移除工作区目录 |
| `/rename` | 重命名会话 |
| `/restart` | 进程内重载并保留会话 |
| `/resume` | 恢复指定会话或打开选择器 |
| `/retry` | 重试上一个失败的助手回合 |
| `/review` | 生成审查提示并用 task 调 reviewer 子代理 |
| `/rewind` | `/branch` 的别名（回退到较早的用户消息） |
| `/settings` | 打开设置界面 |
| `/shake` | 机械丢弃重内容（工具结果/图片/thinking），不调用模型 |
| `/share` | 端到端加密分享会话快照 |
| `/slow` | 切换 slow 服务档 |
| `/stats` | 打开本地统计面板 |
| `/subagents` | Agent Hub 别名，直接落在 Activity 区 |
| `/switch` | 仅本会话切换模型 |
| `/tan` | 把旁支工作交给后台完整 agent |
| `/trace` | 把本会话 trace 放进 stats 面板 |
| `/tree` | 打开会话内树导航 |
| `/unpin` | 取消固定会话 |
| `/usage` | 查看 token 用量 |
| `/vibe` | 进入/退出 director 模式 |
| `/wt` | 迁入新 worktree |

### 7.3 默认快捷键速查（全局）

常用快捷键速查（全局默认，一行一个）：

| 快捷键 | 动作 |
|---|---|
| `Enter` | 空闲时提交；运行中发送 = steer 当前回合 |
| `Ctrl+Enter` / `Ctrl+Q` | 排队 follow-up 消息；审批提示中 = 直接批准 |
| `Alt+Up` / `Shift+Up` | 把排队的消息取回编辑器 |
| `Esc` | 中断运行 / 取消弹层 / 拒绝审批 |
| `Ctrl+C` | 清空未发送草稿（再按 `Up` 可取回）；连按两次退出 |
| `Ctrl+R` | 搜索提示词历史 |
| `Ctrl+P` / `Shift+Ctrl+P` | 前后循环角色模型 |
| `Alt+P` | 仅本会话临时选模型 |
| `Alt+M` | 模型选择器（可设置角色） |
| `Shift+Tab` | 循环思考档位 |
| `Ctrl+T` | 显示/隐藏 thinking 块 |
| `Alt+Shift+P` | 切换 plan 模式 |
| `Ctrl+O` | 展开/收起工具输出与审批详情 |
| `Ctrl+Shift+O` | 显示/隐藏工具活动 |
| `F5` / `Alt+R` | 重试上一个失败的助手回合 |
| `Alt+A` / `Ctrl+S` | 打开/关闭 Agent Hub（`/hub` 同效，落 Activity 区） |
| 连按 `←`（空编辑器） | 打开 Agent Hub；聚焦子代理时返回主会话 |
| 连按 `Esc`（空编辑器） | 按 `doubleEscapeAction` 打开回退选择器（默认 `rewind`）或树选择器（`tree`） |
| `Alt+I` | 把 `/btw` 回答里的 steering 提示发送到主会话（`btw.inject` 开时） |
| `Alt+L` | 重置终端显示 |
| `Ctrl+L` | 开启/停止 live voice 模式（同 `/live`） |
| `!命令` / `$代码` | 在输入框直接跑 shell / Python，不经过模型 |

其余键位（Alt+O、Alt+H、Ctrl+G、Alt+G、Alt+K/Alt+Shift+K、剪贴板类 Alt+Shift+L/Alt+Shift+C/Ctrl+Shift+V/Alt+Shift+V/Ctrl+V）与自定义改键以 /hotkeys 与 ~/.omp/agent/keybindings.yml 为准；Hub/树/btw 内键位见 §6.6/§6.7/§6.5。

### 7.4 配置键速查

| 配置键 | 默认 | 一句话 |
|---|---|---|
| `branchSummary.enabled` | `false` | 分支切换时是否提示总结 |
| `btw.inject` | — | 开启后 `Alt+I` 可把带 `<inject>` 的回答发送到主会话（位于 `/settings` → Interaction → "/btw Steering Inject"） |
| `cycleOrder` | `[smol, default, slow]` | 角色模型循环顺序 |
| `display.pinnedAgents` | `collapsed` | 子代理跳转列表：`collapsed`/`full`/`off` |
| `display.subagentLivePreview` | — | 设为 `true` 时在每行下显示当前工具调用 |
| `doubleEscapeAction` | `rewind` | 空编辑器连按 `Esc`：`rewind`/`tree`/`none` |
| `goal.continuationModes` | `["interactive"]` | 目标 active 时自动继续的模式（可加 `rpc`） |
| `goal.enabled` | `true` | 目标模式可用 |
| `goal.statusInFooter` | `true` | 状态栏显示目标指示和 token 预算 |
| `loop.conditionTimeoutMs` | `30000` | `--until`/`--while` 命令超时（0 = 无限） |
| `loop.mode` | `prompt` | 迭代之间：`prompt`/`compact`/`reset` |
| `modelRoles` | — | 角色模型配置（`default`/`smol`/`slow`/`vision`/`plan`/`commit`/`task`/`advisor`…） |
| `tools.approvalMode` | `yolo` | 审批默认模式：`always-ask`/`always-ask-cached`/`write`/`yolo` |
| `tools.restrictedFolders` | — | 这些目录内的操作一律需批准 |
| `tui.mouse` | — | 开启后可直接点击卡片/行聚焦；终端文本选择改用 Shift+drag |
| `tui.vimMode` | `false` | 输入 Vim 编辑模式（默认关闭） |

完整 schema 以 omp config list 为准。
