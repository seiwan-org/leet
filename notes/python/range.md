---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# range（整数の連続をつくる）

`range` は **等間隔の整数の並び** を表すオブジェクト。`for` ループのインデックスを回すときに一番よく使う。
リストを作るわけではなく「start / stop / step だけ覚えている」ので、`range(10**9)` でもメモリをほぼ使わない。

## 基本の 3 つの形

```python
range(stop)              # 0, 1, ..., stop-1
range(start, stop)       # start, start+1, ..., stop-1
range(start, stop, step) # start, start+step, ... （stop の手前まで）

list(range(5))           # [0, 1, 2, 3, 4]
list(range(2, 5))        # [2, 3, 4]
list(range(0, 10, 3))    # [0, 3, 6, 9]
```

- **stop は含まない**（半開区間 `[start, stop)`）。スライス `a[start:stop]` と同じ考え方
- 要素数は `stop - start`（step=1 のとき）。`range(n)` はちょうど n 回回る
- 引数は整数だけ。`range(0, 1, 0.1)` は `TypeError`
- `start >= stop`（step が正のとき）なら空。エラーにはならず、ループが 1 回も回らない

## 逆順に回す

```python
list(range(4, -1, -1))   # [4, 3, 2, 1, 0]   n-1 から 0 まで
list(reversed(range(5))) # [4, 3, 2, 1, 0]   同じ結果。読みやすい
```

- 負の step では **stop は「その手前で止まる」値**。0 まで含めたいなら stop は `-1`
- `range(n - 1, -1, -1)` と `reversed(range(n))` はどちらも O(1) で作れる。迷ったら `reversed` の方が読み間違えにくい

## LeetCode でよく使う形

### 配列のインデックスで回す

```python
for i in range(len(nums)):
    ...
```

インデックスと値の両方が欲しいなら `enumerate` の方が Python らしい。

```python
for i, x in enumerate(nums):
    ...
```

`range(len(...))` が自然なのは、`nums[i]` を書き換える / `nums[i + 1]` など隣を見る / 2 つの配列を同じ添字で見る、といった場面。

### 隣どうしを比べる（i と i+1）

```python
for i in range(len(nums) - 1):      # 最後の要素は相手がいないので 1 つ手前まで
    if nums[i] > nums[i + 1]:
        ...

for i in range(1, len(nums)):       # 1 から始めて i-1 と比べる書き方もある
    if nums[i - 1] > nums[i]:
        ...
```

`zip(nums, nums[1:])` でも書けるが、スライスで O(n) のコピーができる。Python 3.10+ なら `itertools.pairwise(nums)` が便利。

### 二重ループで全ペア（i < j）

```python
n = len(nums)
for i in range(n):
    for j in range(i + 1, n):       # j は i の次から → 同じペアを 2 回見ない、自分自身と組まない
        ...
```

- 回数は n(n-1)/2 で O(n^2)。n が 10^4 を超えるとだいたい TLE なので、ハッシュマップや二ポインタを検討する

### 長さ k の窓（スライディングウィンドウ）

```python
for i in range(len(nums) - k + 1):  # 窓の左端。最後の窓は [n-k, n)
    window = nums[i:i + k]
```

`- k + 1` を忘れると、末尾で窓がはみ出す（スライスなら黙って短くなり、添字アクセスなら `IndexError`）。

### 1 から n まで

```python
for x in range(1, n + 1):           # n を含めたいので stop は n+1
    ...
```

### 回数だけ回す

```python
for _ in range(k):                  # 変数を使わないときは _ にする
    ...
```

### 2 次元グリッドの全マス

```python
rows, cols = len(grid), len(grid[0])
for r in range(rows):
    for c in range(cols):
        grid[r][c]
```

### 2 次元リストを作る

```python
dp = [[0] * cols for _ in range(rows)]   # OK: 行ごとに別のリスト
dp = [[0] * cols] * rows                 # NG: 全行が同じリストを指す
```

## range はシーケンスとして使える

`range` は `list` と同じように扱える操作が多く、しかもリストを作らないぶん速くて省メモリ。

```python
r = range(0, 100, 5)

len(r)        # 20
r[3]          # 15
r[-1]         # 95
r[2:5]        # range(10, 25, 5)   スライスも range のまま
50 in r       # True   O(1) で判定（整数のとき）
51 in r       # False
r.index(30)   # 6
```

- `x in range(...)` は整数なら計算で判定するので O(1)。`lo <= x < hi` と同じ意味で書ける
- `bisect` にも渡せる → [bisect の「答えで二分探索」](bisect.md#答えで二分探索rangekey)

## リストが欲しいとき

```python
list(range(5))          # [0, 1, 2, 3, 4]
[*range(5)]             # 同じ
[i * i for i in range(5)]  # [0, 1, 4, 9, 16]
```

`range` のままでは要素を書き換えられない（イミュータブル）。書き換えたいならリストにする。

## ループ中に範囲は変わらない

```python
nums = [1, 2, 3]
for i in range(len(nums)):   # range(3) はこの時点で確定
    nums.append(0)           # nums が伸びてもループは 3 回で終わる
```

- `range` は作った瞬間の値で固定される。ループ中に長さが変わる処理（要素の削除など）は `while` で書く方が安全
- ループ変数 `i` をループ内で書き換えても、次の周回では range の次の値に戻る（C の `for` とは違う）。添字を自分で飛ばしたいなら `while`

```python
i = 0
while i < len(nums):
    if 条件:
        i += 2               # 自由に進められる
    else:
        i += 1
```

## ハマりどころ

- **stop を含めたつもり**でひとつ足りない（off-by-one）。「1 から n まで」は `range(1, n + 1)`
- 逆順で `range(n - 1, 0, -1)` と書いて **0 が抜ける**。0 まで欲しいなら stop は `-1`
- `range(len(nums) - 1)` を空配列で使うと `range(-1)` → 空なのでエラーにはならない（大抵は好都合だが、意図を確認する）
- `for i in range(len(nums))` の中で `nums` を削除して `IndexError`
- ループ変数を書き換えても次の周回に影響しない

## 計算量のまとめ

| 操作 | 計算量 |
| --- | --- |
| `range(...)` を作る | O(1) |
| `for` で全部回す | O(要素数) |
| `len(r)` / `r[i]` / `r[a:b]` | O(1) |
| `x in r`（整数） | O(1) |
| `list(r)` | O(要素数)（メモリも同じだけ使う） |

## 関連ノート

- [bisect](bisect.md) — `range` を渡して答えで二分探索
- [二ポインタ](../patterns/two-pointers.md) — 二重ループ O(n^2) を O(n) にする典型
- [メモリ効率](memory-efficiency.md) — `range` / ジェネレータでリストを作らない

## 関連問題

<!-- range の使い方が要になった問題を解いたらここに追記する -->
