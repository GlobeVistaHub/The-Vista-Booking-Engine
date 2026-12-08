"""Composite Locked Shot 1 (1..551) -> Reverse Pull-Out (552..581) -> Flush-Spine 3D Curl & Spread 02 (582..649) -> Page 04 Optical Dive (650..666) -> Studio 2 Perfume (667..780)."""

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
from composite_shot1_plus_curl import build_pullout_paper_grade

SHOT1_COMP_DIR = V2_ROOT / "renders" / "shot1_comp"
CURL_DIR = V2_ROOT / "renders" / "shot2_curl"
PERFUME_DIR = V2_ROOT / "renders" / "shot2_perfume"
FASH_551 = V2_ROOT / "renders" / "shot1_fashion" / "frame_0551.png"
OUT_COMP_DIR = V2_ROOT / "renders" / "shot1_to_shot2_comp"
PULLOUT_GRID_JSON = V2_ROOT / "renders" / "pullout_grid.json"
DIVE2_GRID_JSON = V2_ROOT / "renders" / "dive2_grid.json"
V2_AUDIO_MP3 = V2_ROOT / "audio" / "shot1_curl_master_v2.mp3"
OUT_MP4 = V2_ROOT / "preview_shot1_shot2_v2.mp4"


def build_dive2_paper_grade(grid_649: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Match native Studio 2 frame_0650 to the physical shaded ink inside Page 04 at frame_0649."""
    nv, nu, _ = grid_649.shape
    vy = np.linspace(0, nv - 1, 1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    vx = np.ones((1280, 1), dtype=np.float32) * np.linspace(0, nu - 1, 720, dtype=np.float32)[None, :]
    sx = map_coordinates(grid_649[:, :, 0], [vy, vx], order=1, mode="nearest")
    sy = map_coordinates(grid_649[:, :, 1], [vy, vx], order=1, mode="nearest")

    d649 = np.asarray(Image.open(CURL_DIR / "frame_0649.png").convert("RGB"), dtype=np.float32)
    s650 = np.asarray(Image.open(PERFUME_DIR / "frame_0650.png").convert("RGB"), dtype=np.float32)
    u649 = np.stack([map_coordinates(d649[:, :, c], [sy, sx], order=3, mode="nearest") for c in range(3)], axis=2)

    qs = np.linspace(0.5, 99.5, 101)
    luts = np.zeros((3, 256), dtype=np.float32)
    matched = np.empty_like(s650)
    grid_vals = np.arange(256, dtype=np.float32)
    for c in range(3):
        sq = np.percentile(s650[70:1210, 45:675, c], qs)
        uq = np.percentile(u649[70:1210, 45:675, c], qs)
        lut = np.interp(grid_vals, sq, uq, left=uq[0], right=uq[-1])
        luts[c] = lut
        matched[:, :, c] = np.interp(s650[:, :, c], grid_vals, lut)

    spatial = np.ones_like(s650)
    for c in range(3):
        num = gaussian_filter(u649[:, :, c], sigma=56.0)
        den = np.maximum(gaussian_filter(matched[:, :, c], sigma=56.0), 8.0)
        spatial[:, :, c] = np.clip(num / den, 0.84, 1.16)
    return luts, spatial


def main() -> None:
    if OUT_COMP_DIR.exists():
        shutil.rmtree(OUT_COMP_DIR)
    OUT_COMP_DIR.mkdir(parents=True, exist_ok=True)

    g_pull = json.loads(PULLOUT_GRID_JSON.read_text(encoding="utf-8"))
    nv, nu = g_pull["nv"], g_pull["nu"]
    pull_frames = g_pull["frames"]

    g_dive2 = json.loads(DIVE2_GRID_JSON.read_text(encoding="utf-8"))
    dive2_frames = g_dive2["frames"]

    flat_u = np.ones((nv, 1), dtype=np.float32) * np.linspace(0.0, 720.0, nu, dtype=np.float32)[None, :]
    flat_v = np.linspace(0.0, 1280.0, nv, dtype=np.float32)[:, None] * np.ones((1, nu), dtype=np.float32)
    flat_grid = np.stack([flat_u, flat_v], axis=2)

    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    screen_xy = (xs_scr, ys_scr)

    s551_arr = np.asarray(Image.open(FASH_551).convert("RGB"), dtype=np.uint8)
    luts_pull, sp_pull = build_pullout_paper_grade(np.array(pull_frames["582"], dtype=np.float32))
    luts_dive2, sp_dive2 = build_dive2_paper_grade(np.array(dive2_frames["650"], dtype=np.float32))

    # 1. Locked Shot 1 (f=1..551) untouched
    for f in range(1, 552):
        fname = f"frame_{f:04d}.png"
        shutil.copy2(SHOT1_COMP_DIR / fname, OUT_COMP_DIR / fname)

    # 2. Reverse Pull-Out (552..581) + Flush-Spine 3D Curl & Spread 02 (582..649)
    for f in range(552, 650):
        fname = f"frame_{f:04d}.png"
        out_p = OUT_COMP_DIR / fname
        curl_p = CURL_DIR / fname
        if f <= 581:
            fg = Image.open(curl_p).convert("RGBA")
            t_lit = min(1.0, max(0.0, (f - 552.0) / 29.0))
            w_paper = 0.5 * (1.0 - math.cos(math.pi * t_lit))
            bg_graded = apply_paper_grade(s551_arr, luts_pull, sp_pull, w_paper)
            grid_f = np.array(pull_frames[str(f)], dtype=np.float32)
            if f <= 564:
                t_lock = 0.5 * (1.0 + math.cos(math.pi * ((f - 552.0) / 12.0)))
                grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
            warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
            Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")
        else:
            Image.open(curl_p).convert("RGB").save(out_p, "PNG")

    # 3. Seamless Optical Portal Dive into Page 04 Studio 2 Perfume (f=650..666)
    for f in range(650, 667):
        fname = f"frame_{f:04d}.png"
        fg = Image.open(CURL_DIR / fname).convert("RGBA")
        perf_arr = np.asarray(Image.open(PERFUME_DIR / fname).convert("RGB"), dtype=np.uint8)
        t_lit = min(1.0, max(0.0, (f - 650.0) / 16.0))
        w_paper = 0.5 * (1.0 + math.cos(math.pi * t_lit))
        bg_graded = apply_paper_grade(perf_arr, luts_dive2, sp_dive2, w_paper)
        grid_f = np.array(dive2_frames[str(f)], dtype=np.float32)
        if f >= 660:
            t_lock = 0.5 * (1.0 - math.cos(math.pi * ((f - 660.0) / 6.0)))
            grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
        warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
        Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(OUT_COMP_DIR / fname, "PNG")

    # 4. Native Full-Screen 3D Studio 2 Perfume (f=667..780)
    for f in range(667, 781):
        fname = f"frame_{f:04d}.png"
        Image.open(PERFUME_DIR / fname).convert("RGB").save(OUT_COMP_DIR / fname, "PNG")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        "30",
        "-i",
        str(OUT_COMP_DIR / "frame_%04d.png"),
        "-t",
        "26.000",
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
    print(f"[Composite Shot 1 -> Studio 2] Built {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
