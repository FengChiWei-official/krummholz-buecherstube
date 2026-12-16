## Frame

结点编号 **1-based**：`visited(n + 1)`，下标 0 空置不用（图上没有下标 frame，只有编号基准）。`visited` 在**入队时**置位——`push` 与置位可以分两行，但必须同一分支内成对，否则同一点会被重复入队。

## 骨架

``` C++
void BFS(vector<vector<int>> & graph, int n, int start) {
	
	// init states
	// visited uses 1-based index!!!
	vector<int> visited(n+1, 0); 
	
	// queue for level
	queue<int> q; // queue<int> q(); are declaration for a function void -> queue
	
	// on event push, visited should be change.
	q.push(start);
	visited[start] = 1;
	
	while (!q.empty()) {
		auto current_node = q.front();
		// Do Not Forget to POP!
		q.pop();
		
		for (int neb : graph[current_node]) {
			if (!visited[neb]) {
				q.push(neb);
				visited[neb] = 1;
			}
		}
		
		
	}
	
}

```

---

## Thoughts