#!/usr/bin/env python3
"""识别发票 PDF 字段并生成 Excel 汇总表。"""

from __future__ import annotations

import argparse
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


HEADERS = ["购买方信息名称", "销售方信息名称", "总金额"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="识别发票 PDF 并导出购买方、销售方、总金额 Excel 表。")
    parser.add_argument("inputs", nargs="+", type=Path, help="一个或多个 PDF 文件，或包含 PDF 的目录")
    parser.add_argument("--output", "-o", type=Path, help="输出 .xlsx 路径")
    return parser.parse_args()


def collect_pdfs(inputs: list[Path]) -> list[Path]:
    pdfs: list[Path] = []
    for item in inputs:
        if item.is_dir():
            pdfs.extend(sorted(item.glob("*.pdf")))
        elif item.suffix.lower() == ".pdf":
            pdfs.append(item)
    return pdfs


def extract_text(pdf_path: Path) -> str:
    pages: list[str] = []
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            pages.append(page.extract_text() or "")
    return "\n".join(pages)


def clean_name(value: str | None) -> str:
    if not value:
        return ""
    value = re.sub(r"\s+", "", value)
    value = re.sub(r"(统一社会信用代码|纳税人识别号|项目名称|信$|息$).*", "", value)
    return value.strip(" ：:;；")


def parse_amount(value: str | None) -> float | None:
    if not value:
        return None
    normalized = value.replace(",", "").replace("¥", "").replace("￥", "").strip()
    try:
        return float(Decimal(normalized))
    except (InvalidOperation, ValueError):
        return None


def extract_buyer_seller(text: str) -> tuple[str, str]:
    compact = re.sub(r"[ \t]+", " ", text)

    same_line = re.search(
        r"购\s*名称[:：]\s*(?P<buyer>.*?)\s*销\s*名称[:：]\s*(?P<seller>.*?)(?:\n|统一社会信用代码|项目名称)",
        compact,
        re.S,
    )
    if same_line:
        return clean_name(same_line.group("buyer")), clean_name(same_line.group("seller"))

    names = re.findall(r"名称[:：]\s*([^\n]+)", compact)
    if len(names) >= 2:
        return clean_name(names[0]), clean_name(names[1])

    return "", ""


def extract_total_amount(text: str, pdf_path: Path) -> float | None:
    patterns = [
        r"价税合计.*?[（(]小写[）)]\s*[¥￥]?\s*([0-9,]+(?:\.[0-9]{2})?)",
        r"[（(]小写[）)]\s*[¥￥]?\s*([0-9,]+(?:\.[0-9]{2})?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, re.S)
        if match:
            amount = parse_amount(match.group(1))
            if amount is not None:
                return amount

    # 仅作为最后兜底：有些用户把金额放在文件名中。
    filename_match = re.search(r"([0-9]+(?:\.[0-9]{2}))", pdf_path.stem)
    if filename_match:
        return parse_amount(filename_match.group(1))
    return None


def parse_invoice(pdf_path: Path) -> dict:
    text = extract_text(pdf_path)
    buyer, seller = extract_buyer_seller(text)
    amount = extract_total_amount(text, pdf_path)
    return {
        "购买方信息名称": buyer,
        "销售方信息名称": seller,
        "总金额": amount,
    }


def write_excel(rows: list[dict], output_path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "发票识别结果"
    ws.append(HEADERS)
    for row in rows:
        ws.append([row.get(header) for header in HEADERS])

    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    widths = [30, 30, 14]
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=3):
        row[0].alignment = Alignment(vertical="center")
        row[1].alignment = Alignment(vertical="center")
        row[2].alignment = Alignment(horizontal="right", vertical="center")
        row[2].number_format = "#,##0.00"
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:C{ws.max_row}"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def main() -> int:
    args = parse_args()
    pdfs = collect_pdfs(args.inputs)
    if not pdfs:
        print("没有找到可识别的 PDF 文件。", file=sys.stderr)
        return 2

    output = args.output or Path.cwd() / "发票识别结果.xlsx"
    rows = []
    for pdf_path in pdfs:
        rows.append(parse_invoice(pdf_path))
    write_excel(rows, output)
    print(f"已识别 {len(rows)} 张发票，输出: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
