## Definition

``` C

// reverse

/*
int list[n];
*/

int l, r; int swap;
l = 0; r = n; // [l, r) 半开：r 是长度

// loop constant: r - l > 1;
// range is [l, r)
while (r - l > 1) {
	swap = list[l];
	list[l]= list[r - 1];
	list[r - 1]= swap;
	l++; r--; // don't forget!!!
}


```

## Frame

半开 `[l..r)`；`r = n`（上界直接是长度，不需要 `n - 1`）；空区间 `l == r`；步进先交换 `a[l]` 与 `a[r-1]`，再 `l++, r--`。

## 所属

[[Left and Right Pointers]] · [[Two Points]]

## Perspectives

## Distinctions

## Examples

---
## **Related**

[[Loop Invariant Principle]]
[[Left and Right Pointers]]
[[Two Points]]
[[Template of Linked List Reverse]] — 同一动作的链表形态：指针改向而非值交换
