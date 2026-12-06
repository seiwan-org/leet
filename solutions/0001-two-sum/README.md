---
authors: [seiwan]
created: 2026-12-06
updated: 2026-12-06
source: https://leetcode.com/problems/two-sum/
difficulty: Easy
patterns: [hashmap-lookup, two-pointers]
---

# 1. Two Sum

## 問題

<https://leetcode.com/problems/two-sum/>

整数配列 `nums` から、和が `target` になる 2 要素を選び、その**元のインデックス**を返す。解はちょうど 1 つで、同じ要素を 2 回使ってはいけない（同じ値の別要素は使ってよい）。`n ≤ 10^4`。

## 着眼点

- **相方が決まっている。** `x` を見たとき、欲しいのは `target - x` ただ 1 つ。全探索の内側ループは「`target - x` が配列のどこかにあるか」を探しているだけなので、この「探す」を O(1) にすれば O(n) になる → [ハッシュマップで見たものを覚えておく](../../notes/patterns/hashmap-lookup.md)。
- **ソートすれば二ポインタでも解ける。** `nums[l] + nums[r] > target` なら、`nums[r]` は残っている最小の相手と組んでも大きすぎるので捨ててよい（`<` なら `nums[l]` を捨てる）。この「捨ててよい」論証が二ポインタの正しさの核心 → [二ポインタ](../../notes/patterns/two-pointers.md)。
- **制約から計算量を逆算する。** `n ≤ 10^4` で O(n²) は約 5×10^7 回。Python では 1 秒に約 10^7 回が目安なので危ない → [実行時間の目安](../../notes/python/performance-numbers.md)。

## 解法の比較

| 解法 | 時間 | 追加空間 | 一言 |
| --- | --- | --- | --- |
| 全探索 | O(n²) | O(1) | 正しさの基準。`j in range(i + 1, n)` で同じ要素の2回使用を避ける |
| [ソート + 二ポインタ](sort-two-pointers.py) | O(n log n) | O(n) | `(値, インデックス)` の組でソート。Two Sum II・3Sum に発展する |
| [ハッシュマップ](hashmap.py) | O(n) | O(n) | 想定解。空間を使って時間を買う |

## 落とし穴

- **返すのは値ではなく元のインデックス。** `nums.sort()` すると位置が失われる。`sorted((v, i) for i, v in enumerate(nums))` で組にしてソートする → [元のインデックスを保ったままソートする](../../notes/python/sort.md#元のインデックスを保ったままソートする)。
- **同じ値が 2 つあるケース。** `nums = [3, 3]`, `target = 6`。値から後でインデックスを探す（`nums.index(3)` を 2 回）と、両方 `0` が返る。
- **二ポインタのループ条件は `while l < r`。** `l == r` の周回を許すと、同じ要素を 2 回使った和を判定する。解の存在が保証されないとき、`nums = [1, 3, 4]`, `target = 6` で `1+4 < 6 → l++`、`3+4 > 6 → r--`、`l == r == 1` で `3+3 = 6` となり、誤って `(1, 1)` を返す。
- **ハッシュマップは「問い合わせ → 登録」の順。** 逆にすると `nums = [3, 2, 4]`, `target = 6` の `i = 0` で、`3` が自分自身とペアになる。

## 関連

- ノート: [hashmap-lookup](../../notes/patterns/hashmap-lookup.md)・[two-pointers](../../notes/patterns/two-pointers.md)・[dict](../../notes/python/dict.md)・[sort](../../notes/python/sort.md)・[benchmarking](../../notes/python/benchmarking.md)（3 解法を倍々ベンチで比べる）
- 似た問題: [167. Two Sum II - Input Array Is Sorted](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/)（二ポインタがそのまま想定解）・[15. 3Sum](https://leetcode.com/problems/3sum/)（二ポインタの発展形）
- 公式解説: [LeetCode 1. Two Sum — Editorial](https://leetcode.com/problems/two-sum/editorial/)
