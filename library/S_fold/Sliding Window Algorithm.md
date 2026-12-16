## Definition

窗口 `[l..r)` 在序列上同向滑动；`r` 右扩、`l` 左缩，窗口始终满足题面约束。本卡与两个模板都用**半开 frame**：`r` 是窗口右端（**不含**），长度 `r - l`；未入窗区是 `[r..n)`。

## 静态建模

- 窗口：`[l..r)`（半开）；`[0..l)` 已淘汰；`[r..n)` 未入窗。
- 初值：`l = 0, r = 0`（空窗，`l == r`）。
- 每轮：先「纳入 `a[r]` 再 `r++`」（窗口变成 `[l..r)`），再 `while (窗口不满足约束) { 移出 a[l]; l++; }`。
- 空窗口：`l == r`。

## 循环不变量

窗口 `[l..r)` 始终满足约束；`[0..l)` 里不可能有更优解（已淘汰）。

## 终止与收敛

`r == n`（未入窗区 `[n..n)` 为空）；每轮 `r` 前进 1，`l` 只增不减，窗口长度不会无限增长。

## Key Points
- [[Contiguous]]:  Subarray,yes; subsequence, no.
- [[Monotonicity in PC]], when you expand your window, your state shift should be [[Monotonicity in PC]].
	- i.e.  for (array, max subarray), you get a **minus integer**, your algorithm will collapse.
- [[Reversibility]]: operation for **in and out** should be low cost.

## Template
### Principles
1. initialize the window outside the loop
2. update the window, when window **expand**, **not failed**.

[[Template of Sliding Window]]
> i.e. [[1438. Longest Continuous Subarray With Absolute Diff Less Than or Equal to Limit]]

[[Template of Fixed Window]]

---
## **Related**

[[Two Points]] · [[Monotonic Queue]] · [[Contiguous]] · [[Monotonicity in PC]] · [[Reversibility]]
