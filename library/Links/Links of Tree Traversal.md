---
aliases:
---

## Definition

树遍历先定**基础数据流向**，再沿三条维度落地：流向 → 结构 → 状态 → 控制。

## 流向（成员）

- [[Preorder Traversal]] — 顶到底：进入即处理，根先于子树。
- [[Postorder Traversal]] — 底到顶：子树全处理完才轮到根。
- [[Inorder Traversal]] — 中序；BST 上退化为有序序列，前后驱的传递靠它。
- [[Level Order Traversal]] — 层序：队列驱动，按层卡边界。
- [[Breadth-First Search|BFS]] — 判最短路时用；就是层序，只是「停」换成距离/目标。

## 三条辅助维度

1. **结构**：普通指针 / `adj+fa` 无向图 / `parent` 反查。
2. **状态**：参数传什么、返回什么（单值还是元组？尾语义对齐了吗？）、`None` 返回什么幺元；两段状态流的钩子位置见 [[State Flow in Tree DFS]]。
3. **控制**：怎么停（`#` 哨兵 / 值域边界 / 短路 flag）。

## 由遍历派生

- [[Tree Reconstruction from Traversals]] — 前序+中序、后序+中序可唯一还原。
- [[Threaded Binary Tree]] — 空指针域改指中序前驱/后继，遍历不用栈也不用递归。

### 模板

[[Basic Template of DFS]]

## 相关

[[Links of Template]] — 模板入口，树一节从这里下钻。
