"""Composite Locked Shot 1 -> Perfume -> Updated 45f Spread 03 Curl/Dive -> Cycles Studio 3 Watch (`40.20s`)."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
BASE_COMP_DIR = V2_ROOT / "renders" / "shot1_to_watch_curl_comp"
WATCH_DIR = V2_ROOT / "renders" / "shot3_watch"
OUT_COMP_DIR = V2_ROOT / "renders" / "shot1_to_shot3_comp"
V2_AUDIO_MP3 = V2_ROOT / "audio" / "shot1_curl_master_v2.mp3"
OUT_MP4 = V2_ROOT / "preview_shot1_to_shot3_v2.mp4"


def main() -> None:
    if OUT_COMP_DIR.exists():
        shutil.rmtree(OUT_COMP_DIR)
    OUT_COMP_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Frames 1..1001 from verified Shot 1 -> Perfume -> 45f Spread 03 Dive
    for f in range(1, 1002):
        fname = f"frame_{f:04d}.png"
        shutil.copy2(BASE_COMP_DIR / fname, OUT_COMP_DIR / fname)

    # 2. Frames 1002..1247 from Cycles Studio 3 Watch (src 0000..0245)
    for src_f in range(0, 246):
        out_f = 1002 + src_f
        shutil.copy2(WATCH_DIR / f"frame_{src_f:04d}.png", OUT_COMP_DIR / f"frame_{out_f:04d}.png")

    total_frames = 1247
    tot_sec = round(total_frames / 30.0, 3)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y", "-framerate", "30",
        "-i", str(OUT_COMP_DIR / "frame_%04d.png"),
        "-t", f"{tot_sec:.3f}",
        "-i", str(V2_AUDIO_MP3),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    subprocess.run(cmd, check=True)
    print(f"[Composite -> Studio 3 Watch] Built {OUT_MP4} ({tot_sec:.2f}s, {OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
