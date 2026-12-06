# 構成ルールの検査（tools/lint_repo.py）
lint:
    uv run tools/lint_repo.py

# Markdown 中の Mermaid を PNG にして文法エラーと形の崩れを検査する（.claude/skills/diagram/SKILL.md）
mermaid *args:
    uv run .claude/skills/diagram/scripts/check_mermaid.py {{args}}

# NeetCode の提出を problems/log.csv に取り込む（README「解答記録」）。最新の提出を取ってから行を足す
log-sync *args:
    git submodule update --remote neetcode-submissions
    uv run tools/neetlog.py sync {{args}}

# 記入待ちの行と、復習日が来た問題を出す
log-due:
    uv run tools/neetlog.py due
