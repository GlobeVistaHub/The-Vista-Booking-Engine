"""Composite Locked Shot 1 (f=1..551) + Reverse Pull-Out (f=552..581) + Real 3D Page Curl (f=582..650) with V2 Beat-Locked Audio."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

from composite_shot1 import apply_paper_grade, sample_with_grid

SHOT1_COMP_DIR = V2_ROOT / "renders" / "shot1_comp"
CURL_DIR = V2_ROOT / "renders" / "shot2_curl"
FASH_551 = V2_ROOT / "renders" / "shot1_fashion" / "frame_0551.png"
OUT_COMP_DIR = V2_ROOT / "renders" / "shot1_curl_comp"
PULLOUT_GRID_JSON = V2_ROOT / "renders" / "pullout_grid.json"
V2_AUDIO_MP3 = V2_ROOT / "audio" / "shot1_curl_master_v2.mp3"
OUT_MP4 = V2_ROOT / "preview_shot1_curl_v2.mp4"


def build_pullout_paper_grade(grid_582: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Match native Studio 1 frame_0551 exactly to curved printed paper in shot2_curl/frame_0582.png."""
    nv, nu, _ = grid_582.shape
    vy = np.linspace(0, nv - 1, 1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    vx = np.ones((1280, 1), dtype=np.float32) * np.linspace(0, nu - 1, 720, dtype=np.float32)[None, :]
    sx = map_coordinates(grid_582[:, :, 0], [vy, vx], order=1, mode="nearest")
    sy = map_coordinates(grid_582[:, :, 1], [vy, vx], order=1, mode="nearest")

    d582 = np.asarray(Image.open(CURL_DIR / "frame_0582.png").convert("RGB"), dtype=np.float32)
    s551 = np.asarray(Image.open(FASH_551).convert("RGB"), dtype=np.float32)
    u582 = np.stack([map_coordinates(d582[:, :, c], [sy, sx], order=3, mode="nearest") for c in range(3)], axis=2)

    qs = np.linspace(0.5, 99.5, 101)
    luts = np.zeros((3, 256), dtype=np.float32)
    matched = np.empty_like(s551)
    grid_vals = np.arange(256, dtype=np.float32)
    for c in range(3):
        sq = np.percentile(s551[70:1210, 45:675, c], qs)
        uq = np.percentile(u582[70:1210, 45:675, c], qs)
        lut = np.interp(grid_vals, sq, uq, left=uq[0], right=uq[-1])
        luts[c] = lut
        matched[:, :, c] = np.interp(s551[:, :, c], grid_vals, lut)

    spatial = np.ones_like(s551)
    for c in range(3):
        num = gaussian_filter(u582[:, :, c], sigma=56.0)
        den = np.maximum(gaussian_filter(matched[:, :, c], sigma=56.0), 8.0)
        spatial[:, :, c] = np.clip(num / den, 0.86, 1.14)
    return luts, spatial


def main() -> None:
    if OUT_COMP_DIR.exists():
        shutil.rmtree(OUT_COMP_DIR)
    OUT_COMP_DIR.mkdir(parents=True, exist_ok=True)

    gdata = json.loads(PULLOUT_GRID_JSON.read_text(encoding="utf-8"))
    nv, nu = gdata["nv"], gdata["nu"]
    grid_frames = gdata["frames"]

    flat_u = np.ones((nv, 1), dtype=np.float32) * np.linspace(0.0, 720.0, nu, dtype=np.float32)[None, :]
    flat_v = np.linspace(0.0, 1280.0, nv, dtype=np.float32)[:, None] * np.ones((1, nu), dtype=np.float32)
    flat_grid = np.stack([flat_u, flat_v], axis=2)

    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    screen_xy = (xs_scr, ys_scr)

    s551_arr = np.asarray(Image.open(FASH_551).convert("RGB"), dtype=np.uint8)
    luts, spatial = build_pullout_paper_grade(np.array(grid_frames["582"], dtype=np.float32))

    # 1. Copy locked Shot 1 (f=1..551) untouched!
    for f in range(1, 552):
        fname = f"frame_{f:04d}.png"
        shutil.copy2(SHOT1_COMP_DIR / fname, OUT_COMP_DIR / fname)

    # 2. Reverse Optical Pull-Out (f=552..581) + 3D Curl & Spread 02 (f=582..650)
    for f in range(552, 651):
        fname = f"frame_{f:04d}.png"
        out_p = OUT_COMP_DIR / fname
        curl_p = CURL_DIR / fname
        if f <= 581:
            fg = Image.open(curl_p).convert("RGBA")
            # Smooth exposure grade: 0% paper (pure Studio 1) at f=552 -> 100% paper by f=581!
            t_lit = min(1.0, max(0.0, (f - 552.0) / 29.0))
            w_paper = 0.5 * (1.0 - math.cos(math.pi * t_lit))
            bg_graded = apply_paper_grade(s551_arr, luts, spatial, w_paper)

            grid_f = np.array(grid_frames[str(f)], dtype=np.float32)
            if f <= 564:
                # Reverse lock: flat 720x1280 at f=552 -> exact curved surface over f=552..564
                t_lock = 0.5 * (1.0 + math.cos(math.pi * ((f - 552.0) / 12.0)))
                grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock

            warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
            comp = Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB")
            comp.save(out_p, "PNG")
        else:
            Image.open(curl_p).convert("RGB").save(out_p, "PNG")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        "30",
        "-i",
        str(OUT_COMP_DIR / "frame_%04d.png"),
        "-t",
        "21.667",
        "-i",
        str(V2_AUDIO_MP3),
        "-map",
        "0:v:0",
        "-map",
        "1:a:0",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "17",
        "-preset",
        "medium",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(OUT_MP4),
    ]
    subprocess.run(cmd, check=True)
    print(f"[Composite Shot 1 + PullOut + Curl] Built {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
