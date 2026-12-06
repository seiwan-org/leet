# 共通ノート

問題をまたいで使う知識をまとめる場所。解答言語は Python。

## 分類

| フォルダ | 中身 | 例 |
| --- | --- | --- |
| [python/](python/) | Python の書き方・標準ライブラリ | ソート、`collections`、`heapq` |
| [patterns/](patterns/) | 「こういう問題はこう解く」という典型パターン | ハッシュマップで補数を探す、二分探索で答えを決め打つ |
| [algorithms/](algorithms/) | アルゴリズム・データ構造の仕組み | 二分探索、BFS/DFS、Union-Find |

## 一覧

<!-- ノートを追加したらここに 1 行足す -->

### python/

- [benchmarking.md](python/benchmarking.md) — ローカルでベンチを取る（`perf_counter` / `timeit`、`n` を倍々にして計算量を確かめるテンプレート、`tracemalloc` / `psutil`、`cProfile` / `line_profiler`、`pyperf`）
- [bisect.md](python/bisect.md) — `bisect`（`bisect_left` / `bisect_right` の違い、存在判定・個数・floor/ceil、`key=`、`range` で答えを二分探索、`insort`）
- [counter.md](python/counter.md) — `collections.Counter`（個数を数える、`most_common`、0 のキーの扱い、Counter 同士の演算）
- [dict.md](python/dict.md) — `dict`（マップ / ハッシュマップ。取得・追加・削除、`get` / `setdefault`、`defaultdict`、キーにできるもの、対応表・グループ分け・メモ化、`map()` との違い）
- [linked-list.md](python/linked-list.md) — 連結リスト（LeetCode の `ListNode`、たどり方、ダミーノード、反転、fast/slow ポインタ、マージ、テスト用の変換関数）
- [memory-efficiency.md](python/memory-efficiency.md) — メモリ効率（空間計算量の数え方、オブジェクトサイズ、DP の圧縮・in-place・ジェネレータ）
- [performance-numbers.md](python/performance-numbers.md) — 実行時間・メモリの数値の目安（Python は 1 秒に約 10^7 回、制約から計算量を逆算、Memory はベースライン約 17MB からの増分で読む、データ構造ごとの実測サイズ）
- [range.md](python/range.md) — `range`（半開区間 `[start, stop)`、逆順、`range(len())` と `enumerate`、隣どうし・全ペア・窓の回し方、シーケンスとしての O(1) 操作、off-by-one）
- [set.md](python/set.md) — `set`（`in` が O(1)、追加・削除、集合演算、ハッシュ可能な要素と `frozenset`、重複判定）
- [sort.md](python/sort.md) — 配列のソート（`sort` / `sorted` / `key` / 安定ソート）
- [stack.md](python/stack.md) — スタック（`list` の `append` / `pop` / `[-1]`、空チェック、`deque` との使い分け）
- [string.md](python/string.md) — 文字列操作（英数字以外を無視する `isalnum` / 正規表現、`lower` / `casefold`、`ord` / `chr`、`join`）

### patterns/

- [hashmap-lookup.md](patterns/hashmap-lookup.md) — 「見たものを覚えておく」ハッシュマップ
- [two-pointers.md](patterns/two-pointers.md) — 二ポインタ（尺取り法）: ソート済み配列の両端から寄せる

### algorithms/

- [binary-search.md](algorithms/binary-search.md) — 二分探索の仕組みと境界の書き方

## ノートの書き方

- 1 ファイル 1 トピック。ファイル名は英語の kebab-case（例: `two-pointers.md`）
- 先頭に frontmatter を付ける。`authors` は書いた人（`git config user.name`）で、書き足した人を追加していく。`updated` は中身を直した日

  ```yaml
  ---
  authors: [seiwan]
  created: 2026-12-06
  updated: 2026-12-06
  ---
  ```

- 末尾に「関連問題」を置き、[solutions/](../solutions/README.md) の解法か問題の URL へリンクする。`problems/` は Git 外の個人の作業場なので、リンクしない（ほかの人の環境ではリンク切れになる）
