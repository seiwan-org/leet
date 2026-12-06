---
authors: [seiwan]
created: 2026-11-08
updated: 2026-12-06
---

# ローカルでベンチを取る（時間・メモリを手元で測る）

LeetCode に提出しなくても、手元で「どれくらい速いか」「メモリをどれだけ使うか」「計算量は本当に O(n) か」を確かめる方法。
数値の読み方は [実行時間・メモリの数値の目安](performance-numbers.md) を参照。

## どれを使うか

| やりたいこと | 道具 | 手軽さ |
| --- | --- | --- |
| 1 回だけざっくり時間を測る | `time.perf_counter` | ◎ 標準 |
| 1 行の処理を正確に比べる | `python -m timeit` | ◎ 標準 |
| 計算量を確かめる | `n` を倍々にして時間の比を見る（下のテンプレート） | ◎ 標準 |
| 自分のコードが使ったメモリのピーク | `tracemalloc` | ◎ 標準 |
| プロセス全体のメモリ（LeetCode の表示に近い） | `psutil` | ○ `uv run --with psutil` |
| どの関数が遅いか | `cProfile` | ◎ 標準 |
| どの行が遅いか | `line_profiler` | ○ `uv run --with line_profiler` |
| 統計的にしっかり比べる | `pyperf` | ○ `uv run --with pyperf` |

外部ライブラリも `uv run --with パッケージ名` なら、プロジェクトにインストールせずその場で使える。

## 1. `time.perf_counter` でざっくり測る

```python
import time

t0 = time.perf_counter()
result = Solution().twoSum(nums, target)
print(f"{(time.perf_counter() - t0) * 1000:.2f} ms")
```

- `time.time()` ではなく `perf_counter()` を使う（高分解能で、時計合わせの影響を受けない）
- 1 回だけだとぶれるので、何回か測って**最小値**を見るのがよい（最小値 ≒ 邪魔が入らなかったときの値）

## 2. `timeit` で小さな処理を比べる

コマンドラインから 1 行で測れる。`-s` は準備（計測しない）、最後が計測する文。

```sh
uv run python -m timeit -s "nums = list(range(10**5))" "sum(nums)"
uv run python -m timeit -s "nums = list(range(10**5))" "s = 0" "for x in nums: s += x"
```

```text
200 loops, best of 5: 811 usec per loop
```

- 回数は自動で調整され、「5 回の試行のうち最速の 1 ループあたり時間」が出る
- 「`sum` とループどっちが速い？」「`in list` と `in set` の差は？」のような書き方の比較に向いている

コードの中から使う場合:

```python
import timeit

t = min(timeit.repeat(lambda: sorted(nums), number=10, repeat=5)) / 10
print(f"{t * 1000:.2f} ms")
```

## 3. 計算量を確かめる: `n` を倍々にする

**一番役に立つ方法**。`n` を 2 倍にしたとき時間が何倍になるかで計算量が分かる。

| 時間の比（`n` を 2 倍） | 計算量 |
| --- | --- |
| ほぼ 1 倍 | O(1)、O(log n) |
| 約 2 倍 | O(n) |
| 2 倍ちょっと（2.1〜3 倍） | O(n log n)（キャッシュの影響で大きめに出やすい） |
| 約 4 倍 | O(n^2) |
| 約 8 倍 | O(n^3) |

実測例（Two Sum、n = 1000 → 2000 → 4000）:

```text
総当たり O(n^2)       41 ms → 162 ms → 658 ms   （約 4 倍ずつ）
ハッシュマップ O(n)   0.1 ms → 0.3 ms → 0.7 ms   （約 2 倍ずつ。小さすぎる値は比がぶれやすい）
```

### テンプレート

`solution-1.py` のようにファイル名にハイフンがあると `import` できないので、`runpy.run_path` で読み込む。
スクラッチ用のファイル（例: `bench.py`）に書いてプロジェクトのルートで `uv run python bench.py` で実行する。

```python
import random
import runpy
import time
import tracemalloc

Solution = runpy.run_path("problems/0001-two-sum/solution-1.py")["Solution"]


def make_input(n):
    """制約の範囲でランダムな入力を作る。答えが最後に見つかる最悪ケースにしておく"""
    nums = random.sample(range(-10**9, 10**9), n)
    return nums, nums[-1] + nums[-2]


def bench_time(f, args, repeat=5):
    best = float("inf")
    for _ in range(repeat):
        t0 = time.perf_counter()
        f(*args)
        best = min(best, time.perf_counter() - t0)
    return best * 1000  # ms


def bench_mem(f, args):
    tracemalloc.start()
    f(*args)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1e6  # MB


prev = None
for n in (10**4, 2 * 10**4, 4 * 10**4, 8 * 10**4):
    args = make_input(n)
    ms = bench_time(Solution().twoSum, args)
    mb = bench_mem(Solution().twoSum, args)  # 時間とは別に測る（下の注意を参照）
    ratio = f"x{ms / prev:.1f}" if prev else ""
    print(f"n={n:>6}  {ms:7.2f} ms {ratio:>5}  peak {mb:5.2f} MB")
    prev = ms
```

出力例（ソート + 二ポインタの解答）:

```text
n= 10000     5.84 ms        peak  0.85 MB
n= 20000    14.85 ms  x2.5  peak  1.81 MB
n= 40000    39.79 ms  x2.7  peak  3.75 MB
n= 80000   119.86 ms  x3.0  peak  7.63 MB
```

→ 時間は 2.5〜3 倍ずつ（O(n log n)）、メモリは 2 倍ずつ（O(n) 空間。`(値, 添字)` のタプル列を作っているため）。

### 入力の作り方のコツ

- **制約の最大値**で試す（`n` が小さいと O(n^2) でも速く見える）
- **最悪ケース**を作る: 答えが最後にある、全部同じ値、ソート済み・逆順、すべて負の数 など
- ソート済みの入力はランダムより桁違いに速くソートできる（Timsort）。ランダムと両方試すと偏りに気付ける
- `random.seed(0)` を最初に置くと毎回同じ入力になり、比較しやすい

## 4. `tracemalloc` でメモリのピークを測る

```python
import tracemalloc

tracemalloc.start()
result = Solution().twoSum(nums, target)
current, peak = tracemalloc.get_traced_memory()
tracemalloc.stop()
print(f"peak {peak / 1e6:.2f} MB")
```

- `start()` 以降に Python が確保した分だけを数える → **自分の解答の補助領域**が分かる（入力は先に作っておけば含まれない）
- 「空間 O(1) のつもり」なら、`n` を増やしてもピークがほぼ変わらないことを確認できる
- **注意: `tracemalloc` は動作を遅くする**（手元では O(n^2) の総当たりが約 10 倍遅くなった）。時間とメモリは別々に測る

## 5. `psutil` でプロセス全体のメモリを見る

LeetCode の Memory 表示はインタプリタ込みのプロセス全体。それに近い値を見たいとき。

```sh
uv run --with psutil python -c "import psutil; print(psutil.Process().memory_info().rss / 1e6, 'MB')"
```

```python
import psutil

proc = psutil.Process()
before = proc.memory_info().rss
result = Solution().twoSum(nums, target)
after = proc.memory_info().rss
print(f"RSS {after / 1e6:.1f} MB（増分 {(after - before) / 1e6:.1f} MB）")
```

- 素の Python 起動だけで手元（Windows）では約 21MB。これがベースライン
- RSS は OS から見た量なので、Python が確保して返していない分も含む。細かい比較は `tracemalloc` のほうが向く

## 6. `cProfile` / `line_profiler` で遅い場所を探す

関数単位で、どこに時間を使っているか:

```sh
uv run python -m cProfile -s cumtime bench.py
```

- `ncalls`（呼ばれた回数）と `cumtime`（その関数の中で使った合計時間）を見る
- 再帰が想定より多く呼ばれている（メモ化が効いていない）などがすぐ分かる

行単位で見たいときは `line_profiler`。測りたい関数に `@profile` を付けて:

```sh
uv run --with line_profiler kernprof -l -v bench.py
```

- `@profile` は `kernprof` 経由で実行したときだけ定義される。普通に実行するときは外す

## 7. `pyperf` でしっかり比べる

`timeit` より厳密に、複数プロセスで測って平均 ± 標準偏差を出す。「2 つの書き方の差が誤差かどうか」を見たいとき。

```sh
uv run --with pyperf python -m pyperf timeit --fast -s "a = list(range(10**5))" "sum(a)"
```

```text
Mean +- std dev: 965 us +- 13 us
```

- `--fast` を外すとより時間をかけて精度を上げる
- LeetCode の練習なら `timeit` で十分なことが多い。数 % の差を議論したくなったら使う

## 測るときの注意

- **手元と LeetCode のマシンは違う**。絶対値ではなく「書き方 A と B の比」「`n` を倍にしたときの比」で見る
- 測定中に重い作業（ブラウザ・ビルド）をしているとぶれる。何回か測って最小値を取る
- 最初の 1 回は遅いことがある（キャッシュが温まっていない）。`timeit` が複数回回すのはこのため
- `print` は遅い。計測区間の中に入れない
- 小さな `n`（〜100）では差が出にくい。制約の最大値付近で測る

## 関連問題

- [0001 Two Sum](../../solutions/0001-two-sum/README.md) — 総当たり O(n^2) と ハッシュマップ O(n)、ソート + 二ポインタ O(n log n) を倍々ベンチで比べると違いがはっきり出る
