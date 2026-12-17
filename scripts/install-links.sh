#!/usr/bin/env bash
# 把 Codex 和 Claude Code 的全局说明指向本仓库，并安装提交前检查。
# 已有文件会先备份为 *.bak-日期，不会删除。
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
TS=$(date +%Y%m%d-%H%M%S)

link() { # 目标文件  仓库文件
  local target="$1" src="$2"
  mkdir -p "$(dirname "$target")"
  if [ -L "$target" ]; then rm "$target"
  elif [ -e "$target" ]; then
    if [ -s "$target" ]; then echo "⚠️  $target 有内容，备份为 $target.bak-$TS（请检查里面有没有要合并进仓库的内容）"
    else echo "ℹ️  $target 是空文件，备份为 $target.bak-$TS"; fi
    mv "$target" "$target.bak-$TS"
  fi
  ln -s "$src" "$target"
  echo "✅ $target -> $src"
}

link "$HOME/.codex/AGENTS.md"  "$REPO/AGENTS.md"
link "$HOME/.claude/CLAUDE.md" "$REPO/CLAUDE.md"

chmod +x "$REPO/scripts/check-secrets.sh"
mkdir -p "$REPO/.git/hooks"
printf '#!/usr/bin/env bash\nexec "%s/scripts/check-secrets.sh"\n' "$REPO" > "$REPO/.git/hooks/pre-commit"
chmod +x "$REPO/.git/hooks/pre-commit"
echo "✅ 已安装提交前敏感信息检查"
