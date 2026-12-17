"""Read-only evidence extraction. Requires openpyxl; never saves the source workbook."""
import argparse
import hashlib
import json
from pathlib import Path
import openpyxl


def inspect(source, destination):
    source = Path(source).resolve()
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.load_workbook(source, data_only=False)
    cached = openpyxl.load_workbook(source, data_only=True)
    result = {"source_name": source.name, "sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "sheets": []}
    for index, sheet in enumerate(wb, 1):
        item = {"name": sheet.title, "merged_ranges": [str(r) for r in sheet.merged_cells.ranges], "cells": [], "images": []}
        for row in sheet:
            for cell in row:
                if cell.value is None and cell.comment is None:
                    continue
                item["cells"].append({"address": cell.coordinate, "value": cell.value,
                    "formula": cell.value if cell.data_type == "f" else None,
                    "cached_value": cached[sheet.title][cell.coordinate].value if cell.data_type == "f" else None,
                    "style_id": cell.style_id, "number_format": cell.number_format,
                    "comment": cell.comment.text if cell.comment else None})
        # openpyxl exposes embedded image collections through this read-only API.
        for number, picture in enumerate(sheet._images, 1):
            name = f"sheet-{index}-image-{number}.{picture.format}"
            path = destination / name
            path.write_bytes(picture._data())
            anchor = picture.anchor
            marker = getattr(anchor, "_from", None)
            item["images"].append({"path": str(path), "anchor":
                {"row_1based": marker.row + 1, "col_1based": marker.col + 1} if marker is not None else str(anchor),
                "width": picture.width, "height": picture.height})
        result["sheets"].append(item)
    wb.close()
    cached.close()
    target = destination / "workbook-evidence.json"
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps({"evidence": str(target), "sheets": [{"name": s["name"], "cells": len(s["cells"]), "images": len(s["images"])} for s in result["sheets"]]}, ensure_ascii=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    inspect(args.source, args.out)
