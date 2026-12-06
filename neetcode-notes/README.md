# neetcode-notes

NeetCode の問題ごとのメモ（提出へのメモ・解答のまとめ・別解・AI 講評）。問題フォルダと「提出」節の中身は `just log-sync` が [neetcode-submissions/](https://github.com/fdshg693/neetcode-submissions) から差分で同期し、ほかは手で書く。書き方は [AGENTS.md](AGENTS.md)、同期の規則は [neetcode スキルの submissions.md](../.claude/skills/neetcode/submissions.md)。

```sh
just log-sync    # 提出を problems/log.csv とメモに取り込む（同期の後は git diff neetcode-notes で確かめてからコミット）
just log-check   # 難易度の記入待ち・「> 同期」の通知・壊れたマーカーを出す
```

## 一覧

<!-- nc-index:start（just log-sync が書き換える。手で直さない） -->
| 問題 | 難易度 | 最終提出日 |
| --- | --- | --- |
| [Group Anagrams](anagram-groups/README.md) | Medium | 2026-11-08 |
| [Binary Search](binary-search/README.md) | Easy | 2026-11-08 |
| [Best Time to Buy and Sell Stock](buy-and-sell-crypto/README.md) | Easy | 2026-10-24 |
| [Contains Duplicate](duplicate-integer/README.md) | Easy | 2026-10-24 |
| [Invert Binary Tree](invert-a-binary-tree/README.md) | Easy | 2026-11-08 |
| [Valid Anagram](is-anagram/README.md) | Easy | 2026-11-08 |
| [Valid Palindrome](is-palindrome/README.md) | Easy | 2026-11-08 |
| [Longest Substring Without Repeating Characters](longest-substring-without-duplicates/README.md) | Medium | 2026-11-08 |
| [Reverse Linked List](reverse-a-linked-list/README.md) | Easy | 2026-11-08 |
| [Search a 2D Matrix](search-2d-matrix/README.md) | Medium | 2026-11-08 |
| [Top K Frequent Elements](top-k-elements-in-list/README.md) | Medium | 2026-12-05 |
| [Two Sum](two-integer-sum/README.md) | Easy | 2026-11-08 |
| [Two Integer Sum II](two-integer-sum-ii/README.md) | Medium | 2026-11-08 |
| [Valid Parentheses](validate-parentheses/README.md) | Easy | 2026-10-24 |
<!-- nc-index:end -->
