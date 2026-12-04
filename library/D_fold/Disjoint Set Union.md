---
aliases:
  - 并查集
  - DSU
  - Union Find
---
> disjoint means `不相交`
## Definition
> A `set` is a set of elements that represent as a `parent` node.
> ![[DSU_example.png]]
1. union: combine 2 sets
2. find: given a element, tell in which set it is(*return parent*).
3. (make_set): set up a set with new element `e`.


## Why I need DSU
It describes `having relationship`, if each elements have then same root, then they have relationship, else they dont.


## 判环与复杂度

- 判环（无向图）：逐边取两端根——同根则该边成环；异根就合并，继续下一条。扫完没有同根即无环。Kruskal 用同一套 `find` / `union`。
- 死穴：不能用于有向图——看不见箭头，$A\to B$、$A\to C$、$B\to D$、$C\to D$ 的菱形汇合会被误判成环。
- 不按秩、不压缩：树高最坏 $n$，`find` $O(n)$；按秩合并 $O(\log n)$；路径压缩 + 按秩 $O(\alpha(n))$。

---
## **related**：
[[Code Implement of Disjoint Set Union]]
