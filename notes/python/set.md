---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# set（集合）

`set` は **重複しない要素の集まり** 。順序は持たない。
中身はハッシュテーブルなので、**`x in s` が平均 O(1)** で済むのが最大の武器。

「すでに見たか」「重複があるか」「両方に含まれるものは」といった問題で使う。

## 作り方

```python
s = {1, 2, 3}             # リテラル
s = set([1, 2, 2, 3])     # イテラブルから → {1, 2, 3}（重複が消える）
s = set("hello")          # → {'h', 'e', 'l', 'o'}
s = set()                 # 空集合
s = {x % 3 for x in range(10)}   # 内包表記 → {0, 1, 2}
```

- **`{}` は空の dict** であって空の set ではない。空集合は必ず `set()`
- イテラブルから作るのは O(n)

## 追加・削除・判定

```python
s = {1, 2, 3}

s.add(4)          # 追加（すでにあれば何もしない）   O(1)
s.remove(2)       # 削除。無いと KeyError            O(1)
s.discard(9)      # 削除。無くてもエラーにならない    O(1)
x = s.pop()       # 任意の 1 要素を取り出す（どれが出るかは決まっていない）
s.clear()         # 全部消す

3 in s            # 含まれるか   平均 O(1)
3 not in s
len(s)            # 要素数
```

- `remove` と `discard` の違いは「無いときにエラーになるか」だけ。迷ったら `discard`
- `pop()` は「最小値を取り出す」**ではない**。最小値が欲しいなら `heapq` か `min(s)`（O(n)）

### list の `in` との違い

```python
nums = list(range(10**5))
s = set(nums)

99999 in nums     # O(n)  先頭から順に探す
99999 in s        # O(1)  ハッシュで一発
```

ループの中で `in` を何度も使うなら、**先に set にしておく**だけで O(n^2) → O(n) になる。

## 集合演算

```python
a = {1, 2, 3, 4}
b = {3, 4, 5}

a | b     # 和集合     {1, 2, 3, 4, 5}    a.union(b)
a & b     # 積集合     {3, 4}             a.intersection(b)
a - b     # 差集合     {1, 2}             a.difference(b)
a ^ b     # 対称差     {1, 2, 5}          a.symmetric_difference(b)

a <= b    # a が b の部分集合か            a.issubset(b)
a >= b    # a が b を含むか                a.issuperset(b)
a.isdisjoint(b)   # 共通要素が無いか
```

- 演算子版は **両方とも set** でないといけない。メソッド版は引数に list などのイテラブルも渡せる（`a.union([5, 6])`）
- `a |= b`、`a &= b`、`a -= b` で `a` をその場で更新できる（`a.update(b)` なども同じ）
- 積集合 `a & b` は小さい方を基準に回るので O(min(len(a), len(b)))

## 入れられるもの（ハッシュ可能なものだけ）

```python
s = set()
s.add(1)           # OK
s.add("abc")       # OK
s.add((1, 2))      # OK タプルは入る
s.add([1, 2])      # TypeError: unhashable type: 'list'
s.add({1, 2})      # TypeError: unhashable type: 'set'
```

- list・set・dict は中身が変わるので入れられない。**座標などはタプルにして入れる**（グリッドの訪問済み管理でよく使う）
- set を set に入れたい・dict のキーにしたいときは `frozenset`（変更できない set）を使う

```python
visited = set()
visited.add((r, c))          # グリッドの訪問済み

seen = {frozenset({1, 2})}   # 順序を無視した組を覚えておく
frozenset({2, 1}) in seen    # → True
```

## よく使う形

### 重複があるか

```python
def has_duplicate(nums: list[int]) -> bool:
    return len(set(nums)) != len(nums)
```

途中で見つけたら打ち切りたいなら、見たものを覚えながら回す:

```python
seen = set()
for x in nums:
    if x in seen:
        return True
    seen.add(x)
return False
```

### 重複を除く（順序を保ちたいとき）

```python
list(set(nums))              # 順序は保証されない
list(dict.fromkeys(nums))    # 最初に出てきた順を保って重複除去
sorted(set(nums))            # ソートして重複除去
```

### 2 つの配列の共通要素

```python
list(set(nums1) & set(nums2))
```

### 連続する数の始まりを探す

```python
s = set(nums)
for x in s:
    if x - 1 not in s:   # x が連続列の先頭
        ...
```

## 順序について

- set は **順序を持たない**。`for x in s` の順番に依存したコードを書かない
- 小さい整数だと昇順に見えることがあるが、たまたま。並べたいなら `sorted(s)`
- 順序を保ったまま「含まれるか」を O(1) で知りたいなら `dict`（キーだけ使う）

## dict・Counter との使い分け

| やりたいこと | 使うもの |
| --- | --- |
| あるか無いかだけ知りたい | `set` |
| 値に紐づく情報（インデックスなど）も覚えたい | `dict` |
| 何回出てきたか知りたい | [`Counter`](counter.md) |

## 計算量まとめ

| 操作 | 平均 |
| --- | --- |
| `set(iterable)` | O(n) |
| `add` / `remove` / `discard` / `in` | O(1) |
| `a \| b` | O(len(a) + len(b)) |
| `a & b` | O(min(len(a), len(b))) |
| `a - b` | O(len(a)) |
| `a <= b` | O(len(a)) |

- 最悪ケース（ハッシュ衝突だらけ）は O(n) だが、LeetCode では平均で考えてよい
- 空間は O(要素数)。空の `set()` でも 216 バイトあり重い（[メモリ効率](memory-efficiency.md)）

## 関連ノート

- [「見たものを覚えておく」ハッシュマップ](../patterns/hashmap-lookup.md) — 「あるかどうか」だけなら dict の代わりに set
- [Counter](counter.md) — 個数まで知りたいとき

## 関連問題

<!-- set を使った問題を解いたらここに追記する -->
