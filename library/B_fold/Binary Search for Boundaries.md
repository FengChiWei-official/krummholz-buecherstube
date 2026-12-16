## Definition

在有序序列上收缩一个**半开**待查区 `[l..r)`，直到 `l == r`；返回 `l` 作为第一个满足谓词的位置。三种边界见 [[Lower Bound]]、[[Upper Bound]]、[[Equal Bounds]]。

## 静态建模

- 待查区：`[l..r)`（半开），`r = n`。
- 左侧：`[0..l)` 全部不满足谓词；右侧：`[r..n)` 全部满足谓词（或反过来，按谓词定义）。
- 中点：`m = l + (r - l) / 2`（用距离，不用 `(l+r)/2`）。
- 空区间：`l == r`。

## 循环不变量

`[0..l)` 与 `[r..n)` 的性质已经固定；答案若存在，必在 `[l..r)`。

## 终止与收敛

`l == r`（待查区 `[l..l)` 长度为 0）；每轮 `m` 把区间切成两半，长度严格减半，必收敛。

## 骨架（lower_bound 形）

```c
// given: int a[n]; int cur;
int l = 0, r = n;              // [l, r)
while (l < r) {
    int m = l + (r - l) / 2;
    if (a[m] < cur) l = m + 1;  // 跳过不满足的左半
    else            r = m;      // m 可能是答案
}
return l;                       // 第一个 a[l] >= cur
```

## 判据

题面出现「有序」「第一个/最后一个满足」「边界」「插入位置」；要精确值用 [[Equal Bounds]]。

## 相关

[[Binary Search]] · [[Lower Bound]] · [[Upper Bound]] · [[Equal Bounds]] · [[Two Points]] · [[Loop Invariant Principle]]
