<!-- 取得スクリプト scripts/fetch.py の使い方と注意。雛形の書式は scripts/scaffold.py が正本 -->

# 問題を取得する（leetcode スキル）

leet のルートで実行する。`just lc` は `-o problems` 付きで `scripts/fetch.py` を呼ぶ。

```sh
just lc https://leetcode.com/problems/two-sum/                       # problems/0001-two-sum/ を作る（既定 python3）
just lc two-sum --lang cpp                                            # 解答ファイルの言語を指定
just lc two-sum --solution hashmap                                    # 解答ファイルを追加
uv run .claude/skills/leetcode/scripts/fetch.py two-sum               # 標準出力に Markdown を出すだけ
```

- 依存は PEP 723 のインラインメタデータ（`fetch.py` の先頭）で管理しているので、`uv run` で実行する。依存を追加するときもそこに書く
- 問題文は非公式の GraphQL API（`https://leetcode.com/graphql`）の `question(titleSlug)` で取得し、`markdownify` で HTML から Markdown に変換している
- `markdownify` に渡す前に `<sup>` / `<sub>` を `^` / `_` に置き換えている（そのままだと `10^4` が `104` になるため）
- 有料会員限定の問題は `content` が null で返ってくる（問題文の代わりに注記が入る）
- `-o` 指定時、既存ファイルは上書きしない（ユーザーの解答・メモを守るため）。2回目以降は `--solution` を付けたときだけ解答ファイルが増える
- フォルダ名は `{4桁の問題番号}-{スラッグ}`。`solutions/` のフォルダ名もこれに合わせる
- NeetCode の URL や `--neetcode` を渡すとエラーになる。NeetCode のスラッグは LeetCode と別物（例: `two-integer-sum` = LeetCode の `two-sum`）なので、neetcode スキルで取得する
- 雛形（`problem.md`・`approach.md`・`solution-*.{ext}` と「AI 講評」欄）は `scripts/scaffold.py` が作る。neetcode スキルも同じものを使うので、書式を変えるときは両方の出力を確かめる
