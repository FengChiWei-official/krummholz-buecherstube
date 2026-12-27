---
source: CiS 194 Gemini
aliases:
---

## Text

你贴出的这份提纲正是计算机教育史上非常著名的 **宾夕法尼亚大学（UPenn）CIS 194：Haskell 导论（2013年春季版）**，主讲人是知名 Haskell 开发者 Brent Yorgey。直到今天，这份大纲依然被公认为**全世界最好的 Haskell 及函数式编程入门课程之一**（在经典的 *learnhaskell* 学习路线中被列为首选推荐）。

以下从**课程结构、核心教学法、作业设计、时间节奏**以及**现代学习注意事项**五个维度，为你深度剖析这份提纲的精妙之处。

---

### 一、 整体课程脉络：四个清晰的演进阶段

这门为期 12 周的课程没有采用传统编程语言“变量 -> 循环 -> 类 -> 输入输出”的教法，而是精心设计了一条**“纯函数式思维 -> 抽象代数 -> 副作用与上下文”**的爬坡曲线：

| 阶段 | 周次 | 核心主题 | 教学目标 |
| :--- | :--- | :--- | :--- |
| **第一阶段：思维重塑** | Week 1 - 3 | 基础语法、代数数据类型 (ADT)、递归与多态 | 彻底忘掉命令式循环与可变状态，建立“数据驱动”和“递归”的直觉。 |
| **第二阶段：高阶抽象** | Week 4 - 6 | 高阶函数、类型类 (Type Classes)、惰性求值 | 掌握 Haskell 最具特色的三大武器：函数组合、特设多态与无限流/延迟计算。 |
| **第三阶段：代数与边界** | Week 7 - 8 | 折叠与幺半群 (Folds & Monoids)、IO | 用代数结构简化数据结构设计；并在第 8 周才首次正式打破纯度、引入 IO。 |
| **第四阶段：效果三部曲** | Week 9 - 12 | Functor → Applicative → Monad | 循序渐进地攻克 Haskell 最著名也最容易劝退初学者的“单子”家族。 |

---

### 二、 逐周核心内容与实战作业解析

这份大纲的灵魂在于**每一周的作业（Homework）都不是枯燥的语法练习，而是微型的真实工程/算法项目**：

1. **Week 1：Haskell 初探**
   * **内容**：基础类型、模式匹配、列表与递归。
   * **经典设计**：通常包含银行卡号校验（Luhn 算法）和汉诺塔问题，强制用递归和列表拆解来替代 `for` 循环。
2. **Week 2：代数数据类型 (ADT)**
   * **作业文件**：`Log.hs`, `error.log`, `sample.log`。
   * **解析**：用自定义 ADT 建模日志类型（Info/Warning/Error），并手写一棵二叉搜索树（`MessageTree`）来解析和排序日志文件。让初学者立刻体会到 ADT 在**领域建模（Domain Modeling）**上的强大表现力。
3. **Week 3：递归模式、多态与 Prelude**
   * **解析**：不教你手写千篇一律的递归，而是提炼出 `map`、`filter`、`fold` 等通用模式，引入参数多态，并探讨全函数（Total functions）与偏函数（Partial functions）的安全性差异。
4. **Week 4：高阶编程与类型推导**
   * **解析**：引入“整体式编程（Wholemeal Programming）”思想——把数据处理看作管道组合，而不是对单个索引的修改；同时练习柯里化、Point-free 风格以及如何通过折叠（Fold）构造平衡二叉树。
5. **Week 5：深入多态与类型类 (Type Classes)**
   * **作业文件**：`ExprT.hs`, `Parser.hs`, `StackVM.hs`。
   * **解析**：这是全课程的第一个小高潮。学生需要定义算术表达式的 AST（`ExprT`），实现一个求值器，并借助类型类将其编译并运行在一个虚拟的栈式虚拟机（`StackVM`）上——实际上是在做**微型编译器后端与 DSL 设计**。
6. **Week 6：惰性求值 (Lazy Evaluation)**
   * **解析**：深入理解 Thunk、非严格求值带来的“关注点分离”，以及如何利用无限列表（Stream）和惰性特性优雅地实现动态规划与斐波那契/矩阵运算。
7. **Week 7：折叠与幺半群 (Folds and Monoids)**
   * **作业文件**：`Editor.hs`, `Buffer.hs`, `Sized.hs`, `StringBuffer.hs`, `carol.txt`。
   * **解析**：**极其惊艳的工程实践**。学生要用 `Monoid`（幺半群）实现一种带缓存标注的平衡树数据结构（JoinList，类似 Rope），用于支撑一个文本编辑器缓冲区（支持行数统计、Scrabble 计分等）。让抽象的数学概念（Monoid）直接服务于 $O(\log N)$ 的高效数据结构。
8. **Week 8：IO（输入输出）**
   * **作业文件**：`Employee.hs`, `company.txt`。
   * **解析**：**直到第 8 周才教 IO！** 作业先用纯函数解决“公司聚会最大欢乐值”的树形动态规划问题，最后只用极少量的 `IO` 代码读取 `company.txt` 并打印结果，直观展示 Haskell 推崇的**“纯核心 + 薄 IO 外壳（Functional Core, Imperative Shell）”**架构。
9. **Week 9：函子 (Functors)**
   * **亮点**：这一周特意安排了 **`due never (no HW this week)`**，承上启下，在进入最后的高难概念前让学生喘一口气、消化概念。
10. **Week 10 - 11：应用函子 (Applicative Functors Part 1 & 2)**
    * **作业文件**：`AParser.hs`, `SExpr.hs`。
    * **解析**：整整花两周时间讲 `Applicative`！学生从零手写一个解析器组合子库（Parser Combinators），并在第 11 周用它解析 S-表达式（Lisp 语法基础）。通过做 Parser，学生能直观感受到 Applicative 是如何处理“多个独立上下文的组合”的。
11. **Week 12：单子 (Monads)**
    * **作业文件**：`Risk.hs`。
    * **解析**：在彻底理解了 `Functor` 和 `Applicative` 之后，`Monad` 水到渠成地作为“后一步计算依赖前一步结果”的接口出现。作业是用随机单子（Rand Monad）为经典桌游《Risk》编写蒙特卡洛战斗模拟器，充满趣味性。

---

### 三、 这份提纲的四大教学智慧

1. **刻意延迟 `IO` 的引入（Delayed IO）**
   很多教材第一课就教 `do` 语法和 `getLine/putStrLn`，结果导致学生一上来就用 `do` 块写出带缩进的“伪 C 语言”。CIS 194 硬生生把 `IO` 推迟到第 8 周，逼迫学生在纯函数世界里待够两个月，彻底养成不可变思维。
2. **用 `Functor -> Applicative -> Monad` 取代“直接讲 Monad”**
   传统教程最失败的地方就是直接硬塞 Monad，甚至搬出“自函子范畴上的幺半群”这种范畴论黑话。Brent Yorgey 用了 4 周时间铺垫这个阶梯，尤其是用两周的 Parser Combinator 实战把 `Applicative` 讲透，使得第 12 周的 `Monad` 显得极其自然且平易近人。
3. **强调代码风格（Style Guidelines）与文学编程（`.lhs`）**
   大纲第一句就强调：*"All homework assignments should emerge creatively from the Style guidelines."* 课程讲义全部采用 Literate Haskell（`.lhs`）编写，文档即代码，极为重视函数式编程的简洁美感与命名规范，而非仅仅“跑通就行”。
4. **极具人性化的节奏控制**
   仔细看日期，Week 7 讲课是 `25 February`，但作业截止是两周后的 `11 March`（中间是宾大的春假 Spring Break）；紧接着 Week 9 又设置了无作业周。这种“高强度爬坡 -> 缓冲消化 -> 攻克压轴难点”的节奏非常科学。

---

### 四、 如果你现在（2026年）按这份提纲自学，需要注意什么？

由于这份经典大纲诞生于 **2013 年**，十多年来 GHC 编译器和 Haskell 标准库发生过几次重要演进，照着做作业时会遇到以下几个小“坑”：

1. **AMP 提案与 `Semigroup` 变更（最常见编译报错）**
   * **背景**：2013 年时，`Applicative` 还不是 `Monad` 的父类（GHC 7.10 引入），`Semigroup` 也还不是 `Monoid` 的父类（GHC 8.4 引入）。
   * **应对**：在 Week 7 实现 `Monoid` 实例时，现代 GHC 会报错要求你先实现 `Semigroup`（实现 `(<>)`）；在 Week 12 实现 `Monad` 时，现代 GHC 会要求你先实现对应的 `Functor` 和 `Applicative` 实例。了解这一点就能轻松解决编译报错。
2. **环境与工具链过时**
   * 当年的课程指南使用的是老旧的全局 `ghc`/`cabal` 安装方式，早已不适用于现代环境。
   * **建议**：现在学习建议使用 **GHCup** 安装最新版 GHC + Cabal/Stack，搭配 VS Code 的 **Haskell Language Server (HLS)** 插件来进行交互式类型提示与调试。
3. **进阶知识的留白**
   * 这是一门 12 周的**入门半学分课**（Half-credit course），因此大纲止步于基础 Monad，没有覆盖 **Monad Transformers（单子变换器）、并发编程（STM）、Lens 光学透镜、GADT 以及类型级编程** 等中高级主题（部分内容在后续的案例研究或期末项目中涉及）。学完这 12 周后，可以无缝衔接 *Haskell Programming from First Principles* 或 UPenn 2015 年版（Richard Eisenberg 主讲）的进阶内容。

**总结**：这是一份几乎没有废话、直击函数式编程本质的黄金提纲。只要老老实实把每份 `.lhs` 讲义读完、把 11 份作业（特别是 HW2、HW5、HW7、HW10-12）独立敲完，你对 Haskell 和静态类型函数式编程的理解就能超过绝大多数浅尝辄止的初学者。

---

## Thoughts

## **Related**

[[Inner Links of CiS 194 Haskell]]
