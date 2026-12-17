#!/usr/bin/env bash
# 提交前检查暂存区里是否有密钥、令牌、税号、手机号等敏感信息。
# 有 gitleaks 时优先使用（brew install gitleaks），没有时用内置规则。
set -u
cd "$(git rev-parse --show-toplevel)" || exit 1
if command -v gitleaks >/dev/null 2>&1; then
  gitleaks protect --staged --redact -v || { echo "❌ gitleaks 发现疑似敏感信息，已阻止提交"; exit 1; }
fi
# 不区分大小写：密钥、密码类
P1='(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(password|passwd|secret|token|api[_-]?key|密码)[[:space:]]*[:=][[:space:]]*["'"'"']?[^[:space:]"'"'"'<]{6,})'
# 区分大小写：云密钥、统一社会信用代码（税号）、手机号
P2='(AKIA[0-9A-Z]{16}|LTAI[0-9A-Za-z]{12,}|\b9[0-9]{5}[0-9A-Z]{12}\b|\b1[3-9][0-9]{9}\b)'
ADDED=$(git diff --cached -U0 --no-color | grep '^+' | grep -v '^+++' || true)
HITS=$( { echo "$ADDED" | grep -nEi "$P1"; echo "$ADDED" | grep -nE "$P2"; } || true)
if [ -n "$HITS" ]; then
  echo "❌ 暂存内容里疑似有敏感信息（密钥 / 密码 / 税号 / 手机号）："
  echo "$HITS" | cut -c1-160
  echo "请删除或脱敏后再提交。确认是误报可用 git commit --no-verify 跳过。"
  exit 1
fi
echo "✅ 敏感信息检查通过"
