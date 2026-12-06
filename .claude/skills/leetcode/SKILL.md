---
name: leetcode
# 入口だけを書く。手順は同梱の fetch.md（取得）・review.md（講評）・promote.md（昇格）、雛形の書式は scripts/scaffold.py が正本
# 規約の正本: AGENTS.md「共通ベースライン」4・5、solutions/AGENTS.md。neetcode スキルは scripts/scaffold.py と review.md・promote.md を使う（こちらを変えたら neetcode 側も確かめる）
description: Works on LeetCode problems in this repository — fetches a problem from a leetcode.com URL or slug into the personal problems/{NNNN-slug}/ workspace (problem.md, approach.md, solution-*.py), reviews the learner's approach and code by appending dated hints to the "AI 講評" sections, and promotes a solved problem into the tracked solutions/ folder as a rewritten best-practice note. Use when asked to "問題を取得", "フォルダを作って", "講評して", "レビューして", "見て", "添削して", "昇格して", "solutions に残して", "ベストプラクティスとしてまとめて", or to check an approach, complexity estimate or solution in problems/. NeetCode problems (nc-* folders, neetcode.io URLs) and NeetCode submissions use the neetcode skill instead.
---

# leetcode

LeetCode の問題を取得し、`problems/{id}/`（Git 外の作業場）の作業に講評を書き、`solutions/{id}/`（Git 管理）へ昇格する。

## 起動時の情報

- 今日: !`date +%Y-%m-%d`
- 書いた人（git の user.name）: !`git config user.name`

## 依頼ごとに読むもの

| 依頼 | 読むもの |
| --- | --- |
| 問題を取得する・解答ファイルを足す | [fetch.md](fetch.md) |
| 方針・解答に講評を書く | [review.md](review.md) |
| `solutions/` へ昇格する・書き足す | [promote.md](promote.md)、[solutions/AGENTS.md](../../../solutions/AGENTS.md) |

NeetCode の問題（`problems/nc-*`・neetcode.io の URL）と提出は [neetcode スキル](../neetcode/SKILL.md)で扱う。
