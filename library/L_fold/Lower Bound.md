## Definition

第一个 `a[i] >= cur` 的下标；不存在时返回 `n`。半开 `[l..r)`，`r = n`。

## 静态建模

- `[0..l)`：`< cur`；`[r..n)`：`>= cur`；`[l..r)` 未知。
- `m = l + (r - l) / 2`。
- 空区间：`l == r`。

## 循环不变量

`[0..l)` 全部 `< cur`，`[r..n)` 全部 `>= cur`；答案在 `[l..r)`。

## 终止与收敛

`l == r`；返回 `l`。

## 骨架

```c
// given: int a[n]; int cur;
int l = 0, r = n;
while (l < r) {
    int m = l + (r - l) / 2;
    if (a[m] < cur) l = m + 1;
    else            r = m;
}
return l;
```

## 相关

[[Binary Search for Boundaries]] · [[Upper Bound]] · [[Equal Bounds]] · [[Two Points]]
