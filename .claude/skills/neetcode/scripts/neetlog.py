#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Keep a personal solve log and per-problem memos for NeetCode submissions.

NeetCode's GitHub Sync pushes only the code. Result, time taken, help used and
confidence are kept in problems/log.csv (personal, not in git), and longer memos,
summaries and reviews in neetcode-notes/{slug}/README.md (in git):

    sync   Add one log row per submission file that is not in the log yet, and sync the
           "## 提出" section of every memo with the sync repo (added / changed / removed /
           restored submissions). Only marker lines, "> 同期" lines, code link lines,
           frontmatter `updated` / `authors` and the index table are written.
    check  Print what needs attention in the memos (unsynced changes, empty difficulty,
           "> 同期" notices, broken markers). Writes nothing.
    due    List problems to fill in and problems due for review.

Usage:
    uv run .claude/skills/neetcode/scripts/neetlog.py [--log PATH] [--notes DIR] sync [--repo PATH] [--all-status] [--no-memo] [--dry-run]
    uv run .claude/skills/neetcode/scripts/neetlog.py [--notes DIR] check [--repo PATH]
    uv run .claude/skills/neetcode/scripts/neetlog.py [--log PATH] [--notes DIR] due

The rules live in README.md ("解答記録": columns, review intervals, NeetCode settings) and
.claude/skills/neetcode/submissions.md (memo sync rules). When they change, change this script too.
"""

import argparse
import codecs
import csv
import datetime as dt
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

# leet のルート。cwd や置き場所の深さに依らず、このスクリプトを含むリポジトリにする
ROOT = Path(subprocess.run(
    ["git", "-C", str(Path(__file__).resolve().parent), "rev-parse", "--show-toplevel"],
    capture_output=True, text=True, encoding="utf-8", check=True,
).stdout.strip())
DEFAULT_REPO = ROOT / "neetcode-submissions"
DEFAULT_LOG = ROOT / "problems" / "log.csv"
DEFAULT_NOTES = ROOT / "neetcode-notes"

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

# --- メモの書式（neetcode-notes/AGENTS.md・submissions.md と揃える） ---
SECTION = "## 提出"
NOTICE = "> 同期"
CODE_PREFIX = "コード: "
MARKER_RE = re.compile(r"^<!-- nc-sub (.*?) -->\s*$")
ATTR_RE = re.compile(r'(\w+)=(?:"([^"]*)"|(\S+))')
ATTR_ORDER = ("repo", "path", "blob", "date", "removed")
INDEX_START = "<!-- nc-index:start（just log-sync が書き換える。手で直さない） -->"
INDEX_END = "<!-- nc-index:end -->"
FENCE_RE = re.compile(r"^\s*(```|~~~)")


# --- 提出リポジトリの走査 --------------------------------------------------

@dataclass
class Submission:
    path: str      # {トピック}/{slug}/submission-N.{ext}
    problem: str
    name: str      # submission-N
    blob: str      # 今の blob（全桁）
    date: str      # 最後に追加された日（取れなければ空）
    commit: str    # そのファイルを最後に変えた commit


@dataclass
class Repo:
    id: str                 # owner/repo（GitHub）か local/{フォルダ名}
    owner: str
    link_base: str | None   # https://github.com/owner/repo（GitHub でなければ None）
    subs: list[Submission]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout


def repo_identity(repo: Path) -> tuple[str, str, str | None]:
    try:
        url = git(repo, "remote", "get-url", "origin").strip()
    except subprocess.CalledProcessError:
        url = ""
    m = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    if m:
        owner, name = m.groups()
        return f"{owner}/{name}", owner, f"https://github.com/{owner}/{name}"
    return f"local/{repo.resolve().name}", repo.resolve().name, None


def split_submission(path: str) -> tuple[str, str] | None:
    parts = path.split("/")
    if len(parts) == 3 and parts[2].startswith("submission-"):
        return parts[1], parts[2].rsplit(".", 1)[0]
    return None


def log_first_seen(repo: Path, *extra: str) -> dict[str, tuple[str, str]]:
    """path -> (commit, date) of the newest commit in `git log {extra}` that names the path."""
    out = git(repo, "log", "-z", "--no-renames", "--name-only", "--date=short",
              "--format=@%H@%ad", *extra)
    seen: dict[str, tuple[str, str]] = {}
    head = ("", "")
    for token in out.split("\0"):
        token = token.lstrip("\n")
        if token.startswith("@"):
            _, commit, date = token.split("@", 2)
            head = (commit, date)
        elif token:
            seen.setdefault(token, head)
    return seen


def scan_repo(repo: Path) -> Repo:
    if not (repo / ".git").exists():
        sys.exit(
            f"{repo} is not a git checkout. Run: git submodule update --init neetcode-submissions"
        )
    rid, owner, link_base = repo_identity(repo)
    added = log_first_seen(repo, "--diff-filter=A")
    changed = log_first_seen(repo)
    subs = []
    for entry in git(repo, "ls-tree", "-r", "-z", "HEAD").split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        key = split_submission(path)
        if key is None:
            continue
        subs.append(Submission(
            path=path, problem=key[0], name=key[1], blob=meta.split()[2],
            date=added.get(path, ("", ""))[1], commit=changed.get(path, ("", ""))[0],
        ))
    subs.sort(key=lambda s: (s.date, s.problem, sub_number(s.name)))
    return Repo(rid, owner, link_base, subs)


def sub_number(name: str) -> int:
    m = re.search(r"(\d+)$", name)
    return int(m.group(1)) if m else 0


# --- 解答記録（problems/log.csv） --------------------------------------------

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


def sync_log(args, repo: Repo) -> None:
    rows = read_log(args.log)
    known = {(r["problem"], r["submission"]) for r in rows}
    added = 0
    for s in repo.subs:
        if (s.problem, s.name) in known:
            continue
        rows.append({
            "date": s.date, "problem": s.problem, "submission": s.name,
            "result": "" if args.all_status else "AC",
        })
        known.add((s.problem, s.name))
        added += 1
    rows.sort(key=lambda r: r["date"])  # 安定ソート。同じ日の中は足した順のまま
    if args.dry_run:
        print(f"[dry-run] {added} row(s) would be added to {args.log}")
        return
    write_log(args.log, rows)
    print(f"{added} row(s) added to {args.log}")


# --- テキストファイルの読み書き（改行コードと BOM を保つ） ------------------

@dataclass
class TextFile:
    path: Path
    lines: list[str]
    bom: bool = False
    newline: str = "\n"
    original: bytes | None = None

    @classmethod
    def load(cls, path: Path) -> "TextFile":
        raw = path.read_bytes()
        text = raw.decode("utf-8-sig")
        newline = "\r\n" if "\r\n" in text else "\n"
        return cls(path, text.replace("\r\n", "\n").split("\n"),
                   raw.startswith(codecs.BOM_UTF8), newline, raw)

    def encoded(self) -> bytes:
        data = self.newline.join(self.lines).encode("utf-8")
        return codecs.BOM_UTF8 + data if self.bom else data

    def changed(self) -> bool:
        return self.encoded() != self.original

    def save(self) -> None:
        """中身が変わったときだけ、一時ファイルに書いてから置き換える。"""
        if not self.changed():
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".neetlog-")
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(self.encoded())
            os.replace(tmp, self.path)
        except BaseException:
            Path(tmp).unlink(missing_ok=True)
            raise


# --- メモ（neetcode-notes/{slug}/README.md） ---------------------------------

def parse_marker(line: str) -> dict | None:
    m = MARKER_RE.match(line)
    if not m:
        return None
    return {a.group(1): a.group(2) if a.group(2) is not None else a.group(3)
            for a in ATTR_RE.finditer(m.group(1))}


def format_marker(attrs: dict) -> str:
    keys = [k for k in ATTR_ORDER if k in attrs] + [k for k in attrs if k not in ATTR_ORDER]
    parts = []
    for k in keys:
        v = attrs[k]
        parts.append(f'{k}="{v}"' if (k == "path" or not v or " " in v) else f"{k}={v}")
    return f"<!-- nc-sub {' '.join(parts)} -->"


def code_line(repo: Repo, s: Submission) -> str | None:
    if not repo.link_base or not s.commit:
        return None
    return f"{CODE_PREFIX}[{s.path.rsplit('/', 1)[1]}]({repo.link_base}/blob/{s.commit}/{quote(s.path)})"


def section_range(lines: list[str], heading: str) -> tuple[int, int] | None:
    """(見出しの行, 次の `## ` 見出しの行か末尾)。コードブロックの中は見ない。"""
    start, in_fence = None, False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence or not line.startswith("## "):
            continue
        if start is not None:
            return start, i
        if line.rstrip() == heading:
            start = i
    return (start, len(lines)) if start is not None else None


def frontmatter_range(lines: list[str]) -> tuple[int, int] | None:
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return 0, i
    return None


def frontmatter_value(lines: list[str], key: str) -> str | None:
    fm = frontmatter_range(lines)
    if not fm:
        return None
    for line in lines[fm[0] + 1:fm[1]]:
        if line.startswith(f"{key}:"):
            return line.split(":", 1)[1].strip()
    return None


def set_frontmatter(lines: list[str], key: str, value: str) -> None:
    fm = frontmatter_range(lines)
    if not fm:
        return
    for i in range(fm[0] + 1, fm[1]):
        if lines[i].startswith(f"{key}:"):
            lines[i] = f"{key}: {value}"
            return


def add_author(lines: list[str], user: str) -> None:
    value = frontmatter_value(lines, "authors")
    m = re.fullmatch(r"\[(.*)\]", value or "")
    if not user or not m:
        return
    names = [n.strip() for n in m.group(1).split(",") if n.strip()]
    if user not in names:
        set_frontmatter(lines, "authors", f"[{', '.join(names + [user])}]")


def title_of(lines: list[str], fallback: str) -> str:
    fm = frontmatter_range(lines)
    for line in lines[(fm[1] + 1 if fm else 0):]:
        if line.startswith("# "):
            return line[2:].strip()
    return fallback


def new_memo(slug: str, user: str, today: str) -> list[str]:
    title = " ".join(w.capitalize() for w in slug.split("-"))
    return [
        "---",
        f"authors: [{user}]",
        f"created: {today}",
        f"updated: {today}",
        f"source: https://neetcode.io/problems/{slug}",
        "difficulty:",
        "---",
        "",
        f"# {title}",
        "",
        "## まとめ",
        "",
        "<!-- 解き方の要点・別解の比較・関連する問題やノートなど。自由に書く（neetcode-notes/AGENTS.md） -->",
        "",
        SECTION,
        "",
    ]


@dataclass
class Report:
    actions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def sync_memo(tf: TextFile, slug: str, repo: Repo, primary: str | None, subs: list[Submission],
              user: str, today: str, rel: str, report: Report) -> None:
    lines = tf.lines
    markers: dict[tuple[str, str], list[int]] = {}
    for i, line in enumerate(lines):
        if (attrs := parse_marker(line)) is not None:
            markers.setdefault((attrs.get("repo", ""), attrs.get("path", "")), []).append(i)
    dups = [k for k, v in markers.items() if len(v) > 1]
    if dups:
        for k in dups:
            report.warnings.append(f"{rel}: 同じ提出のマーカーが {len(markers[k])} つある（{k[1]}）。書き換えない")
        return
    if section_range(lines, SECTION) is None:
        report.warnings.append(f"{rel}: 「{SECTION}」見出しが無い。書き換えない")
        return

    by_path = {s.path: s for s in subs}
    touched = False

    # 既にある節（下から処理して、行を足しても上の行番号がずれないようにする）
    for (rid, path), (i,) in sorted(markers.items(), key=lambda kv: -kv[1][0]):
        if rid != repo.id:
            continue
        attrs = parse_marker(lines[i])
        s = by_path.get(path)
        notices = []
        if s is None:
            if "removed" not in attrs:
                attrs["removed"] = today
                notices.append("提出が消えた")
        else:
            if "removed" in attrs:
                del attrs["removed"]
                notices.append("提出が戻った")
            old = attrs.get("blob", "")
            if not old or not s.blob.startswith(old):
                attrs["blob"] = s.blob[:7]
                attrs["date"] = s.date
                notices.insert(0, f"提出コードが変わった（旧 {old or '-'}）")
                new_code = code_line(repo, s)
                if new_code and i + 1 < len(lines) and lines[i + 1].startswith(CODE_PREFIX):
                    lines[i + 1] = new_code
        if not notices:
            continue
        lines[i] = format_marker(attrs)
        # 通知はコードのリンク行の下（引用の続きにリンク行が吸い込まれないように）。新しいものが上
        at = i + 2 if i + 1 < len(lines) and lines[i + 1].startswith(CODE_PREFIX) else i + 1
        for note in reversed(notices):
            lines.insert(at, f"{NOTICE} {today}: {note}")
        report.actions.append(f"{rel}: {path.rsplit('/', 1)[1]} — {' / '.join(notices)}")
        touched = True

    # 節の無い提出を「提出」節の末尾に足す
    new = [s for s in subs if (repo.id, s.path) not in markers]
    if new:
        start, end = section_range(lines, SECTION)
        body = lines[start:end]
        while body and not body[-1].strip():
            body.pop()
        suffix = "" if primary is None or repo.id == primary else f"（{repo.owner}）"
        for s in sorted(new, key=lambda s: sub_number(s.name)):
            block = ["", f"### {s.name}{suffix}",
                     format_marker({"repo": repo.id, "path": s.path, "blob": s.blob[:7], "date": s.date})]
            if code := code_line(repo, s):
                block.append(code)
            block += ["", "#### メモ", "", "#### AI 講評"]
            body += block
            report.actions.append(f"{rel}: {s.name} の節を足した")
        body.append("")
        lines[start:end] = body  # 末尾の "" は、次の見出しの前の空行かファイル末尾の改行になる
        add_author(lines, user)
        touched = True

    if touched:
        set_frontmatter(lines, "updated", today)


def index_rows(notes: Path) -> list[str]:
    rows = []
    for folder in sorted(p for p in notes.iterdir() if p.is_dir() and not p.name.startswith(".")):
        readme = folder / "README.md"
        if not readme.exists():
            continue
        lines = TextFile.load(readme).lines
        dates = [a.get("date", "") for line in lines if (a := parse_marker(line)) and "removed" not in a]
        last = max((d for d in dates if d), default="")
        diff = frontmatter_value(lines, "difficulty") or ""
        rows.append(f"| [{title_of(lines, folder.name)}]({folder.name}/README.md) | {diff} | {last} |")
    return ["| 問題 | 難易度 | 最終提出日 |", "| --- | --- | --- |"] + rows


def sync_index(notes: Path, report: Report, dry_run: bool) -> None:
    path = notes / "README.md"
    if path.exists():
        tf = TextFile.load(path)
    else:
        tf = TextFile(path, ["# neetcode-notes", "", INDEX_START, INDEX_END, ""])
    starts = [i for i, l in enumerate(tf.lines) if l.strip() == INDEX_START]
    ends = [i for i, l in enumerate(tf.lines) if l.strip() == INDEX_END]
    if len(starts) != 1 or len(ends) != 1 or ends[0] < starts[0]:
        report.warnings.append(f"{path.name}: 一覧のマーカー行（nc-index:start / end）が1組ない。一覧を書き換えない")
        return
    tf.lines[starts[0] + 1:ends[0]] = index_rows(notes)
    if tf.changed():
        report.actions.append(f"{notes.name}/README.md: 一覧を更新した")
        if not dry_run:
            tf.save()


def sync_memos(notes: Path, repo: Repo, dry_run: bool) -> Report:
    report = Report()
    today = dt.date.today().isoformat()
    try:
        user = subprocess.run(["git", "config", "user.name"], capture_output=True,
                              text=True, encoding="utf-8").stdout.strip()
    except OSError:
        user = ""
    primary = repo_identity(DEFAULT_REPO)[0] if (DEFAULT_REPO / ".git").exists() else None

    subs_by_problem: dict[str, list[Submission]] = {}
    for s in repo.subs:
        subs_by_problem.setdefault(s.problem, []).append(s)
    existing = {p.name for p in notes.iterdir() if p.is_dir() and (p / "README.md").exists()} if notes.is_dir() else set()

    for slug in sorted(existing | set(subs_by_problem)):
        path = notes / slug / "README.md"
        rel = f"{notes.name}/{slug}/README.md"
        if path.exists():
            tf = TextFile.load(path)
        else:
            tf = TextFile(path, new_memo(slug, user, today))
            report.actions.append(f"{rel}: 作った")
        sync_memo(tf, slug, repo, primary, subs_by_problem.get(slug, []), user, today, rel, report)
        if not dry_run:
            tf.save()
    # dry-run では作ったつもりのメモを書かないので、一覧は既にあるメモだけで数える
    if not dry_run:
        notes.mkdir(parents=True, exist_ok=True)
    if notes.is_dir():
        sync_index(notes, report, dry_run)
    return report


def print_report(report: Report, dry_run: bool) -> None:
    tag = "[dry-run] " if dry_run else ""
    print(f"{tag}memo: {len(report.actions)} change(s)")
    for a in report.actions:
        print(f"  {a}")
    for w in report.warnings:
        print(f"warn: {w}")


def memo_todo(notes: Path) -> list[str]:
    """記入待ち・確認待ち（difficulty が空、> 同期 の行）。"""
    todo = []
    if not notes.is_dir():
        return todo
    for folder in sorted(p for p in notes.iterdir() if p.is_dir() and (p / "README.md").exists()):
        rel = f"{notes.name}/{folder.name}/README.md"
        lines = TextFile.load(folder / "README.md").lines
        if not frontmatter_value(lines, "difficulty"):
            todo.append(f"{rel}:1: difficulty が空（Easy / Medium / Hard）")
        for no, line in enumerate(lines, 1):
            if line.startswith(NOTICE):
                todo.append(f"{rel}:{no}: {line}")
    return todo


# --- サブコマンド ---------------------------------------------------------------

def cmd_sync(args) -> None:
    repo = scan_repo(args.repo)
    sync_log(args, repo)
    if args.no_memo:
        return
    report = sync_memos(args.notes, repo, args.dry_run)
    print_report(report, args.dry_run)
    if report.actions and not args.dry_run:
        print(f"確かめてからコミットする: git diff {args.notes}")


def cmd_check(args) -> None:
    pending = Report()
    if (args.repo / ".git").exists():
        pending = sync_memos(args.notes, scan_repo(args.repo), dry_run=True)
    else:
        print(f"{args.repo} が無いので、未同期の提出は調べない")
    todo = memo_todo(args.notes)
    print(f"## 未同期（just log-sync で反映）: {len(pending.actions)}")
    for a in pending.actions:
        print(f"  {a}")
    print(f"\n## 要対応（記入・確認。確認した「{NOTICE}」の行は消してよい）: {len(todo)}")
    for t in todo:
        print(f"  {t}")
    if pending.warnings:
        print(f"\n## 警告（手で直す）: {len(pending.warnings)}")
        for w in pending.warnings:
            print(f"  {w}")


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
    print(f"\nneetcode-notes の要対応: {len(memo_todo(args.notes))}（詳細は just log-check）")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--log", type=Path, default=DEFAULT_LOG, help="log CSV (default: problems/log.csv)")
    ap.add_argument("--notes", type=Path, default=DEFAULT_NOTES,
                    help="memo folder (default: neetcode-notes/)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    repo_help = "NeetCode sync repo checkout (default: neetcode-submissions/)"
    s = sub.add_parser("sync", help="add log rows and sync memos for synced submissions")
    s.add_argument("--repo", type=Path, default=DEFAULT_REPO, help=repo_help)
    s.add_argument("--all-status", action="store_true",
                   help="sync filter is 'all': leave result empty instead of AC")
    s.add_argument("--no-memo", action="store_true", help="only update the log CSV")
    s.add_argument("--dry-run", action="store_true", help="print what would change, write nothing")
    s.set_defaults(func=cmd_sync)
    c = sub.add_parser("check", help="list memo items that need attention (writes nothing)")
    c.add_argument("--repo", type=Path, default=DEFAULT_REPO, help=repo_help)
    c.set_defaults(func=cmd_check)
    d = sub.add_parser("due", help="list rows to fill in and problems due for review")
    d.set_defaults(func=cmd_due)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
