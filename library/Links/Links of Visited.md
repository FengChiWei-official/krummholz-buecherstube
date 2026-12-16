## Definition

visited 的多视角入口：它是状态机（三色）、有标记时机（entry / push / exit），而每种遍历用途对它的要求不同。

## 状态与时机

[[Template of Visited States]] — 三色语义、三种标记时机、用途矩阵
[[DFS Implement Principle]] — 「调用 / 入栈前置位」的入口规则

## 按用途

- 连通块 / 可达：[[Connectivity DFS]]
- 全部路径（局部位 + 撤销）：[[Backtracking DFS]]
- 判环：[[Template of Cycle Detection]]
- 找路径（一条 / 全部 / 最短路）：[[Template of Path Finding]]
- 层序与无权最短路：[[BFS Templates]]

## 实例

[[200. Number of Islands]] — 网格连通块：全局 visited + entry 标记

## 相关

[[Depth First Search]] · [[Types of BFS & DFS]] · [[Links of Template]]
