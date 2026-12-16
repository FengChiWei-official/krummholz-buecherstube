---
aliases:
---

## Definition

判环写法由「图有向还是无向」决定，两者不能互换：**无向靠 `parent`，有向靠三色**。用错则两个方向都错——无向用三色会把每条边都当回边，有向用 0/1 会把菱形汇合当环。

## 选型

| 图 | 信号 | 为什么 |
|---|---|---|
| 无向 | 撞到「已访问且不是父亲」 | 边双向，回边 = 撞上祖先或兄弟 |
| 有向 | 撞到**灰**（还在递归栈上） | 只有回边成环；撞黑只是汇合 |
| 任意 | Kahn 出队点数 $< n$ | 不递归，顺带指出「哪些点在环上」 |

## 骨架

### 无向（传 parent）

```cpp
bool dfs_undirected(int u, int p) {
    vis[u] = 1;
    for (int v : g[u]) {
        if (v == p) continue;               // 父亲不算环
        if (vis[v]) return true;            // 已访问且非父 ⇒ 环
        if (dfs_undirected(v, u)) return true;
    }
    return false;
}
```

### 有向（三色，遇灰即回边）

```cpp
// 0 白 / 1 灰 / 2 黑
bool dfs_directed(int u) {
    color[u] = 1;
    for (int v : g[u]) {
        if (color[v] == 1) return true;                 // 回边
        if (color[v] == 0 && dfs_directed(v)) return true;
    }
    color[u] = 2;
    return false;
}
```

### Kahn（不递归，顺带定位环）

```cpp
int popped = 0;
while (!q.empty()) {
    int u = q.front(); q.pop();
    popped++;
    for (int v : g[u])
        if (--indeg[v] == 0) q.push(v);
}
// popped < n ⇒ 有环；剩下入度 > 0 的点在环上或环的下游
```

## 判据

- 题面出现「是否存在环」「能否排完拓扑序」「这是不是树」（树 = 连通且 $e = n-1$，无环）。
- 自环：无向里 `v == u` 时 `v == p` 不成立，会正确报环；有向自环是灰，同样报环。
- 重边：无向图两条平行边会被判成环（数学上成立，2-环）；要排除就在读边时去重。
- 只要「有没有环」用 Kahn 最省心；要「环在哪」用三色记回边的两端。

## 复杂度

$O(n+e)$；Kahn 额外 $O(n)$ 入度数组。

## 相关

[[Template of Visited States]] · [[Depth First Search]] · [[Topological Sort]] · [[Directed Graphs]] · [[Undirected Graphs]] · [[Links of Visited]]
