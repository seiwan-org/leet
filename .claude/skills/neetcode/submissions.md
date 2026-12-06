<!-- 解答記録（problems/log.csv）と scripts/neetlog.py の使い方。列・復習間隔・NeetCode の設定の正本は README「解答記録」。変えたら scripts/neetlog.py も同じコミットで直す -->

# 提出を取り込む・解答記録（neetcode スキル）

NeetCode の GitHub Sync が `neetcode-submissions/`（サブモジュール）へ提出コードを push する。提出ごとの記録（結果・時間・自信度・復習日）は `problems/log.csv`（Git 外。各自のもの）に付ける。列・復習間隔・Sync の設定は [README「解答記録」](../../../README.md#解答記録neetcode) が正本。

```sh
just log-sync                                       # サブモジュールを最新にしてから、新しい提出を log.csv に1行ずつ足す
just log-sync --repo temp/my-neetcode-submissions   # 自分の提出リポジトリの clone を使う（seiwan 以外）
just log-due                                        # 記入待ちの行と、復習日が来た問題を出す
```

- スクリプトは [scripts/neetlog.py](scripts/neetlog.py)（標準ライブラリだけ）。既定のパス（`neetcode-submissions/`・`problems/log.csv`）は、スクリプトを含むリポジトリのルート（`git rev-parse --show-toplevel`）から決めるので、どこで実行しても leet を指す
- 提出は `{トピック}/{slug}/submission-N.{ext}`。日付は Sync のコミット日、行の重複は `(problem, submission)` で判定する
- `log.csv` の手で書いた列（`minutes`・`help`・`confidence`・`next_review`・`note`）は依頼がない限り書き換えない。行を足すのは `just log-sync` に任せる
- `just log-sync` は `git submodule update --remote` で参照を進める。leet にサブモジュールの差分が出たら、leet でコミットしてよい（AGENTS.md「neetcode-submissions/」）
- 復習日が来た問題を解き直すときは、`problems/nc-{slug}/` が無ければ `just nc {slug}` で取得する
