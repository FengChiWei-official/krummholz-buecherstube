---
aliases:
---

## Definition

### 课程1

Loop -> [[Recursive]]
认识[[Unfold|unfold]]， 用seed生成列表
### 课程2

[[Type Class]] [[Enumeration Types|Sum Types]]
字符串处理。word string -> list
树建立： build list = [[Fold|foldr]] insert Leaf list

### 课程3

列表处理：
加index zip， [[List Comprehension|列表生成]]
[[Pattern Matching|模式匹配]]， 这是理解递归的最佳心智模型之一。

### 课程4

[[Whole Meal Programming]]
[[Point-free|point free]]: 省略最后一个参数： 形成一个针对单一数据流的管道。
如果有工序需要用到别的数据可以是这样：

`fun1 = foldr (*) 1 . map ((-) 2) . filter even`
`foldr (*) 1`,`map ((-) 2)`和`filter even`都是[[Partial Application|先输入部分参数]]后产生的单数据流水线。
一般都可以写成:
`f xs = f1 . f2 . f3 $ xs` -> `f = f1 . f2 . f3`
序列形数据的通用思路
1. `[a] -> b`
	1. 生成`[a]`
		1. 通项公式：[[List Comprehension|列表生成器]]， zip， zip3
		2. 递推公式： [[Fold|foldl， foldr]]， iterate
	2. take系列
	3. 这种类型一般用到`map`(`<$>`), `filter`, [[Fold|foldr]]（[[Higher-Order Function]]）

### 课程5

多态理论： 
参数多态 = 泛型
类型变量约束， 要类型有相关类型的函数定义。
往往知道其中几个， 其他的可以免费得到。


## Perspectives

## Distinctions

## Examples

---
## **Related**

[[ToC of CiS 194]]: 目录
[[Haskell Todo]] — Haskell / functional programming 卡簇的 Todo
[[Links of Haskell's Properties]] — Haskell 的性质
