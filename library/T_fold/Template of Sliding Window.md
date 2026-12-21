## Frame

半开 `[l..r)`；`r` 是窗口右端（不含）；长度 `r - l`；未入窗 `[r..n)`。

## 骨架

``` cpp

class Solution {

public:
	int longestSubarray(vector<int>& nums, int limit) {
		int l = 0, r = 0;        // window is [l, r)
		// window's state
		deque<int> qM;
		deque<int> qm;
		// answer
		int ans = 0;
		while (r < (int)nums.size()) {
		
			// 1. right expand: take nums[r], then r++
			// // update state1 Max queue
			while (!qM.empty() && nums[qM.back()] <= nums[r]) {
				qM.pop_back();
			}
			qM.push_back(r);
			
			
			// // update state1 Max queue
			while (!qm.empty() && nums[qm.back()] >= nums[r]) {
				qm.pop_back();
			}
			qm.push_back(r);
			
			r++;     // now window is [l, r)
			
			// 3. left shrinking
			while (
				!qM.empty() && !qm.empty() && 
				nums[qM.front()] - nums[qm.front()] > limit
			) {
			
				if (qM.front() == l) qM.pop_front();
				if (qm.front() == l) qm.pop_front();
				l++;
			
			}

			// update answer
			// window size is **r - l** (half-open), no +1
			
			ans = max(ans, r - l);
			
			}
		return ans;
	}
};

```

---

## Thoughts

## 所属

[[Sliding Window Algorithm]] · [[Two Points]]
