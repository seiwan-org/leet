---
name: leet-review
# 規約の正本: AGENTS.md「共通ベースライン」5（AI フィードバックの書き方）。このファイルには講評の手順と観点だけを書く
# 対になるスキル: leet-promote（講評を経て残す価値が見えた解法を solutions/ へ昇格する）
description: Reviews the learner's work on a LeetCode/NeetCode problem in problems/{id}/ (problem.md, approach.md, solution-*.py) and appends dated feedback to the "AI 講評" section at the end of each file, giving hints before answers and linking notes/. Use when asked to "講評して", "レビューして", "見て", "添削して", or to check an approach, complexity estimate, or solution for a problem in problems/.
---

# leet-review

`problems/{id}/` の学習者の作業に講評を書く。`problems/` は Git 外の個人の作業場なので、講評も Git には入らない。

## 起動時の情報

- 今日: !`date +%Y-%m-%d`

## 手順

1. **対象を決める。** 依頼で指定されたファイル。指定がなければ、その問題フォルダで最近書き足されたファイル（`approach.md` か `solution-*.py`）を対象にし、どれを見たかを最後に伝える。`problem.md` も読み、制約と例を把握する。
2. **既存の講評を読む。** 対象ファイル末尾の「AI 講評」欄に前回までの講評があれば読み、同じ指摘を繰り返さない。前回のヒントに学習者が応えていれば、そこから講評を始める。
3. **観点に沿って講評を書く**（下の「観点」）。
4. **対象ファイル末尾の「AI 講評」欄に追記する。**
   - Markdown は `### {今日}` の見出し、コードは `# --- {今日} ---` のコメント行で区切る。同じ日に2回目なら `### {今日}（{何への講評か}）` のように区別する。
   - 既存の講評は消さない。
   - 学習者の本文・コードは書き換えない。改善案は講評欄に書く。
5. **関連ノートにリンクする。** 講評で触れたパターン・アルゴリズム・Python の書き方に `notes/` のノートがあれば相対リンクする（例: `[二分探索](../../notes/algorithms/binary-search.md)`）。昇格済みの似た問題があれば `../../solutions/{id}/README.md` へもリンクしてよい。
6. **次の一手を1行で示す**（例: 「`[3, 3]` を手でトレースしてみる」）。

## 観点

| 対象 | 見るところ |
| --- | --- |
| `problem.md` | 問題の着眼点、典型パターン、関連問題 |
| `approach.md` | 方針の妥当性、計算量の見積もりの正誤、見落としているエッジケース、別解のヒント |
| `solution-*.py` | 正しさ（反例があれば具体的な入力で）、計算量、可読性・Python らしい書き方 |

- **答えをいきなり出さない。** まずヒント（問い・反例・注目すべき制約）の形で書く。学習者が答えを求めたときだけ解法を示す。
- 計算量は制約（`n ≤ 10^4` など）から逆算して、通るかどうかまで言う（目安は [performance-numbers](../../../notes/python/performance-numbers.md)）。
- 反例は小さな具体的入力で示し、どこで誤るかをトレースする。
- 解答言語は Python。他言語との比較は求められたときだけ。

## 講評の後

- 問題をまたいで使える知識が出てきたら、`notes/` にノートを足すか既存ノートに追記するかを提案する（書き方は [notes/README.md](../../../notes/README.md)）。
- 解き終えて、別の問題でも使える着眼点や反例付きのハマりどころが揃ったら、`solutions/` への昇格（leet-promote スキル）を提案する。昇格するかは学習者が決める。
