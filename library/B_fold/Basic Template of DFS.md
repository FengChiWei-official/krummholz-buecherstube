---
aliases:
---

## Definition

``` c

子树返回信息/前驱信息 dfs(父节点下发信息: 本节点索引) 
{

	// 不动点
	if (没有更小节点) {
		return 幺元；
	}
	
	if (其他熔断机制（bst用）) {
		return；
	}
	
	
	vl = dfs(l);
	vr = dfs(r);
	// 这里交换两个子树，调结构
	root -> v = f(vl, vr, root-> v);
	
	return 信息；
}

```


---
## **Related**

[[Links of Tree Traversal]]: Template of DFS traversal
