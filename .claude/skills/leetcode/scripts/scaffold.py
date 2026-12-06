"""問題の dict から、problems/ の学習用フォルダ（problem.md・approach.md・solution-*.{ext}）を作る。

サイトに依存しない部分だけを置く。取得スクリプト（leetcode・neetcode スキルの scripts/fetch.py）が import する。
標準ライブラリだけで書く（取得側の依存を持ち込まない）。

受け取る question dict の形:
    questionFrontendId  問題番号の文字列。NeetCode など番号の無い問題は None
    title, titleSlug, difficulty, url
    contentMarkdown     Markdown 済みの問題文。取得できなければ None
    topicTags           [{"name": ...}]
    hints               Markdown 済みのヒントの文字列のリスト
    codeSnippets        [{"langSlug": ..., "code": ...}]。langSlug は LeetCode の名前（python3・golang など）
"""

import sys
from pathlib import Path

# langSlug -> (拡張子, コードフェンス名, 行コメント記号)
LANGS = {
    "python3": ("py", "python", "#"),
    "python": ("py", "python", "#"),
    "cpp": ("cpp", "cpp", "//"),
    "c": ("c", "c", "//"),
    "java": ("java", "java", "//"),
    "csharp": ("cs", "csharp", "//"),
    "javascript": ("js", "javascript", "//"),
    "typescript": ("ts", "typescript", "//"),
    "golang": ("go", "go", "//"),
    "rust": ("rs", "rust", "//"),
    "kotlin": ("kt", "kotlin", "//"),
    "swift": ("swift", "swift", "//"),
    "scala": ("scala", "scala", "//"),
    "dart": ("dart", "dart", "//"),
    "php": ("php", "php", "//"),
    "ruby": ("rb", "ruby", "#"),
}

AI_REVIEW_HEADING = "## AI 講評"
AI_REVIEW_PLACEHOLDER = "<!-- AI が講評を追記する欄。日付見出し（### YYYY-MM-DD）ごとに追記していく -->"


def display_title(q: dict) -> str:
    if q["questionFrontendId"]:
        return f"{q['questionFrontendId']}. {q['title']}"
    return f"{q['title']} (NeetCode)"


def folder_name(q: dict) -> str:
    if q["questionFrontendId"]:
        return f"{int(q['questionFrontendId']):04d}-{q['titleSlug']}"
    # NeetCode には問題番号がないので nc- を付けて区別する
    return f"nc-{q['titleSlug']}"


def find_snippet(q: dict, lang: str) -> str | None:
    snippet = next((s for s in q["codeSnippets"] or [] if s["langSlug"] == lang), None)
    if snippet:
        return snippet["code"].rstrip()
    available = ", ".join(s["langSlug"] for s in q["codeSnippets"] or [])
    print(f"警告: 言語 '{lang}' のテンプレートがありません ({available})", file=sys.stderr)
    return None


def to_markdown(q: dict, lang: str | None, review: bool = False) -> str:
    tags = ", ".join(t["name"] for t in q["topicTags"]) or "-"
    lines = [
        f"# {display_title(q)}",
        "",
        f"- URL: {q['url']}",
        f"- Difficulty: {q['difficulty']}",
        f"- Tags: {tags}",
        "",
        "## Problem",
        "",
    ]

    if q.get("contentMarkdown"):
        lines.append(q["contentMarkdown"])
    else:
        lines.append("_有料会員限定の問題のため、問題文を取得できませんでした。_")

    if q["hints"]:
        lines += ["", "## Hints", ""]
        for i, hint in enumerate(q["hints"], 1):
            lines.append(f"{i}. {hint}")

    if lang:
        code = find_snippet(q, lang)
        if code:
            fence = LANGS.get(lang, (lang, lang, "#"))[1]
            lines += ["", "## Code", "", f"```{fence}", code, "```"]

    if review:
        lines += ["", "---", "", AI_REVIEW_HEADING, "", "<!-- 問題の着眼点・典型パターン・関連問題など -->", ""]

    return "\n".join(lines) + "\n"


def approach_template(q: dict, solution_file: str) -> str:
    return f"""# 解答方針 — {display_title(q)}

## 問題の整理

- 入力:
- 出力:
- 制約から読み取れること:

## 方針 1

- アイデア:
- 計算量: 時間 O(?) / 空間 O(?)
- コード: [{solution_file}](./{solution_file})

## 詰まった点・気づき

-

---

{AI_REVIEW_HEADING}

{AI_REVIEW_PLACEHOLDER}
"""


def solution_template(q: dict, lang: str, name: str) -> str:
    c = LANGS.get(lang, (lang, lang, "#"))[2]
    code = find_snippet(q, lang) or f"{c} TODO"
    bar = f"{c} {'=' * 60}"
    return f"""{c} {display_title(q)} — 解法: {name}
{c} 方針:
{c} 計算量: 時間 O(?) / 空間 O(?)

{code}


{bar}
{c} AI 講評
{c} (AI が講評を追記する欄。日付見出し「--- YYYY-MM-DD ---」ごとに追記していく)
{bar}
"""


def write_if_absent(path: Path, text: str) -> None:
    if path.exists():
        print(f"スキップ (既存): {path}")
        return
    path.write_text(text, encoding="utf-8")
    print(f"作成しました: {path}")


def scaffold(q: dict, out_dir: Path, lang: str, solution: str | None) -> None:
    folder = out_dir / folder_name(q)
    folder.mkdir(parents=True, exist_ok=True)
    ext = LANGS.get(lang, (lang, lang, "#"))[0]

    write_if_absent(folder / "problem.md", to_markdown(q, None, review=True))

    existing = sorted(folder.glob("solution-*"))
    if solution is None:
        if existing:
            # 初回以降は明示的に --solution を指定したときだけ解答ファイルを増やす
            first = existing[0].name
        else:
            first = f"solution-1.{ext}"
            write_if_absent(folder / first, solution_template(q, lang, "1"))
    else:
        first = existing[0].name if existing else f"solution-{solution}.{ext}"
        write_if_absent(folder / f"solution-{solution}.{ext}", solution_template(q, lang, solution))

    write_if_absent(folder / "approach.md", approach_template(q, first))
