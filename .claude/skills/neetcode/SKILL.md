---
name: neetcode
# 入口だけを書く。取得は fetch.md、解答記録と提出メモ（neetcode-notes/）の同期は submissions.md。講評・昇格の手順は leetcode スキルの review.md・promote.md が正本で、ここには NeetCode 固有の差分だけを書く
# 依存: leetcode スキル（scripts/fetch.py が ../leetcode/scripts/scaffold.py を import し、講評・昇格は ../leetcode/*.md を読む）。leetcode 側を変えたらこちらも確かめる
description: Works on NeetCode problems in this repository — fetches a problem from a neetcode.io URL or NeetCode slug into the personal problems/nc-{slug}/ workspace, syncs NeetCode GitHub Sync submissions (neetcode-submissions/) into the solve log problems/log.csv and the per-problem memos neetcode-notes/{slug}/README.md and lists problems due for review, writes summaries and alternative solutions in neetcode-notes/, and reviews or promotes nc-* problems and NeetCode submissions. Use when asked to "NeetCode の問題を取得", "neetcode.io の問題", "提出を取り込む", "解答記録", "log-sync", "復習日", "復習する問題", "提出を講評", "提出メモ", "neetcode-notes", "まとめを書く", "別解", or to review / promote a problems/nc-* folder or a file in neetcode-submissions/. LeetCode problems (leetcode.com URLs, NNNN-* folders) use the leetcode skill instead.
---

# neetcode

NeetCode の問題を取得し（`problems/nc-{slug}/`）、GitHub Sync の提出を解答記録と問題ごとのメモ（`neetcode-notes/{slug}/`）に取り込み、`nc-*` の問題と提出を講評・昇格する。

## 起動時の情報

- 今日: !`date +%Y-%m-%d`
- 書いた人（git の user.name）: !`git config user.name`

## 依頼ごとに読むもの

| 依頼 | 読むもの |
| --- | --- |
| 問題を取得する・解答ファイルを足す | [fetch.md](fetch.md) |
| 提出を取り込む・解答記録・復習日・メモの同期 | [submissions.md](submissions.md) |
| 問題のまとめ・別解・提出へのメモを書く | [neetcode-notes/AGENTS.md](../../../neetcode-notes/AGENTS.md) |
| 方針・解答・提出に講評を書く | [leetcode スキルの review.md](../leetcode/review.md) と、下の「講評・昇格の差分」 |
| `solutions/` へ昇格する・書き足す | [leetcode スキルの promote.md](../leetcode/promote.md)、[solutions/AGENTS.md](../../../solutions/AGENTS.md) と、下の「講評・昇格の差分」 |

LeetCode の問題（leetcode.com の URL・`problems/NNNN-*`）は leetcode スキルで扱う。

## 講評・昇格の差分

leetcode スキルの手順のうち、NeetCode で変わるところだけを書く。ほかは review.md・promote.md のとおり。

- **問題フォルダ**は `problems/nc-{slug}/`、`solutions/` も `solutions/nc-{slug}/`。`{slug}` は NeetCode のスラッグ（LeetCode と別物。例: `two-integer-sum` = LeetCode の `two-sum`）
- **review.md の手順1（対象を決める）**: 「提出を講評して」と頼まれたら、`neetcode-submissions/{トピック}/{slug}/submission-N.py` を読む。指定が無ければその問題の最新の `submission-N`。問題文は `problems/nc-{slug}/problem.md`、無ければ先に `just nc {slug}` で取得する
- **review.md の手順4（書き先）**: `neetcode-submissions/` はサブモジュールで、手で編集しない（AGENTS.md「neetcode-submissions/」）。提出への講評は `neetcode-notes/{slug}/README.md` の、その提出の節の `#### AI 講評` に日付見出し（`##### YYYY-MM-DD`）で追記する（[submissions.md](submissions.md)「講評の書き先」）。`problems/nc-{slug}/` のファイルへの講評は review.md のとおり
- 講評や復習の相談では `just log-due` の結果と `problems/log.csv` の `note` を材料にしてよい（[submissions.md](submissions.md)）
- **promote.md の手順3（昇格元）**: `problems/nc-{slug}/` に加えて、`neetcode-notes/{slug}/`（まとめ・提出ごとのメモと講評・別解）と `neetcode-submissions/` の提出コードも読む。昇格しても `neetcode-notes/{slug}/` は消さない
