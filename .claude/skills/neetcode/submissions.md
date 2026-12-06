<!-- 解答記録（problems/log.csv）と提出メモ（neetcode-notes/）の同期、scripts/neetlog.py の使い方。列・復習間隔・NeetCode の設定の正本は README「解答記録」、メモの同期の規則の正本はこのファイル。変えたら scripts/neetlog.py も同じコミットで直す -->

# 提出を取り込む・解答記録・提出メモ（neetcode スキル）

NeetCode の GitHub Sync が `neetcode-submissions/`（サブモジュール）へ提出コードを push する。`just log-sync` はそれを2か所に取り込む。

- `problems/log.csv`（Git 外。各自のもの）— 提出ごとの記録（結果・時間・自信度・復習日）。列・復習間隔・Sync の設定は [README「解答記録」](../../../README.md#解答記録neetcode) が正本
- `neetcode-notes/{slug}/README.md`（Git 管理）— 問題ごとのメモ。「提出」節に提出ごとの節を差分で同期する。書き方は [neetcode-notes/AGENTS.md](../../../neetcode-notes/AGENTS.md)

```sh
just log-sync                                       # サブモジュールを最新にしてから、log.csv とメモを同期する
just log-sync --dry-run                             # 何が変わるかだけ出す（何も書かない）
just log-sync --no-memo                             # log.csv だけ
just log-sync --repo temp/my-neetcode-submissions   # 自分の提出リポジトリの clone を使う（seiwan 以外）
just log-check                                      # メモの要対応（未同期・難易度の記入待ち・「> 同期」の通知・壊れたマーカー）
just log-due                                        # 記入待ちの行と、復習日が来た問題（末尾にメモの要対応の件数）
```

- スクリプトは [scripts/neetlog.py](scripts/neetlog.py)（標準ライブラリだけ）。既定のパス（`neetcode-submissions/`・`problems/log.csv`・`neetcode-notes/`）は、スクリプトを含むリポジトリのルート（`git rev-parse --show-toplevel`）から決めるので、どこで実行しても leet を指す。`--log`・`--notes` で変えられる
- 対象はサブモジュールでチェックアウトしている commit（`HEAD`）のファイル。提出は `{トピック}/{slug}/submission-N.{ext}`。日付はそのファイルが最後に追加された Sync のコミット日
- `log.csv` の行の重複は `(problem, submission)` で判定する。手で書いた列（`minutes`・`help`・`confidence`・`next_review`・`note`）は依頼がない限り書き換えない。行を足すのは `just log-sync` に任せる。短い一言は `note`、長いメモ・講評は `neetcode-notes/`
- `just log-sync` は `git submodule update --remote` で参照を進める。leet にサブモジュールの差分が出たら、leet でコミットしてよい（AGENTS.md「neetcode-submissions/」）
- **メモの同期は Git 管理のファイルを書き換える。** `git diff neetcode-notes` で確かめてからコミットする（同期はコミットしない）
- 復習日が来た問題を解き直すときは、`problems/nc-{slug}/` が無ければ `just nc {slug}` で取得する

## メモの同期の規則

提出の節はマーカー行 `<!-- nc-sub repo=... path="..." blob=... date=... -->` で照合する。キーは `repo`（`owner/repo`。GitHub 以外の remote は `local/{フォルダ名}`）と `path`。見出しの文字やマーカーの無い節・別解ファイルは見ない。

| 状態 | 同期がすること |
| --- | --- |
| 問題のフォルダが無い | フォルダと雛形の `README.md` を作る。見出しはスラッグからの仮の名前、`difficulty` は空（`just log-check` に出る。同期はネットワークを使わない） |
| 提出があり、節が無い | 「提出」節の末尾（次の `## ` 見出しの前、無ければファイル末尾）に節を足す |
| 節があり、blob が同じ | 何もしない |
| 節があり、blob が違う | マーカーの `blob`・`date` とリンクの commit を更新し、リンク行の下に `> 同期 {今日}: 提出コードが変わった（旧 {blob}）` を足す。本文は触らない |
| 節があり、提出が消えた | マーカーに `removed={今日}` を足し、`> 同期 {今日}: 提出が消えた` を足す。節とリンク（commit 固定なので開ける）は残す |
| `removed` 付きの節の提出が戻った | `removed` を外し、`> 同期 {今日}: 提出が戻った` を足す。blob も違えば上の「blob が違う」も合わせて行う |
| 同じ `repo`・`path` のマーカーが2つ以上ある／「提出」節が無い | そのファイルは書き換えず、`sync`・`check` で警告する |

- 書き換えるのはマーカー行・リンク行・`> 同期` 行・frontmatter の `updated`（中身を変えたときだけ）と `authors`（節を足した人がいなければ追加）・`neetcode-notes/README.md` の一覧の表だけ。二重に実行しても結果は変わらない
- `> 同期` の行は通知。確かめたら消してよい（状態はマーカーに残っているので、再び足されることはない）
- リンクは `https://github.com/{owner}/{repo}/blob/{そのファイルを最後に変えた commit}/{path}`。remote が GitHub でなければリンク行を省く
- `--repo` で別の人の提出リポジトリを渡すと、同じ問題のメモに `### submission-N（{owner}）` の節を別に足す（`neetcode-submissions/` の remote と同じリポジトリなら見出しに owner を付けない）
- Sync がトピックのフォルダを動かすと `path` が変わり、「旧 path の削除＋新 path の追加」になる。自動では付け替えない。メモを移すときは、旧い節のメモ・講評を新しい節へ手で移す
- 変更・削除の検出は `git ls-tree -r -z HEAD` の blob ハッシュ、日付は `git log --diff-filter=A --no-renames`。書くときは一時ファイルに書いてから置き換え、改行コード（CRLF/LF）と BOM を元のまま保つ。中身が変わらないファイルは書き直さない

## 講評の書き先

提出への講評は `neetcode-notes/{slug}/README.md` の、その提出の節の `#### AI 講評` に日付見出し（`##### YYYY-MM-DD`）で追記する。節が無ければ先に `just log-sync`。
