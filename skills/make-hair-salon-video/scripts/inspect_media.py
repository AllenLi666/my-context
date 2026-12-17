#!/usr/bin/env python3
"""Inventory salon media and extract review frames without touching originals."""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mkv"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".webp"}


def probe(path):
    command = [
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=index,codec_type,width,height,r_frame_rate,rotation:stream_tags=rotate",
        "-of", "json", str(path),
    ]
    result = subprocess.run(
        command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True,
    )
    return json.loads(result.stdout)


def extract_frame(path, at, output):
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{at:.3f}", "-i", str(path), "-frames:v", "1",
        "-vf", "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2:color=black",
        str(output),
    ]
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_folder", type=Path)
    parser.add_argument("output_folder", type=Path)
    args = parser.parse_args()

    if not args.input_folder.is_dir():
        parser.error(f"输入文件夹不存在：{args.input_folder}")
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        print("需要安装 FFmpeg，并确保 ffmpeg 与 ffprobe 位于 PATH。", file=sys.stderr)
        return 2

    source = args.input_folder.resolve()
    output = args.output_folder.resolve()
    if output == source or source in output.parents:
        parser.error("检查结果必须放在原素材文件夹之外，避免混入原素材。")
    output.mkdir(parents=True, exist_ok=True)

    files = sorted(p for p in source.rglob("*") if p.is_file())
    records = []
    media_index = 0
    for path in files:
        suffix = path.suffix.lower()
        if suffix not in VIDEO_EXTENSIONS | IMAGE_EXTENSIONS:
            continue
        media_index += 1
        record = {"id": media_index, "path": str(path), "name": path.name, "kind": "image"}
        if suffix in VIDEO_EXTENSIONS:
            try:
                metadata = probe(path)
                duration = float(metadata.get("format", {}).get("duration") or 0)
                video_stream = next(
                    (s for s in metadata.get("streams", []) if s.get("codec_type") == "video"), {}
                )
                record.update({
                    "kind": "video",
                    "duration": round(duration, 3),
                    "width": video_stream.get("width"),
                    "height": video_stream.get("height"),
                    "rotation": video_stream.get("rotation") or video_stream.get("tags", {}).get("rotate", 0),
                })
                frame_times = sorted({max(0.0, duration * ratio) for ratio in (0.15, 0.5, 0.85)})
                thumbnails = []
                for frame_number, at in enumerate(frame_times, 1):
                    thumb = output / f"{media_index:03d}-{frame_number}-{at:.1f}s.jpg"
                    extract_frame(path, at, thumb)
                    thumbnails.append(str(thumb))
                record["thumbnails"] = thumbnails
            except (subprocess.CalledProcessError, ValueError, StopIteration) as exc:
                record["error"] = str(exc)
        else:
            thumb = output / f"{media_index:03d}-image.jpg"
            command = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(path),
                "-frames:v", "1", "-vf",
                "scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2:color=black",
                str(thumb),
            ]
            try:
                subprocess.run(command, check=True)
                record["thumbnails"] = [str(thumb)]
            except subprocess.CalledProcessError as exc:
                record["error"] = str(exc)
        records.append(record)

    inventory = output / "inventory.json"
    inventory.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已检查 {len(records)} 个媒体文件")
    print(f"素材清单：{inventory}")
    print(f"抽帧目录：{output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
