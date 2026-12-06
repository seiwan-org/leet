# Leet Code 学習プロジェクト

LeetCode（<https://leetcode.com>）・NeetCode の問題を Python で解いて学ぶリポジトリ。各自の作業は Git 外の `problems/` で行い、残す価値のある解法と問題をまたぐ知識だけを Git 管理する。

| フォルダ | 中身 | Git |
| --- | --- | --- |
| `problems/` | 各自の作業場。問題文・方針・解答・AI 講評 | 管理しない |
| [solutions/](solutions/README.md) | 昇格した解法。着眼点・解法の比較・落とし穴と解法コード | 管理する |
| [notes/](notes/README.md) | 問題をまたいで使う共通ノート（Python の書き方・典型パターン・アルゴリズム） | 管理する |
| [neetcode-notes/](neetcode-notes/README.md) | NeetCode の問題ごとのメモ。まとめ・別解・提出ごとのメモと AI 講評。提出の節は `just log-sync` が同期する | 管理する |
| `neetcode-submissions/` | NeetCode の提出コード。NeetCode の GitHub Sync が自動で push する（[fdshg693/neetcode-submissions](https://github.com/fdshg693/neetcode-submissions)） | サブモジュール |

## 学習の流れ

1. 問題を取得してフォルダを作る

   ```sh
   just lc https://leetcode.com/problems/two-sum/          # LeetCode → problems/0001-two-sum/
   just nc https://neetcode.io/problems/two-integer-sum    # NeetCode → problems/nc-two-integer-sum/
   ```

2. `problem.md` で問題を読む
3. `approach.md` に方針（アイデア・計算量）を書く
4. `solution-1.py` にコードを書く。別の解き方を試すときは解答ファイルを追加する

   ```sh
   just lc two-sum --solution hashmap
   ```

5. AI に講評を頼む（`leetcode` スキル。NeetCode の問題・提出は `neetcode` スキル）。各ファイル末尾の「AI 講評」欄に追記してもらう
6. 残す価値がある解法は `solutions/` へ昇格する（`leetcode`・`neetcode` スキル）。問題文は入れず、学びを書き直して置く
7. 問題をまたいで使える知識（Python の書き方・解き方のパターン・アルゴリズムの仕組み）は [notes/](notes/README.md) にまとめる
8. NeetCode で解いたら、結果・所要時間・自信度を記録して復習日を決める（下の「解答記録」）。まとめ・別解・提出へのメモは [neetcode-notes/](neetcode-notes/README.md) に書く（提出への講評もここ）

## 解答記録（NeetCode）

記録のスクリプトは `neetcode` スキルの `scripts/neetlog.py`（`just log-sync`・`just log-due`・`just log-check` で呼ぶ）。NeetCode の GitHub Sync が残すのは**コードと提出日時だけ**で、正解したか・何分かかったか・ヒントを見たかは残らない。そこで、提出ごとに 1 行の記録を `problems/log.csv`（Git 外。各自のもの）に付け、自信度から次の復習日を決める。

### 1. NeetCode の GitHub Sync を設定する（最初に 1 回）

1. <https://neetcode.io/profile/github> で GitHub アカウントを連携する。提出用のリポジトリ（既定名 `neetcode-submissions`）が自分の GitHub に作られる
2. 同じページで次のように設定する
   - **Auto-commit**: オン（提出のたびに自動で push）
   - **Status filter**: **Accepted only**。理由: 「ファイルがある = 正解した」と読めるようになり、`log-sync` が結果欄を `AC` で埋められる。All のままだと不正解の提出も混ざり、どれが正解か区別できない
   - 過去の提出も入れたいときは **Bulk Sync** を押す
3. このリポジトリの `neetcode-submissions/` は seiwan の提出リポジトリを指している。ほかの人は自分の提出リポジトリを手元に clone し、`--repo` で渡す（サブモジュールの参照は変えない）

   ```sh
   git clone https://github.com/{自分のユーザー名}/neetcode-submissions.git temp/my-neetcode-submissions
   just log-sync --repo temp/my-neetcode-submissions   # このときは submodule の更新は空振りしてよい
   ```

### 2. 記録する

```sh
just log-sync   # 新しい提出を problems/log.csv に 1 行ずつ足し、neetcode-notes/ のメモも同期する（日付・問題・submission・result=AC は自動）
just log-due    # 記入待ちの行と、復習日が来た問題を出す
just log-check  # neetcode-notes/ の要対応（難易度の記入待ち・提出が変わった/消えた通知など）
```

`log-sync` のあと、`problems/log.csv` をエディタか表計算ソフトで開き、空欄を埋める。

| 列 | 中身 | 誰が埋めるか |
| --- | --- | --- |
| `date` | 提出日（Sync の commit 日） | 自動 |
| `problem` | NeetCode のスラッグ | 自動 |
| `submission` | `submission-N`。紙やほかの場所で解き直した行を手で足すときは空でよい | 自動 |
| `result` | `AC` / `WA` / `TLE` など。Status filter が All なら `--all-status` で空にして手で書く | 自動（Accepted only のとき） |
| `minutes` | 解き終わるまでの分数 | 手で |
| `help` | `none` / `hint` / `solution`（何を見たか） | 手で |
| `confidence` | 1〜5。5 = 何も見ずにすぐ書ける | 手で |
| `next_review` | 次に解き直す日。空なら `confidence` から計算する（1→1日後、2→3日後、3→7日後、4→14日後、5→30日後） | 空でよい。決めたいときだけ手で |
| `note` | 計算量、つまずいた所など | 手で（任意） |

- 記入待ちに出るのは、問題ごとの**最新の行**だけ。同じ問題を何度か出し直したときは最後の行だけ埋めればよい
- 復習日が来たら NeetCode で解き直す。提出すれば次の `log-sync` で行が増えるので、また埋める
- `log-sync` は `neetcode-notes/{slug}/README.md`（Git 管理）の「提出」節にも、提出ごとの節（GitHub のコードへのリンク・メモ欄・AI 講評欄）を足す。提出が変わった・消えた・戻ったときは節に `> 同期` の通知を足し、手で書いた部分は触らない（規則は neetcode スキルの `submissions.md`）。同期の後は `git diff neetcode-notes` で確かめてからコミットする。`log.csv` の `note` は短い一言、長いメモはこちら
- 実行時間・メモリの順位は記録しない。理由: 実行のたびに大きく揺れ、面接で問われる力とも関係が薄い。代わりに `note` に計算量（例: `O(n) / O(n)`）を書く

参考にしたやり方: 表に「試した日・解けるまでの時間・次に解く日」を付ける方法（[LeetCode Discuss](https://leetcode.com/discuss/general-discussion/1124635/How-to-LeetCode:-What-I-Learned-from-a-Year-of-LeetCoding-Challenge-Problems)）、自信度で復習間隔を決める方法（[Leetcode2ankiPlus](https://github.com/UjjwalSharma01/Leetcode2ankiPlus)・[LeetSRS](https://leetsrs.com/blog/spaced-repetition-for-leetcode)）。どちらも LeetCode 用で NeetCode では動かないので、Sync の履歴から行を作る形にした。

## フォルダ構成

```text
problems/                   Git 外。各自の作業場
└── 0001-two-sum/
    ├── problem.md          問題文 + AI 講評
    ├── approach.md         解答方針の検討 + AI 講評
    ├── solution-1.py       解法 1 のコード + AI 講評
    └── solution-hashmap.py 解法 2 のコード + AI 講評
problems/log.csv            NeetCode の解答記録（just log-sync で行が増える）
solutions/                  昇格した解法（一覧は solutions/README.md）
└── 0001-two-sum/
    ├── README.md           着眼点・解法の比較・落とし穴
    └── hashmap.py          解法コード（解き方ごとに 1 ファイル）
neetcode-notes/             NeetCode の問題ごとのメモ（一覧は neetcode-notes/README.md）
└── two-integer-sum/
    └── README.md           まとめ + 提出ごとの節（メモ・AI 講評）。別解の *.py も置ける
notes/                      共通ノート（索引は notes/README.md）
├── python/                 Python の書き方・標準ライブラリ
├── patterns/               典型パターン
└── algorithms/             アルゴリズム・データ構造の仕組み
```

## 検査

```sh
just log-sync   # NeetCode の新しい提出を problems/log.csv と neetcode-notes/ に取り込む
just log-due    # 記入待ちの行と復習日が来た問題
just log-check  # neetcode-notes/ の要対応
just lint       # solutions/・notes/・neetcode-notes/ の frontmatter・一覧・リンク、problems/ が Git に入っていないこと
```

## エージェント用スキル

スキルの実体は `.claude/skills/` にある。`.agents/skills` はそこへのシンボリックリンクで、Codex など Claude Code 以外のエージェントも同じスキルを使える（Windows で clone するとシンボリックリンクがただのテキストファイルになることがある）。

| スキル | 用途 | 前提条件 |
| --- | --- | --- |
| `leetcode` | LeetCode の問題の取得（`just lc`）、`problems/` の方針・解答への講評、`solutions/` への昇格 | uv |
| `neetcode` | NeetCode の問題の取得（`just nc`）、提出の解答記録と `neetcode-notes/` への取り込み（`just log-sync`・`just log-due`・`just log-check`）、`nc-*` の問題と提出への講評・昇格（手順は `leetcode` スキルのものを使う） | uv。`leetcode` スキル |
| `web-lookup` | Web 検索・公式ドキュメント・ライブラリ API・既知 URL の本文取得 | uv。検索先によっては API キー（使う人だけ用意する） |
| `diagram` | 図の形式の選び方と Mermaid の書き方。`just mermaid` で描画を検査する | 検査を使うときだけ uv・pnpm・Chrome |

- `web-lookup` は seiwan が skill-tools で入れてコミットしている既製スキル。更新も seiwan 側で行う（`.skill-tools/` はローカルの絶対パスを含むためコミットしない）。`diagram` は concepts リポジトリのスキルをコピーしたもので、描き方の正本は concepts。`leetcode`・`neetcode` はこのリポジトリ用に書いたスキルで、ここで直す。旧 `leet-review`・`leet-promote` スキルと `leet2md.py` はこの2つに統合したので、`/leet-review` のような呼び出しは使えない（「講評して」「昇格して」と頼むか `/leetcode`・`/neetcode` を使う）。
- エージェント向けのルールは [AGENTS.md](AGENTS.md) にまとめている。
