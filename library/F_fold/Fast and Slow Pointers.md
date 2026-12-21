 ## Definition

两个指针同向、步长不同：`slow` 每轮 1 步，`fast` 每轮 2 步（或 `fast` 先走 k 步）。链表没有下标，用「两个指针的距离/相遇」代替区间。

## 静态建模

- 找中点：`slow` 从 `head` 起，`fast` 从 `head` 起；`fast` 走 2 步，`slow` 走 1 步。
- 倒数第 k 个：`fast` 先从 `head` 走 k 步，`slow` 再从 `head` 起；之后同步走。
- 判环：`slow` 走 1 步，`fast` 走 2 步；有环必相遇。
- 这里的「区间」是两个指针之间的**距离**，不是数组下标 frame；距离用步数写，不用 `[l..r)`。

## 循环不变量

- 找中点：`fast` 走过的步数是 `slow` 的两倍；`fast` 到链尾时，`slow` 在中点。
- 倒数 k：`fast` 与 `slow` 的距离恒为 k；`fast` 到链尾时，`slow` 是倒数第 k 个。
- 判环：`fast` 每轮比 `slow` 多走 1 步，环内距离每轮减 1。

## 终止与收敛

- 找中点：`fast == NULL` 或 `fast->next == NULL`。
- 倒数 k：`fast == NULL`。
- 判环：`fast == NULL`（无环）或 `slow == fast`（有环）。

## 骨架

```c
// 中点（偶数个结点时取后半段起点）
struct Node *slow = head, *fast = head;
while (fast && fast->next) {
    slow = slow->next;
    fast = fast->next->next;
}
return slow;

// 倒数第 k 个
struct Node *slow = head, *fast = head;
for (int i = 0; i < k; i++) fast = fast->next;
while (fast) { slow = slow->next; fast = fast->next; }
return slow;
```

## 判据

题面出现「中点 / 后半段 / 倒数第 k / 是否有环」；链表题优先想快慢，不要先量长。

## 复杂度

$O(n)$ 时间 / $O(1)$ 空间。

## 相关

[[Two Points]] · [[Read-Write Two Pointers]] · [[Length Alignment]] · [[Interleaving Merge]] · [[Reverse]] · [[Linked List]]
