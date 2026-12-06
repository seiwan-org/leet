全体ルールはルートの [AGENTS.md](../AGENTS.md) を参照。

# solutions の書き方

`problems/`（Git 外の個人の作業場）から、残す価値のある学びだけを昇格して置く。NeetCode の問題は [neetcode-notes/](../neetcode-notes/AGENTS.md)（Git 管理の全問のメモ）も昇格元にする。正解集ではない。昇格の手順は [leetcode スキルの promote.md](../.claude/skills/leetcode/promote.md)。

## 昇格の基準

次のどれかに当てはまる問題だけを昇格する。全問を昇格しない。

- 別の問題でも使える着眼点がある（例: 「相方が決まっている → ハッシュマップで覚えておく」）
- ハマりどころを反例付きで説明できる
- 解き方を複数比べると、計算量・書き方のトレードオフが見える

理由: 解いた問題を全部置くと、読み返す価値のあるものが埋もれる。

## 置き方

```text
solutions/
├── README.md              # 一覧（問題・難易度・パターン）
└── {フォルダ名}/            # problems/ と同じ名前（0001-two-sum、nc-{スラッグ}）
    ├── README.md          # frontmatter と本文
    └── {解き方}.py         # 解法コード。解き方ごとに1ファイル（例: hashmap.py）
```

- フォルダ名は `problems/` と同じにする（取得スクリプトが作る名前。leetcode スキルの `scripts/scaffold.py`）。理由: 作業場と昇格先を対応させる。
- 解法コードのファイル名は英小文字のケバブケースで、解き方を表す名前（`solution-1.py` のような番号は使わない）。
- 昇格したら [README.md](README.md) の一覧に1行足す。

## README.md の frontmatter

```yaml
---
authors: [seiwan]          # 書いた人（git config user.name）。書き足した人を追加していく
created: 2026-12-06        # 昇格した日
updated: 2026-12-06        # 最後に中身を直した日
source: https://leetcode.com/problems/two-sum/   # 問題の URL
difficulty: Easy           # Easy / Medium / Hard
patterns: [hashmap-lookup, two-pointers]          # notes/patterns/ のファイル名（拡張子なし）。無ければ []
---
```

## README.md の本文

見出しはこの順に置く。

1. `# {番号}. {タイトル}`（NeetCode は番号なし）
2. `## 問題` — 問題の URL と、自分の言葉での要約2〜3行。**問題文は貼らない。** 理由: 問題文は第三者の著作物で、取得スクリプト（leetcode・neetcode スキル）でいつでも取得できる。
3. `## 着眼点` — この問題から持ち帰る考え方。別の問題で使える形で書く。
4. `## 解法の比較` — 解き方ごとの時間・空間計算量と一言の表。各行から解法コードへリンクする。
5. `## 落とし穴` — 反例付きで。
6. `## 関連` — `notes/` のノート、似た問題（URL か `solutions/` 内）。

## 解法コード

- 先頭のコメントに、解き方の名前・方針1行・計算量（`# 計算量: 時間 O(n) / 空間 O(n)`）を書く。
- LeetCode にそのまま提出できる `class Solution` の形にする。
- 学習者の作業ファイルの講評欄（AI 講評）は持ち込まない。学びは README.md に書き直す。

## リンク

- `problems/` へはリンクしない。理由: Git 外なので、ほかの人の環境ではリンク切れになる。
- 規約は `tools/lint_repo.py` が検査している。規約を変えたら、スクリプトも同じコミットで直す。
