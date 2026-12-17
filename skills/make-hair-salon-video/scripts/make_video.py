#!/usr/bin/env python3
"""Render a vertical salon video from a reviewed JSON edit manifest."""

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".heic", ".webp"}


def srt_time(seconds):
    milliseconds = max(0, round(seconds * 1000))
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    whole_seconds, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d},{milliseconds:03d}"


def write_srt(captions, output):
    blocks = []
    for index, caption in enumerate(captions, 1):
        start = float(caption["start"])
        end = float(caption["end"])
        text = str(caption["text"]).strip()
        if end <= start or not text:
            raise ValueError(f"第 {index} 条字幕的时间或文字无效")
        blocks.append(f"{index}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
    output.write_text("\n".join(blocks), encoding="utf-8")


def run(command):
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--overwrite", action="store_true", help="允许覆盖已存在的输出文件")
    parser.add_argument("--check", action="store_true", help="只检查清单，不生成视频")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        print("需要安装 FFmpeg，并确保 ffmpeg 位于 PATH。", file=sys.stderr)
        return 2
    if not args.manifest.is_file():
        parser.error(f"清单不存在：{args.manifest}")
    if args.output.exists() and not args.overwrite and not args.check:
        parser.error(f"输出已存在：{args.output}；如需覆盖请添加 --overwrite")

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    width = int(data.get("width", 1080))
    height = int(data.get("height", 1920))
    fps = int(data.get("fps", 30))
    transition = float(data.get("transition", 0.35))
    clips = data.get("clips") or []
    if not clips:
        parser.error("清单中没有 clips")
    if width <= 0 or height <= 0 or fps <= 0:
        parser.error("width、height 和 fps 必须为正数")

    resolved_clips = []
    durations = []
    for index, clip in enumerate(clips, 1):
        path = Path(clip["path"]).expanduser().resolve()
        duration = float(clip.get("duration", 0))
        start = float(clip.get("start", 0))
        if not path.is_file():
            parser.error(f"第 {index} 个素材不存在：{path}")
        if duration <= 0 or start < 0:
            parser.error(f"第 {index} 个素材的 start 或 duration 无效")
        resolved_clips.append((path, start, duration, clip.get("fit", "crop")))
        durations.append(duration)

    if len(clips) > 1 and (transition <= 0 or transition >= min(durations)):
        parser.error("transition 必须大于 0，并小于最短镜头时长")
    total_duration = sum(durations) - transition * max(0, len(durations) - 1)
    if total_duration <= 0 or not math.isfinite(total_duration):
        parser.error("计算后的总时长无效")

    music = data.get("music") or {}
    music_path = None
    if music.get("path"):
        music_path = Path(music["path"]).expanduser().resolve()
        if not music_path.is_file():
            parser.error(f"音乐文件不存在：{music_path}")

    captions = data.get("captions") or []
    if captions:
        write_srt(captions, args.output.with_suffix(".srt"))

    print(f"镜头数：{len(clips)}")
    print(f"预计时长：{total_duration:.3f} 秒")
    print(f"音乐：{music_path if music_path else '无'}")
    if args.check:
        print("清单检查通过")
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    command = ["ffmpeg", "-hide_banner", "-y" if args.overwrite else "-n"]
    for path, start, duration, _fit in resolved_clips:
        if path.suffix.lower() in IMAGE_EXTENSIONS:
            command.extend(["-loop", "1", "-framerate", str(fps), "-t", f"{duration:.3f}", "-i", str(path)])
        else:
            command.extend(["-ss", f"{start:.3f}", "-t", f"{duration:.3f}", "-i", str(path)])

    music_input = None
    if music_path:
        music_input = len(resolved_clips)
        command.extend(["-stream_loop", "-1", "-ss", str(float(music.get("start", 0))), "-i", str(music_path)])

    filters = []
    for index, (_path, _start, duration, fit) in enumerate(resolved_clips):
        if fit == "contain":
            geometry = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
            )
        else:
            geometry = (
                f"scale={width}:{height}:force_original_aspect_ratio=increase,"
                f"crop={width}:{height}"
            )
        fade_in = ",fade=t=in:st=0:d=0.25" if index == 0 else ""
        filters.append(
            f"[{index}:v]{geometry},setsar=1,fps={fps},format=yuv420p,"
            f"settb=AVTB,setpts=PTS-STARTPTS{fade_in}[v{index}]"
        )

    current = "v0"
    elapsed = durations[0]
    for index in range(1, len(resolved_clips)):
        offset = elapsed - transition
        output_label = f"x{index}"
        filters.append(
            f"[{current}][v{index}]xfade=transition=fade:duration={transition:.3f}:"
            f"offset={offset:.3f}[{output_label}]"
        )
        current = output_label
        elapsed += durations[index] - transition

    fade_out_start = max(0, total_duration - 0.35)
    filters.append(
        f"[{current}]trim=duration={total_duration:.3f},setpts=PTS-STARTPTS,"
        f"fade=t=out:st={fade_out_start:.3f}:d=0.35[outv]"
    )
    if music_input is not None:
        volume = max(0.0, min(1.0, float(music.get("volume", 0.32))))
        audio_fade_out = max(0, total_duration - 0.8)
        filters.append(
            f"[{music_input}:a]atrim=duration={total_duration:.3f},asetpts=PTS-STARTPTS,"
            f"volume={volume:.3f},afade=t=in:st=0:d=0.4,"
            f"afade=t=out:st={audio_fade_out:.3f}:d=0.8[outa]"
        )

    command.extend(["-filter_complex", ";".join(filters), "-map", "[outv]"])
    if music_input is not None:
        command.extend(["-map", "[outa]", "-c:a", "aac", "-b:a", "192k"])
    else:
        command.append("-an")
    command.extend([
        "-t", f"{total_duration:.3f}", "-c:v", "libx264", "-preset", "medium",
        "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(fps),
        "-movflags", "+faststart", str(args.output),
    ])
    run(command)
    print(f"视频已生成：{args.output}")
    if captions:
        print(f"字幕已生成：{args.output.with_suffix('.srt')}")
    print("发布前请人工检查人物、剪前/过程/剪后状态、裁切、隐私和音乐授权。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
