#!/usr/bin/env python3
"""将人工/视觉识别后的行 JSON 写成 Excel。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


DEFAULT_HEADERS = [
    "门店",
    "购买日期",
    "品项名称",
    "数量",
    "金额",
    "图证",
    "图证_2",
    "入库写单号，不入库写不入库",
    "费用类型",
    "费用类型_2",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="将图证识别后的 JSON 行数据写成 Excel。")
    parser.add_argument("input_json", type=Path, help="识别后的 JSON 数组文件")
    parser.add_argument("--output", "-o", type=Path, default=Path("图证识别结果.xlsx"), help="输出 .xlsx 路径")
    parser.add_argument("--headers", nargs="*", help="自定义输出列顺序")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows = json.loads(args.input_json.read_text(encoding="utf-8"))
    headers = args.headers or DEFAULT_HEADERS

    wb = Workbook()
    ws = wb.active
    ws.title = "图证识别结果"
    ws.append(headers)
    for item in rows:
        ws.append([item.get(header) for header in headers])

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for col_idx, header in enumerate(headers, start=1):
        width = 14
        if header in {"门店", "品项名称", "入库写单号，不入库写不入库"}:
            width = 24
        if header.startswith("图证"):
            width = 42
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for cell in row:
            cell.alignment = Alignment(vertical="center")
        for col_idx, header in enumerate(headers, start=1):
            if header == "金额":
                ws.cell(row[0].row, col_idx).number_format = "#,##0.00"
            if "日期" in header:
                ws.cell(row[0].row, col_idx).number_format = "yyyy-mm-dd"

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{ws.max_row}"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(args.output)
    print(f"已写出 {len(rows)} 行: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
