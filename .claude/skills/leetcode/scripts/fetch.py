# /// script
# requires-python = ">=3.10"
# dependencies = ["markdownify>=0.13"]
# ///
"""LeetCode の問題 URL・スラッグから問題文を Markdown で出力する。NeetCode の問題は neetcode スキルの fetch を使う。

使い方（leet のルートで。`just lc` は `-o problems` 付きで呼ぶ）:
    uv run .claude/skills/leetcode/scripts/fetch.py https://leetcode.com/problems/two-sum/   # 標準出力
    uv run .claude/skills/leetcode/scripts/fetch.py two-sum -o problems                       # 学習用フォルダを作成
    uv run .claude/skills/leetcode/scripts/fetch.py two-sum -o problems --lang cpp            # 解答ファイルの言語を指定
    uv run .claude/skills/leetcode/scripts/fetch.py two-sum -o problems --solution hashmap    # 解答ファイルを追加
"""

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

from markdownify import markdownify

# PEP 723 のスクリプトはパッケージではないので、同じフォルダの scaffold.py を cwd によらず import できるようにする
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scaffold import scaffold, to_markdown  # noqa: E402

GRAPHQL_URL = "https://leetcode.com/graphql"

QUERY = """
query questionData($titleSlug: String!) {
  question(titleSlug: $titleSlug) {
    questionFrontendId
    title
    titleSlug
    difficulty
    isPaidOnly
    content
    topicTags { name }
    hints
    codeSnippets { langSlug code }
  }
}
"""

NEETCODE_HINT = "NeetCode の問題は neetcode スキルの fetch を使ってください（スラッグが LeetCode と別物です）"


def extract_slug(url_or_slug: str) -> str:
    m = re.search(r"leetcode\.(?:com|cn)/problems/([\w-]+)", url_or_slug)
    if m:
        return m.group(1)
    if "neetcode.io" in url_or_slug:
        raise ValueError(NEETCODE_HINT)
    if re.fullmatch(r"[\w-]+", url_or_slug):
        return url_or_slug
    raise ValueError(f"問題の URL またはスラッグとして解釈できません: {url_or_slug}")


def html_to_markdown(html: str) -> str:
    # 10<sup>4</sup> が "104" にならないよう、先に ^ 記法へ置き換える
    html = re.sub(r"<sup>(.*?)</sup>", r"^\1", html)
    html = re.sub(r"<sub>(.*?)</sub>", r"_\1", html)
    content = markdownify(html, heading_style="ATX", bullets="-")
    content = content.replace("\xa0", " ")
    # "**Follow-up:**Can" のように太字直後に空白がない箇所を補う
    content = re.sub(r"(\*\*[^*\n]+\*\*)(?=\w)", r"\1 ", content)
    return re.sub(r"\n{3,}", "\n\n", content).strip()


def fetch_question(slug: str) -> dict:
    """LeetCode の問題を取得し、本文とヒントを Markdown にした dict（scaffold.py の形）で返す。"""
    body = json.dumps({"query": QUERY, "variables": {"titleSlug": slug}}).encode()
    req = urllib.request.Request(
        GRAPHQL_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Referer": f"https://leetcode.com/problems/{slug}/",
            "User-Agent": "Mozilla/5.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    question = (data.get("data") or {}).get("question")
    if not question:
        raise LookupError(f"問題が見つかりません: {slug}")
    question["url"] = f"https://leetcode.com/problems/{question['titleSlug']}/"
    # 有料会員限定の問題は content が null
    question["contentMarkdown"] = html_to_markdown(question["content"]) if question["content"] else None
    question["hints"] = [markdownify(h).strip() for h in question["hints"] or []]
    return question


def main() -> None:
    parser = argparse.ArgumentParser(description="LeetCode の問題を Markdown で出力")
    parser.add_argument("url", help="問題の URL またはスラッグ (例: two-sum)")
    parser.add_argument("--neetcode", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument(
        "--lang",
        help="コードテンプレートの言語 (例: python3, cpp, java)。-o 指定時の既定は python3",
    )
    parser.add_argument(
        "-o", "--out-dir", type=Path, help="指定するとその下に問題ごとの学習用フォルダを作成"
    )
    parser.add_argument(
        "--solution", metavar="NAME", help="解答ファイル solution-NAME.{ext} を追加 (例: hashmap)"
    )
    args = parser.parse_args()

    if args.neetcode:
        sys.exit(f"エラー: {NEETCODE_HINT}")
    if args.solution and not re.fullmatch(r"[\w-]+", args.solution):
        sys.exit(f"エラー: --solution には英数字・_・- のみ使えます: {args.solution}")

    try:
        q = fetch_question(extract_slug(args.url))
    except (ValueError, LookupError, OSError) as e:
        sys.exit(f"エラー: {e}")

    if args.out_dir:
        scaffold(q, args.out_dir, args.lang or "python3", args.solution)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(to_markdown(q, args.lang))


if __name__ == "__main__":
    main()
