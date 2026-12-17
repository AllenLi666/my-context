#!/usr/bin/env python3
"""Render a subtle vertical hair-color showcase with FFmpeg."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_video", type=Path)
    parser.add_argument("output_folder", type=Path)
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds")
    parser.add_argument("--duration", type=float, default=8.0, help="Input segment duration")
    parser.add_argument("--speed", type=float, default=0.9, help="Playback speed; 0.9 is gentle slow motion")
    parser.add_argument("--brightness", type=float, default=0.015, help="FFmpeg eq brightness, -1 to 1")
    parser.add_argument("--saturation", type=float, default=1.04, help="Subtle saturation multiplier")
    args = parser.parse_args()

    if not args.input_video.is_file():
        parser.error("输入视频不存在：%s" % args.input_video)
    if args.duration <= 0:
        parser.error("duration 必须大于 0")
    if not 0.5 <= args.speed <= 1.5:
        parser.error("speed 必须在 0.5 到 1.5 之间")
    if not -0.1 <= args.brightness <= 0.1:
        parser.error("brightness 建议保持在 -0.1 到 0.1 之间")
    if not 0.8 <= args.saturation <= 1.2:
        parser.error("saturation 必须在 0.8 到 1.2 之间，避免改变真实发色")
    if shutil.which("ffmpeg") is None:
        print("未检测到 FFmpeg，请先安装后再生成视频。", file=sys.stderr)
        return 2

    args.output_folder.mkdir(parents=True, exist_ok=True)
    output = args.output_folder / "hair-color-showcase.mp4"
    video_filter = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        "setpts=PTS/{speed},"
        "eq=brightness={brightness}:contrast=1.03:saturation={saturation}:gamma=1.01,"
        "unsharp=5:5:0.35:5:5:0.0,"
        "fps=30,format=yuv420p"
    ).format(speed=args.speed, brightness=args.brightness, saturation=args.saturation)

    command = [
        "ffmpeg", "-hide_banner", "-y",
        "-ss", str(args.start), "-t", str(args.duration),
        "-i", str(args.input_video),
        "-an", "-vf", video_filter,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-movflags", "+faststart", str(output),
    ]
    subprocess.run(command, check=True)
    print("已生成：%s" % output)
    print("发布前请人工检查真实发色、裁切、隐私和顾客授权。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
