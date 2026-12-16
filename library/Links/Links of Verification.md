---
aliases:
---

## Definition

验证性算法 = **不重算，只查判据**：构造器产出解，验证器只判断给定解是否合法，代价必须低于重算一遍。

写法三步：① **换坐标** —— 把「全局顺序 / 结构」变成一个可 $O(1)$ 读的量（位置表 `pos[]`、哈希、排序后的数组）；② 判据写成**逐条局部检查**（每条边、每个元素各查一次）；③ 汇总成布尔。

## 骨架

拓扑序验证器（换坐标 + 逐边检查，$O(n+e)$）：

```cpp
// 给定 n、边表 edges、候选序 p（长度 n）
bool verify_topo(int n, vector<pair<int, int>>& edges, vector<int>& p) {
    vector<int> pos(n, -1);
    for (int i = 0; i < n; i++) {
        int u = p[i];
        if (u < 0 || u >= n || pos[u] != -1) return false;  // 先验排列本身：越界 / 重复
        pos[u] = i;                                        // 换坐标：顶点 → 位置
    }
    for (auto [u, v] : edges)
        if (pos[u] >= pos[v]) return false;                // 每条边一条局部判据
    return true;
}
```

先验「`p` 是不是排列」再验边，是这类写法最容易漏的一步：重排一个含重复元素的数组会让 `pos[]` 静默覆盖。

## 换坐标

- [[Topological Sort]] — 验证给定排列：`pos[v] = p 中的下标`，再对每条边查 `pos[u] < pos[v]`；$O(n+e)$，不必重排
- [[Using Hashing to Verify Bucket Array Equality]] — 哈希把「两数组是否相等」压成一次比较
- [[Order-Agnostic Equality]] — 先把「顺序无关的相等」定义清楚，验证才可能有判据

## 判据写成局部检查

- [[Pre-condition Check]] — 先用粗判挡掉越界，再把匹配写在安全区内：验证的边界处理同样要前置
- [[Loop Invariant Principle]] — 不变量就是可以断言在每一轮上的验证点

## 验证 ≠ 唯一性

- [[Topological Sort]] — 一个合法序**不蕴含**它唯一。唯一 ⇔ Kahn 每一步「入度 0 的顶点」恒为一个（等价说法：该偏序是全序 / DAG 含哈密顿路径）。「验证一个解」是逐条查边，「判定唯一」是数解的个数，要第二个算法
- [[Template of Cycle Detection]] — 「有没有环」同样靠终止计数当判据（`popped < n`），而不是重算一遍

## 相关

[[Correctness]] · [[Links of Loop Termination]] · [[Index of Algorithm]]
