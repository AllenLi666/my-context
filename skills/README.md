# Skills（可复用操作流程）

来源：`~/.codex/skills/`（2026-12-17 复制）。Codex 和 Claude Code 的 Skill 格式相同（文件夹 + SKILL.md），可通用。

| Skill | 用途 |
|---|---|
| `batch-tax-deduction` | 按税号逐户登录电子税务局，采集指定月份抵扣勾选税额、保存原图、生成月度 Excel（只读采集） |
| `excel-to-dataset` | 根据 Excel 里的前端样式截图和指标定义，生成报表数据集结构 |
| `extract-invoice-fields` | 识别电子发票 / 增值税发票 PDF 关键字段，汇总成 Excel |
| `extract-taobao-evidence-rows` | 从 Excel“图证”列的订单截图中抽取明细行 |
| `find-cross-store-price-gaps` | 找出不同门店同名品项的单价差异（过滤零价） |
| `make-hair-color-showcase` | 用真实门店素材做竖版发色特写展示视频 |
| `make-hair-salon-video` | 用美发门店素材做 15/30 秒 9:16 朋友圈案例视频 |
| `split-store-sheets` | Excel 按门店拆分成多个工作表 |
| `tcsl-business-report` | 天财商龙后台查询并导出营业情况明细 |
| `update-memory` | 把工作结论更新到 my-context 记忆仓库，确认后提交推送（说“更新记忆”触发） |
| `video-to-dish-standard` | 根据菜品制作视频整理菜品量化与制作标准（业务核对稿） |

## 注意
- `batch-tax-deduction/assets/accounts.csv`、`mapping.csv` 在仓库里只保留表头。真实税号映射留在本机 `~/.codex/skills/` 里，不上传。
  因此 `scripts/test_batch_tax.py` 里依赖真实映射的测试在仓库副本中不能直接通过。
- 未复制 Codex 自带的系统 Skills（`.system/`），以及 `SKILL_副本*.md`、`SKILL.md.zip` 等备份文件。

## 让工具用上这些 Skill（可选）
- Claude Code：`ln -s ~/my-context/skills/<名字> ~/.claude/skills/<名字>`
- Codex：本机 `~/.codex/skills/` 已有原件；以后想以仓库为准，可改为软链接到这里。
