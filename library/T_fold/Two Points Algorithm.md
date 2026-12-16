## Definition

同一序列上两个指针以不同方向/步长移动；本库按「四种步长」分型，方法统一在 [[Two Points]]。

## 四种步长

| 变体 | 指针关系 | 不变量核心 | 典型 |
|---|---|---|---|
| [[Left and Right Pointers]] | 两端向中间 | 答案若存在必在 `[l..r]` | 反转、Two Sum II |
| [[Read-Write Two Pointers]] | read 每步走，write 按 keep 条件走 | `a[0..w-1]` 是已读部分中满足 keep 的元素 | 原地删除、去重、压缩 |
| [[Fast and Slow Pointers]] | 同向、步长不同（1 vs 2 / 相距 k） | 快慢距离恒定 | 链表中点、倒数 k、判环 |
| [[Sliding Window Algorithm]] | 同向、窗口可伸缩 | 窗口始终满足约束 | 子串/子数组 |

## 同一心法的其他族

- [[Partition]] — 一趟切分：`[l..i]` / `[i+1..j-1]` / `[j..r)`。
- [[Binary Search for Boundaries]] — 待查区收缩到 `l == r`。

## 相关

[[Two Points]] · [[Loop Invariant Principle]]
