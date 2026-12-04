---
aliases:
  - 强连通分量
  - SCC
---

## Definition

有向图的极大强连通子图：分量内任意两点互相可达，再加一个点就不再强连通。

## 判据与边界

- 单个孤立点是 SCC（大小 1）；带自环的单点也是。
- **不能拓扑排序 ⇔ 存在大小 $\ge2$ 的 SCC**（或带自环的单点）。
- 缩点（每个 SCC 压成一个点）后是 DAG；SCC 之间只能单向连边，不能成环。

## 求法

- **Tarjan**：一次 DFS，用 `dfn` / `low` 找低链接，栈弹出即一个 SCC。
- **Kosaraju**：正图 DFS 定完成序，再按逆完成序在反图上 DFS。
- 两者都是 $O(n+e)$ 时间、$O(n)$ 空间。

## 与判环的关系

只要问「有没有环」，三色 DFS 或 Kahn 就够；要知道「环由哪些点组成 / 谁被困在环里」，才需要 SCC。

## 复杂度

$O(n+e)$ 时间；缩点后得到 DAG，可在其上跑拓扑排序与关键路径。

---
## **Related**

[[Directed Acyclic Graph]] — 缩点后的形状就是 DAG
[[Topological Sort]] — 出队点数不足留下的正是 SCC
[[Depth First Search]] — 三色与 Tarjan 共用一次 DFS 的框架
