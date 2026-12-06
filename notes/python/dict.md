---
authors: [seiwan]
created: 2026-11-08
updated: 2026-12-06
---

# dict（マップ / ハッシュマップ）

`dict` は **キー → 値** の対応を持つ入れ物。他の言語の `Map` / `HashMap` / 連想配列にあたる。
中身はハッシュテーブルなので、**キーで引く・追加する・`in` で判定するのが平均 O(1)**。

「値からインデックスを引きたい」「何回出てきたか」「グループ分けしたい」「対応表を持ちたい」といった問題で使う。

## 作り方

```python
d = {"a": 1, "b": 2}              # リテラル
d = {}                            # 空の dict（空の set ではない）
d = dict(a=1, b=2)                # キーワード引数から（キーは文字列になる）
d = dict([("a", 1), ("b", 2)])    # (キー, 値) のペアから
d = dict(zip(keys, values))       # 2 つのリストを対応させる
d = {x: x * x for x in range(5)}  # 内包表記 → {0: 0, 1: 1, 2: 4, 3: 9, 4: 16}
d = dict.fromkeys("abc", 0)       # 同じ初期値で → {'a': 0, 'b': 0, 'c': 0}
```

- `dict.fromkeys(keys, [])` のように **ミュータブルな値を渡すと全キーで同じ list を共有する** ので注意。list を持たせたいなら内包表記か `defaultdict(list)`

## 取得・追加・削除・判定

```python
d = {"a": 1, "b": 2}

d["c"] = 3            # 追加（あれば上書き）                 O(1)
d["a"]                # 取得。無いと KeyError                O(1)
d.get("z")            # 取得。無いと None                    O(1)
d.get("z", 0)         # 取得。無いと既定値 0
del d["a"]            # 削除。無いと KeyError                O(1)
d.pop("b")            # 削除して値を返す。無いと KeyError
d.pop("z", None)      # 削除。無くてもエラーにしない
d.setdefault("k", []) # 無ければ [] を入れてから、その値を返す

"c" in d              # キーがあるか   平均 O(1)
len(d)                # 要素数
```

- **`in` が見るのはキーだけ**。値を探す `x in d.values()` は O(n)
- `d[key]` と `d.get(key)` の使い分け: 必ずあると分かっているなら `d[key]`（無ければバグなのでエラーで気付ける）、無いかもしれないなら `get`

## ループ

```python
for k in d:               # キー
for v in d.values():      # 値
for k, v in d.items():    # キーと値の組（一番よく使う）
```

- ループ中に **キーを追加・削除するとエラー**（`RuntimeError: dictionary changed size during iteration`）。消したいなら `for k in list(d):` でコピーを回す
- Python 3.7 以降、**挿入順が保たれる**（順番に依存してよい）。ソート順が欲しいなら `sorted(d)` / `sorted(d.items())`

## defaultdict — 「無ければ初期値」を自動で

```python
from collections import defaultdict

count = defaultdict(int)      # 無いキーは 0 から
for c in s:
    count[c] += 1             # if c not in count: ... が要らない

groups = defaultdict(list)    # 無いキーは [] から
for word in words:
    groups[len(word)].append(word)
```

- `int` → 0、`list` → `[]`、`set` → `set()`。引数は「呼ぶと初期値を返す関数」
- 注意: **`groups[k]` と参照しただけでキーが作られる**。存在確認は `k in groups` で行う
- 個数を数えるだけなら [`Counter`](counter.md) の方が便利

## キーにできるもの（ハッシュ可能なものだけ）

```python
d[1] = ...             # OK
d["abc"] = ...         # OK
d[(1, 2)] = ...        # OK タプルは入る（座標・状態のメモに便利）
d[[1, 2]] = ...        # TypeError: unhashable type: 'list'
d[frozenset({1, 2})]   # OK 順序を無視した組
```

- 値は何でもよい（list・dict もOK）。制約があるのはキーだけ
- list をキーにしたいときは `tuple(lst)` に変換する

## よく使う形

### 値 → インデックスを覚える（Two Sum 型）

```python
seen = {}
for i, x in enumerate(nums):
    if target - x in seen:
        return [seen[target - x], i]
    seen[x] = i
```

詳しくは [「見たものを覚えておく」ハッシュマップ](../patterns/hashmap-lookup.md)。

### 対応表（括弧のペアなど）

```python
pairs = {")": "(", "]": "[", "}": "{"}
if c in pairs:            # 閉じ括弧か
    expected = pairs[c]   # 対応する開き括弧
```

if 文を並べる代わりに dict で引くと、追加・変更が楽で読みやすい。

### グループ分け（アナグラムなど）

```python
groups = defaultdict(list)
for w in strs:
    groups[tuple(sorted(w))].append(w)   # 並べ替えた文字列をキーに
return list(groups.values())
```

### 個数を数える

```python
count = {}
for x in nums:
    count[x] = count.get(x, 0) + 1
# Counter(nums) と同じ
```

### 値で並べ替える・最大のキーを取る

```python
sorted(d.items(), key=lambda kv: kv[1], reverse=True)  # 値の降順
max(d, key=d.get)                                      # 値が最大のキー
```

### メモ化（再帰の結果を覚える）

```python
memo = {}
def f(n):
    if n in memo:
        return memo[n]
    ...
    memo[n] = result
    return result
```

`functools.cache` を付けても同じことができる。

## dict 同士の操作

```python
a = {"x": 1, "y": 2}
b = {"y": 3, "z": 4}

a | b              # 結合（重複キーは右が勝つ） {'x': 1, 'y': 3, 'z': 4}   3.9+
a.update(b)        # a をその場で更新
a == b             # 中身（キーと値）が同じか。順序は関係ない
a.keys() & b.keys()   # 共通のキー（keys() は set のように演算できる）
```

## set・Counter との使い分け

| やりたいこと | 使うもの |
| --- | --- |
| あるか無いかだけ知りたい | [`set`](set.md) |
| キーに紐づく情報（インデックスなど）も覚えたい | `dict` |
| 無いキーに初期値を入れながら貯めたい | `defaultdict` |
| 何回出てきたか知りたい | [`Counter`](counter.md) |

## 計算量まとめ

| 操作 | 平均 |
| --- | --- |
| `d[k]` / `d[k] = v` / `del d[k]` / `k in d` / `get` | O(1) |
| `v in d.values()` | O(n) |
| ループ（`keys` / `values` / `items`） | O(n) |
| `dict(iterable)` / `copy()` | O(n) |
| `sorted(d)` | O(n log n) |

- 最悪ケース（ハッシュ衝突だらけ）は O(n) だが、LeetCode では平均で考えてよい
- 空間は O(要素数)。1 要素あたり list よりかなり重い（[メモリ効率](memory-efficiency.md)）

## おまけ: 組み込み関数 `map()` との違い

名前が似ているが、`map()` は **全要素に関数を適用する** 関数で、dict とは別物。

```python
nums = list(map(int, "1 2 3".split()))   # → [1, 2, 3]
# 内包表記で書く方が Python らしいことが多い
nums = [int(x) for x in "1 2 3".split()]
```

- `map()` は遅延評価のイテレータを返すので、何度も使うなら `list()` に変換する

## 関連ノート

- [「見たものを覚えておく」ハッシュマップ](../patterns/hashmap-lookup.md) — dict を使う典型パターン
- [set](set.md) — 値が要らないとき
- [Counter](counter.md) — 個数を数える専用の dict

## 関連問題

- [0001. Two Sum](../../solutions/0001-two-sum/README.md) — 値 → インデックスの dict で O(n)
- [Valid Parentheses (NeetCode)](https://neetcode.io/problems/validate-parentheses) — 括弧の対応表
