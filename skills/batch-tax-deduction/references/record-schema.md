# 记录与命令

prepare从模板缓存映射建run.json、mapping.csv和不含密码的accounts.csv；脚本拒绝覆盖已有run。税号是唯一键，记录不指定行号。模板路径及SHA256绑定，模板变动需重新建任务或明确迁移。

```bash
python3 scripts/batch_tax.py prepare --template /absolute/template.xlsx --source-sheet 9月 --period 2026-10 --date-to 2026-10-27 --run /absolute/run/run.json
python3 scripts/batch_tax.py record --run /absolute/run/run.json --record /absolute/company.json
python3 scripts/batch_tax.py summary --run /absolute/run/run.json
python3 scripts/batch_tax.py payload --run /absolute/run/run.json --out /absolute/run/values.json
```

单户JSON示例（数字仅示例）：

```json
{
  "tax_no": "模板税号",
  "observed_tax_no": "模板税号",
  "observed_company": "模板会计主体",
  "status": "complete",
  "period": "2026-10",
  "date_from": "2026-10-01",
  "date_to": "2026-10-27",
  "query_status": "未勾选",
  "query_completed": true,
  "queried_invoice_count": 25,
  "covered_invoice_count": 25,
  "invoice_amount_total": "10000.00",
  "tax_total": "600.00",
  "source": "preview",
  "screenshot": "/absolute/evidence/tax-no.png",
  "extra_screenshots": [],
  "collected_at": "2026-10-27T18:00:00+08:00",
  "preview_cancelled": true,
  "note": "已核对25/25，预览后取消，未提交"
}
```

source=preview/table/export。preview完成必须preview_cancelled=true。table/export完成须带invoice_rows：每行invoice_no、amount、effective_tax，按发票号拒绝重复并核对份数和金额。完整成功须查询完成、公司/税号匹配、覆盖份数=总份数>0、原图存在、金额非负且两位小数。

no_data仅限查询成功且份数/金额均0，有截图。partial保留部分数值供复核，但Excel税额列空，状态列写部分覆盖及部分税额。failed/awaiting_login/unsupported必须note，税额空。pending由prepare生成。截图及额外截图哈希由record计算。

record原子更新单户结果，重试替换不累加。当前税款所属期不匹配时不能complete。不要把登录密码、验证码、cookie、token写入JSON。
