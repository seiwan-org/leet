# Leet Code 学習プロジェクト

LeetCode（<https://leetcode.com>）・NeetCode の問題を Python で解いて学ぶリポジトリ。各自の作業は Git 外の `problems/` で行い、残す価値のある解法と問題をまたぐ知識だけを Git 管理する。

| フォルダ | 中身 | Git |
| --- | --- | --- |
| `problems/` | 各自の作業場。問題文・方針・解答・AI 講評 | 管理しない |
| [solutions/](solutions/README.md) | 昇格した解法。着眼点・解法の比較・落とし穴と解法コード | 管理する |
| [notes/](notes/README.md) | 問題をまたいで使う共通ノート（Python の書き方・典型パターン・アルゴリズム） | 管理する |
| `neetcode-submissions/` | NeetCode の提出コード。NeetCode の GitHub Sync が自動で push する（[fdshg693/neetcode-submissions](https://github.com/fdshg693/neetcode-submissions)） | サブモジュール |

## 学習の流れ

1. 問題を取得してフォルダを作る

   ```sh
   uv run leet2md.py https://leetcode.com/problems/two-sum/ -o problems
   ```

2. `problem.md` で問題を読む
3. `approach.md` に方針（アイデア・計算量）を書く
4. `solution-1.py` にコードを書く。別の解き方を試すときは解答ファイルを追加する

   ```sh
   uv run leet2md.py two-sum -o problems --solution hashmap
   ```

5. AI に講評を頼む（`leet-review` スキル）。各ファイル末尾の「AI 講評」欄に追記してもらう
6. 残す価値がある解法は `solutions/` へ昇格する（`leet-promote` スキル）。問題文は入れず、学びを書き直して置く
7. 問題をまたいで使える知識（Python の書き方・解き方のパターン・アルゴリズムの仕組み）は [notes/](notes/README.md) にまとめる

## フォルダ構成

```text
problems/                   Git 外。各自の作業場
└── 0001-two-sum/
    ├── problem.md          問題文 + AI 講評
    ├── approach.md         解答方針の検討 + AI 講評
    ├── solution-1.py       解法 1 のコード + AI 講評
    └── solution-hashmap.py 解法 2 のコード + AI 講評
solutions/                  昇格した解法（一覧は solutions/README.md）
└── 0001-two-sum/
    ├── README.md           着眼点・解法の比較・落とし穴
    └── hashmap.py          解法コード（解き方ごとに 1 ファイル）
notes/                      共通ノート（索引は notes/README.md）
├── python/                 Python の書き方・標準ライブラリ
├── patterns/               典型パターン
└── algorithms/             アルゴリズム・データ構造の仕組み
```

## 検査

```sh
just lint      # solutions/・notes/ の frontmatter・一覧・リンク、problems/ が Git に入っていないこと
```

## エージェント用スキル

スキルの実体は `.claude/skills/` にある。`.agents/skills` はそこへのシンボリックリンクで、Codex など Claude Code 以外のエージェントも同じスキルを使える（Windows で clone するとシンボリックリンクがただのテキストファイルになることがある）。

| スキル | 用途 | 前提条件 |
| --- | --- | --- |
| `leet-review` | `problems/` の方針・解答に講評を書く | なし |
| `leet-promote` | `problems/` の問題を `solutions/` へ昇格する | なし |
| `web-lookup` | Web 検索・公式ドキュメント・ライブラリ API・既知 URL の本文取得 | uv。検索先によっては API キー（使う人だけ用意する） |
| `diagram` | 図の形式の選び方と Mermaid の書き方。`just mermaid` で描画を検査する | 検査を使うときだけ uv・pnpm・Chrome |

- `web-lookup` は seiwan が skill-tools で入れてコミットしている既製スキル。更新も seiwan 側で行う（`.skill-tools/` はローカルの絶対パスを含むためコミットしない）。`diagram` は concepts リポジトリのスキルをコピーしたもので、描き方の正本は concepts。`leet-review`・`leet-promote` はこのリポジトリ用に書いたスキルで、ここで直す。
- エージェント向けのルールは [AGENTS.md](AGENTS.md) にまとめている。
