#!/usr/bin/env python3
"""Run automated video QA (streams, duration, EBU R128 loudness, contact sheet) on a rendered MP4."""
import argparse
import json
import os
import re
import shutil
import subprocess

FFMPEG_DIR_FALLBACK = r"C:\Users\ASUS\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin"


def resolve_bin(name: str) -> str:
    return shutil.which(name) or os.path.join(FFMPEG_DIR_FALLBACK, f"{name}.exe")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    args = ap.parse_args()

    ffmpeg = resolve_bin("ffmpeg")
    ffprobe = resolve_bin("ffprobe")
    probe = json.loads(subprocess.check_output(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", args.video],
        text=True,
    ))
    ebur = subprocess.run(
        [ffmpeg, "-i", args.video, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    summary_block = ebur.split("Summary:")[-1] if "Summary:" in ebur else ebur
    i_m = re.findall(r"I:\s*([-\d.]+)\s*LUFS", summary_block)
    tp_m = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", summary_block)

    sheet = os.path.splitext(args.video)[0] + "_qa_sheet.png"
    subprocess.run(
        [ffmpeg, "-y", "-i", args.video, "-vf", "fps=1/5,scale=360:-1,tile=4x3", "-frames:v", "1", sheet],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    # Also grab 1s-apart consecutive frames (t=0.2, 1.2, 2.2, 3.2) to prove real-time countdown ticking & beat transition!
    timer_sheet = os.path.splitext(args.video)[0] + "_timer_transition_strip.png"
    subprocess.run(
        [ffmpeg, "-y", "-i", args.video, "-vf", "fps=1,scale=360:-1,tile=4x1", "-frames:v", "1", timer_sheet],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    vstream = next(s for s in probe["streams"] if s["codec_type"] == "video")
    print(json.dumps({
        "video": args.video,
        "resolution": f"{vstream['width']}x{vstream['height']}",
        "duration_s": round(float(probe["format"]["duration"]), 2),
        "integrated_lufs": float(i_m[-1]) if i_m else None,
        "true_peak_dbfs": float(tp_m[-1]) if tp_m else None,
        "qa_contact_sheet": sheet,
        "timer_transition_strip": timer_sheet,
    }, indent=2))


if __name__ == "__main__":
    main()
