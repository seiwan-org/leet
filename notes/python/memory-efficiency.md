---
authors: [seiwan]
created: 2026-11-08
updated: 2026-12-06
---

# メモリ効率（空間計算量と Python のオブジェクトサイズ）

LeetCode で「空間計算量 O(1) で」「Memory Limit Exceeded」と言われたときに見直すポイント。

- 提出結果の `Memory: 18 MB` などの数値の読み方 → [実行時間・メモリの数値の目安](performance-numbers.md)
- 手元でメモリ・時間を測る方法 → [ローカルでベンチを取る](benchmarking.md)

## 空間計算量の数え方

- **入力そのもの**は普通カウントしない。数えるのは自分が追加で確保した分（補助領域）
- **戻り値**もカウントしないのが一般的（問題文に従う）
- **再帰の深さ**はコールスタックとして O(深さ) 使う。見落としやすい
- スライス `nums[1:]`、`sorted()`、`list(...)`、文字列の連結は**コピーを作る**ので O(n)

```python
# O(n) 空間: スライスで毎回コピー（時間も O(n^2) になる）
def total(nums):
    if not nums:
        return 0
    return nums[0] + total(nums[1:])

# O(1) 空間: 変数だけ
def total(nums):
    s = 0
    for x in nums:
        s += x
    return s
```

## Python のオブジェクトは重い

`sys.getsizeof` で見るとこれくらい（64bit CPython 3.13 の実測、単位はバイト）。

| もの | サイズ |
| --- | --- |
| `int`（小さい値） | 28 |
| `float` | 24 |
| `""` / `"a"` | 41 / 42 |
| `[]` | 56（+ 要素 1 個につき参照 8） |
| `()` | 40（+ 要素 1 個につき参照 8） |
| `{}` | 64 |
| `set()` | 216 |
| `range(10**6)` | 48（中身を持たない） |

- `list` は要素への**参照**（8 バイト）を並べているだけで、要素本体は別に確保される
  - `list(range(10**6))` はリスト本体 8MB + int 本体 28MB ≒ **36MB**
- `getsizeof` はコンテナ本体のサイズだけで、中身は含まない
- `-5`〜`256` の int はキャッシュされていて共有される

## 節約テクニック

### 必要な分だけ覚える（DP の配列を変数に）

直前の数個しか参照しないなら、配列全体を持たない。

```python
# O(n): dp 配列
dp = [0] * (n + 1)
dp[1] = 1
for i in range(2, n + 1):
    dp[i] = dp[i - 1] + dp[i - 2]

# O(1): 直前 2 つだけ
a, b = 0, 1
for _ in range(n):
    a, b = b, a + b
```

2 次元 DP も「前の行しか使わない」なら 1 行（または 2 行）に圧縮できる。

### その場で書き換える（in-place）

入力配列を書き換えてよい問題なら、新しい配列を作らずに二ポインタなどで上書きする。
→ [二ポインタ](../patterns/two-pointers.md)

```python
nums.sort()          # その場（sorted(nums) はコピー）
nums.reverse()       # その場（nums[::-1] はコピー）
nums[:] = new_items  # 同じリストオブジェクトの中身を差し替え
```

### ジェネレータ・`range` で遅延評価

全部をリストに溜めず、1 個ずつ作って捨てる。

```python
sum([x * x for x in nums])   # 一度リストを作る: O(n)
sum(x * x for x in nums)     # ジェネレータ: O(1)

any(x < 0 for x in nums)     # 見つかった時点で止まる
```

### 文字列は `join` で組み立てる

`str` は不変なので `s += c` を繰り返すと（最適化が効かない場合）毎回コピーが走る。

```python
parts = []
for c in chars:
    parts.append(c)
s = "".join(parts)
```

### 大量の数値なら `array` / `bytearray`

型が決まっているなら、参照ではなく値をそのまま詰めて持てる。

```python
import array
a = array.array("i", [0] * 1000)  # 約 4KB（list なら参照だけで 8KB）
seen = bytearray(10**6)            # フラグ配列。1 要素 1 バイト（約 1MB）
```

### 再帰を反復に

再帰の深さが n になるなら O(n) のスタックを使う（Python は既定で約 1000 段で `RecursionError`）。
明示的なスタックやループに書き換えると、メモリも上限も自分で管理できる。
→ [スタック](stack.md)

## ハマりどころ

```python
grid = [[0] * 3] * 2   # 同じ行リストを 2 回参照しているだけ
grid[0][0] = 1
print(grid)            # [[1, 0, 0], [1, 0, 0]]  ← 両方変わる

grid = [[0] * 3 for _ in range(2)]  # 行ごとに別のリストを作る
```

- `[0] * n` は int が不変なので問題なし。`[[]] * n` や `[[0] * m] * n` のように**可変オブジェクトを掛け算で複製**すると共有される
- メモリを減らすために参照を共有するのはアリだが、書き換えるなら別物にする

## 時間とのトレードオフ

メモリを使えば速くなる場面は多い（ハッシュマップで O(n^2) → O(n) など）。
LeetCode では基本は時間優先でよく、「空間 O(1) で」と指定されたときや MLE が出たときに上のテクニックを検討する。

## 関連問題

- [0001 Two Sum](../../solutions/0001-two-sum/README.md) — ハッシュマップで O(n) 空間を使って時間を O(n) に。ソート + 二ポインタなら追加の辞書は不要
- [0004 Median of Two Sorted Arrays](https://leetcode.com/problems/median-of-two-sorted-arrays/) — 2 つを結合したリストを作ると O(m+n) 空間。二分探索なら O(1)
- [nc Buy and Sell Crypto](https://neetcode.io/problems/buy-and-sell-crypto) — 「これまでの最安値」を変数 1 つで持てば O(1) 空間
- [nc Validate Parentheses](https://neetcode.io/problems/validate-parentheses) — スタックで O(n) 空間が必要な例
