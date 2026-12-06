#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Keep a personal solve log for NeetCode submissions (problems/log.csv).

NeetCode's GitHub Sync pushes only the code. Result, time taken, help used and
confidence are not recorded anywhere, so this script keeps them in a CSV:

    sync  Add one row per synced submission file that is not in the log yet.
          Date and problem come from the sync repo's git history; the rest you fill in.
    due   List problems to fill in and problems due for review.

Usage:
    uv run .claude/skills/neetcode/scripts/neetlog.py [--log PATH] sync [--repo PATH] [--all-status]
    uv run .claude/skills/neetcode/scripts/neetlog.py [--log PATH] due

The rules (columns, review intervals, NeetCode settings) are written in README.md
("解答記録"). When they change there, change this script too.
"""

import argparse
import csv
import datetime as dt
import subprocess
import sys
from pathlib import Path

# leet のルート。cwd や置き場所の深さに依らず、このスクリプトを含むリポジトリにする
ROOT = Path(subprocess.run(
    ["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "--show-toplevel"],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout.strip())
DEFAULT_REPO = ROOT / "neetcode-submissions"
DEFAULT_LOG = ROOT / "problems" / "log.csv"

COLUMNS = [
    "date",         # YYYY-MM-DD（提出日。sync が埋める）
    "problem",      # NeetCode のスラッグ（sync が埋める）
    "submission",   # submission-N（sync が埋める。手で足した復習の行は空でよい）
    "result",       # AC / WA / TLE / ...
    "minutes",      # 解き終わるまでの分数
    "help",         # none / hint / solution
    "confidence",   # 1〜5（5 = 何も見ずにすぐ書ける）
    "next_review",  # YYYY-MM-DD。空なら confidence から計算する
    "note",         # 自由メモ（計算量、つまずいた所など）
]

# confidence → 次の復習までの日数
INTERVAL_DAYS = {1: 1, 2: 3, 3: 7, 4: 14, 5: 30}


def read_log(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_log(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def synced_submissions(repo: Path) -> list[tuple[str, str, str]]:
    """(date, problem, submission) for every file the sync added, oldest first."""
    if not (repo / ".git").exists():
        sys.exit(
            f"{repo} is not a git checkout. Run: git submodule update --init neetcode-submissions"
        )
    out = subprocess.run(
        ["git", "-C", str(repo), "log", "--reverse", "--diff-filter=A",
         "--name-only", "--date=short", "--format=@%ad"],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    found, date = [], ""
    for line in out.splitlines():
        if line.startswith("@"):
            date = line[1:]
            continue
        # <topic>/<problem>/submission-N.<ext>
        parts = line.strip().strip('"').split("/")
        if len(parts) == 3 and parts[2].startswith("submission-"):
            found.append((date, parts[1], parts[2].rsplit(".", 1)[0]))
    return found


def cmd_sync(args) -> None:
    rows = read_log(args.log)
    known = {(r["problem"], r["submission"]) for r in rows}
    added = 0
    for date, problem, sub in synced_submissions(args.repo):
        if (problem, sub) in known:
            continue
        rows.append({
            "date": date, "problem": problem, "submission": sub,
            "result": "" if args.all_status else "AC",
        })
        known.add((problem, sub))
        added += 1
    rows.sort(key=lambda r: r["date"])  # 安定ソート。同じ日の中は git の順のまま
    write_log(args.log, rows)
    print(f"{added} row(s) added to {args.log}")


def next_review(row: dict) -> dt.date | None:
    if row.get("next_review"):
        return dt.date.fromisoformat(row["next_review"])
    try:
        days = INTERVAL_DAYS[int(row.get("confidence") or "")]
    except (ValueError, KeyError):
        return None
    return dt.date.fromisoformat(row["date"]) + dt.timedelta(days=days)


def cmd_due(args) -> None:
    rows = read_log(args.log)
    if not rows:
        sys.exit(f"{args.log} is empty. Run `just log-sync` first.")
    today = dt.date.today()

    # 問題ごとの最新の行が未記入なら記入待ち（古い提出の空欄は放っておいてよい）
    last = {r["problem"]: r for r in rows}
    todo = [r for r in last.values() if not r.get("confidence")]
    # 問題ごとに、confidence のある最新の行で復習日を決める
    latest: dict[str, dict] = {}
    for r in rows:
        if r.get("confidence"):
            latest[r["problem"]] = r  # rows は日付順なので後勝ち
    due = sorted(
        ((d, p) for p, r in latest.items() if (d := next_review(r)) and d <= today)
    )

    print(f"## 記入待ち（confidence が空）: {len(todo)}")
    for r in todo:
        print(f"  {r['date']}  {r['problem']}  {r['submission']}")
    print(f"\n## 復習日が来た問題: {len(due)}")
    for d, p in due:
        print(f"  {d}  {p}  https://neetcode.io/problems/{p}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--log", type=Path, default=DEFAULT_LOG, help="log CSV (default: problems/log.csv)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sync", help="add rows for new synced submissions")
    s.add_argument("--repo", type=Path, default=DEFAULT_REPO,
                   help="NeetCode sync repo checkout (default: neetcode-submissions/)")
    s.add_argument("--all-status", action="store_true",
                   help="sync filter is 'all': leave result empty instead of AC")
    s.set_defaults(func=cmd_sync)
    d = sub.add_parser("due", help="list rows to fill in and problems due for review")
    d.set_defaults(func=cmd_due)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
