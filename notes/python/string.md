---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# 文字列操作（英数字だけ残す・大文字小文字をそろえる）

LeetCode の文字列問題では「**記号や空白を無視して、大文字小文字を区別せずに比べる**」という前処理がよく出る（回文判定など）。
そのための道具をまとめる。

Python の `str` は**イミュータブル**（書き換えられない）。`s.lower()` などはすべて**新しい文字列を返す**だけで、`s` 自体は変わらない。

```python
s = "Hello"
s.lower()     # → 'hello'（新しい文字列）
s             # → 'Hello' のまま
s = s.lower() # 使うなら代入する
```

## 大文字小文字をそろえる

```python
"Hello World".lower()       # 'hello world'  すべて小文字
"Hello World".upper()       # 'HELLO WORLD'  すべて大文字
"hELLo".swapcase()          # 'HellO'        大小を入れ替え
"hello world".capitalize()  # 'Hello world'  先頭だけ大文字、残りは小文字
"hello world".title()       # 'Hello World'  単語の先頭を大文字
"Straße".casefold()         # 'strasse'      lower より強い正規化
```

- 比較のためにそろえるなら **`lower()` で十分**（LeetCode の入力はほぼ ASCII）
- `casefold()` は `ß` → `ss` のように言語ごとの大文字小文字の違いまで吸収する。実務で多言語テキストを比べるとき用
- 判定だけなら `isupper()` / `islower()`

### 大文字小文字を無視して比べる

```python
a.lower() == b.lower()
```

## 英数字以外を無視する

### 1 文字ずつ判定するメソッド

| メソッド | True になる文字 | 例 |
| --- | --- | --- |
| `c.isalnum()` | 英字 or 数字 | `'a'`, `'Z'`, `'7'` |
| `c.isalpha()` | 英字（文字） | `'a'`, `'Z'` |
| `c.isdigit()` | 数字 | `'0'`〜`'9'` |
| `c.isspace()` | 空白（スペース・タブ・改行） | `' '`, `'\n'` |
| `c.isupper()` / `c.islower()` | 大文字 / 小文字 | |

- `'_'` や `' '`、`','` などの記号は `isalnum()` で **False**
- 文字列全体にも使える: `"abc123".isalnum()` → True（全部の文字が英数字なら True。空文字は False）

### 注意: Unicode の文字も True になる

```python
"é".isalnum()    # True
"一".isalnum()   # True（漢字も「文字」）
"²".isalnum()    # True（上付き数字も「数字」）
```

LeetCode の制約が「printable ASCII」なら気にしなくてよい。**ASCII の英数字だけ**に厳密に絞りたいなら `c.isascii() and c.isalnum()` とする。

### 書き方 1: 内包表記 + join（基本形）

```python
s = "A man, a plan, a canal: Panama"

cleaned = "".join(c.lower() for c in s if c.isalnum())
# → 'amanaplanacanalpanama'
```

- 「**フィルタ（if）してから変換（lower）して、join でつなぐ**」。これが一番読みやすく、よく使う
- O(n) 時間・O(n) 空間

文字列を `+=` で 1 文字ずつ足していくのは避ける。毎回新しい文字列が作られるので、最悪 O(n²) になる（CPython は最適化されることもあるが当てにしない）。
ためるならリストに `append` して最後に `"".join(lst)`。

### 書き方 2: 正規表現

```python
import re

re.sub(r"[^a-z0-9]", "", s.lower())   # 先に小文字化 → a-z0-9 以外を消す
re.sub(r"[^A-Za-z0-9]", "", s)        # 大小そのまま、英数字以外を消す
```

- `[^...]` は「…以外」。ASCII に限定されるので Unicode の心配がない
- `\W`（英数字とアンダースコア以外）は `_` を残してしまうので、この用途には使わない

```python
re.sub(r"\W", "", "a_b c")   # → 'a_bc'  ← _ が残る
```

### 書き方 3: 新しい文字列を作らない（二ポインタ）

空間 O(1) にしたいときは、前処理済みの文字列を作らずに**読みながら飛ばす**。

```python
def is_palindrome(s: str) -> bool:
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        else:
            if s[i].lower() != s[j].lower():
                return False
            i += 1
            j -= 1
    return True
```

- 英数字でない文字はポインタを進めるだけで、比較は `lower()` 同士で行う
- 詳しくは [二ポインタ](../patterns/two-pointers.md)

## 文字 ⇔ 数値（ord / chr）

```python
ord("a")    # 97
ord("A")    # 65
chr(97)     # 'a'

ord(c) - ord("a")   # 'a'→0, 'b'→1, ..., 'z'→25
```

- 英小文字を **長さ 26 の配列の添字**にするときの定番。`Counter` の代わりに `[0] * 26` で数えられる
- `ord("a") - ord("A")` は 32。手で大小変換することもできるが、Python では `lower()` を使えばよい

## その他よく使うメソッド

```python
"  hi  ".strip()          # 'hi'        両端の空白を削除（lstrip / rstrip も）
"a,b,c".split(",")        # ['a', 'b', 'c']
"a  b   c".split()        # ['a', 'b', 'c']  引数なしは連続空白でまとめて分割
"-".join(["a", "b"])      # 'a-b'
"hello".replace("l", "L") # 'heLLo'
"hello".find("l")         # 2（無ければ -1）
"hello".count("l")        # 2
"hello".startswith("he")  # True（endswith も）
"hello"[::-1]             # 'olleh'  反転
```

### 特定の文字だけまとめて消す: translate

```python
s.translate(str.maketrans("", "", " ,:"))   # 空白・カンマ・コロンを削除
```

消したい文字が決まっているときに速い。英数字以外すべて、なら内包表記か正規表現のほうが楽。

## 計算量のまとめ

| 操作 | 計算量 |
| --- | --- |
| `lower()` / `upper()` / `strip()` / `replace()` | O(n) |
| `c.isalnum()` など（1 文字） | O(1) |
| `"".join(...)` | O(合計の長さ) |
| `s[::-1]`、スライス | O(切り出す長さ) |
| ループ内で `s += c` | 最悪 O(n²)（避ける） |

## 関連ノート

- [二ポインタ](../patterns/two-pointers.md) — 前処理せずに両端から読み飛ばす
- [Counter](counter.md) — 文字の出現回数を数える

## 関連問題

<!-- 文字列の前処理を使った問題を解いたらここに追記する -->
