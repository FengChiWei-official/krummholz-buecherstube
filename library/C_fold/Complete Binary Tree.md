---
aliases:
  - CBT
---

## Definition
A [[Binary Tree]] of depth `i` is a [[Complete Binary Tree|CBT]] if:
1. All levels of the Tree is filled, except the **last level**.
2. - The last level has all nodes as far **left** as possible.

所以能直接顺序存储：层序编号即可，父子关系由下标算出，见 [[Binary Tree]] §顺序存储。

## 计数

- 层数 $k=\lfloor\log_2 n\rfloor+1=\lceil\log_2(n+1)\rceil$，等价于 $2^{k-1}\le n\le 2^k-1$。
- $n_1\in\{0,1\}$：$n$ 为奇数时 $n_1=0$、$n_0=(n+1)/2$；$n$ 为偶数时 $n_1=1$、$n_0=n/2$。合写 $n_0=\lceil n/2\rceil$。
- 叶子只可能出现在最后两层；「叶子都在同一层」推不出满——$n=2^k-2$ 时只在末层缺最右一个位置。

## 实例：第 6 层有 8 个叶子

- 树高 6：第 6 层 8 个全是叶，$n=31+8=39$。
- 树高 7：第 6 层满 32 个，末 8 个是叶（前 24 个有孩子），第 7 层 $23\times2+1=47$，$n=63+47=110$。
- 两解都要；把「8 个叶子」读成「8 个节点」就只剩 $39$。


---
## **Related**：
[[Heap]], [[Segment Tree]], ...
