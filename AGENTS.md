リポジトリの概要は [README.md](README.md) を参照。

# ルール

## このリポジトリの役割

LeetCode・NeetCode の問題を解いて学ぶ。置き場所はトップフォルダで3つに分ける。

| フォルダ | 役割 | Git |
| --- | --- | --- |
| `problems/` | 各自の作業場。問題文・方針・解答・AI 講評 | 管理しない（`.gitignore`） |
| [solutions/](solutions/README.md) | 昇格した解法。残す価値のある学びだけ | 管理する |
| [notes/](notes/README.md) | 問題をまたいで使う共通ノート | 管理する |
| `neetcode-submissions/` | NeetCode の提出コード（GitHub Sync が自動 push） | サブモジュール。手で編集・コミットしない |

**解答言語は Python に固定。** 講評・解説・ノートのコード例もすべて Python で書く（他言語との比較は求められたときだけ）。理由: 言語をまたぐと比較の話が増え、アルゴリズムの学びがぼやける。

## 作業ごとに読むもの

サブフォルダの AGENTS.md・スキルは自動では読まれない。作業の前に読む。

| 作業 | 読むもの |
| --- | --- |
| 問題を取得する | 下の「leet2md.py」 |
| 方針・解答に講評を書く | [leet-review スキル](.claude/skills/leet-review/SKILL.md) |
| `solutions/` へ昇格する・書き足す | [solutions/AGENTS.md](solutions/AGENTS.md)、[leet-promote スキル](.claude/skills/leet-promote/SKILL.md) |
| ノートを書く | 下の「notes/ の書き方」、[notes/README.md](notes/README.md)「ノートの書き方」 |

## neetcode-submissions/（サブモジュール）

- NeetCode の GitHub Sync が [fdshg693/neetcode-submissions](https://github.com/fdshg693/neetcode-submissions) へ自動で push する。中のファイルは編集・コミットしない。理由: 手で足したコミットは Sync の push と衝突する。
- 最新を取り込むときは `git submodule update --remote neetcode-submissions` で参照を進め、leet でコミットする。
- 講評・昇格の材料として読むのはよい。昇格先は `solutions/`（書き直し。共通ベースライン 4）。
- Sync の README は NeetCode が生成するので、設定手順などはそこに書かず leet の README「解答記録」に書く。

## 解答記録（problems/log.csv・tools/neetlog.py）

- 列・復習間隔・NeetCode の設定は README「解答記録」が正本。変えたら `tools/neetlog.py` も同じコミットで直す
- `problems/log.csv` は各自の記録（Git 外）。手で書いた列（`minutes`・`help`・`confidence`・`next_review`・`note`）は依頼がない限り書き換えない。行を足すのは `just log-sync` に任せる
- 講評や復習の相談を受けたら `just log-due` の結果と `note` を材料にしてよい

## problems/（Git 外の作業場）

- `problems/{4桁の問題番号}-{スラッグ}/`（例: `problems/0001-two-sum/`）。NeetCode の問題は `problems/nc-{スラッグ}/`
  - `problem.md` — 問題文。末尾に「AI 講評」欄（問題の着眼点・典型パターン・関連問題）
  - `approach.md` — 解答方針の検討メモ。方針を複数並べられる。末尾に「AI 講評」欄
  - `solution-{名前}.py` — 最終コード。解き方ごとに 1 ファイル（例: `solution-1.py`, `solution-hashmap.py`）。末尾のコメントブロックが「AI 講評」欄
- Git 管理のファイル（`solutions/`・`notes/`・README など）から `problems/` へリンクしない。理由: ほかの人の環境ではリンク切れになる。問題へは URL か `solutions/` でリンクする。
- `problems/` のファイルは依頼がない限り消さない。昇格した後も残す。

## leet2md.py

```sh
uv run leet2md.py https://leetcode.com/problems/two-sum/            # 標準出力
uv run leet2md.py two-sum -o problems                               # 学習用フォルダを作成（既定 python3）
uv run leet2md.py two-sum -o problems --lang cpp                    # 解答ファイルの言語を指定
uv run leet2md.py two-sum -o problems --solution hashmap            # 解答ファイルを追加
uv run leet2md.py https://neetcode.io/problems/two-integer-sum -o problems  # NeetCode の問題
uv run leet2md.py two-integer-sum --neetcode -o problems            # NeetCode をスラッグで指定
```

- 依存は PEP 723 のインラインメタデータ（スクリプト先頭）で管理しているので、`uv run` で実行する。依存を追加するときもそこに書く
- 問題文は非公式の GraphQL API（`https://leetcode.com/graphql`）の `question(titleSlug)` で取得し、`markdownify` で HTML から Markdown に変換している
- `markdownify` に渡す前に `<sup>` / `<sub>` を `^` / `_` に置き換えている（そのままだと `10^4` が `104` になるため）
- 有料会員限定の問題は `content` が null で返ってくる
- NeetCode は非公式 API（`https://neetcode.io/api/getProblemMetadataFunctionHttp`、body は `{"data": {"problemId": slug}}`）で取得し、LeetCode の `question` と同じ形の dict に揃えている
  - 説明文は最初から Markdown（`contentMarkdown`）。末尾の `<details>` からヒントと推奨計算量を抜き出し、残りの HTML は捨てる
  - 問題番号がないので、フォルダ名は `nc-{スラッグ}`（例: `problems/nc-two-integer-sum/`）
  - NeetCode のスラッグは LeetCode と別物（例: `two-integer-sum` = LeetCode の `two-sum`）
- `-o` 指定時、既存ファイルは上書きしない（ユーザーの解答・メモを守るため）

## notes/ の書き方

「ソートってどうやるんだっけ」「この手の問題はどう解く」「〇〇法の仕組み」のような、特定の問題に依存しない知識はここに書く。

- 分類は `python/`（Python の書き方・標準ライブラリ）・`patterns/`（典型パターン「こういう問題はこう解く」）・`algorithms/`（アルゴリズム・データ構造の仕組み）の3つ
- 1 ファイル 1 トピック。ファイル名は英語の kebab-case（例: `two-pointers.md`）
- 先頭に frontmatter `authors`・`created`・`updated`（共通ベースライン 3）
- 同じトピックのノートが既にあれば新しく作らず追記する。ノートを追加したら `notes/README.md` の一覧に 1 行足す
- 末尾に「関連問題」欄を置き、`solutions/` の解法か問題の URL へリンクする。問題を解いて関連が見つかったら追記していく
- ユーザーの質問に答えた内容を残す価値がありそうなら、ノートにするか提案する

## 書いた後に更新するもの

- 昇格した → [solutions/README.md](solutions/README.md) の一覧と、関係するノートの「関連問題」
- ノートを足した → [notes/README.md](notes/README.md) の一覧
- 作業の最後に `just lint`（共通ベースライン 7）

## ガードレール

- 依頼者以外が書いたものの扱いは共通ベースライン 3。
- `temp/` は参照専用。編集しない。
- 問題文を Git 管理のファイルに貼らない。理由: 第三者の著作物で、`leet2md.py` でいつでも取得できる。

## 環境

- Windows。シェルは Git Bash か PowerShell
- Python の実行と依存管理には uv を使う（pip や venv を直接使わない）

## 共通ベースライン

concepts・design・leet・zenn の4リポジトリで同じ文面を置く。変えるときは4つを揃える（文面の正本は concepts）。このリポジトリでの具体的な場所は次の「このリポジトリでの当てはめ」に書く。

1. **入口ファイル**: `README.md`（人向け: 何があり、どう使うか）・`AGENTS.md`（エージェント向けルール。冒頭で README を指す）・`CLAUDE.md`（`@./AGENTS.md` の1行だけ）。下位フォルダに AGENTS.md を置くのは、書き方が違うフォルダだけ。理由: 人とエージェントで読むものを分け、どのエージェントからも同じルールが読めるようにする。
2. **置き場所の3分類**: トップフォルダで「Git 管理の共有物（長く残す）」「Git 外の個人の作業場」「`temp/`（Git 外。生成物・一時ファイル）」を分ける。理由: 共有物と個人の作業が混ざると、何を残すべきか分からなくなる。
3. **作成者**: Git 管理の共有物には frontmatter `authors: [...]`・`created`・`updated`（YYYY-MM-DD）を付ける。値は `git config user.name`。人ごとのフォルダは作らない。依頼者が `authors` にいない共有物を大きく書き換えるときは、先に確認する。理由: フォルダで分けると共有物が人ごとに散らばるので、誰が書いたかはファイル側に残す。
4. **昇格**: 個人の作業から共有物へは「昇格」で移す。昇格はコピーではなく書き直しで、共有物の書式に合わせる。理由: 作業中のメモは本人向けの書き方のままでは、ほかの人が読めない。
5. **AI フィードバックの書き方**: 学習者の文面・コードは書き換えない。講評は対象ファイル末尾の欄へ日付見出しで追記する（Markdown は `### YYYY-MM-DD`、コードは `# --- YYYY-MM-DD ---` のコメント行）。答えをいきなり出さず、ヒントから書く（求められたときは除く）。関連する共有ノート・解説があればリンクする。理由: 学習者が考えた跡と講評の履歴を残す。
6. **図と調査**: 図は Mermaid を基本にし、`diagram` スキルに従う。調べ物は `web-lookup` スキルを使う。仕様・数値には出典 URL と前提を添える。理由: Mermaid は差分が読め、出典があれば後から確かめ直せる。
7. **検査**: `just lint` で `tools/lint_repo.py`（PEP 723・`uv run`）を実行し、作業の最後にエラーを0にする。規約を変えたら、スクリプトも同じコミットで直す。理由: 規約と検査がずれると、どちらが正しいか分からなくなる。
8. **スキルの置き場所**: 実体は `.claude/skills/`、`.agents/skills` はそこへの相対シンボリックリンク（`../.claude/skills`）。既製スキルは `skill-tools` で入れてコミットし、`.skill-tools/` はコミットしない。理由: Claude Code 以外のエージェントも同じスキルを使えるようにし、`.skill-tools/` に入るローカルの絶対パスを共有しない。

### このリポジトリでの当てはめ

| 項目 | leet での扱い |
| --- | --- |
| 2. 共有物 | `solutions/`・`notes/` |
| 2. 個人の作業場 | `problems/`（`.gitignore`。講評もここに書くので Git に入らない） |
| 2. `temp/` | 参照用の持ち込み置き場・生成物。編集しない |
| 3. 作成者 | `solutions/{id}/README.md`（[solutions/AGENTS.md](solutions/AGENTS.md)）と `notes/` の各ノートに `authors`・`created`・`updated` |
| 4. 昇格 | `problems/{id}/` → `solutions/{id}/`（[leet-promote スキル](.claude/skills/leet-promote/SKILL.md)） |
| 5. AI フィードバック | `problems/` の各ファイル末尾の「AI 講評」欄（[leet-review スキル](.claude/skills/leet-review/SKILL.md)） |
