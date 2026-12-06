<!-- 取得スクリプト scripts/fetch.py の使い方と注意。雛形の書式は leetcode スキルの scripts/scaffold.py が正本 -->

# 問題を取得する（neetcode スキル）

leet のルートで実行する。`just nc` は `-o problems` 付きで `scripts/fetch.py` を呼ぶ。

```sh
just nc https://neetcode.io/problems/two-integer-sum                  # problems/nc-two-integer-sum/ を作る（既定 python3）
just nc two-integer-sum --lang cpp                                    # 解答ファイルの言語を指定（LeetCode の名前で）
just nc two-integer-sum --solution hashmap                            # 解答ファイルを追加
uv run .claude/skills/neetcode/scripts/fetch.py two-integer-sum       # 標準出力に Markdown を出すだけ
```

- 標準ライブラリだけで書いている（PEP 723 の `dependencies = []`）。`uv run` で実行する
- 雛形（`problem.md`・`approach.md`・`solution-*.{ext}` と「AI 講評」欄）は [leetcode スキルの scripts/scaffold.py](../leetcode/scripts/scaffold.py) を import して作る。leetcode スキルが無いとエラーで止まる。`-o` 指定時は既存ファイルを上書きしない（ふるまいは [leetcode スキルの fetch.md](../leetcode/fetch.md) と同じ）
- NeetCode の非公式 API（`https://neetcode.io/api/getProblemMetadataFunctionHttp`、body は `{"data": {"problemId": slug}}`）で取得し、`scaffold.py` の question dict の形に揃える
  - 説明文は最初から Markdown なので `contentMarkdown` にそのまま入れる。末尾の `<details>` からヒントと推奨計算量を抜き出し（`<b>`・`<code>` などは Markdown に直す）、残りの HTML（トピック・Company Tags）は捨てる
  - 例の Input/Output が ` ```java ` で囲まれているのでプレーンなコードフェンスにする
  - `starterCode` のキーは LeetCode の langSlug に直す（`python`→`python3`、`go`→`golang`）。`--lang` も LeetCode の名前で指定する
- 問題番号が無いので、フォルダ名は `nc-{スラッグ}`（例: `problems/nc-two-integer-sum/`）
- NeetCode のスラッグは LeetCode と別物（例: `two-integer-sum` = LeetCode の `two-sum`）。leetcode.com の URL を渡すとエラーになるので、leetcode スキルの `just lc` を使う
