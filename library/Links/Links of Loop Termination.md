---
aliases:
---

## Definition

终止条件只有一个问题：**「待处理集合还剩什么」**。它由两部分合取而成——本轮最深一次解引用链逐层非空（安全），待处理集合非空（进度），取先失效的那个。退出后再用「不变量 + 退出条件」读出结论，所以「要不要补最后一格」是可判定的，不是手感。

四种写法只是这条规则在不同解引用深度下的取值：`while (p)` 链长 1；`while (p->next)` 与 `while (fast && fast->next)` 链长 2；下标型则把「待处理集合」直接写成区间长度。

## 原则层

- [[Loop Invariant Principle]] — 终止是三步证明的最后一步：「不变量 ∧ 退出条件 ⇒ 结论」
- [[Looper Boundary Conditions]] — 半开 `[start, end)`：`state == end` 就是待处理集合空
- [[Looper Design Normal Form]] — 上界必须是位置常量；`state` 一旦进条件比较，终止就不再可证
- [[Two Points]] — 三步法第 3 步：未知区长度为 0 即停，且每轮必须严格缩短

## 下标型（待处理集合 = 区间长度）

- [[Left and Right Pointers]] — `r - l > 1`：候选缩到 0 或 1
- [[Binary Search for Boundaries]] — `l == r`：待查区 `[l..r)` 空
- [[Lower Bound]] · [[Upper Bound]] · [[Equal Bounds]] — 同一条 `l == r`，退出后直接读 `l`
- [[Sliding Window Algorithm]] — `r == n`：未入窗区空
- [[Partition]] — `j == r`：未知区空
- [[Read-Write Two Pointers]] — `r == n`：读完即止
- [[Four Boundaries Traversal Matrix]] — `left < right && top < bottom`：四条边各收一轮，边收空即停

## 指针与链表（无下标 frame）

- [[Fast and Slow Pointers]] — `fast && fast->next` 的两项合取 = 本轮要解引用两层
- [[Linked List]] — 「改结构先取前序」：`prev` 就是把上界收到「`p` 非空」的具体手段
- [[Dummy Head Node]] — 虚拟头让「删首元」与「删中间」共用一个条件，特判被消掉
- [[Circular Linked List]] — 没有 `NULL` 兜底，收口改成「回到起点或计数」
- [[Rear Pointer for a Linked List]] — 「最后一个」由尾指针而非 `NULL` 表达，删除时要额外维护

## 树与图（容器空 / base case）

- [[Basic Template of DFS]] — 空树返回幺元是**安全终止**，熔断是**语义终止**，两者不是一类 bug
- [[State Flow in Tree DFS]] — 进入 / 退出两个钩子的位置，决定结论在哪一处收
- [[Level Order Traversal]] — 层序把 `q.size()` 冻成 `sz`，层边界才是终止单位
- [[Connectivity DFS]] — 撞 `vis` 即隐式终止：无路可走就是待处理集合空
- [[Backtracking DFS]] — 到终点收集，返回前必须撤销
- [[Depth First Search]] — 两种 DFS 模式的终止语义不同：连通是「走不动」，全路径是「到终点」
- [[Template of Visited States]] — 标记时机 ≠ 终止条件；决定退出的是容器/指针，不是 `visited`
- [[Template of Path Finding]] — 起终点相同、不可达是显式分支，不是靠循环条件兜住
- [[Template of Cycle Detection]] — Kahn 的 `popped < n`：终止计数本身即结论
- [[Topological Sort]] — 排不完 ⇒ 有环，终止条件直接承担判断

## 相关

[[Links of Visited]] · [[Links of Tree Traversal]] · [[Links of Template]] · [[Index of Algorithm]]
