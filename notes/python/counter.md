---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# Counter（要素の個数を数える）

`collections.Counter` は **「要素 → 出現回数」を数える dict** 。
`dict` のサブクラスなので、dict と同じように `c[key]` で読み書きできる。

「何が何回出てきたか」が知りたい問題（アナグラム判定、最頻値、重複チェック）で、数える処理を 1 行で書ける。

## 作り方

```python
from collections import Counter

Counter("banana")              # Counter({'a': 3, 'n': 2, 'b': 1})
Counter([1, 2, 2, 3, 3, 3])    # Counter({3: 3, 2: 2, 1: 1})
Counter(["a", "b", "a"])       # Counter({'a': 2, 'b': 1})
Counter()                      # 空。あとから数える
Counter({"a": 2, "b": 1})      # dict から
```

- 文字列・リストなど**イテラブルなら何でも**渡せる。作るのは O(n)

## 読み書き

```python
c = Counter("banana")

c["a"]          # → 3
c["z"]          # → 0   ← 無いキーでも KeyError にならない（ここが dict と違う）
"z" in c        # → False（c["z"] を読んでもキーは追加されない）

len(c)          # 種類の数（キーの数）→ 3
c.total()       # 個数の合計 → 6（Python 3.10+。それ以前は sum(c.values())）

c["z"] += 1     # 無いキーにもいきなり += できる（0 から始まる）
c["a"] -= 1     # 減らす → 2
```

自分で数えるのと比べると:

```python
# dict で数える
count = {}
for x in nums:
    count[x] = count.get(x, 0) + 1

# Counter なら
count = Counter(nums)
```

## 0 以下になったキーに注意

`-=` で 0 になってもキーは**消えない**。`len(c)` や `in` で「残っている種類」を見たいときは自分で消す。

```python
c = Counter("aab")
c["b"] -= 1
c                # Counter({'a': 2, 'b': 0})  ← b が残っている
len(c)           # → 2

if c["b"] == 0:
    del c["b"]   # 消す
len(c)           # → 1
```

- スライディングウィンドウで「窓の中の種類数」を `len(c)` で取るときによくハマる
- `+c`（単項プラス）で 0 以下のキーを一括で取り除いた新しい Counter が作れる

## よく使うメソッド

### most_common — 多い順に取り出す

```python
c = Counter("banana")

c.most_common()     # [('a', 3), ('n', 2), ('b', 1)]  全部、多い順
c.most_common(1)    # [('a', 3)]                      上位 1 件
c.most_common(1)[0][0]   # 最頻値 → 'a'
```

- 回数が同じ要素は**最初に出てきた順**
- `most_common(k)` は内部で `heapq.nlargest` を使うので O(n log k)。全部なら O(n log n)

### update / subtract — まとめて足す・引く

```python
c = Counter("aab")
c.update("abc")       # 足す   → Counter({'a': 3, 'b': 2, 'c': 1})
c.subtract("aaa")     # 引く   → Counter({'b': 2, 'c': 1, 'a': 0})
```

- `subtract` は 0 や**マイナスも残す**

### elements — 個数ぶん展開する

```python
list(Counter({"a": 2, "b": 1}).elements())   # ['a', 'a', 'b']
```

## Counter 同士の演算

```python
a = Counter("aab")    # a:2, b:1
b = Counter("abc")    # a:1, b:1, c:1

a + b    # Counter({'a': 3, 'b': 2, 'c': 1})  足し算
a - b    # Counter({'a': 1})                  引き算（0 以下は消える）
a & b    # Counter({'a': 1, 'b': 1})          共通部分（min）
a | b    # Counter({'a': 2, 'b': 1, 'c': 1})  和集合（max）
a == b   # False                              比較
```

- `-` 演算子は 0 以下を**消す**、`subtract` メソッドは**残す**。違いに注意
- `==` は「全キーの個数が一致するか」。Python 3.10+ では個数 0 のキーは無いものとして扱う

## 典型的な使い方

### アナグラム判定

```python
def is_anagram(s: str, t: str) -> bool:
    return Counter(s) == Counter(t)
```

O(n)。`sorted(s) == sorted(t)` だと O(n log n)。

### 「t の文字を s で賄えるか」（部分集合判定）

```python
def can_construct(ransom: str, magazine: str) -> bool:
    return not (Counter(ransom) - Counter(magazine))   # 足りない分が残らなければ OK
```

Python 3.10+ なら `Counter(ransom) <= Counter(magazine)` でも書ける。

### 上位 k 個

```python
def top_k_frequent(nums: list[int], k: int) -> list[int]:
    return [x for x, _ in Counter(nums).most_common(k)]
```

### 一度しか出てこない要素

```python
c = Counter(s)
for i, ch in enumerate(s):
    if c[ch] == 1:
        return i     # 最初のユニークな文字の位置
```

「1 周目で数える → 2 周目で数を見る」の 2 パス構成はよく使う。

## defaultdict(int) との使い分け

| | `Counter` | `defaultdict(int)` |
| --- | --- | --- |
| 無いキーを読む | 0 を返す。**キーは増えない** | 0 を返す。**キーが追加される** |
| まとめて数える | `Counter(iterable)` で一発 | ループで `d[x] += 1` |
| `most_common` / 演算子 | ある | ない |

- 個数を数えるだけなら `Counter` で十分。迷ったら `Counter`
- 値が個数以外（リストを溜めるなど）なら `defaultdict(list)` などを使う

## 計算量のまとめ

| 操作 | 計算量 |
| --- | --- |
| `Counter(iterable)` | O(n) |
| `c[x]` / `c[x] += 1` / `del c[x]` | O(1) |
| `most_common(k)` | O(n log k) |
| `most_common()` | O(n log n) |
| `a + b`, `a - b`, `a == b` など | O(キーの種類数) |

- 空間は O(種類数)。英小文字だけなら最大 26 なので O(1) とみなせる

## 関連ノート

- [「見たものを覚えておく」ハッシュマップ](../patterns/hashmap-lookup.md) — Counter は「個数を覚えておく」版

## 関連問題

<!-- Counter を使った問題を解いたらここに追記する -->
