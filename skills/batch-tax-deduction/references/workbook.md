# 生成月份sheet

模板含WPS DISPIMG及外部VLOOKUP缓存。为保留9月所有部件，先用Artifact Tool生成新增值，再用标准OOXML定点加入新sheet和图片，不通用重存原文件。

先加载spreadsheets skill及load_workspace_dependencies。按其要求首次author前运行operation marker。在本次工作目录链接bundled node_modules，将scripts/values.mjs复制到该目录执行（不要把symlink打包）。

```bash
python3 scripts/batch_tax.py payload --run /absolute/run/run.json --out /absolute/run/values.json
node /absolute/work/values.mjs /absolute/run/values.json /absolute/run/values.xlsx /absolute/run/preview.png
python3 scripts/batch_tax.py build --run /absolute/run/run.json --values /absolute/run/values.xlsx --out /absolute/outputs/税额汇总.xlsx
python3 scripts/batch_tax.py verify --run /absolute/run/run.json --workbook /absolute/outputs/税额汇总.xlsx
```

只支持本项目已识别列：A序号 B门店 C主体 D税号 E金额 F使用 G净留抵 H备注 I补充。模板列变动先适配，不能猜。新sheet E改本月勾选税额，F/G留空，H网站原图，I状态与范围。新月C/D写已核对的映射值快照，避免依赖缺失的外部文件；原9月公式、缓存和图证均保留。只有complete/no_data写E，partial写I，不混进完整合计。完整采集的详细note保留在run.json，表中简要显示状态、范围和覆盖份数。

build拒绝覆盖已有月份sheet；需要刷新时以原模板重新生成输出。每户原图字节嵌入H对应行，缩放显示、调行高列宽。原图可在Excel放大。其他状态无图也不能沿用9月图片。

查看values预览核对值，再尽可能用Excel/LibreOffice检查最终工作簿的图片位置和可读性。无原生渲染时，运行verify校验图片原字节、锚点、金额、行高、列宽、原9月部件；报告“未做原生Excel视觉验收”，不把values预览冒充最终工作簿渲染。

最终输出xlsx和同名.summary.json，连同evidence原图及run.json可续跑资料交付，不打包accounts.csv或凭据。
