# my-context：我的跨 AI 记忆仓库

一个仓库，所有 AI 共用。换任何 AI，只要让它先读 `AGENTS.md`。

## 结构
```
AGENTS.md        给所有 AI 的总说明和索引（唯一真本）
CLAUDE.md        Claude Code 入口，只导入 AGENTS.md
profile/         我是谁、沟通与协作方式
projects/        各项目的背景、口径、状态（标注【事实】【计划】【待核实】）
skills/          可复用操作流程（从 Codex 迁入）
logs/            按月记录重要进展
archive/         Codex 原始记忆备份（已脱敏，只作查阅，不是规则）
scripts/         安装软链接、提交前敏感信息检查
```

## 各工具怎么接入
| 工具 | 方式 |
|---|---|
| Codex | `~/.codex/AGENTS.md` → 软链接到本仓库 `AGENTS.md`（运行 `scripts/install-links.sh`） |
| Claude Code | `~/.claude/CLAUDE.md` → 软链接到本仓库 `CLAUDE.md`（同上） |
| Claude 网页 / App | 设置里的个人偏好写一句“完整背景见 GitHub 私有仓库 AllenLi666/my-context，先读 AGENTS.md”，需要时连接 GitHub |
| 其他 AI | 对话开头发：先读 my-context 仓库的 AGENTS.md |

## 安全规则
- 仓库必须是 **Private**。
- 不放：账号、密码、令牌、验证码、密钥、税号映射、客户原始数据、发票/票据原件。
- 原件（PPT、Excel、图片）留在本地或 OSS，这里只写摘要和路径。
- 每次提交前自动运行 `scripts/check-secrets.sh`（安装脚本会配置 git hook）。

## 日常更新
```bash
cd ~/my-context && git add -A && git commit -m "更新：xxx" && git push
```
