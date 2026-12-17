# 技术环境与设备

最后核实：2026-12-17（凭证、连接、部署状态不要假定仍有效）

## 原则
- 服务器操作：先检查现状和风险，再给可复制、逐步执行的命令。
- 不假定历史凭证、连接、部署或网络配置仍然有效。

## 环境
- Mac（Intel x64）。系统 python3 版本较旧，跑 Codex 自带脚本时曾需用 Codex 捆绑的 Python 运行时。
- 曾缺少 LibreOffice，DOCX→PDF 转换失败；做转换前先检测可用工具。
- Claude 桌面版的 VM 镜像曾占用大量磁盘（未删除）。

## 服务器与网络
- 阿里云服务器（receipt-platform 部署处），通过 Workbench 操作。
- DigitalOcean VPS 上的 WireGuard 握手 / 速度问题未解决；曾建议轮换私钥，未确认是否执行。
- GitHub 项目 `AllenLi666/vps-kit`：Hysteria2、AmneziaWG、逐设备配置、分流。README 不证明已部署。

## AI 工具
- Codex：全局说明 `~/.codex/AGENTS.md`（已指向本仓库），记忆在 `~/.codex/memories*`。
- Claude Code：`~/.claude/CLAUDE.md`（已指向本仓库）。
- 本仓库就是跨工具的统一记忆。
