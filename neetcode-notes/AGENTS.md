全体ルールはルートの [AGENTS.md](../AGENTS.md) を参照。

# neetcode-notes の書き方

NeetCode の問題ごとのメモ置き場（Git 管理）。提出へのメモ・解答のまとめ・別解・関連内容を書く。全問の記録で、`solutions/` はここから選んで他人向けに書き直したもの（昇格しても、ここは消さない）。提出の同期の規則の正本は [neetcode スキルの submissions.md](../.claude/skills/neetcode/submissions.md)。

## 置き方

```text
neetcode-notes/
├── README.md              # 一覧（問題・難易度・最終提出日）。表は just log-sync が書き換える
└── {slug}/                # NeetCode のスラッグ（neetcode-submissions/ の問題フォルダ名と同じ）
    ├── README.md          # frontmatter・まとめ・提出ごとの節
    ├── {名前}.py           # 別解など、自分で書いたコード（任意。英小文字のケバブケース）
    └── {名前}.md           # 補足（任意。英小文字のケバブケース）
```

- 問題フォルダと `README.md` は `just log-sync` が作る。手で作るときも同じ形にする。
- 一覧（`README.md` の `nc-index:start`〜`nc-index:end` の間）は同期が各メモの見出し・`difficulty`・提出の日付から作り直す。手で直さない。

## README.md の形

```markdown
---
authors: [seiwan]          # 書いた人（git config user.name）。書き足した人を追加していく
created: 2026-12-07
updated: 2026-12-07        # 同期で中身が変わったときも更新される
source: https://neetcode.io/problems/two-integer-sum
difficulty: Easy           # Easy / Medium / Hard。同期は空で作るので手で埋める（just log-check に出る）
---

# Two Sum                   ← 同期は仮にスラッグから付ける。NeetCode の問題名に直してよい

## まとめ
（解き方の要点・別解の比較・関連する問題やノート。自由に書く。見出しを足してもよい）

## 提出

### submission-2
<!-- nc-sub repo=fdshg693/neetcode-submissions path="Data Structures & Algorithms/two-integer-sum/submission-2.py" blob=1f4aa1f date=2026-11-08 -->
コード: [submission-2.py](https://github.com/fdshg693/neetcode-submissions/blob/{commit}/...)
> 同期 2026-12-07: 提出コードが変わった（旧 85644e7）

#### メモ
（この提出へのメモ。自由に書く）

#### AI 講評
（講評の追記先。共通ベースライン 5 の日付見出し）
```

## ツールが管理する行

`just log-sync`（neetcode スキルの `scripts/neetlog.py`）が書き換えるのは次だけ。ほかはすべて人のもので、同期は触らない。

- `<!-- nc-sub ... -->` のマーカー行と、その直下の `コード:` のリンク行
- `> 同期 {日付}: ...` の通知行（足すだけ。確認したら人が消してよい）
- 「提出」節の末尾に足す、新しい提出の節（`### submission-N` から `#### AI 講評` まで）
- frontmatter の `updated`（中身を変えたとき）と `authors`（節を足した人がいなければ追加）
- `neetcode-notes/README.md` の一覧の表

エージェントもマーカー行・リンク行を書き換えない。理由: 同期は節をマーカー行だけで照合するので、壊すと二重に節が足されたり、変更を拾えなくなる。提出を別のメモへ移すときは節ごと（マーカー行を含めて）動かす。

## 書くときの決まり

- 問題文と提出コードは貼らない。要約と URL・リンクだけ。理由: 問題文は第三者の著作物（ルートの AGENTS.md「ガードレール」）で、コードはリンクで読める。別解として自分で書き直したコードは `{名前}.py` に置いてよい。
- 提出への講評は、その提出の節の `#### AI 講評` に日付見出し（`##### YYYY-MM-DD`）で追記する。学習者の書いた「メモ」は書き換えない（共通ベースライン 5）。
- `## 提出` の見出しは消さない・名前を変えない（同期が節を足せなくなり、`just lint` も通らない）。
- `problems/` へはリンクしない（Git 外）。ノートは `../../notes/...`、昇格した解法は `../../solutions/nc-{slug}/README.md` へ相対リンクする。
- 規約は `tools/lint_repo.py` が検査している。規約を変えたら、スクリプトも同じコミットで直す。
