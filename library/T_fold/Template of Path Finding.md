---
aliases:
---

## Definition

「找路径」不是一种算法，是三种不同的问题：一条路径、全部简单路径、最短路。它们对 `visited` 的要求互相冲突，选错就写不出来。

## 三类

| 问题 | 算法 | visited | 路径载体 | 复杂度 |
|---|---|---|---|---|
| 一条路径（存在即可） | DFS 返回 bool | 全局 0/1 | `path` 栈，回溯时 pop | $O(n+e)$ |
| 全部简单路径 | 回溯 DFS | **局部位**，成对置位/撤销 | `path` 栈 | 与解数同阶 |
| 无权最短路 | BFS | 入队时 0/1 | `parent` 数组，终点倒推 | $O(n+e)$ |

判据：只要「一条」→ DFS 早退最快；要「全部」→ 必须回溯并撤销；要「最短」→ BFS 是唯一正确的层序。

## 骨架

### ① 一条路径（DFS + path 栈）

```cpp
vector<int> path;
vector<int> vis(n, 0);

bool dfs_path(int u, int t) {
    vis[u] = 1;
    path.push_back(u);
    if (u == t) return true;                        // 找到即返回，不再 pop
    for (int v : g[u])
        if (!vis[v] && dfs_path(v, t)) return true;
    path.pop_back();                                // 这条支路不通，撤销
    return false;
}
// 返回 true 时 path 就是 s → t 的一条路径；false 表示不可达
```

### ② 全部简单路径（回溯，visited 必须撤销）

```cpp
vector<int> path;
vector<int> vis(n, 0);
vector<vector<int>> ans;

void dfs_all(int u, int t) {
    vis[u] = 1;
    path.push_back(u);
    if (u == t) ans.push_back(path);
    else for (int v : g[u]) if (!vis[v]) dfs_all(v, t);
    path.pop_back();
    vis[u] = 0;                                     // 撤销：别的路径还要用 u
}
```

### ③ 无权最短路（BFS + parent 反查）

```cpp
vector<int> dist(n, -1), parent(n, -1);
queue<int> q;
dist[s] = 0; q.push(s);                             // 入队时标记
while (!q.empty()) {
    int u = q.front(); q.pop();
    if (u == t) break;                              // 第一次出队到 t 就是最短
    for (int v : g[u]) if (dist[v] == -1) {
        dist[v] = dist[u] + 1;
        parent[v] = u;
        q.push(v);
    }
}
// 倒推 t → … → s，再 reverse；parent[t] == -1 表示不可达
```

## parent 反查 vs path 栈

| | parent 反查 | path 栈 |
|---|---|---|
| 存什么 | 每个点「从哪来」，$O(n)$ | 当前这一条路径，$O(\text{深度})$ |
| 适合 | 最短路；每点一个前驱就够 | 全部路径；需要中途判「在不在路径上」 |
| 撤销 | 不需要（`vis` 一次性） | 必须成对撤销，否则兄弟分支串味 |
| 拿单条 | 终点倒推即得 | 栈本身就是 |

## 边界

- 起点 = 终点：① 立即 `true`；② 收集 `[s]`；③ `dist = 0`。
- 不可达：① 返回 `false` 且 `path` 已清空；② 无解；③ `parent[t] == -1`。
- `vis` 与 `path` 分工不同：`vis` 说「处理过没有」，`path` 说「当前路径上有谁」。回溯版两者都要，且都要撤销。

## 相关

[[Template of Visited States]] · [[Depth First Search]] · [[Backtracking DFS]] · [[Connectivity DFS]] · [[Breadth-First Search]] · [[Links of Visited]]
