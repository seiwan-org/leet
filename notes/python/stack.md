---
authors: [seiwan]
created: 2026-10-24
updated: 2026-12-06
---

# スタック（list で扱う）

スタックは **後に入れたものから先に取り出す（LIFO: Last In, First Out）** データ構造。
皿を積み重ねるイメージで、触れるのは常に一番上だけ。

Python には専用のスタック型はなく、**`list` をそのまま使う**のが定番。

## 基本操作

```python
stack = []

stack.append(1)    # push: 上に積む        O(1)
stack.append(2)
stack.append(3)    # stack == [1, 2, 3]   ← 右端が「一番上」

top = stack[-1]    # peek: 一番上を見る（取り出さない）  O(1) → 3
x = stack.pop()    # pop: 一番上を取り出す              O(1) → 3, stack == [1, 2]

len(stack)         # 要素数 → 2
```

| 操作 | 書き方 | 計算量 |
| --- | --- | --- |
| push | `stack.append(x)` | O(1)（償却） |
| pop | `stack.pop()` | O(1) |
| peek | `stack[-1]` | O(1) |
| 空か判定 | `not stack` | O(1) |

- **右端（末尾）を「上」として使う**のがポイント。`pop(0)` や `insert(0, x)` は先頭側を動かすので O(n) になり遅い

## 空のスタックに注意

空のときに `pop()` や `stack[-1]` をすると `IndexError` になる。取り出す前に空かどうかを確かめる。

```python
stack = []

if stack:            # 空でなければ True（空リストは偽）
    top = stack[-1]

# 「空でない かつ 一番上が条件を満たす」はまとめて書ける（左が偽なら右は評価されない）
if stack and stack[-1] == "a":
    stack.pop()
```

- `if len(stack) == 0:` より `if not stack:` のほうが Python らしい
- 処理の最後に「スタックが空になっているか」を返り値に使うこともよくある: `return not stack`

## スタックをループで使う典型形

```python
for ch in s:
    if 積む条件:
        stack.append(ch)
    else:
        if not stack:          # 取り出す相手がいない
            ...
        top = stack.pop()
        ...                    # top と ch を比べるなど
```

「今見ている要素」と「**直前に積んだ、まだ片付いていない要素**」を比べたいときに効く。

## 対応表は dict で持つと便利

ペアになっているもの（例: 開始タグと終了タグ）を判定するときは、if を並べるより dict にまとめると短く、間違えにくい。

```python
# 例: HTML 風のタグの対応
pair = {"</b>": "<b>", "</i>": "<i>"}

tag = "</b>"
tag in pair        # 終了タグか？ → True（dict の in はキーを見る。O(1)）
pair[tag]          # 対応する開始タグ → "<b>"
```

## deque という選択肢

`collections.deque` も `append` / `pop` が O(1) なのでスタックとして使える。
ただしスタック用途だけなら `list` で十分。**両端から出し入れしたい（キュー）ときに deque を使う**、と覚えておけばよい。

```python
from collections import deque

q = deque()
q.append(1)      # 右に追加
q.popleft()      # 左から取り出す O(1)  ← list の pop(0) は O(n)

len(q)           # 要素数 O(1)（list と同じく len を使う。q.size() のようなメソッドはない）
if not q:        # 空判定も list と同じ書き方
    ...
```

## どんな問題でスタックを疑うか

- **入れ子・対応関係**がある（括弧、タグ、`if` と `end` など）
- 「**直近の**まだ処理していないもの」と今の要素を比べたい
- 処理を**取り消す / 戻る**（ブラウザの戻る、Undo、パスの `..`）
- 再帰を自前のループに書き換えたい（DFS など）

## 関連問題

- [nc Valid Parentheses](https://neetcode.io/problems/validate-parentheses) — 入れ子・対応関係の典型
