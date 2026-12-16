---
aliases:
---

## Definition

``` c

struct ListNode* reverseList(struct ListNode* head) {
    struct ListNode* prev = NULL;
    struct ListNode* curr = head;
    
    while (curr != NULL) {
        struct ListNode* next = curr->next; // 1. 暂存下一个节点
        curr->next = prev;                  // 2. 反转指针
        prev = curr;                        // 3. prev 往前走
        curr = next;                        // 4. curr 往前走
    }
    
    return prev; // 循环结束时 curr == NULL，prev 即新头节点
}

```

## Frame

无下标 frame：`prev` 是已逆置段的头，`curr` 是未逆置段的头，两者之间的边已全部反向。初值 `prev = NULL, curr = head`；终止 `curr == NULL`（未逆置段为空），**结论在 `prev`**。

循环体里最深一次解引用是 `curr->next`，所以条件只要一层 `curr != NULL`；这也是它比 `while (curr->next)` 少一次特判的原因。

## 不变量

每轮开始：`prev` 及之前是已逆置段，`curr` 及之后保持原序且未动。

第 1 步「暂存 `next`」守的就是后半段的完整性 —— 第 2 步一旦把 `curr->next` 改指 `prev`，不先存旧目标就再也找不到后半条链，见 [[Linked List]] §基本规范。

## 边界

- 空表：`head == NULL`，循环不进入，返回 `NULL`（`prev` 的初值就是答案）。
- 单结点：一轮后 `curr` 变 `NULL`，`prev` 是该结点，其 `next` 已被置 `NULL`。
- 不要用「头结点」变体：本模板无 `dummy`，第一个真实结点就是 `head`；要统一删除/插入形状才引入 [[Dummy Head Node]]。

## 所属

[[Reverse]] · [[Linked List]]

## 相关

[[Loop Invariant Principle]] — 不变量就是「已逆置段 / 未逆置段」的切分
[[Links of Loop Termination]] — 终止 `curr == NULL` 与「结论在 `prev`」是那张卡的两条判据
[[Template of Reverse]] — 同一动作的数组形态：值交换 ↔ 指针改向
