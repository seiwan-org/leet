---
name: leet-promote
# 規約の正本: solutions/AGENTS.md（昇格の基準・置き方・frontmatter・本文の見出し）。このファイルには手順と判断だけを書く
# 対になるスキル: leet-review（problems/ の作業への講評）
description: Promotes a solved problem from the personal, untracked problems/{id}/ workspace into the tracked solutions/{id}/ folder — rewriting the learner's approach, code and AI feedback into a best-practice note (key insight, solution comparison, pitfalls with counterexamples) and clean solution files, then updating solutions/README.md and the related-problem links in notes/. Use when asked to "昇格して", "solutions に残して", "ベストプラクティスとしてまとめて", or to save a solved problem's lessons for others.
---

# leet-promote

`problems/{id}/`（Git 外）から `solutions/{id}/`（Git 管理）へ、残す価値のある学びを書き直して移す。規約は [solutions/AGENTS.md](../../../solutions/AGENTS.md) が正本。書く前に必ず読む。

## 起動時の情報

- 今日: !`date +%Y-%m-%d`
- 書いた人（git の user.name）: !`git config user.name`

## 手順

1. **昇格の基準に当てはまるか確かめる**（solutions/AGENTS.md「昇格の基準」）。当てはまらなければ、理由を添えて「昇格しなくてよいのでは」と伝え、ユーザーの判断を待つ。
2. **既に `solutions/{id}/` があるか確かめる。** あれば新しく作らず書き足す。`authors` に書いた人がいなければ追加し、`updated` を今日にする。`authors` に依頼者がいない解法を大きく書き換えるときは、先に確認する。
3. **昇格元を読む。** `problems/{id}/` の `problem.md`・`approach.md`・`solution-*.py` と、それぞれの「AI 講評」欄。
4. **`solutions/{id}/README.md` を書く。** frontmatter と本文の見出しは solutions/AGENTS.md のとおり。
   - コピーではなく書き直す。学習者の作業メモ・講評のやり取りは、読み手向けの「着眼点」「落とし穴」に組み替える。
   - 問題文は貼らない。URL と自分の言葉の要約2〜3行だけ。
   - `patterns` は `notes/patterns/` に実在するファイル名だけ。合うパターンのノートが無ければ `[]` にし、ノートを足すかを提案する。
5. **解法コードを書く。** 解き方ごとに `{解き方}.py`。学習者のコードを土台に、正しさを確かめたうえで読みやすく整える。`if __name__ == "__main__":` に例の入力で `assert` を置き、`uv run solutions/{id}/{解き方}.py` で通ることを確かめる。
6. **一覧とノートを更新する。**
   - [solutions/README.md](../../../solutions/README.md) の表に1行足す。
   - 関係する `notes/` のノートの「関連問題」に `../../solutions/{id}/README.md` へのリンクを足す（既に問題 URL で載っていれば置き換える）。ノートの `updated` を今日にし、`authors` に書いた人がいなければ追加する。
7. **`just lint` を実行し、エラーを0にする。**
8. 作ったファイルを伝える。`problems/{id}/` は消さない（個人の作業場なので、消すかは本人が決める）。
