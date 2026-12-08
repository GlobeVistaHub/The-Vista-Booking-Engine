"""Composite Perspective + Curved-Grid Optical Portal w/ Zero-Snap Exposure & Shading Continuity, and encode preview_shot1_v2.mp4."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
DESK_DIR = V2_ROOT / "renders" / "shot1_desk"
FASH_DIR = V2_ROOT / "renders" / "shot1_fashion"
COMP_DIR = V2_ROOT / "renders" / "shot1_comp"
GRID_JSON = V2_ROOT / "renders" / "portal_grid.json"
AUDIO_MP3 = Path(r"e:\Projects\the-vista_booking_engine\public\explosion_studio\audio\explosion_master_audio.mp3")
OUT_MP4 = V2_ROOT / "preview_shot1_v2.mp4"


def find_perspective_coeffs(dst_pts: list[list[float]], src_pts: list[list[float]]) -> list[float]:
    """Compute projective coeffs mapping screen (x, y) -> canonical (X, Y)."""
    matrix = []
    for p_dst, p_src in zip(dst_pts, src_pts):
        x, y = p_dst
        X, Y = p_src
        matrix.append([x, y, 1, 0, 0, 0, -X * x, -X * y])
        matrix.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    A = np.array(matrix, dtype=np.float64)
    B = np.array(src_pts, dtype=np.float64).reshape(8)
    return np.linalg.solve(A, B).tolist()


def apply_persp_uv(coeffs: list[float], xs: np.ndarray, ys: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    a, b, c, d, e, f, g, h = coeffs
    denom = g * xs + h * ys + 1.0
    return (a * xs + b * ys + c) / denom, (d * xs + e * ys + f) / denom


def sample_with_grid(img_arr: np.ndarray, grid_pts: np.ndarray, screen_xy: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    """Warp canonical 720x1280 image into screen space using projective fit + smooth curved-arch residual."""
    nv, nu, _ = grid_pts.shape
    src_quad = [[0.0, 0.0], [720.0, 0.0], [720.0, 1280.0], [0.0, 1280.0]]
    dst_quad = [
        grid_pts[0, 0].tolist(),
        grid_pts[0, -1].tolist(),
        grid_pts[-1, -1].tolist(),
        grid_pts[-1, 0].tolist(),
    ]
    coeffs = find_perspective_coeffs(dst_quad, src_quad)
    xs_scr, ys_scr = screen_xy
    u_base, v_base = apply_persp_uv(coeffs, xs_scr, ys_scr)

    # Compute exact residual at the grid vertices and interpolate smoothly inside + nearest outside
    gx = grid_pts[:, :, 0].ravel()
    gy = grid_pts[:, :, 1].ravel()
    u_true = (np.ones((nv, 1)) * np.linspace(0.0, 719.0, nu)[None, :]).ravel()
    v_true = (np.linspace(0.0, 1279.0, nv)[:, None] * np.ones((1, nu))).ravel()
    u_pred, v_pred = apply_persp_uv(coeffs, gx, gy)
    du = u_true - u_pred
    dv = v_true - v_pred

    pts = np.column_stack([gx, gy])
    lin_du = LinearNDInterpolator(pts, du)
    lin_dv = LinearNDInterpolator(pts, dv)
    near_du = NearestNDInterpolator(pts, du)
    near_dv = NearestNDInterpolator(pts, dv)

    # Evaluate only inside tight bounding box of the portal + 24px margin for speed
    x0 = max(0, int(np.floor(gx.min())) - 24)
    x1 = min(720, int(np.ceil(gx.max())) + 24)
    y0 = max(0, int(np.floor(gy.min())) - 24)
    y1 = min(1280, int(np.ceil(gy.max())) + 24)

    u_map = u_base.copy()
    v_map = v_base.copy()
    sub_x = xs_scr[y0:y1, x0:x1]
    sub_y = ys_scr[y0:y1, x0:x1]
    r_du = lin_du(sub_x, sub_y)
    r_dv = lin_dv(sub_x, sub_y)
    nan_m = np.isnan(r_du)
    if np.any(nan_m):
        r_du[nan_m] = near_du(sub_x[nan_m], sub_y[nan_m])
        r_dv[nan_m] = near_dv(sub_x[nan_m], sub_y[nan_m])
    u_map[y0:y1, x0:x1] += r_du
    v_map[y0:y1, x0:x1] += r_dv

    out = np.empty((1280, 720, 4), dtype=np.uint8)
    for ch in range(3):
        warped = map_coordinates(img_arr[:, :, ch].astype(np.float32), [v_map, u_map], order=3, mode="nearest")
        out[:, :, ch] = np.clip(np.rint(warped), 0, 255).astype(np.uint8)
    out[:, :, 3] = 255
    return out


def build_paper_grade(grid_234: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Fit zero-ghost per-channel quantile LUT + smooth low-freq spatial paper shading from u234 vs s235."""
    nv, nu, _ = grid_234.shape
    vy = np.linspace(0, nv - 1, 1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    vx = np.ones((1280, 1), dtype=np.float32) * np.linspace(0, nu - 1, 720, dtype=np.float32)[None, :]
    sx = map_coordinates(grid_234[:, :, 0], [vy, vx], order=1, mode="nearest")
    sy = map_coordinates(grid_234[:, :, 1], [vy, vx], order=1, mode="nearest")

    d234 = np.asarray(Image.open(DESK_DIR / "frame_0234.png").convert("RGB"), dtype=np.float32)
    s235 = np.asarray(Image.open(FASH_DIR / "frame_0235.png").convert("RGB"), dtype=np.float32)
    u234 = np.stack([map_coordinates(d234[:, :, c], [sy, sx], order=3, mode="nearest") for c in range(3)], axis=2)

    qs = np.linspace(0.5, 99.5, 101)
    luts = np.zeros((3, 256), dtype=np.float32)
    matched = np.empty_like(s235)
    grid_vals = np.arange(256, dtype=np.float32)
    for c in range(3):
        # Crop inner 88% to avoid border contamination from paper edge
        sq = np.percentile(s235[70:1210, 45:675, c], qs)
        uq = np.percentile(u234[70:1210, 45:675, c], qs)
        lut = np.interp(grid_vals, sq, uq, left=uq[0], right=uq[-1])
        luts[c] = lut
        matched[:, :, c] = np.interp(s235[:, :, c], grid_vals, lut)

    # Low-frequency spatial illumination ratio (sigma=56px) captures curved book shading + candle falloff cleanly
    spatial = np.ones_like(s235)
    for c in range(3):
        num = gaussian_filter(u234[:, :, c], sigma=56.0)
        den = np.maximum(gaussian_filter(matched[:, :, c], sigma=56.0), 8.0)
        spatial[:, :, c] = np.clip(num / den, 0.86, 1.14)
    return luts, spatial


def apply_paper_grade(bg_rgb: np.ndarray, luts: np.ndarray, spatial: np.ndarray, w: float) -> np.ndarray:
    if w <= 1e-4:
        return bg_rgb
    graded = np.empty_like(bg_rgb, dtype=np.float32)
    for c in range(3):
        graded[:, :, c] = luts[c][bg_rgb[:, :, c]] * spatial[:, :, c]
    blended = bg_rgb.astype(np.float32) * (1.0 - w) + np.clip(graded, 0.0, 255.0) * w
    return np.clip(np.rint(blended), 0, 255).astype(np.uint8)


def main() -> None:
    if COMP_DIR.exists():
        shutil.rmtree(COMP_DIR)
    COMP_DIR.mkdir(parents=True, exist_ok=True)

    gdata = json.loads(GRID_JSON.read_text(encoding="utf-8"))
    nv, nu = gdata["nv"], gdata["nu"]
    grid_frames = gdata["frames"]

    flat_u = np.ones((nv, 1), dtype=np.float32) * np.linspace(0.0, 720.0, nu, dtype=np.float32)[None, :]
    flat_v = np.linspace(0.0, 1280.0, nv, dtype=np.float32)[:, None] * np.ones((1, nu), dtype=np.float32)
    flat_grid = np.stack([flat_u, flat_v], axis=2)

    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    screen_xy = (xs_scr, ys_scr)

    luts, spatial = build_paper_grade(np.array(grid_frames["234"], dtype=np.float32))

    for f in range(1, 552):
        fname = f"frame_{f:04d}.png"
        out_p = COMP_DIR / fname
        desk_p = DESK_DIR / fname
        fash_p = FASH_DIR / fname

        if f <= 234:
            shutil.copy2(desk_p, out_p)
        elif f <= 266:
            bg_arr = np.asarray(Image.open(fash_p).convert("RGB"), dtype=np.uint8)
            fg = Image.open(desk_p).convert("RGBA")

            # Smooth cosine ease for paper-lighting -> live studio lighting over f=234..261 (~0.90s, 0 step jump!)
            t_lit = min(1.0, max(0.0, (f - 234.0) / 27.0))
            w_paper = 0.5 * (1.0 + math.cos(math.pi * t_lit))
            bg_graded = apply_paper_grade(bg_arr, luts, spatial, w_paper)

            grid_f = np.array(grid_frames[str(f)], dtype=np.float32)
            if f >= 254:
                # Smoothly settle curved surface -> exact flat 720x1280 over f=254..266
                t_lock = 0.5 * (1.0 - math.cos(math.pi * ((f - 254.0) / 12.0)))
                grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock

            warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
            warped_bg = Image.fromarray(warped_arr, mode="RGBA")
            comp = Image.alpha_composite(warped_bg, fg).convert("RGB")
            comp.save(out_p, "PNG")
        else:
            shutil.copy2(fash_p, out_p)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg,
        "-y",
        "-framerate",
        "30",
        "-i",
        str(COMP_DIR / "frame_%04d.png"),
        "-t",
        "18.367",
        "-i",
        str(AUDIO_MP3),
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
    print(f"[Composite Shot 1] Built {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
