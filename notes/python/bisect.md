---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# bisect（二分探索の標準ライブラリ）

`bisect` は **ソート済みリストに対する二分探索** を 1 行で書ける標準ライブラリ。
自分で `while lo < hi` を書くと境界でバグりやすいので、使える場面ではこちらを使う。

二分探索そのものの仕組み・自前で書くときの書き方は [二分探索](../algorithms/binary-search.md) を参照。

## bisect_left と bisect_right

どちらも「`x` をリストに挿入して、ソート順を保てる位置」を返す。違いは **`x` と同じ値があったときに左に入るか右に入るか** だけ。

```python
from bisect import bisect_left, bisect_right

a = [1, 2, 2, 2, 5]
#    0  1  2  3  4   ← インデックス

bisect_left(a, 2)    # → 1   2 以上が初めて現れる位置（同じ値の左端）
bisect_right(a, 2)   # → 4   2 より大きいものが初めて現れる位置（同じ値の右端の次）

bisect_left(a, 3)    # → 4   無い値なら left も right も同じ
bisect_right(a, 3)   # → 4
bisect_left(a, 0)    # → 0   全部より小さい
bisect_left(a, 9)    # → 5   全部より大きい → len(a)
```

覚え方:

| 関数 | 返す位置 | 言い換え |
| --- | --- | --- |
| `bisect_left(a, x)` | `a[i] >= x` となる最初の `i` | `x` **未満** の要素の個数 |
| `bisect_right(a, x)` | `a[i] > x` となる最初の `i` | `x` **以下** の要素の個数 |

- `bisect(a, x)` は `bisect_right` の別名
- 戻り値は `0` 〜 `len(a)`。**`len(a)` が返ることがある**ので、`a[i]` を読む前に範囲チェックする

## よく使う形

### x が含まれるか

```python
def contains(a: list[int], x: int) -> bool:
    i = bisect_left(a, x)
    return i < len(a) and a[i] == x
```

### x の位置（無ければ -1）

```python
def index_of(a: list[int], x: int) -> int:
    i = bisect_left(a, x)
    return i if i < len(a) and a[i] == x else -1
```

### x の個数

```python
bisect_right(a, x) - bisect_left(a, x)
```

### 範囲 [lo, hi] に入る要素の個数

```python
bisect_right(a, hi) - bisect_left(a, lo)
```

### x 以上の最小値 / x 以下の最大値

```python
i = bisect_left(a, x)
ceil = a[i] if i < len(a) else None        # x 以上で最小

j = bisect_right(a, x) - 1
floor = a[j] if j >= 0 else None           # x 以下で最大
```

「x より大きい最小値」なら `bisect_right`、「x 未満の最大値」なら `bisect_left(a, x) - 1`。

## lo / hi で探索範囲を絞る

```python
bisect_left(a, x, lo=2, hi=5)   # a[2:5] の中だけ探す（戻り値は a 全体でのインデックス）
```

- スライス `a[2:5]` を作ると O(n) のコピーが走るので、範囲指定はこちらで

## key= で「何で比べるか」を指定する（Python 3.10+）

```python
pairs = [(1, "a"), (3, "b"), (5, "c")]   # 1 要素目でソート済み

bisect_right(pairs, 3, key=lambda t: t[0])   # → 2
```

- `key` は **リストの要素にだけ** 適用される。`x` には適用されないので、`x` は「key を通した後の値」で渡す（上の例ではタプルではなく `3`）
- 3.9 以前は、キーだけのリスト `keys = [t[0] for t in pairs]` を別に作って探す

### 降順のリスト

`bisect` は昇順前提。降順なら符号を反転させたキーで探す。

```python
d = [9, 7, 5, 3, 1]
bisect_left(d, -5, key=lambda v: -v)   # → 2（5 の位置）
```

## 答えで二分探索（range + key）

`range` もシーケンスなので `bisect` に渡せる。「条件 `ok(x)` が False...False True...True と並ぶとき、最初の True」を探せる。

```python
def ok(x: int) -> bool:
    return x * x >= 50

bisect_left(range(0, 100), True, key=ok)   # → 8（8*8=64 >= 50 となる最小の x）
```

- `False < True` なので、`key` の結果（bool）の並びの中で `True` の挿入位置 = 最初の True
- `range` はリストを作らないので、範囲が 10^9 でもメモリを食わない
- 条件が単調（一度 True になったらずっと True）でないと正しく動かない

## insort — ソート順を保ったまま挿入

```python
from bisect import insort

a = [1, 3, 5]
insort(a, 4)    # a → [1, 3, 4, 5]
```

- 位置を探すのは O(log n) だが、**リストへの挿入が O(n)**。何度も挿入するなら全体で O(n^2) になりうる
- 「追加しながら最小値を取り出す」なら [`heapq`](https://docs.python.org/ja/3/library/heapq.html)、「追加しながら任意の順位を引く」なら `sortedcontainers.SortedList`（LeetCode では使える）を検討

## ハマりどころ

- **ソートされていないリストに使っても エラーにならない**。おかしな値が返るだけ
- 戻り値 `len(a)` を `a[i]` で読んで `IndexError`
- `key=` を使うとき `x` にも key を通した値を渡し忘れる
- `bisect_left` と `bisect_right` の取り違え。「同じ値の左端か、右端の次か」を例 `[1, 2, 2, 2, 5]` で確かめると早い

## 計算量のまとめ

| 操作 | 計算量 |
| --- | --- |
| `bisect_left` / `bisect_right` | O(log n) |
| `insort_left` / `insort_right` | O(n)（探索 O(log n) + 挿入 O(n)） |
| `key=` 付き | O(log n) 回 key を呼ぶ |

## 関連ノート

- [二分探索](../algorithms/binary-search.md) — 仕組みと自前で書くときの境界の扱い
- [ソート](sort.md) — `bisect` の前にソートが必要

## 関連問題

<!-- bisect を使った問題を解いたらここに追記する -->
