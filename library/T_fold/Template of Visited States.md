---
aliases:
---

## Definition

`visited` 不是布尔，是**状态机**：它记录「这个点走到哪一步了」。遍历对不对，取决于标记发生的**时机**，而不是有没有标记。

## 三色

| 值 | 名 | 含义 |
|---|---|---|
| 0 | 白 | 未访问 |
| 1 | 灰 | 已进入，子树没走完（还在递归栈上） |
| 2 | 黑 | 子树已走完，结论已提交 |

只用一个 0/1 布尔时，「灰」和「黑」被压成一档 —— **能判连通，不能判有向环**：DAG 里的菱形汇合会被误判成环。

## 三种标记时机

| 时机 | 写法 | 适用 | 不能用于 |
|---|---|---|---|
| 进入（entry） | 遍历邻居**之前** `vis[u] = 1` | 连通块、可达、网格染色 | 需要区分「在栈上 / 已完成」的判环 |
| 入队/入栈（push） | `vis[v] = 1` 紧接 `push(v)` | 迭代 DFS、BFS 层序 | 需要退出时机的（拓扑） |
| 退出（exit） | 后序位置 `vis[u] = 2` 并提交结果 | 拓扑序、子树聚合（后代计数、树形 DP） | 连通性（会指数级重复展开） |

入口规则见 [[DFS Implement Principle]]：`vis[nxt]` 必须在「调用 / 入栈**之前**」置位；写在函数体第一行也行，但漏掉一个分支就是指数级。

## 用途矩阵

| 用途 | visited 形态 | 标记时机 | 出口 |
|---|---|---|---|
| 连通块 / 可达 | 0/1 全局 | entry | 无邻居可走 |
| 有向判环 | 三色 | entry(灰) / exit(黑) | 遇灰即回边 |
| 拓扑序 | 三色 | entry(灰) / exit(黑) | 后序取逆序 |
| 全部简单路径 | 0/1 **局部位** | entry 置位、return 前撤销 | 到终点收集 |
| 无权最短路 | 0/1 + `parent` | push（入队时） | 出队到终点即停 |

## 骨架

递归三色，判环与拓扑共用一份：

```cpp
// 0 白 / 1 灰 / 2 黑
vector<int> color(n, 0);
vector<int> order;                  // 后序：拓扑序取逆序
bool has_cycle = false;

void dfs(int u) {
    color[u] = 1;                   // 进入：白 → 灰
    for (int v : g[u]) {
        if (color[v] == 1) {        // 撞灰 = 回边，有向图判环的唯一信号
            has_cycle = true;
            return;
        }
        if (color[v] == 0) dfs(v);
    }
    color[u] = 2;                   // 退出：灰 → 黑，子树结论已提交
    order.push_back(u);
}
```

迭代版：用 `(u, phase)` 显式模拟栈帧，判环与拓扑都需要它（深度大时不炸栈）：

```cpp
// phase 0 = 进入帧，phase 1 = 退出帧
vector<int> color(n, 0);
stack<pair<int, int>> st;
st.push({s, 0});
while (!st.empty()) {
    auto [u, phase] = st.top(); st.pop();
    if (phase == 0) {
        if (color[u] != 0) continue;      // 已被别的分支处理过
        color[u] = 1;
        st.push({u, 1});                  // 退出帧先压，保证后序
        for (int v : g[u]) {
            if (color[v] == 1) { has_cycle = true; break; }
            if (color[v] == 0) st.push({v, 0});
        }
    } else {
        color[u] = 2;
        order.push_back(u);
    }
}
```

## 坑

- 迭代版忘压退出帧 → 后序拿不到，拓扑序直接错。
- 有向图用 0/1 判环 → 菱形汇合误判成环；反过来无向图用三色也判不对（边双向，撞灰是常态），无向要传 `parent`，见 [[Template of Cycle Detection]]。
- `vis` 与 `path` 不是一回事：`vis` 回答「处理过没有」，`path` 回答「当前这条路径上有谁」。回溯版两者都要，且都要成对撤销，见 [[Template of Path Finding]]。

## 复杂度

$O(n + e)$ 时间；递归深度或显式栈 $O(n)$；网格上是 $O(rs \times cs)$。

## 相关

[[Depth First Search]] · [[Connectivity DFS]] · [[Backtracking DFS]] · [[DFS Implement Principle]] · [[Template of Cycle Detection]] · [[Template of Path Finding]] · [[Links of Visited]]
