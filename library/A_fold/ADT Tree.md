---
aliases:
  - Tree
---

## Definition

A special kind of [[ADT Graph|Graph]].

## 计数母式

$n$ 个结点、$m$ 条边、度为 $i$ 的结点 $n_i$ 个：

$$n=m+1,\qquad n=\sum_{i\ge1} n_i,\qquad m=\sum_{i\ge1} i\,n_i
\;\Longrightarrow\;
\sum_{i\ge1}(i-1)\,n_i=n_0-1$$

- 二叉树：$n_0=n_2+1$。
- 最大度为 4 的树：$n_0=n_2+2n_3+3n_4+1$。
- 「度为 4 的树」取到最大度，必有度 4 结点；「4 叉树」只是上限，可以没有。
- 每条边都是割边：删 $k$ 条边得 $k+1$ 棵树。



---
## **Related**

[[Binary Tree]]

[[Links of Properties of Trees]]

[[Edgings Point of Trees]]

