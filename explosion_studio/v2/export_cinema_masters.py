"""Export Dual Broadcast Cinema Masters (Native-Crisp 4K 2160x3840 + Supersampled 1080p 1080x1920) w/ Filmic LUT, Bloom, Halation & Micro-Grain."""

from __future__ import annotations

import subprocess
from pathlib import Path

import imageio_ffmpeg

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
FRAMES_DIR = V2_ROOT / "renders" / "final_full_v2_frames"
AUDIO_M4A = V2_ROOT / "audio" / "v2_watch_patched.m4a"
OUT_4K = V2_ROOT / "HarfenWLaken_Showcase_4K_2160x3840.mp4"
OUT_1080P = V2_ROOT / "HarfenWLaken_Showcase_1080p_1080x1920.mp4"


def _cinema_4k_filtergraph() -> str:
    # Crisp shimmer-free Lanczos upscale + subtle static filmic S-curve + warm color balance (zero bloom/halation/cas/grain)
    return (
        "scale=2160:3840:flags=lanczos+accurate_rnd+full_chroma_int,"
        "curves=m='0/0 0.22/0.195 0.5/0.5 0.78/0.805 1/1',"
        "colorbalance=rm=0.008:gm=0.003:bm=-0.008:rh=0.015:gh=0.007:bh=-0.012,"
        "format=yuv420p"
    )


def main() -> None:
    total_frames = 2020
    tot_sec = round(total_frames / 30.0, 3)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    fg_4k = _cinema_4k_filtergraph()

    # Single-pass split: encode 4K 2160x3840 Master + Supersampled 1080x1920 Reels Master from identical Cinema Grade!
    cmd = [
        ffmpeg, "-y",
        "-framerate", "30",
        "-i", str(FRAMES_DIR / "frame_%04d.png"),
        "-t", f"{tot_sec:.3f}",
        "-i", str(AUDIO_M4A),
        "-filter_complex",
        f"[0:v]{fg_4k},split=2[v4k][v4k_src];[v4k_src]scale=1080:1920:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p[v1080]",
        # 4K Output (Facebook, YouTube Shorts, LinkedIn)
        "-map", "[v4k]", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "5.1",
        "-pix_fmt", "yuv420p", "-crf", "15", "-maxrate", "28M", "-bufsize", "56M",
        "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart",
        str(OUT_4K),
        # 1080p Supersampled Output (Instagram Reels, TikTok)
        "-map", "[v1080]", "-map", "1:a:0",
        "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.2",
        "-pix_fmt", "yuv420p", "-crf", "16", "-maxrate", "14M", "-bufsize", "28M",
        "-preset", "medium",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
        str(OUT_1080P),
    ]
    subprocess.run(cmd, check=True)
    for p in (OUT_4K, OUT_1080P):
        print(f"[Cinema Master] Built {p.name} ({p.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
