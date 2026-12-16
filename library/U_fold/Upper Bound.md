## Definition

第一个 `a[i] > target` 的下标；不存在时返回 `n`。半开 `[l..r)`，`r = n`。

## 静态建模

- `[0..l)`：`<= target`；`[r..n)`：`> target`；`[l..r)` 未知。
- `m = l + (r - l) / 2`。

## 循环不变量

`[0..l)` 全部 `<= target`，`[r..n)` 全部 `> target`；答案在 `[l..r)`。

## 终止与收敛

`l == r`；返回 `l`。

## Templates

```cpp

// given
vector<int> nums;
int target;

//
int l = 0, r = nums.size();
while(l<r) {
	int m = l + (r-l)/2; // Attention! Out of Limit
	// int vm = nums[m]; no need, just one time.
	
	// get rid of this switch
	// nums[m], not m.
	// `<=` means if target is `5` and nums is 1 3 5 5 5 7, got 1 2 5 5 5 (7)
	if (nums[m] <= target) l = m+1; 
	// r is not include in this situation.
	// however, the end case is left meeting right, breaking the rule.
	// this situasion makes r become a possible solution.
	else r = m; 
}

return l;
```

## 相关

[[Binary Search for Boundaries]] · [[Lower Bound]] · [[Equal Bounds]] · [[Two Points]]
