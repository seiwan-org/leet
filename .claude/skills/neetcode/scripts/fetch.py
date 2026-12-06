# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""NeetCode の問題 URL・スラッグから問題文を Markdown で出力する。LeetCode の問題は leetcode スキルの fetch を使う。

雛形の生成は leetcode スキルの scripts/scaffold.py を import する（leetcode スキルが必要）。

使い方（leet のルートで。`just nc` は `-o problems` 付きで呼ぶ）:
    uv run .claude/skills/neetcode/scripts/fetch.py https://neetcode.io/problems/two-integer-sum   # 標準出力
    uv run .claude/skills/neetcode/scripts/fetch.py two-integer-sum -o problems                    # 学習用フォルダを作成
    uv run .claude/skills/neetcode/scripts/fetch.py two-integer-sum -o problems --lang cpp         # 解答ファイルの言語を指定
    uv run .claude/skills/neetcode/scripts/fetch.py two-integer-sum -o problems --solution hashmap # 解答ファイルを追加
"""

import argparse
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

# 雛形は leetcode スキルの scaffold.py が正本。スキル間の依存を隠さないよう、無ければはっきり止める
SCAFFOLD_DIR = Path(__file__).resolve().parents[2] / "leetcode" / "scripts"
if not (SCAFFOLD_DIR / "scaffold.py").exists():
    sys.exit(f"エラー: leetcode スキルが必要です（{SCAFFOLD_DIR / 'scaffold.py'} がありません）")
sys.path.insert(0, str(SCAFFOLD_DIR))
from scaffold import scaffold, to_markdown  # noqa: E402

API_URL = "https://neetcode.io/api/getProblemMetadataFunctionHttp"

# LeetCode の langSlug -> NeetCode の starterCode のキー（同じものは省略）。scaffold.py は LeetCode の名前で探す
NEETCODE_LANGS = {"python3": "python", "golang": "go"}
FROM_NEETCODE_LANG = {v: k for k, v in NEETCODE_LANGS.items()}

LEETCODE_HINT = "LeetCode の問題は leetcode スキルの fetch を使ってください（スラッグが NeetCode と別物です）"


def extract_slug(url_or_slug: str) -> str:
    m = re.search(r"neetcode\.io/problems/([\w-]+)", url_or_slug)
    if m:
        return m.group(1)
    if "leetcode." in url_or_slug:
        raise ValueError(LEETCODE_HINT)
    if re.fullmatch(r"[\w-]+", url_or_slug):
        return url_or_slug
    raise ValueError(f"問題の URL またはスラッグとして解釈できません: {url_or_slug}")


def inline_html_to_markdown(text: str) -> str:
    """ヒント中の短い HTML（<b>・<code>・<a> など）を Markdown にする。ブロック要素は想定しない。"""
    text = re.sub(r"<code>(.*?)</code>", lambda m: f"`{html.unescape(m.group(1))}`", text, flags=re.S)
    text = re.sub(r"</?(?:b|strong)>", "**", text)
    text = re.sub(r"</?(?:i|em)>", "*", text)
    text = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r"[\2](\1)", text, flags=re.S)
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"<[^>]+>", "", text)
    # 改行・字下げは HTML では空白1つ扱い
    return html.unescape(re.sub(r"\s+", " ", text)).strip()


def fetch_question(slug: str) -> dict:
    """NeetCode の問題を取得し、scaffold.py の question dict の形に揃えて返す。"""
    body = json.dumps({"data": {"problemId": slug}}).encode()
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res).get("data")
    if not data or not data.get("name"):
        raise LookupError(f"問題が見つかりません: {slug}")

    # 説明文は Markdown だが、末尾にトピック・ヒント等が <details> の HTML で入っている
    desc = data.get("description") or ""
    hints = []
    for summary, inner in re.findall(r"<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", desc, re.S):
        summary = summary.strip()
        if summary.startswith("Hint"):
            hints.append(inline_html_to_markdown(inner))
        elif summary.startswith("Recommended"):
            hints.append(inline_html_to_markdown(f"<b>{summary}:</b> {inner}"))
    desc = re.sub(r"<details.*?</details>", "", desc, flags=re.S)
    desc = re.sub(r"<br\s*/?>", "", desc)
    # 例の Input/Output が ```java で囲まれているのでプレーンにする
    desc = re.sub(r"^```java$", "```", desc, flags=re.M)

    slug = data.get("id", slug)
    return {
        "questionFrontendId": None,
        "title": data["name"],
        "titleSlug": slug,
        "difficulty": data.get("difficulty", "-"),
        "contentMarkdown": desc.strip() or None,
        "topicTags": [{"name": t} for t in data.get("topics") or []],
        "hints": hints,
        "codeSnippets": [
            {"langSlug": FROM_NEETCODE_LANG.get(k, k), "code": v}
            for k, v in (data.get("starterCode") or {}).items()
        ],
        "url": f"https://neetcode.io/problems/{slug}",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="NeetCode の問題を Markdown で出力")
    parser.add_argument("url", help="問題の URL またはスラッグ (例: two-integer-sum)")
    parser.add_argument(
        "--lang",
        help="コードテンプレートの言語。LeetCode の名前で指定 (例: python3, cpp, golang)。-o 指定時の既定は python3",
    )
    parser.add_argument(
        "-o", "--out-dir", type=Path, help="指定するとその下に問題ごとの学習用フォルダ nc-{slug}/ を作成"
    )
    parser.add_argument(
        "--solution", metavar="NAME", help="解答ファイル solution-NAME.{ext} を追加 (例: hashmap)"
    )
    args = parser.parse_args()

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
