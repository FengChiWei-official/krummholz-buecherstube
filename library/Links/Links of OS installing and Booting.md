---
aliases:
---

## Definition


// 按照下面的创建卡片， 修正部分名字
[[Concept of Operating System|OS]] 
[[Firmware on Motherboard]]
[[MBR]] in [[Boot Sector]]
[[PBR]] = [[VBR]]
[[Bootloader]]
[[Partition of Disk]]



## Perspectives

### bootstrap

[[Firmware on Motherboard]] is the first program loaded during booting. Then [[Firmware on Motherboard]] loads [[MBR]] in the first [[Sector]]. [[MBR]] loads all [[PBR]]s in every [[Partition of Disk]] and gives a table of partitions.
[[PBR]] 

[[Bootloader]] uses readonly file system driver, gets all files/directories in directories named `/boot`.

then [[Concept of Operating System|OS]] mount all fs in fstab.
when mounting, [[Superblock]]s are important.

复位 → POST → 固件按 boot order 找设备                                 ① ROM 中的引导程序
  → LBA 0 读进 0x7C00            BIOS int 13h：只认扇区，不认文件   ← fs 尚不存在
  → MBR                                                                 ② 磁盘引导程序
  → 活动分区 VBR / PBR                                                  ③ 分区引导程序
  → bootloader（启动管理器）                                            ④ 系统初始化程序
  → bootloader 自带 fs 驱动：grub.cfg → vmlinuz + initramfs        ← 第 1 次进场
  → 切保护模式 / 长模式 → 跳内核
  → 解压 → initramfs(cpio) 解到 rootfs（ramfs/tmpfs）              ← 第 2 次进场（内存 fs）
  → exec /init（第一个用户进程，PID 1）                            ④ 的终点：控制权交给用户态
  → 加载 fs 驱动 → mount 真根 → switch_root                        ← 第 3 次进场（真根）
  → exec /sbin/init（仍是 PID 1）
  → systemd 按 fstab 挂其余 fs → 之后被中断驱动                     ← 第 4 次进场

### Install a OS

[[Physical Formatting]]
[[High-level formatting]]
[[Create Partition]]
[[OS Installer]]

## Distinctions

## Examples

---
## **Related**

[[How a Computer Boots Itself]]
[[自举链路-复位矢量到第一个进程]]
[[Links of File System Metadata and Management]]
