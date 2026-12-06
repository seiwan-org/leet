# 構成ルールの検査（tools/lint_repo.py）
lint:
    uv run tools/lint_repo.py

# LeetCode の問題を取得して problems/ に学習用フォルダを作る（.claude/skills/leetcode/fetch.md）
lc slug_or_url *args:
    uv run .claude/skills/leetcode/scripts/fetch.py {{slug_or_url}} -o problems {{args}}

# Markdown 中の Mermaid を PNG にして文法エラーと形の崩れを検査する（.claude/skills/diagram/SKILL.md）
mermaid *args:
    uv run .claude/skills/diagram/scripts/check_mermaid.py {{args}}

# NeetCode の提出を problems/log.csv と neetcode-notes/ に取り込む（README「解答記録」・neetcode スキルの submissions.md）。最新の提出を取ってから同期する
log-sync *args:
    git submodule update --remote neetcode-submissions
    uv run .claude/skills/neetcode/scripts/neetlog.py sync {{args}}

# 記入待ちの行と、復習日が来た問題を出す
log-due:
    uv run .claude/skills/neetcode/scripts/neetlog.py due

# NeetCode の問題を取得して problems/nc-{slug}/ を作る（.claude/skills/neetcode/fetch.md）
nc slug_or_url *args:
    uv run .claude/skills/neetcode/scripts/fetch.py {{slug_or_url}} -o problems {{args}}

# neetcode-notes/ の要対応（未同期の提出・難易度の記入待ち・「> 同期」の通知・壊れたマーカー）を出す。何も書き換えない
log-check:
    uv run .claude/skills/neetcode/scripts/neetlog.py check
