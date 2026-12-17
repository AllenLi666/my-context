#!/usr/bin/env python3
"""从 Excel 图证列中抽取 WPS DISPIMG 图片并生成识别清单。"""

from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from openpyxl import load_workbook
from openpyxl.utils.datetime import from_excel
from PIL import Image, ImageDraw


DISPIMG_RE = re.compile(r'DISPIMG\("([^"]+)"')
NS = {
    "xdr": "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EMBED_ATTR = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="抽取 Excel 图证列中的图片并生成 manifest。")
    parser.add_argument("input", type=Path, help="输入 .xlsx 文件")
    parser.add_argument("--sheet", default="Sheet1", help="工作表名称，默认 Sheet1")
    parser.add_argument("--output-dir", "-o", type=Path, default=Path("evidence_out"), help="输出目录")
    parser.add_argument("--sample-limit", type=int, default=12, help="contact_sheet 最多展示的图片数")
    return parser.parse_args()


def unique_headers(headers: list[str | None]) -> list[str]:
    counts: dict[str, int] = {}
    result: list[str] = []
    for idx, header in enumerate(headers, start=1):
        base = str(header).strip() if header else f"列{idx}"
        counts[base] = counts.get(base, 0) + 1
        result.append(base if counts[base] == 1 else f"{base}_{counts[base]}")
    return result


def display_value(header: str, value):
    if value is None:
        return None
    if "日期" in header and isinstance(value, (int, float)):
        try:
            return from_excel(value).date().isoformat()
        except Exception:
            return value
    return value


def parse_cellimages(xlsx_path: Path) -> dict[str, str]:
    with zipfile.ZipFile(xlsx_path) as archive:
        if "xl/cellimages.xml" not in archive.namelist():
            return {}
        rel_root = ET.fromstring(archive.read("xl/_rels/cellimages.xml.rels"))
        rels = {el.attrib["Id"]: el.attrib["Target"] for el in rel_root}
        root = ET.fromstring(archive.read("xl/cellimages.xml"))
        id_to_target: dict[str, str] = {}
        for pic in root.findall(".//xdr:pic", NS):
            c_nv_pr = pic.find(".//xdr:cNvPr", NS)
            blip = pic.find(".//a:blip", NS)
            if c_nv_pr is None or blip is None:
                continue
            image_id = c_nv_pr.attrib.get("name")
            rel_id = blip.attrib.get(EMBED_ATTR)
            target = rels.get(rel_id or "")
            if image_id and target:
                id_to_target[image_id] = target
        return id_to_target


def extract_dispimg_id(value) -> str | None:
    if not isinstance(value, str):
        return None
    match = DISPIMG_RE.search(value)
    return match.group(1) if match else None


def write_image_from_archive(xlsx_path: Path, target: str, dest: Path) -> None:
    with zipfile.ZipFile(xlsx_path) as archive:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(archive.read(f"xl/{target}"))


def build_contact_sheet(image_paths: list[Path], output_path: Path, limit: int) -> None:
    picks = image_paths[:limit]
    if not picks:
        return
    thumb_w, thumb_h, label_h = 280, 220, 24
    cols = 2
    rows = (len(picks) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * (thumb_h + label_h)), "white")
    draw = ImageDraw.Draw(sheet)
    for idx, path in enumerate(picks):
        img = Image.open(path).convert("RGB")
        img.thumbnail((thumb_w - 10, thumb_h - 10))
        x0 = (idx % cols) * thumb_w
        y0 = (idx // cols) * (thumb_h + label_h)
        draw.text((x0 + 5, y0 + 4), path.parent.name + "/" + path.name[:24], fill=(0, 0, 0))
        sheet.paste(img, (x0 + (thumb_w - img.width) // 2, y0 + label_h + 5))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output_path, quality=90)


def main() -> int:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    image_map = parse_cellimages(args.input)

    workbook = load_workbook(args.input, data_only=False)
    worksheet = workbook[args.sheet]
    raw_headers = [worksheet.cell(1, col).value for col in range(1, worksheet.max_column + 1)]
    headers = unique_headers(raw_headers)
    evidence_cols = [idx + 1 for idx, raw in enumerate(raw_headers) if str(raw).strip() == "图证"]

    rows = []
    all_images: list[Path] = []
    for row_idx in range(2, worksheet.max_row + 1):
        row_dir = args.output_dir / f"row_{row_idx}"
        values = {}
        evidence = []
        has_content = False
        for col_idx, header in enumerate(headers, start=1):
            value = worksheet.cell(row_idx, col_idx).value
            if value is not None:
                has_content = True
            values[header] = display_value(header, value)
        if not has_content:
            continue

        for col_idx in evidence_cols:
            cell_value = worksheet.cell(row_idx, col_idx).value
            image_id = extract_dispimg_id(cell_value)
            if not image_id:
                continue
            target = image_map.get(image_id)
            image_path = None
            if target:
                suffix = Path(target).suffix or ".png"
                image_path = row_dir / f"row{row_idx}_col{col_idx}_{image_id}{suffix}"
                write_image_from_archive(args.input, target, image_path)
                all_images.append(image_path)
            evidence.append({
                "column": col_idx,
                "header": headers[col_idx - 1],
                "image_id": image_id,
                "archive_target": target,
                "image_path": str(image_path) if image_path else None,
            })

        rows.append({"row_number": row_idx, "values": values, "evidence": evidence})

    manifest = {"source": str(args.input), "sheet": args.sheet, "headers": headers, "rows": rows}
    (args.output_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    with (args.output_dir / "manifest.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["row_number", *headers, "evidence_images"])
        for row in rows:
            writer.writerow([
                row["row_number"],
                *[row["values"].get(header) for header in headers],
                ";".join([item["image_path"] or "" for item in row["evidence"]]),
            ])

    build_contact_sheet(all_images, args.output_dir / "contact_sheet.jpg", args.sample_limit)
    print(f"已抽取 {len(all_images)} 张图证图片，行数 {len(rows)}，输出目录: {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
