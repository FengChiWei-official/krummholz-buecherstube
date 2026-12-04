---
aliases:
  - DAG
---

## Definition

有向且无环的图。边 $u\to v$ 表示「$u$ 先于 $v$」的偏序。

## 三个判据

- **汇合不是环**：入度 $\ge2$ 的多路径汇合在 DAG 里合法，所以「碰到已访问点」推不出环。
- **拓扑序存在 ⇔ 无环**：能排出拓扑序就没有环；排不出则含 SCC（大小 $\ge2$，或带自环）。
- **重编号后成三角阵**：按拓扑序编号（$u\to v\Rightarrow u<v$）后，邻接矩阵是严格上三角——下三角与对角线全 0；原编号下通常不是三角阵。

## 判环

三色 DFS：遇**灰**（在递归栈上）才是回边；遇**黑**只是普通汇合。也可用 Kahn（出队点数 $<n$）或 Tarjan 求 SCC。

---
## **Related**

[[Directed Graphs]]: Sometimes, there are confused.
[[Layered Directed Acyclic Graph]]: Instance.