#!/usr/bin/env python3
"""将宽表数据源工作表按门店拆分为每个门店一个工作表。"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


INVALID_SHEET_CHARS = re.compile(r"[\[\]:*?/\\]")
DEFAULT_SUMMARY_NAMES = {"合计", "总计", "小计", "汇总", "SUM", "TOTAL"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="从第一个或指定数据源工作表生成每个门店一个工作表。"
    )
    parser.add_argument("input", type=Path, help="输入 .xlsx 工作簿")
    parser.add_argument("--output", "-o", type=Path, help="输出 .xlsx 路径")
    parser.add_argument("--source-sheet", help="数据源 sheet 名称；默认使用第一个 sheet")
    parser.add_argument(
        "--keep-zero",
        action="store_true",
        help="保留门店金额为 0 的行",
    )
    parser.add_argument(
        "--no-sort",
        action="store_true",
        help="保持源表行顺序，不按非营业额金额排序",
    )
    parser.add_argument(
        "--summary-names",
        nargs="*",
        default=sorted(DEFAULT_SUMMARY_NAMES),
        help="这些表头名称会作为汇总列跳过，不生成门店 sheet",
    )
    return parser.parse_args()


def is_blank(value) -> bool:
    return value is None or (isinstance(value, str) and not value.strip())


def numeric_value(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return value
    return None


def should_include_amount(value, keep_zero: bool) -> bool:
    if is_blank(value):
        return False
    number = numeric_value(value)
    if number is None:
        return True
    return keep_zero or number != 0


def base_sheet_title(raw_name: str) -> str:
    base = INVALID_SHEET_CHARS.sub("_", str(raw_name)).strip() or "Store"
    return base[:31]


def safe_sheet_title(raw_name: str, existing: set[str]) -> str:
    base = base_sheet_title(raw_name)
    candidate = base
    suffix = 1
    while candidate in existing:
        marker = f"_{suffix}"
        candidate = f"{base[:31 - len(marker)]}{marker}"
        suffix += 1
    existing.add(candidate)
    return candidate


def copy_dimensions(source_ws, target_ws) -> None:
    for idx in range(1, 5):
        letter = get_column_letter(idx)
        source_dim = source_ws.column_dimensions.get(letter)
        if source_dim and source_dim.width:
            target_ws.column_dimensions[letter].width = source_dim.width
    target_ws.column_dimensions["A"].width = max(target_ws.column_dimensions["A"].width or 0, 36)
    target_ws.column_dimensions["B"].width = max(target_ws.column_dimensions["B"].width or 0, 14)
    target_ws.column_dimensions["C"].width = max(target_ws.column_dimensions["C"].width or 0, 18)
    target_ws.column_dimensions["D"].width = max(target_ws.column_dimensions["D"].width or 0, 12)


def write_row(target_ws, row_idx: int, values: Iterable) -> None:
    for col_idx, value in enumerate(values, start=1):
        target_ws.cell(row_idx, col_idx).value = value


def style_sheet(ws, total_row: int) -> None:
    header_fill = PatternFill("solid", fgColor="D9EAF7")
    header_font = Font(bold=True)
    total_fill = PatternFill("solid", fgColor="FFF2CC")

    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center")

    for row in ws.iter_rows(min_row=2, max_row=total_row, min_col=1, max_col=4):
        row[2].number_format = "#,##0.00"
        row[3].number_format = "0.00%"
        for cell in row:
            cell.alignment = Alignment(vertical="center")

    for cell in ws[total_row]:
        cell.font = Font(bold=True)
        cell.fill = total_fill

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:D{total_row}"


def build_store_sheet(wb, source_ws, store_name: str, store_col: int, args, existing_titles: set[str]) -> str:
    title = safe_sheet_title(store_name, existing_titles)
    if title in wb.sheetnames:
        del wb[title]
    ws = wb.create_sheet(title)
    copy_dimensions(source_ws, ws)

    write_row(ws, 1, ["门店", "标签", store_name, "占比"])

    rows = []
    revenue_row = None
    for source_row in range(2, source_ws.max_row + 1):
        item = source_ws.cell(source_row, 1).value
        label = source_ws.cell(source_row, 2).value
        amount = source_ws.cell(source_row, store_col).value
        if is_blank(item) and is_blank(label):
            continue
        if not should_include_amount(amount, args.keep_zero):
            continue
        row = {
            "source_row": source_row,
            "item": item,
            "label": label,
            "amount": amount,
            "sort_amount": abs(numeric_value(amount) or 0),
        }
        if str(item).strip() == "营业额" and revenue_row is None:
            revenue_row = row
        else:
            rows.append(row)

    if not args.no_sort:
        rows.sort(key=lambda r: (-r["sort_amount"], r["source_row"]))

    output_rows = []
    if revenue_row:
        output_rows.append(revenue_row)
    output_rows.extend(rows)

    for idx, row in enumerate(output_rows, start=2):
        write_row(ws, idx, [row["item"], row["label"], row["amount"], f"=C{idx}/$C$2"])

    total_row = len(output_rows) + 2
    if total_row == 3:
        total_formula = "=0"
    else:
        total_formula = f"=SUM(C3:C{total_row - 1})"
    write_row(ws, total_row, ["合计", None, total_formula, f"=C{total_row}/$C$2"])
    style_sheet(ws, total_row)
    return title


def main() -> int:
    args = parse_args()
    if not args.input.exists():
        print(f"找不到输入文件: {args.input}", file=sys.stderr)
        return 2

    output = args.output or args.input.with_name(f"{args.input.stem}-by-store.xlsx")
    wb = load_workbook(args.input)
    source_ws = wb[args.source_sheet] if args.source_sheet else wb[wb.sheetnames[0]]
    summary_names = {str(name).strip().upper() for name in args.summary_names}

    store_headers = []
    for col in range(3, source_ws.max_column + 1):
        header = source_ws.cell(1, col).value
        if is_blank(header):
            continue
        normalized = str(header).strip().upper()
        if normalized in summary_names:
            continue
        store_headers.append((str(header).strip(), col))

    if not store_headers:
        print("没有在数据源表头行找到门店列。", file=sys.stderr)
        return 3

    source_title = source_ws.title
    existing_titles = {name for name in wb.sheetnames if name != source_title}
    store_names = {name for name, _ in store_headers}
    store_base_names = {base_sheet_title(name) for name, _ in store_headers}
    for sheet_name in list(wb.sheetnames):
        if sheet_name != source_title and (sheet_name in store_names or sheet_name in store_base_names):
            del wb[sheet_name]
            existing_titles.discard(sheet_name)

    created = []
    for store_name, col in store_headers:
        created.append(build_store_sheet(wb, source_ws, store_name, col, args, existing_titles))

    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    print(f"已在 {output} 生成 {len(created)} 个门店 sheet")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
