---
authors: [seiwan]
created: 2026-11-08
updated: 2026-11-08
---

# 連結リスト（ListNode の扱い方）

連結リスト（Linked List）は **「値」と「次のノードへの参照」を持つノードを鎖のようにつないだ** データ構造。
Python の `list`（配列）と違い、インデックスで直接アクセスできない代わりに、つなぎ替えだけで挿入・削除ができる。

LeetCode では自分でクラスを作らず、**問題側が `ListNode` を用意している**。

## LeetCode の ListNode

```python
# LeetCode の解答欄にコメントで書かれている定義
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
```

```
head
 ↓
[1] → [2] → [3] → None
```

- `head` は**先頭ノードへの参照**。リスト全体を表すのはこの 1 つだけ
- 最後のノードの `next` は `None`
- **空のリストは `head is None`**。`head.val` を読む前に必ず考える
- 型ヒントは `Optional[ListNode]`（`ListNode | None`）

## 配列との比較

| 操作 | `list`（配列） | 連結リスト |
| --- | --- | --- |
| i 番目を読む | O(1) | O(n)（先頭からたどる） |
| 先頭に挿入・削除 | O(n) | O(1) |
| 途中に挿入・削除（場所が分かっている） | O(n) | O(1) |
| 長さを知る | O(1) | O(n)（数えるしかない） |

## ローカルで試すための変換関数

LeetCode の入力 `[1,2,3]` は実際には `ListNode` で渡される。手元でテストするときはこの 2 つがあると便利。

```python
def build(values: list[int]) -> ListNode | None:
    dummy = ListNode()
    cur = dummy
    for v in values:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next


def to_list(head: ListNode | None) -> list[int]:
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


to_list(build([1, 2, 3]))   # → [1, 2, 3]
build([])                   # → None
```

## 基本: たどる

```python
cur = head
while cur:              # cur が None になったら終わり
    print(cur.val)
    cur = cur.next
```

- `while cur:` は「今いるノードがある間」。最後のノードも処理される
- `while cur.next:` は「次がある間」。**最後のノードで止まる**（末尾に追加したいときなど）。ただし `cur` が `None` だと `AttributeError`
- `head` を直接動かすと先頭を見失う。**別の変数 `cur` で歩く**のが基本

## ダミーノード（番兵）

「先頭ノードが消えるかもしれない」「新しいリストを作る」ときは、**先頭の手前に仮のノードを置く**と場合分けが消える。

```python
def remove_elements(head: ListNode | None, val: int) -> ListNode | None:
    dummy = ListNode(0, head)   # dummy → head → ...
    cur = dummy
    while cur.next:
        if cur.next.val == val:
            cur.next = cur.next.next   # 次を飛ばす = 削除
        else:
            cur = cur.next
    return dummy.next           # 本当の先頭（消えていれば新しい先頭）
```

- 返すのは `dummy` ではなく **`dummy.next`**
- 削除は「消したいノードの**ひとつ前**」に立って `prev.next = prev.next.next` とする。だから前に立てる dummy が効く

## 反転（つなぎ替えの基本形）

```python
def reverse(head: ListNode | None) -> ListNode | None:
    prev = None
    cur = head
    while cur:
        nxt = cur.next     # 1. 次を退避（つなぎ替えると失うので）
        cur.next = prev    # 2. 向きを逆に
        prev = cur         # 3. 1 歩進む
        cur = nxt
    return prev            # 最後に cur は None、prev が新しい先頭
```

```
None ← [1]   [2] → [3] → None
       prev  cur
```

- つなぎ替える前に**次を変数に退避**するのが鉄則。忘れるとその先が全部失われる
- Python なら多重代入で 1 行にも書ける: `cur.next, prev, cur = prev, cur, cur.next`（右辺が先に全部評価される）。ただし順序を間違えると壊れるので、慣れるまでは 4 行で書く

## 速いポインタと遅いポインタ

2 つのポインタを**速度を変えて**進めると、長さを数えずに位置が分かる。

### 真ん中を見つける

```python
slow = fast = head
while fast and fast.next:
    slow = slow.next          # 1 歩
    fast = fast.next.next     # 2 歩
# slow が真ん中（偶数長なら後ろ側の真ん中）
```

### サイクル（輪）があるか

```python
def has_cycle(head: ListNode | None) -> bool:
    slow = fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:      # 追いついた = 輪がある
            return True
    return False              # fast が末尾に着いた = 輪はない
```

- ノードの比較は **`is`**（同じオブジェクトか）。`==` だと値の比較になりうる
- `set` に訪問済みノードを入れても判定できるが O(n) 空間。fast/slow なら O(1)

### 後ろから k 番目

`fast` を先に k 歩進めてから、2 つを同じ速度で進める。`fast` が末尾に着いたとき `slow` が後ろから k 番目。

## 2 つのソート済みリストをマージ

```python
def merge(a: ListNode | None, b: ListNode | None) -> ListNode | None:
    dummy = ListNode()
    tail = dummy
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b        # 残った方をそのままつなぐ
    return dummy.next
```

- 新しいノードは作らず、**既存ノードをつなぎ替える**だけなので O(1) 空間
- `a or b` は「`a` が `None` なら `b`」

## よくあるミス

- `head` が `None`（空リスト）や 1 ノードだけのケースを試していない
- `cur.next.next` を読む前に `cur.next` が `None` でないか確かめていない → `AttributeError: 'NoneType' object has no attribute ...`
- つなぎ替えの前に `next` を退避していない
- `head` で直接歩いて、最後に先頭を返せなくなる
- ダミーノードを使ったのに `dummy` を返してしまう（`dummy.next` が正しい）

## どんな問題で使うか / 迷ったら

- 入力が `ListNode` なら、まず「**ダミーノード**」「**反転**」「**fast/slow**」のどれかで解けないか考える
- 長さや位置がややこしければ、一度 `to_list` 的に配列へ移してしまうのも手（O(n) 空間を許すなら簡単になる）
- 両端からの出し入れがしたいだけなら、自前で連結リストを作らず `collections.deque` を使う（[スタック](stack.md) 参照）

## 関連問題

<!-- 連結リストの問題を解いたらここに追記する -->
