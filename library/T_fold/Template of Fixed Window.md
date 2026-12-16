## Frame

半开 `[l..r)`；固定长度 `p.size()`；窗口左端就是 `l = r - p.size()`（不需要 `+1`）。

## 骨架

### 计数数组版

```cpp
class Solution {
public:
    vector<int> findAnagrams(string s, string p) {
        if (s.size() < p.size()) return {};
        
        vector<int> p_cnt(26, 0); // 目標頻率
        vector<int> s_cnt(26, 0); // 窗口頻率
        vector<int> ans;

        // 1. 初始化：統計 p 的頻率
        for (char c : p) p_cnt[c - 'a']++;

        // 2. 開始滑動窗口：window = [l, r)
        int l = 0, r = 0;
        while (r < (int)s.size()) {
            // 【進窗】：取 s[r]，然後 r++
            s_cnt[s[r++] - 'a']++;

            // 【出窗】：窗口長度超過 p.size()，左指針必須移動
            // 半開 frame：長度 = r - l，位置就是 l 本身
            if (r - l > (int)p.size()) {
                s_cnt[s[l++] - 'a']--;
            }

            // 【結算】：長度已等於 p.size()，比較兩個頻率數組是否完全一致
            // vector 的 == 運算符已經重載過，會比較內容是否相同，複雜度 O(26)
            if (r - l == (int)p.size() && s_cnt == p_cnt) {
                ans.push_back(l);
            }
        }

        return ans;
    }
};
```



### 哈希表 + satisfy 版

```cpp
vector<int> findAnagrams(string s, string p) {
    unordered_map<char, int> target;
    for (char c : p) target[c]++;
    
    unordered_map<char, int> window;
    int satisfy = 0; // 有多少種字符的數量已經完全匹配了
    vector<int> ans;

    int l = 0, r = 0;            // window is [l, r)
    while (r < (int)s.size()) {
        char cur = s[r++];
        if (target.count(cur)) {
            window[cur]++;
            if (window[cur] == target[cur]) satisfy++;
        }

        if (r - l > (int)p.size()) {
            char out = s[l++];
            if (target.count(out)) {
                if (window[out] == target[out]) satisfy--;
                window[out]--;
            }
        }

        // 當滿足條件的字符種類數等於 target 的大小時，說明找到了
        if (r - l == (int)p.size() && satisfy == (int)target.size()) {
            ans.push_back(l);
        }
    }
    return ans;
}

```

---

## Thoughts
[[Bucketing Chars]] -> [[Bucketing with Vector]]

## 所属

[[Sliding Window Algorithm]] · [[Two Points]]
