## Definition

精确查找：先做一次 [[Lower Bound]] 得到第一个 `>= target` 的位置 `l`；若 `l < n && a[l] == target` 返回 `l`，否则返回 `-1`。

## 静态建模

- 待查区 `[l..r)` 半开，`r = n`；先用 lower_bound 收缩到 `l == r`。
- 找到候选后再做一次相等判断。

## 循环不变量

与 [[Lower Bound]] 相同：`[0..l) < target`，`[r..n) >= target`；`l == r` 后检查 `a[l]`。

## 终止与收敛

`l == r`；检查 `a[l]` 是否等于 `target`。

## 骨架

```c
// given: int a[n]; int target;
int l = 0, r = n;
while (l < r) {
    int m = l + (r - l) / 2;
    if (a[m] < target) l = m + 1;
    else               r = m;
}
return (l < n && a[l] == target) ? l : -1;
```

## 相关

[[Binary Search for Boundaries]] · [[Lower Bound]] · [[Upper Bound]] · [[Two Points]]
