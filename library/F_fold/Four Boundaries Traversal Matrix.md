---
aliases:
  - Four Boundaries Traversal Matrix
---

## Frame

二维半开：行 `[top..bottom)`、列 `[left..right)`；四条边分别是 `top` 行、`right-1` 列、`bottom-1` 行、`left` 列；边走完就把它收成新的上界（`top++` / `right--` / `bottom--` / `left++`）。

## qwq
``` cpp
//given
int cols; int rows;

// set up: 四条边都是半开的上界
int left = 0,  right  = cols;   // cols [left, right)
int top  = 0,  bottom = rows;   // rows [top, bottom)

while (left < right && top < bottom) {
	for (int i = left; i < right; i++) {
		// do sth with (top, i)
	}
	top++;
	
	for (int i = top; i < bottom; i++) {
		// do sth with (i, right - 1)
	}
	right--;
	
	// if (top < bottom) {} — you can skip that only when the matrix is square
	if (top < bottom) {
		for (int i = right - 1; i >= left; i--) {
			// do sth with (bottom - 1, i)
		}
		bottom--;
	}
	
	if (left < right) {
		for (int i = bottom - 1; i >= top; i--) {
			// do sth with (i, left)
		}
		left++;
	}
}
```




---
## **Related**：
