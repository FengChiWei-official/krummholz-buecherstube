---
aliases:
  - DFS
---

## Definition
This page is an index that explains two distinct usages of DFS and links to the canonical notes.

### Two DFS modes

- **Connectivity DFS**: use when the goal is reachability or counting connected components (mark visited on entry). See [[Connectivity DFS]].
- **Backtracking / Full-path DFS**: use when enumerating full paths/solutions (mark/unmark around recursion). See [[Backtracking DFS]].

### Cycle detection

- **无向图**：记 `parent`，撞到「非父的已访问点」即成环。并查集逐边查根等价，且支持在线加边。
- **有向图**：必须三色——遇**灰**（在递归栈上）才是回边，遇**黑**只是普通汇合。只用一个 visited 会把 DAG 的菱形汇合误判成环。
- **Kahn** 是另一条路线：出队点数 $<n$ 即有环。

### Implement / Further reading
- [[DFS Implement Principle]]
- [[Graph DFS Template]]
- [[Links of Visited]]
- [[Types of BFS & DFS]]

### Examples (linked to the appropriate canonical note)
- [[200. Number of Islands]] — connectivity example (see [[Connectivity DFS]]).
- [[archives/algorithms/841. Keys and Rooms]] — reachability example (connectivity / BFS alternative).

---
## **Related**

[[Breadth-First Search|BFS]]

[[Different Types of State]]