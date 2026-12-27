# Garuda + ML4W 升级维护教程

本机是三层叠起来的：**Garuda Linux（Arch 滚动分支）** → **ML4W OS 2.17（Hyprland dotfiles）** → **自己的 overlay 仓 `Repositories/dotfiles`**。每层都会重写下一层的文件，通用 Arch 教程只说 pacman、通用 ML4W 教程只说 dotfiles，两者都会给出错误指引——照 Arch 教程走会漏掉 hotfix 与 dkms 重建，照 ML4W 教程走会用 `paru -Syu` 绕过 garuda-update 并冲掉 overlay 的软链。

所以本教程的骨架不是命令清单，而是**所有权地图**：先知道每个文件/包归谁管、升级时会发生什么，再执行一条带通过标准的四级升级流程，最后按症状查表处理。

文中数字均为 2026-12-26/27 实测（2044 个包、438 个显式包、31 个 AUR 包、2 个 Flatpak；`checkupdates` 89 个、ML4W 检查器 107 个待更新）。

## 1. 一页速查

**升级（三步，顺序不可换；本机已封装，别手抄裸命令）**

```bash
system-update install         # 系统 + AUR + flatpak；Garuda 下实际执行 garuda-update -a
dotfiles update               # ML4W dotfiles + 重链 overlay + doctor 校验 + hyprctl reload（仅当上游有新版）
sudo reboot
```

**验证（重启后，六条全绿才算完成）**

```bash
dotfiles check              # 软链、copy 漂移、可执行位、configerrors 一起看；exit 0 = 通过
dotfiles host               # 确认 host profile 解析到你想要的机器（本机 kiramiralinus）
hyprctl configerrors        # 无输出
systemctl --failed          # 0 loaded units listed
nvidia-smi                  # 正常列出 RTX 4060 与 620.85.02
garuda-health               # 无 failed
```

**回滚（两级，粒度不同）**

```bash
sudo downgrade <包名>                       # 只回单个包，保留下一步的其余升级
sudo snapper -c root rollback <N>           # 整个 / 回到某次快照（需从 GRUB 快照菜单进系统后执行）
```

两个包装器的行为都写在仓里，不是黑盒：`system-update --help`、`dotfiles --help`；`system-update install --dry-run` 只打印将要执行的命令（本机输出 `garuda-update -a`）。

本机的全部维护入口就这几条：`dotfiles link | check | update | host | log | status`、`system-update install [--dry-run] | check | boot`。记住它们，比记十句裸命令可靠。

## 2. 所有权地图

升级出问题的根源永远是「不清楚这东西归谁」。下面 9 行覆盖本机全部可变状态。

| 东西 | 归谁管 | 升级时发生什么 | 你要改配置该动哪 |
|---|---|---|---|
| 系统包 `/usr`、`/etc`：2044 个，来自 `[garuda] [core] [extra] [multilib] [chaotic-aur]` | pacman + garuda-update | 整体替换；你对 `/etc` 的改动被新版本顶掉，你的旧文件留成 `*.pacnew` | 改完 `/etc` 后用 `sudo pacdiff` 合并；5 个 `*.pacnew` 见 §5 |
| 31 个 AUR 包：`hyprmod`、`hyprsysteminfo`、`python-hyprland-config`、`python-hyprland-monitors`、`linuxqq`、`proton-ge-custom-bin` 等 | paru（本机唯一 AUR helper，无 yay） | 重新拉 PKGBUILD 本地编译，失败多因上游改依赖 | 不用手改；编译失败先 `paru -Sua` 看单独报错 |
| 内核 `linux-zen 7.3.9` + `linux-lts 6.18.70`、`nvidia-open-dkms 620.85.02` | pacman + dkms + dracut | dkms 重编 nvidia 模块，`/etc/pacman.d/hooks/90-dracut-install.hook` 自动重建两份 initramfs | 不改；只在新内核起不来时换 `linux-lts` 启动 |
| `~/.config/hypr`、`~/.config/waybar`、`~/.config/walker`、`~/.config/ml4w`、`~/.config/quickshell` | ML4W profile：这些全是**指向** `~/.mydotfiles/com.ml4w.dotfiles.stable/` 的软链 | dotfiles 更新会重写 profile 内上游同路径文件；你的版本只在你选中 restore 清单或列入 blacklist 时保留（见 §3 检查点 2） | 不改这些软链本身；自定义写进 overlay 仓（下一行） |
| overlay 仓 `/mnt/dataset/@data/Repositories/dotfiles`（`~/Repositories` 是指向 `@data/Repositories` 的软链） | git（origin `FengChiWei-official/dotfiles`），由 `dotfiles link/update` 部署 | `dotfiles update` 在 ML4W 安装器跑完后**重新建立**这些软链；`post.sh` 钩子在安装器**部署前**先链一次，保证直接跑安装器也不断链 | **你的所有自定义都改这里**：`hypr/custom.lua`、`hypr/conf/custom/`、`hypr/hosts/<host>/init.lua`、`hypr/scripts/custom/`、`ml4w/settings/installupdates.sh`；改完 `dotfiles link` |
| `~/.mydotfiles/`（profile 本体 + `backups/`） | ml4w-dotfiles-installer 0.3.1 | 每次更新前自动整目录备份到 `backups/profile-updates/<profile>/<时间戳>/`，旧备份永不删除 | 只读，不手改；要从这里取回旧文件 |
| `/` 的 btrfs `@` 子卷 | snapper 0.13.2 + snap-pac 3.0.1 + grub-btrfs 4.14 | 每个 pacman 事务自动 pre/post 快照（root 配置保留 10 个，重要 5 个） | 不用手改；回滚只回到 `@` |
| 独立子卷 `@home @root @srv @cache @log @tmp`、`/mnt/dataset`（`@backup`/`@data`）、`/mnt/sharedDS`（NTFS） | 谁都不管 | **不随快照回滚恢复**，升级失败也不受影响 | 自己备份到 `/mnt/dataset/@backup` 或 `~/.mydotfiles/backups/` |
| `/boot/efi` 96M vfat（已用 28M，剩 69M） | GRUB 2.16（单引导，无 systemd-boot） | grub 包更新重写引导；内核与 initramfs 实际在 btrfs 的 `/boot`，不占 EFI | 不放任何东西；efi 分区只留引导文件 |

三条推论，记住就能避开九成事故：

1. **`~/.config` 是别人的目录**。`~/.config/hypr`、`~/.config/waybar` 等是指向 profile 的软链；其中 `custom.lua`、`conf/custom/`、`host/`、`scripts/custom/` 又是**指向 overlay 仓**的软链。所以「改配置」分两种：改 ML4W 上游文件 = 下次更新被顶掉；改 overlay 仓 = 有 git 记录、可 review、可回滚——后者才是本机的正确姿势。
2. **升级顺序固定**：系统（`system-update install`）→ ML4W dotfiles（`dotfiles update`）→ 重启。倒过来做，dotfiles 的 migration 会跑在旧系统上；而直接 `bash <(curl …)` 而不走 `dotfiles update`，则安装器跑完后没有人重链 overlay（`post.sh` 钩子只在部署前链过一次）。
3. **回滚只回到 `@` 子卷的过去**。你的 `/home`（`@home`）、日志、缓存、数据集都不在快照里；overlay 仓在 `/mnt/dataset`，也不在。回滚不是备份，别把它当备份用。

## 3. 升级手册

四个检查点，每个都有通过标准；不通过就别进下一个，直接跳到 §4 对应症状号。

### 检查点 0 — 准备（约 5 分钟）

```bash
dotfiles host                             # 确认 host profile：本机 id=kiramiralinus，入口 hypr/hosts/kiramiralinus/init.lua
dotfiles check                            # 通过标准：全 ok、exit 0；有 DRIFT/HYPRLAND CONFIG ERRORS 先修
system-update check                       # 待更新计数（本机 107），只是数字，不改系统
df -h /                                   # 通过标准：可用 > 15G
sudo paccache -rk2                        # 每个包保留最近 2 版；本机缓存 126G，这是最大可回收项
sudo paccache -ruk0                       # 删掉已卸载包的全部缓存
garuda-health                             # 有 failed 就先 garuda-health --fix
sudo pacdiff                              # 合并 5 个待处理 pacnew；图形化：DIFFPROG=meld sudo -E pacdiff
pacman -Qqe > ~/pkglist-$(date +%F).txt   # 显式包清单（438 个），出事时对照
pacman -Qqm > ~/aurlist-$(date +%F).txt   # AUR 清单（31 个）
sudo snapper -c root create -d "manual-before-upgrade-$(date +%F)"   # 可选；snap-pac 在安装阶段另有 pre/post 快照
```

通过标准：`dotfiles check` exit 0；`/` 可用 > 15G；`garuda-health` 无 failed；5 个 `*.pacnew` 已合并或明确决定忽略；接好电源；没有正在跑的编译/渲染/虚拟机。

5 个待处理文件：`/etc/security/faillock.conf.pacnew`、`/etc/paru.conf.pacnew`（35 行 vs 新版 41 行）、`/etc/proxychains.conf.pacnew`、`/etc/tpm2-tss/fapi-profiles/P_ECCP384SHA384.json.pacnew`、`/etc/tpm2-tss/fapi-profiles/P_RSA3072SHA384.json.pacnew`；另有一个 `/etc/v2ray/config.json.pacsave`（旧包被卸载时留下的）。优先看 `paru.conf`：它决定 `paru -Sua` 的行为。

### 检查点 1 — 系统 + AUR

```bash
system-update install --dry-run    # 先看它要执行什么：本机打印 garuda-update -a
system-update install              # 确认后执行；结尾自动 flatpak update + 刷新 waybar/qs
```

通过标准：脚本正常退出、无未解决冲突、日志里能看到 dracut 重建两份 initramfs（`nvidia-open-dkms` 会重编模块）、无「签名无效」或 404。

`system-update` 是仓里的封装（`/mnt/dataset/@data/Repositories/dotfiles/bin/system-update`），规则写死的：`ID=garuda` 时只走 `garuda-update -a`，garuda-update 缺失就**报错退出**，绝不静默退回 paru/pacman；其它 Arch 才按 yay → paru → pacman 退让。执行完依次 `flatpak update`、`pkill -RTMIN+1 waybar`、`qs ipc call updates refresh`。所以手动补跑也应当用同样两条刷新命令，而不是只敲一句 pacman。

先看懂 garuda-update 做了什么（`/usr/lib/garuda/garuda-update/help` 原文）：自更新 → 用 rate-mirrors 重排镜像 → 刷新 archlinux 与 chaotic keyring → 自动处理开发者批准的包冲突 hotfix → 做 CoW 感知的空间检查（btrfs 快照会吃掉空间，先算清）→ 执行 pacman 更新（常见提示由 auto-pacman 代答）→ 事后任务（mlocate、fish 补全、micro 插件）→ 必要时展示配置变更 changelog。

三条注意：

- `-a` 就是 `UPDATE_AUR=1`，等价于系统更新后用 paru 补 AUR。**不要把 `UPDATE_AUR=1` 写进 `/etc/garuda/garuda-update/config` 常驻**——AUR 编译失败会卡住整个升级，按需加参数更好。
- 只补 AUR 时用 `paru -Sua`；Flatpak 两个应用由 `system-update install` 结尾自动处理，也可单跑 `flatpak update`；两者都不该被 pacman 管。
- initramfs 没生成（`ls /boot/initramfs-*` 时间戳还是旧的）就补：`sudo dracut-rebuild`。`/etc/dracut.conf.d/` 目前为空，没有自定义 dracut 配置。

急救（同样来自 help 原文，按破坏性从小到大）：

```bash
garuda-update remote keyring    # 只刷 keyring
garuda-update remote fix        # 重置 pacman.conf + 刷 keyring
garuda-update remote fullfix    # 上面两步 + 重装系统里全部包（最后手段）
```

### 检查点 2 — ML4W dotfiles（先保护，再更新）

本机 `~/.config/ml4w/version.json` 是 **2.17**，上游 stable 清单（`hyprland-dotfiles-stable.dotinst`）当前是 **2.17.1**，所以现在有可更新的 dotfiles 版本。

**第一步：写 blacklist。** 安装器读 `~/.config/ml4w-dotfiles-installer/com.ml4w.dotfiles.stable/blacklist`，该目录存在但文件**尚未创建**：

```bash
mkdir -p ~/.config/ml4w-dotfiles-installer/com.ml4w.dotfiles.stable
$EDITOR ~/.config/ml4w-dotfiles-installer/com.ml4w.dotfiles.stable/blacklist
```

写入（一行一个，相对 profile 根，`#` 开头是注释）：

```
# 上游会重写、但本机改过或生成过的路径
.config/hypr/custom.lua
.config/waybar/colors.css
.config/waybar/modules.json
.config/walker/colors.css
```

匹配规则（`utils.sh` 的 `is_blacklisted`）：精确相等、路径在该条目之下、或该条目是路径的祖先，三种都算命中，末尾斜杠会被规范化。所以列深层文件也会让整棵父目录跳过重链——本机父目录已经是软链，跳过无害；但别指望 blacklist 能替你在新机器上建链。

本机这几个条目为什么必须列：`~/.config/hypr/custom.lua`、`conf/custom/`、`~/.config/hypr/scripts/custom` 现在都是**指向 overlay 仓的软链**。`copy_with_blacklist` 用 `cp -a` 覆盖，目标若是软链就**写穿过去**——上游一旦重新 ship 同名文件，被改的会是你的 git 仓库工作区（`git status` 里突然多出改动），而不是 profile。blacklist 是这件事唯一的挡板。`.config/waybar/colors.css`、`modules.json`、`.config/walker/colors.css` 则是主题切换器每天在写的生成文件，同样不该被上游版本盖掉；而 `.config/ml4w/settings/installupdates.sh` 由 overlay 以 `copy` 模式管理（见 `targets`），已被 restore 清单里的 `.config/ml4w/settings` 覆盖，不必重复列。

blacklist 不是唯一保护：更新向导还会弹一个 **restore 清单**（20 项，默认全选 = 全部保留你的版本）：`.config/ml4w/settings`、`input.lua`、`gesture.lua`、`monitors.lua`、`hyprland-gui.lua`、`conf/{monitor,keybinding,environment,layout,windowrule,animation,decoration,window,workspace}.lua`、`hyprsunset.conf`、`hypridle.conf`、`workspaces.lua`、`.config/gtk-3.0`、`.config/gtk-4.0`、`.gtkrc-2.0`。这 20 项已被覆盖，不必再进 blacklist。

**第二步：执行更新。**

```bash
dotfiles update
```

它等于：下载并运行 ML4W 安装器 → `install.sh`（按 `targets` 重链 overlay）→ `doctor.sh`（校验）→ `hyprctl reload`。**不要直接 `bash <(curl -s https://ml4w.com/os/stable)`**：安装器的用户钩子 `post.sh` 是在 `run_setup_logic()` 里被 source 的，也就是**部署之前**——直接跑安装器，钩子先把链接建一遍，随后安装器把新 dotfiles 覆盖上去，overlay 的链接状态就没人复核了（日志里那句 `hook finished before deployment; run 'dotfiles check' after the installer exits` 说的就是这件事）。

安装器本身做四件事，顺序固定（0.3.1 源码）：装基础依赖 → 判 `IS_UPDATE`（profile 目录已存在即更新）→ 整目录备份到 `~/.mydotfiles/backups/profile-updates/com.ml4w.dotfiles.stable/<时间戳>/` → 让你勾 restore 清单 → 按 blacklist 复制新 dotfiles → 重建 `~/.config/*` 软链（被覆盖的旧文件另存到 `backups/com.ml4w.dotfiles.stable/<时间戳>/`）→ 写 `active.json` → 跑 migration 脚本。

通过标准：脚本打印 `Installation successful`、`~/.mydotfiles/backups/profile-updates/com.ml4w.dotfiles.stable/` 新增一个时间戳目录、`dotfiles update` 结尾的 `doctor.sh` 全 ok、`active.json` 仍是 `{"active":"com.ml4w.dotfiles.stable"}`。

**不要**用旧备份整目录覆盖新 profile：migration 脚本已经在新结构上跑过，盖回去等于制造半个旧半个新的混合体。真要回退单个文件，从 `backups/profile-updates/` 取那一个文件，或对 overlay 仓 `git checkout -- <file>`。

**第三步：重载并检查。**

```bash
dotfiles check            # 通过标准：全 ok、exit 0（含 hyprctl configerrors empty）
dotfiles log 20           # 上下文：~/.local/state/dotfiles/ml4w-post.log 里钩子那一段
hyprctl configerrors      # 通过标准：无输出
```

不通过 → §4 S3。改完 overlay 仓的文件后先 `dotfiles link` 再 `hyprctl reload`，别只 reload——软链没更新时 reload 加载的还是旧内容。

### 检查点 3 — 重启后验证

重启前留一个退路：`Ctrl+Alt+F3` 能切到的 TTY，或另一台机器的 SSH 会话。

```bash
dotfiles check                # 通过标准：全 ok、exit 0
dotfiles host                 # 通过标准：id=kiramiralinus，entry 指向 hosts/kiramiralinus/init.lua
hyprctl version               # 通过标准：≥ 0.57.2
hyprctl configerrors          # 通过标准：无输出
pgrep -a waybar; pgrep -a quickshell   # 状态栏两轨：waybar（当前在跑，用主题目录下的 config/style.css）+ quickshell（qs）
systemctl --failed            # 通过标准：0 loaded units listed
journalctl -b -p 3 --no-pager | tail -40   # 无 error 级刷屏
nvidia-smi                    # 通过标准：列出 RTX 4060，驱动 620.85.02
garuda-health                 # 通过标准：无 failed
```

任一项不通过 → §4 对应症状。

### 维护节奏（升级之外）

| 周期 | 做什么 | 为什么是本机有效项 |
|---|---|---|
| 每周 | `system-update install`；`system-update check`、`checkupdates \| wc -l`、`paru -Qu`（只看不改） | rolling 分支拖两周以上，冲突会叠加；107 与 89 两个数字来源不同，不必相等 |
| 每次改配置后 | `dotfiles link && dotfiles check`，再在 overlay 仓提交：`cd ~/Repositories/dotfiles && git add -A && git commit -m "…"` | 自定义只有在 git 里才可回滚；没提交的改动不属于任何一次快照（`/mnt/dataset` 不在 `@` 子卷里） |
| 每月 | `sudo paccache -rk2`；`sudo journalctl --vacuum-size=200M`；`sudo btrfs filesystem usage /`；`sudo snapper -c root list` | 本机缓存 126G、日志 71M；btrfs 快照会吃空间，要看着 |
| 每月 | `sudo pacman -Rns $(pacman -Qtdq)`；`flatpak uninstall --unused`；`sudo pacdiff` | 当前 10 个孤儿包；无孤儿时该命令会报「target not found」，属正常 |
| 每季 | `garuda-health --fix`；`sudo dracut-rebuild`；确认快照没堆积 | dracut 配置为空时重建是幂等的，安全 |

`system-update boot` 已可挂进登录自启：同一个 boot_id 只提示一次，`~/.local/state/system-update/notified-<boot_id>` 落盘后不再重复。不想被提示就别挂，状态栏本身已经显示计数。

`btrfs-balance / defrag / scrub / trim` 四个 timer 已 enabled，每月 1 日自动跑（下次 2027-01-01），不要手工再跑一遍。

`grub-btrfsd.service` 当前 **disabled**：GRUB 快照菜单不是实时的，靠 pacman 事务后的 `/etc/pacman.d/hooks/20-grub-btrfs-config.hook` 刷新。想让它实时刷新就 `sudo systemctl enable --now grub-btrfsd.service`；不开也能回滚，只是菜单里最新快照可能缺一条。

## 4. 症状 → 处理

| # | 症状 | 判定 | 动作 |
|---|---|---|---|
| S1 | 重启后进不了 Wayland / 黑屏 | 有光标或能切 TTY | `Ctrl+Alt+F3` 登录 → GRUB 菜单选 `linux-lts` 启动 → 能进就 `sudo downgrade nvidia-utils nvidia-open-dkms`；还是不行就 `sudo snapper -c root rollback <N>` |
| S2 | `nvidia-smi` 失败 / 分辨率异常 | `nvidia-smi`、`cat /proc/driver/nvidia/version`、`dkms status` | `sudo dracut-rebuild`；仍失败则 `sudo downgrade nvidia-open-dkms nvidia-utils`；必要时改用 `linux-lts` 启动 |
| S3 | `hyprctl configerrors` 报错 | `dotfiles check` 的输出、报错里点名的文件 | 冲突项搬进 overlay 仓 `hypr/conf/custom/` 的模块；改完 `dotfiles link && hyprctl reload`，必要时重跑 `dotfiles update` |
| S4 | 包冲突 / keyring 失效 | `system-update install` 报签名无效或 404 | `garuda-update remote keyring` → 不行再 `garuda-update remote fix` → 最后 `garuda-update remote fullfix` |
| S5 | 空间不足 | `df -h /`、`sudo btrfs filesystem usage /` | `sudo paccache -rk2` 再 `sudo paccache -ruk0`；`sudo snapper -c root list` 后 `sudo snapper -c root delete <N>`；`sudo btrfs filesystem balance /` 或 `btrfs-assistant` |
| S6 | dotfiles 更新后自定义丢了 | `cd ~/Repositories/dotfiles && git status`；再看 `~/.mydotfiles/backups/` 两个目录 | 自定义本应在 overlay 仓：`git checkout -- <file>` 取回；误改在 profile 里的，从 `backups/profile-updates/` 最新时间戳取那一个文件，路径写进 blacklist，再 `dotfiles link && dotfiles check` |
| S7 | pacman 报 `db.lck` 被锁 | `pgrep -a pacman; pgrep -a paru` | **先确认没有 pacman/paru 进程在跑**，再 `sudo rm /var/lib/pacman/db.lck`；不要用 ML4W 的 Unlock Pacman（无条件删锁） |
| S8 | ML4W 报 Timeshift 未安装 | 菜单点 Snapshot 后报错 | 本机快照栈是 snapper：`sudo snapper -c root create -d "manual-$(date +%F)"` 或 `btrfs-assistant`；不要按提示去装 timeshift |

## 5. 本机缺陷与修复

七条，都是 ML4W dotfiles 假设「标准 Arch + timeshift + yay」与本机「Garuda + snapper + paru」之间的落差。

**① Welcome 的 Install Updates 已被 overlay 接管（原缺陷是直接 `paru -Syu`，绕过 garuda-update）。** ML4W 自带的 `~/.config/ml4w/scripts/ml4w-install-system-updates` 在只装 paru 的分支里就是一句 `paru -Syu`，会丢掉 hotfix、mirrorlist 重排、CoW 空间检查与 keyring 刷新。本机这个入口已经换掉了：Quickshell 的 `UpdatesModule.qml` 执行 `~/.config/ml4w/settings/installupdates.sh`，而该文件由 overlay 仓以 `copy` 模式部署，内容只有一句 `exec $terminal --class dotfiles-floating -e "$HOME/.local/bin/system-update" install`。所以点更新图标 = `garuda-update -a` + `flatpak update` + 刷新状态栏。

```bash
cmp ~/.config/ml4w/settings/installupdates.sh ~/Repositories/dotfiles/ml4w/settings/installupdates.sh && echo in-sync
```

风险只有一个：dotfiles 更新时把 restore 清单里的 `.config/ml4w/settings` 取消勾选，就会被上游的 `paru` 版本顶掉。发现不对就 `dotfiles link`——`copy` 模式在内容不同时会先备份再重写。

**② `~/.config/ml4w/settings/aur.sh` 内容是 `yay`，本机没有 yay。** 消费者是 `ml4w-arch-cleanup` 与 `scripts/arch/{cleanup,snapshot,installtimeshift}.sh`，所以快照/清理菜单会失败。修复（该文件在 profile 内，更新后可能被重置——`settings/` 已在 restore 清单里，正常情况会保留）：

```bash
echo paru > ~/.config/ml4w/settings/aur.sh
```

**③ `ml4w-check-dotfiles-update` 读的路径不存在。** 它读 `~/.config/ml4w/version/version.json`，实际文件是 `~/.config/ml4w/version.json`，且没有 `version/` 目录。后果：状态栏的「dotfiles 有新版」提示可能永远不亮（UI 表现未核实）。修复：

```bash
mkdir -p ~/.config/ml4w/version && ln -sf ../version.json ~/.config/ml4w/version/version.json
```

**④ `hyprland.conf` 末尾 source 一个不存在的文件。** 第 74 行 `source = ~/.config/hypr/conf/custom.conf`，该文件不存在；本机自定义走的是 overlay 仓的 `hypr/custom.lua`（由 `hyprland.lua` 在末尾 `require`）→ `conf/custom/init.lua` → 各模块，所以这行是上游遗留的空 source，当前没有产生 config error。真要消掉它就从旧备份取回，或建个空文件：

```bash
cp ~/.mydotfiles/backups/hypr-custom-legacy-20260923/custom.conf ~/.config/hypr/conf/custom.conf
# 或留空：: > ~/.config/hypr/conf/custom.conf
```

后果：一旦你建了这个文件，必须同时把 `.config/hypr/conf/custom.conf` 加进 blacklist——否则将来上游若重建同名文件会覆盖它。

**⑤ Snapshot 菜单按 Timeshift 设计。** `scripts/ml4w-snapshot` 与 `scripts/arch/snapshot.sh` 都是 `timeshift --create`，未装时提示用 `$aur_helper -S timeshift`（而 `$aur_helper` 是 yay，必然失败）。本机不装 timeshift，用 §4 S8 的 snapper 命令替代。

**⑥ Unlock Pacman 无条件删锁。** `scripts/ml4w-unlock-pacman` 只判断 `db.lck` 存在就 `sudo rm`，不查进程。另一个 pacman 正在装包时点它会直接损坏数据库。永远先手查：

```bash
pgrep -a pacman; pgrep -a paru; fuser /var/lib/pacman/db.lck
```

**⑦ 相邻项：`/etc/paru.conf.pacnew` 待合并**（35 行 vs 41 行），`sudo pacdiff` 时优先处理它——paru 的行为变了，`paru -Sua` 的参数与输出也跟着变。

## 6. 危险操作黑名单

1. **手改 ML4W 上游文件**（`hyprland.conf`、`conf/*.lua` 里非 custom 的那批、`waybar` 主题目录）— 更新即被顶掉；自定义只进 overlay 仓的 `hypr/custom.lua`、`hypr/conf/custom/`、`hypr/hosts/<host>/`。改仓里的文件没问题，但要 `dotfiles link` 并提交 git。
2. **覆盖 `~/.mydotfiles/`** — 那是 profile 本体加软链备份，覆盖等于同时毁掉当前配置和回退路径。
3. **用旧备份整目录盖回新 profile** — migration 已在新结构上跑过，混合体谁也修不好。
4. **`pacman -Rdd` 掉 nvidia/dkms 依赖** — 强制删依赖会让下次内核更新时 dkms 静默失败，直接进不了图形界面。
5. **升级中途 Ctrl-C** — dkms 编译或 dracut 阶段被打断，会留下没有 initramfs 的内核；恢复要 chroot。
6. **在 `/boot/efi` 放内核或备份** — 96M 已用 28M，efi 只放引导文件，内核在 `/boot`（btrfs）。
7. **绕开 `dotfiles update` 直接 `bash <(curl …)` 后不跑 `dotfiles check`** — 安装器的 `post.sh` 钩子在部署前执行，部署后没人复核软链；这条最容易在「只是更新一下 dotfiles」时踩到。
8. **不查进程就 `rm /var/lib/pacman/db.lck`** — 见 §5 缺陷⑥；锁通常是真的有 pacman 在跑。

## Related

- [[Arch Linux]] — 发行版基座与滚动仓库语义；Garuda 的 `[garuda]` 仓库排在 `[core]` 之前，理解这一点才知道为什么不能直接 `pacman -Syu`。
- [[Hyprland]] — 窗口管理器上游；`hyprctl configerrors`、`reload` 与 `windowrule {}` 块语法都出自这里，ML4W 只是它的配置层。
- [[Hyprland(ml4w) Config]] — 本机 ML4W 配置的既有笔记；本文的 `custom.lua` / `conf/custom/` 结构在那篇里有逐文件说明。
