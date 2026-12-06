#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Lint the layout rules of this repository (solutions/, notes/ and neetcode-notes/).

Usage:
    uv run tools/lint_repo.py [--strict]

The rules are copied from AGENTS.md, solutions/AGENTS.md, notes/README.md and neetcode-notes/AGENTS.md.
Those files are the source of truth: when a rule changes there, change this script too.

Checks:
    - root / solutions / neetcode-notes have AGENTS.md and CLAUDE.md; CLAUDE.md is only `@./AGENTS.md`
    - the first line of the root AGENTS.md links README.md
    - no AGENTS.md / CLAUDE.md below solutions/ and notes/
    - problems/ is not tracked by git (`git ls-files problems` is empty)
    - solutions/{id}/ names match problems/ naming (NNNN-{slug} or nc-{slug})
    - solutions/{id}/ holds README.md and kebab-case *.py only
    - solutions/{id}/README.md frontmatter: authors / created / updated / source / difficulty / patterns,
      difficulty is Easy / Medium / Hard, every pattern is a file in notes/patterns/
    - every solution is listed in solutions/README.md
    - notes/{分類}/{topic}.md: 分類 is python / patterns / algorithms, kebab-case names,
      frontmatter authors / created / updated, listed in notes/README.md
    - neetcode-notes/{slug}/: slug is kebab-case, holds README.md and kebab-case *.py / *.md only,
      README.md frontmatter authors / created / updated / source / difficulty (empty or Easy / Medium / Hard),
      has a `## 提出` heading, listed in neetcode-notes/README.md
    - relative Markdown links resolve (root *.md, solutions/, notes/, neetcode-notes/, and the *.md of the repo's own
      skills .claude/skills/leetcode/ and neetcode/) and never point into problems/

`problems/`, `temp/` and the rest of `.claude/` are not checked.
Problems are printed as `path:line: message`.
Exit code 1 if any error. `--strict` also fails on warnings.
"""

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

import yaml

ROOT = Path(__file__).resolve().parent.parent
CLAUDE_BODY = "@./AGENTS.md"
RULE_FILES = ("AGENTS.md", "CLAUDE.md")
KEBAB = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
SOLUTION_DIR = re.compile(r"^(\d{4}|nc)(-[a-z0-9]+)+$")
NOTE_GROUPS = {"python", "patterns", "algorithms"}
AUTHOR_KEYS = ("authors", "created", "updated")
SOLUTION_KEYS = AUTHOR_KEYS + ("source", "difficulty", "patterns")
MEMO_KEYS = AUTHOR_KEYS + ("source", "difficulty")
MEMO_SECTION = "## 提出"  # neetcode スキルの scripts/neetlog.py が節を足す見出し
DIFFICULTIES = {"Easy", "Medium", "Hard"}
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
# リンクを検査するこのリポジトリ用のスキル（既製・コピーしたスキルは対象外）
LINKED_SKILLS = (".claude/skills/leetcode", ".claude/skills/neetcode")


class Linter:
    def __init__(self, root):
        self.root = root
        self.errors, self.warnings = [], []

    def _fmt(self, path, line, msg):
        rel = path.relative_to(self.root).as_posix() if path != self.root else "."
        return f"{rel}:{line}: {msg}" if line else f"{rel}: {msg}"

    def err(self, path, line, msg):
        self.errors.append(self._fmt(path, line, msg))

    def warn(self, path, line, msg):
        self.warnings.append(self._fmt(path, line, msg))

    # --- helpers -----------------------------------------------------------

    def frontmatter(self, path):
        """Return the frontmatter dict, or None after reporting an error."""
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
        if not match:
            self.err(path, 1, "frontmatter が無い")
            return None
        try:
            data = yaml.safe_load(match.group(1))
        except yaml.YAMLError as e:
            self.err(path, 1, f"frontmatter が YAML として読めない: {e}")
            return None
        if not isinstance(data, dict):
            self.err(path, 1, "frontmatter が key: value の形になっていない")
            return None
        return data

    def check_keys(self, path, data, keys):
        for key in keys:
            if key not in data:
                self.err(path, 1, f"frontmatter に {key} が無い")
        if "authors" in data and not (isinstance(data["authors"], list) and data["authors"]):
            self.err(path, 1, "frontmatter の authors は1人以上の配列にする")
        for key in ("created", "updated"):
            if key in data and not isinstance(data[key], dt.date):
                self.err(path, 1, f"frontmatter の {key} は YYYY-MM-DD にする")

    @staticmethod
    def children(folder):
        return [p for p in sorted(folder.iterdir()) if not p.name.startswith(".")]

    # --- checks ------------------------------------------------------------

    def check_rule_files(self):
        if not (self.root / "README.md").exists():
            self.err(self.root, 0, "必須ファイル README.md が無い")
        for folder in (self.root, self.root / "solutions", self.root / "neetcode-notes"):
            for name in RULE_FILES:
                if not (folder / name).exists():
                    self.err(folder, 0, f"必須ファイル {name} が無い")
            claude = folder / "CLAUDE.md"
            if claude.exists() and claude.read_text(encoding="utf-8").strip() != CLAUDE_BODY:
                self.err(claude, 1, f"CLAUDE.md の中身は `{CLAUDE_BODY}` の1行だけにする")
        agents = self.root / "AGENTS.md"
        if agents.exists():
            lines = [l for l in agents.read_text(encoding="utf-8").splitlines() if l.strip()]
            if not lines or "](README.md)" not in lines[0]:
                self.err(agents, 1, "AGENTS.md の冒頭の行で README.md を指す（共通ベースライン 1）")
        for top, pattern in (("solutions", "*/**/"), ("notes", "**/"), ("neetcode-notes", "*/**/")):
            for name in RULE_FILES:
                for path in sorted((self.root / top).glob(f"{pattern}{name}")):
                    self.err(path, 0, f"{name} はルートと solutions/・neetcode-notes/ の直下にだけ置く")

    def check_problems_untracked(self):
        try:
            out = subprocess.run(
                ["git", "ls-files", "problems"],
                cwd=self.root, capture_output=True, text=True, check=True,
            ).stdout
        except (OSError, subprocess.CalledProcessError) as e:
            self.warn(self.root, 0, f"git ls-files を実行できなかった: {e}")
            return
        for line in out.splitlines()[:5]:
            self.err(self.root / line, 0, "problems/ は Git 外の作業場。追跡しない（git rm --cached）")

    def check_solutions(self):
        solutions = self.root / "solutions"
        index = solutions / "README.md"
        if not index.exists():
            self.err(solutions, 0, "必須ファイル README.md が無い")
        index_text = index.read_text(encoding="utf-8") if index.exists() else ""
        patterns = {p.stem for p in (self.root / "notes" / "patterns").glob("*.md")}
        for folder in self.children(solutions):
            if folder.is_file():
                if folder.name not in ("README.md",) + RULE_FILES:
                    self.err(folder, 0, "solutions/ 直下には README.md・AGENTS.md・CLAUDE.md と問題フォルダだけを置く")
                continue
            if not SOLUTION_DIR.match(folder.name):
                self.err(folder, 0, "フォルダ名は problems/ と同じ NNNN-{slug} か nc-{slug} にする")
            if f"]({folder.name}/README.md)" not in index_text:
                self.err(index, 0, f"{folder.name} が一覧に無い")
            for path in self.children(folder):
                if path.name == "README.md" or (path.is_file() and path.suffix == ".py" and KEBAB.match(path.stem)):
                    continue
                self.err(path, 0, "解法フォルダに置けるのは README.md と {解き方}.py（ケバブケース）だけ")
            readme = folder / "README.md"
            if not readme.exists():
                self.err(folder, 0, "必須ファイル README.md が無い")
                continue
            data = self.frontmatter(readme)
            if data is None:
                continue
            self.check_keys(readme, data, SOLUTION_KEYS)
            if "source" in data and not re.match(r"^https?://", str(data["source"])):
                self.err(readme, 1, "frontmatter の source は問題の URL にする")
            if "difficulty" in data and data["difficulty"] not in DIFFICULTIES:
                self.err(readme, 1, "frontmatter の difficulty は Easy / Medium / Hard にする")
            if "patterns" in data:
                if not isinstance(data["patterns"], list):
                    self.err(readme, 1, "frontmatter の patterns は配列にする（無ければ []）")
                else:
                    for name in data["patterns"]:
                        if name not in patterns:
                            self.err(readme, 1, f"pattern {name} が notes/patterns/ に無い")

    def check_notes(self):
        notes = self.root / "notes"
        index = notes / "README.md"
        index_text = index.read_text(encoding="utf-8") if index.exists() else ""
        if not index.exists():
            self.err(notes, 0, "必須ファイル README.md が無い")
        for group in self.children(notes):
            if group.is_file():
                if group.name != "README.md":
                    self.err(group, 0, "notes/ 直下には README.md と分類フォルダだけを置く")
                continue
            if group.name not in NOTE_GROUPS:
                self.err(group, 0, f"分類は {' / '.join(sorted(NOTE_GROUPS))} のどれかにする")
            for note in self.children(group):
                if not (note.is_file() and note.suffix == ".md"):
                    self.err(note, 0, "ノートは {topic}.md の1ファイルにする")
                    continue
                if not KEBAB.match(note.stem):
                    self.err(note, 0, "ノートのファイル名は英小文字のケバブケースにする")
                if f"]({group.name}/{note.name})" not in index_text:
                    self.err(index, 0, f"{group.name}/{note.name} が一覧に無い")
                if (data := self.frontmatter(note)) is not None:
                    self.check_keys(note, data, AUTHOR_KEYS)

    def check_neetcode_notes(self):
        notes = self.root / "neetcode-notes"
        index = notes / "README.md"
        if not index.exists():
            self.err(notes, 0, "必須ファイル README.md が無い")
        index_text = index.read_text(encoding="utf-8") if index.exists() else ""
        for folder in self.children(notes):
            if folder.is_file():
                if folder.name not in ("README.md",) + RULE_FILES:
                    self.err(folder, 0, "neetcode-notes/ 直下には README.md・AGENTS.md・CLAUDE.md と問題フォルダだけを置く")
                continue
            if not KEBAB.match(folder.name):
                self.err(folder, 0, "フォルダ名は NeetCode のスラッグ（英小文字のケバブケース）にする")
            if f"]({folder.name}/README.md)" not in index_text:
                self.err(index, 0, f"{folder.name} が一覧に無い（just log-sync で足す）")
            for path in self.children(folder):
                if path.name == "README.md" or (
                    path.is_file() and path.suffix in (".py", ".md") and KEBAB.match(path.stem)
                ):
                    continue
                self.err(path, 0, "メモのフォルダに置けるのは README.md とケバブケースの *.py・*.md だけ")
            readme = folder / "README.md"
            if not readme.exists():
                self.err(folder, 0, "必須ファイル README.md が無い")
                continue
            if (data := self.frontmatter(readme)) is not None:
                self.check_keys(readme, data, MEMO_KEYS)
                if "source" in data and not re.match(r"^https?://", str(data["source"])):
                    self.err(readme, 1, "frontmatter の source は問題の URL にする")
                if data.get("difficulty") not in DIFFICULTIES | {None, ""}:
                    self.err(readme, 1, "frontmatter の difficulty は空か Easy / Medium / Hard にする")
            lines = readme.read_text(encoding="utf-8").splitlines()
            if MEMO_SECTION not in (l.rstrip() for l in lines):
                self.err(readme, 0, f"「{MEMO_SECTION}」見出しが無い（同期が提出の節を足せない）")

    def check_links(self):
        problems = (self.root / "problems").resolve()
        files = sorted(self.root.glob("*.md"))
        for top in ("solutions", "notes", "neetcode-notes") + LINKED_SKILLS:
            files += sorted((self.root / top).rglob("*.md"))  # まだ無いフォルダは空になるだけ
        for path in files:
            in_fence = False
            for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if FENCE_RE.match(line):
                    in_fence = not in_fence
                    continue
                if in_fence:
                    continue
                for target in LINK_RE.findall(INLINE_CODE_RE.sub("", line)):
                    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                        continue
                    resolved = (path.parent / unquote(target.split("#", 1)[0])).resolve()
                    if resolved == problems or problems in resolved.parents:
                        self.err(path, no, f"problems/ は Git 外なのでリンクしない: {target}")
                    elif not resolved.exists():
                        self.err(path, no, f"リンク切れ: {target}")

    def run(self):
        self.check_rule_files()
        self.check_problems_untracked()
        if (self.root / "solutions").is_dir():
            self.check_solutions()
        if (self.root / "notes").is_dir():
            self.check_notes()
        if (self.root / "neetcode-notes").is_dir():
            self.check_neetcode_notes()
        self.check_links()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--strict", action="store_true", help="警告でも失敗扱いにする")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    linter = Linter(ROOT)
    linter.run()
    for line in linter.warnings:
        print(f"warn : {line}")
    for line in linter.errors:
        print(f"error: {line}")
    print(f"lint_repo: {len(linter.errors)} error(s), {len(linter.warnings)} warning(s)")
    return 1 if linter.errors or (args.strict and linter.warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
