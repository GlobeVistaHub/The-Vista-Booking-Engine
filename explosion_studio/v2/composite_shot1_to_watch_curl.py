"""Composite Locked Shot 1 -> Unhurried 45f Pullout+Curl+45f Dive -> Studio 2 Perfume -> Calm Hold -> 45f Pullout+Curl+45f Dive -> Watch."""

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
FASH_551 = V2_ROOT / "renders" / "shot1_fashion" / "frame_0551.png"
CURL2_DIR = V2_ROOT / "renders" / "shot2_curl"
PERFUME_DIR = V2_ROOT / "renders" / "shot2_perfume"
PERFUME_650 = PERFUME_DIR / "frame_0650.png"
PERFUME_780 = PERFUME_DIR / "frame_0780.png"
CURL3_DIR = V2_ROOT / "renders" / "shot3_curl"
WATCH_HERO = V2_ROOT / "stills" / "page3_frames" / "page06_hero_watch.png"

OUT_COMP_DIR = V2_ROOT / "renders" / "shot1_to_watch_curl_comp"
PULL2_GRID_JSON = V2_ROOT / "renders" / "pullout_grid.json"
DIVE2_GRID_JSON = V2_ROOT / "renders" / "dive2_grid.json"
PULL3_GRID_JSON = V2_ROOT / "renders" / "pullout3_grid.json"
DIVE3_GRID_JSON = V2_ROOT / "renders" / "dive3_grid.json"
V2_AUDIO_MP3 = V2_ROOT / "audio" / "shot1_curl_master_v2.mp3"
OUT_MP4 = V2_ROOT / "preview_shot1_to_watch_curl_v2.mp4"


def build_region_paper_grade(curl_png: Path, native_png: Path, grid_mat: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Match native 3D hero frame tone/lighting seamlessly into the physical printed page window."""
    nv, nu, _ = grid_mat.shape
    vy = np.linspace(0, nv - 1, 1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    vx = np.ones((1280, 1), dtype=np.float32) * np.linspace(0, nu - 1, 720, dtype=np.float32)[None, :]
    sx = map_coordinates(grid_mat[:, :, 0], [vy, vx], order=1, mode="nearest")
    sy = map_coordinates(grid_mat[:, :, 1], [vy, vx], order=1, mode="nearest")

    d_img = np.asarray(Image.open(curl_png).convert("RGB"), dtype=np.float32)
    s_img = np.asarray(Image.open(native_png).convert("RGB"), dtype=np.float32)
    u_img = np.stack([map_coordinates(d_img[:, :, c], [sy, sx], order=3, mode="nearest") for c in range(3)], axis=2)

    qs = np.concatenate([np.linspace(0.5, 98.0, 96), [99.0, 99.6, 99.9, 100.0]])
    luts = np.zeros((3, 256), dtype=np.float32)
    matched = np.empty_like(s_img)
    grid_vals = np.arange(256, dtype=np.float32)
    for c in range(3):
        sq = np.percentile(s_img[70:1210, 45:675, c], qs)
        uq = np.percentile(u_img[70:1210, 45:675, c], qs)
        # Preserve specular & warm gold peak chroma instead of crushing highlights down to mipmap paper averages
        if sq[-1] >= 230.0 and uq[-1] < sq[-1]:
            uq[-1] = max(uq[-1], sq[-1] * 0.94)
            uq[-2] = max(uq[-2], 0.5 * (uq[-3] + uq[-1]))
        lut = np.interp(grid_vals, sq, uq, left=uq[0], right=max(uq[-1], 240.0))
        luts[c] = lut
        matched[:, :, c] = np.interp(s_img[:, :, c], grid_vals, lut)

    spatial = np.ones_like(s_img)
    for c in range(3):
        num = gaussian_filter(u_img[:, :, c], sigma=56.0)
        den = np.maximum(gaussian_filter(matched[:, :, c], sigma=56.0), 8.0)
        spatial[:, :, c] = np.clip(num / den, 0.86, 1.15)
    return luts, spatial, np.clip(u_img, 0, 255).astype(np.uint8)


def _best_shift_subpx(
    a_gray: np.ndarray,
    b_gray: np.ndarray,
    rng: int = 10,
    valid_mask: np.ndarray | None = None,
) -> tuple[float, float]:
    """Find (dx, dy) with subpixel accuracy aligning a_gray -> b_gray, optionally masked to valid pixels."""
    if valid_mask is not None:
        ag = (a_gray - a_gray[valid_mask].mean()) / (a_gray[valid_mask].std() + 1e-6)
        bg = (b_gray - b_gray[valid_mask].mean()) / (b_gray[valid_mask].std() + 1e-6)
    else:
        ag = (a_gray - a_gray.mean()) / (a_gray.std() + 1e-6)
        bg = (b_gray - b_gray.mean()) / (b_gray.std() + 1e-6)
    h, w = ag.shape
    scores = np.zeros((2 * rng + 1, 2 * rng + 1), dtype=np.float64)
    for j, dy in enumerate(range(-rng, rng + 1)):
        for i, dx in enumerate(range(-rng, rng + 1)):
            asub = ag[max(0, -dy) : h + min(0, -dy), max(0, -dx) : w + min(0, -dx)]
            bsub = bg[max(0, dy) : h + min(0, dy), max(0, dx) : w + min(0, dx)]
            if valid_mask is not None:
                vm = valid_mask[max(0, -dy) : h + min(0, -dy), max(0, -dx) : w + min(0, -dx)]
                scores[j, i] = float(np.mean(asub[vm] * bsub[vm])) if np.any(vm) else -1.0
            else:
                scores[j, i] = float(np.mean(asub * bsub))
    jm, im = np.unravel_index(int(np.argmax(scores)), scores.shape)
    dx0, dy0 = float(im - rng), float(jm - rng)
    # 1D parabolic quadratic refinement in X and Y
    if 0 < im < 2 * rng:
        s_l, s_c, s_r = scores[jm, im - 1], scores[jm, im], scores[jm, im + 1]
        den = 2.0 * (s_l - 2.0 * s_c + s_r)
        if abs(den) > 1e-9:
            dx0 += max(-0.5, min(0.5, (s_l - s_r) / den))
    if 0 < jm < 2 * rng:
        s_u, s_c, s_d = scores[jm - 1, im], scores[jm, im], scores[jm + 1, im]
        den = 2.0 * (s_u - 2.0 * s_c + s_d)
        if abs(den) > 1e-9:
            dy0 += max(-0.5, min(0.5, (s_u - s_d) / den))
    return dx0, dy0


def estimate_pullout_curl_alignment(
    curl44_png: Path,
    curl45_png: Path,
    native_png: Path,
    grid_44: np.ndarray,
    grid_45: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, tuple[float, float]]:
    """Compute paper LUT/spatial on exact f=45 inner portal + subpixel canonical alignment matching Blender TurnPage."""
    fg44 = np.asarray(Image.open(curl44_png).convert("RGBA"))
    c45 = np.asarray(Image.open(curl45_png).convert("RGB"), dtype=np.float32)
    nat = np.asarray(Image.open(native_png).convert("RGB"), dtype=np.uint8)

    if grid_45 is None:
        gx0 = max(0, int(grid_44[:, :, 0].min()))
        gx1 = min(719, int(grid_44[:, :, 0].max()))
        gy0 = max(0, int(grid_44[:, :, 1].min()))
        gy1 = min(1279, int(grid_44[:, :, 1].max()))
        y_a, y_b = max(0, gy0 - 28), min(1280, gy1 + 28)
        x_a, x_b = max(0, gx0 - 28), min(720, gx1 + 28)
        yy_c, xx_c = np.mgrid[y_a:y_b, x_a:x_b]
        collar_valid = (fg44[y_a:y_b, x_a:x_b, 3] >= 250) & ~((xx_c >= gx0 - 3) & (xx_c <= gx1 + 3) & (yy_c >= gy0 - 3) & (yy_c <= gy1 + 3))
        rx, ry = _best_shift_subpx(
            np.mean(fg44[y_a:y_b, x_a:x_b, :3].astype(np.float32), axis=2),
            np.mean(c45[y_a:y_b, x_a:x_b], axis=2),
            rng=8,
            valid_mask=collar_valid,
        )
        grid_45 = grid_44.copy()
        grid_45[:, :, 0] += rx
        grid_45[:, :, 1] += ry
    else:
        grid_45 = np.asarray(grid_45, dtype=np.float32)

    gx0 = max(0, int(grid_45[:, :, 0].min()))
    gx1 = min(719, int(grid_45[:, :, 0].max()))
    gy0 = max(0, int(grid_45[:, :, 1].min()))
    gy1 = min(1279, int(grid_45[:, :, 1].max()))

    # Compute LUT+spatial on exact f=45 portal, then damped iterative refinement locking inner image to TurnPage f=45 (<0.1px!)
    luts, spatial, _ = build_region_paper_grade(curl45_png, native_png, grid_45)
    graded_nat = apply_paper_grade(nat, luts, spatial, 1.0)
    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    c45_gray = np.mean(c45, axis=2)

    x0 = max(0, gx0 + 18)
    x1 = min(719, gx1 - 18)
    y0 = max(0, gy0 + 18)
    y1 = min(1279, gy1 - 18)
    portal_w = max(1.0, float(grid_45[0, -1, 0] - grid_45[0, 0, 0]))
    portal_h = max(1.0, float(grid_45[-1, 0, 1] - grid_45[0, 0, 1]))

    dx_canon, dy_canon = 0.0, 0.0
    best_dx, best_dy, best_err = 0.0, 0.0, 1e9
    for _it in range(6):
        if abs(dx_canon) > 0.02 or abs(dy_canon) > 0.02:
            xs = np.clip(xs_scr + dx_canon, 0.0, 719.0)
            ys = np.clip(ys_scr + dy_canon, 0.0, 1279.0)
            probe_rgb = np.empty_like(graded_nat)
            for ch in range(3):
                probe_rgb[:, :, ch] = np.clip(np.rint(map_coordinates(graded_nat[:, :, ch].astype(np.float32), [ys, xs], order=1, mode="nearest")), 0, 255).astype(np.uint8)
        else:
            probe_rgb = graded_nat
        warped_it = sample_with_grid(probe_rgb, grid_45, (xs_scr, ys_scr))
        err = float(np.mean(np.abs(warped_it[y0:y1, x0:x1, :3].astype(np.float32) - c45[y0:y1, x0:x1])))
        if err < best_err:
            best_err, best_dx, best_dy = err, dx_canon, dy_canon
        ix, iy = _best_shift_subpx(np.mean(warped_it[y0:y1, x0:x1, :3].astype(np.float32), axis=2), c45_gray[y0:y1, x0:x1], rng=8)
        if abs(ix) < 0.04 and abs(iy) < 0.04:
            best_dx, best_dy = dx_canon, dy_canon
            break
        dx_canon = max(-16.0, min(16.0, dx_canon - 0.8 * ix * (720.0 / portal_w)))
        dy_canon = max(-16.0, min(16.0, dy_canon - 0.8 * iy * (1280.0 / portal_h)))
    return luts, spatial, (best_dx, best_dy)


def apply_pullout_curl_blend(
    nat_rgb: np.ndarray,
    luts: np.ndarray,
    spatial: np.ndarray,
    _unused_u: object,
    shift_xy: tuple[float, float],
    sf: int,
    n_pull: int = 44,
) -> np.ndarray:
    """Apply smooth cosine paper grade + continuous 45-frame subpixel framing lock (0 late slide, 0 edge bleed)."""
    t_lit = min(1.0, max(0.0, float(sf) / float(n_pull)))
    w_paper = 0.5 * (1.0 - math.cos(math.pi * t_lit))
    bg_graded = apply_paper_grade(nat_rgb, luts, spatial, w_paper)

    dx, dy = shift_xy
    if sf > 0 and (abs(dx) > 0.05 or abs(dy) > 0.05):
        xs = np.clip(np.arange(720, dtype=np.float32)[None, :] + (dx * t_lit), 0.0, 719.0) * np.ones((1280, 1), dtype=np.float32)
        ys = np.clip(np.arange(1280, dtype=np.float32)[:, None] + (dy * t_lit), 0.0, 1279.0) * np.ones((1, 720), dtype=np.float32)
        aligned = np.empty_like(bg_graded)
        for ch in range(3):
            aligned[:, :, ch] = np.clip(
                np.rint(map_coordinates(bg_graded[:, :, ch].astype(np.float32), [ys, xs], order=1, mode="nearest")),
                0,
                255,
            ).astype(np.uint8)
        bg_graded = aligned
    return bg_graded


def main() -> None:
    import os
    dive_only = os.environ.get("REBUILD_DIVE_ONLY", "0") == "1" and (OUT_COMP_DIR / "frame_1002.png").exists()
    if not dive_only:
        if OUT_COMP_DIR.exists():
            shutil.rmtree(OUT_COMP_DIR)
        OUT_COMP_DIR.mkdir(parents=True, exist_ok=True)

    g_pull2 = json.loads(PULL2_GRID_JSON.read_text(encoding="utf-8"))
    nv, nu = g_pull2["nv"], g_pull2["nu"]
    pull2_frames = g_pull2["frames"]
    dive2_frames = json.loads(DIVE2_GRID_JSON.read_text(encoding="utf-8"))["frames"]
    pull3_frames = json.loads(PULL3_GRID_JSON.read_text(encoding="utf-8"))["frames"]
    dive3_frames = json.loads(DIVE3_GRID_JSON.read_text(encoding="utf-8"))["frames"]

    flat_u = np.ones((nv, 1), dtype=np.float32) * np.linspace(0.0, 719.0, nu, dtype=np.float32)[None, :]
    flat_v = np.linspace(0.0, 1279.0, nv, dtype=np.float32)[:, None] * np.ones((1, nu), dtype=np.float32)
    flat_grid = np.stack([flat_u, flat_v], axis=2)

    def build_hermite_dive_grids(frames_dict: dict, f_lock: int, f_end: int) -> dict[int, np.ndarray]:
        """Compute C1-continuous monotonic deceleration grids from f_lock -> flat_grid (0 overshoot/snap)."""
        g0 = np.array(frames_dict[str(f_lock)], dtype=np.float32)
        g_prev = np.array(frames_dict[str(f_lock - 1)], dtype=np.float32)
        w0 = float(g0[-1, -1, 0] - g0[0, 0, 0])
        dw = max(1.0, w0 - float(g_prev[-1, -1, 0] - g_prev[0, 0, 0]))
        span = float(f_end - f_lock)
        m0 = min(2.8, (dw / max(1.0, 719.0 - w0)) * span)
        out_grids = {}
        for fk in range(f_lock, f_end + 1):
            u = (fk - f_lock) / span
            s = (-2.0 * u ** 3 + 3.0 * u ** 2) + m0 * (u ** 3 - 2.0 * u ** 2 + u)
            out_grids[fk] = g0 * (1.0 - s) + flat_grid * s
        return out_grids

    dive2_lock = build_hermite_dive_grids(dive2_frames, 674, 688)
    dive3_lock = build_hermite_dive_grids(dive3_frames, 903, 917)

    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    screen_xy = (xs_scr, ys_scr)

    s551_arr = np.asarray(Image.open(FASH_551).convert("RGB"), dtype=np.uint8)
    p650_arr = np.asarray(Image.open(PERFUME_650).convert("RGB"), dtype=np.uint8)
    p780_arr = np.asarray(Image.open(PERFUME_780).convert("RGB"), dtype=np.uint8)
    w0_arr = np.asarray(Image.open(WATCH_HERO).convert("RGB"), dtype=np.uint8)

    luts_pull2, sp_pull2, shift_pull2 = estimate_pullout_curl_alignment(CURL2_DIR / "frame_0596.png", CURL2_DIR / "frame_0597.png", FASH_551, np.array(pull2_frames["596"], dtype=np.float32), grid_45=pull2_frames.get("597"))
    u_pull2 = None
    luts_dive2, sp_dive2, u_dive2 = build_region_paper_grade(CURL2_DIR / "frame_0643.png", PERFUME_650, np.array(dive2_frames["644"], dtype=np.float32))
    luts_pull3, sp_pull3, shift_pull3 = estimate_pullout_curl_alignment(CURL3_DIR / "frame_0825.png", CURL3_DIR / "frame_0826.png", PERFUME_780, np.array(pull3_frames["825"], dtype=np.float32), grid_45=pull3_frames.get("826"))
    u_pull3 = None
    luts_dive3, sp_dive3, u_dive3 = build_region_paper_grade(CURL3_DIR / "frame_0872.png", WATCH_HERO, np.array(dive3_frames["873"], dtype=np.float32))

    if not dive_only:
        # 1. Locked Shot 1 (1..551)
        for f in range(1, 552):
            fname = f"frame_{f:04d}.png"
            shutil.copy2(SHOT1_COMP_DIR / fname, OUT_COMP_DIR / fname)

        # 2. Unhurried 45f Pull-Out (552..596) + 42f 3D Curl Spread 02 (597..643)
        for f in range(552, 644):
            fname = f"frame_{f:04d}.png"
            out_p = OUT_COMP_DIR / fname
            curl_p = CURL2_DIR / fname
            if f <= 596:
                fg = Image.open(curl_p).convert("RGBA")
                bg_graded = apply_pullout_curl_blend(s551_arr, luts_pull2, sp_pull2, u_pull2, shift_pull2, f - 552, n_pull=44)
                grid_f = np.array(pull2_frames[str(f)], dtype=np.float32)
                if f <= 566:
                    t_lock = 0.5 * (1.0 + math.cos(math.pi * ((f - 552.0) / 14.0)))
                    grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
                warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
                Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")
            else:
                Image.open(curl_p).convert("RGB").save(out_p, "PNG")

    # 3. Silky 45f Hoodie-Matched Dive into Page 04 Perfume (644..688)
    for f in range(644, 689):
        fname = f"frame_{f:04d}.png"
        fg = Image.open(CURL2_DIR / fname).convert("RGBA")
        t_lit = min(1.0, max(0.0, (f - 644.0) / 44.0))
        w_paper = 0.5 * (1.0 + math.cos(math.pi * t_lit))
        bg_graded = apply_paper_grade(p650_arr, luts_dive2, sp_dive2, w_paper)
        if f < 660:
            w_u = 0.5 * (1.0 + math.cos(math.pi * ((f - 644.0) / 16.0)))
            bg_graded = np.clip(u_dive2.astype(np.float32) * w_u + bg_graded.astype(np.float32) * (1.0 - w_u), 0, 255).astype(np.uint8)
        grid_f = dive2_lock[f] if f >= 674 else np.array(dive2_frames[str(f)], dtype=np.float32)
        warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
        Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(OUT_COMP_DIR / fname, "PNG")

    if not dive_only:
        # 4. Cycles Studio 2 Perfume Sequence (src 650..780 shifted cleanly +39 -> out 689..819)
        for i, src_f in enumerate(range(650, 781)):
            out_f = 689 + i
            shutil.copy2(PERFUME_DIR / f"frame_{src_f:04d}.png", OUT_COMP_DIR / f"frame_{out_f:04d}.png")
        for out_f in range(820, 865):
            shutil.copy2(PERFUME_780, OUT_COMP_DIR / f"frame_{out_f:04d}.png")

    # 5. Unhurried 45f Pull-Out from Perfume (865..909 -> src 781..825) + 42f 3D Curl Spread 03 (910..956 -> src 826..872)
    curl3_shift = 865 - 781  # +84 frames shift!
    if not dive_only:
        for out_f in range(865, 957):
            src_f = out_f - curl3_shift
            src_name = f"frame_{src_f:04d}.png"
            out_p = OUT_COMP_DIR / f"frame_{out_f:04d}.png"
            curl_p = CURL3_DIR / src_name
            if src_f <= 825:
                fg = Image.open(curl_p).convert("RGBA")
                bg_graded = apply_pullout_curl_blend(p780_arr, luts_pull3, sp_pull3, u_pull3, shift_pull3, src_f - 781, n_pull=44)
                grid_f = np.array(pull3_frames[str(src_f)], dtype=np.float32)
                if src_f <= 795:
                    t_lock = 0.5 * (1.0 + math.cos(math.pi * ((src_f - 781.0) / 14.0)))
                    grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
                warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
                Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")
            else:
                Image.open(curl_p).convert("RGB").save(out_p, "PNG")

    # 6. Silky 45f Hoodie-Synced Dive into Page 06 Watch (957..1001 -> src 873..917) + Watch Frame 1 at 1002
    for out_f in range(957, 1002):
        src_f = out_f - curl3_shift
        src_name = f"frame_{src_f:04d}.png"
        fg = Image.open(CURL3_DIR / src_name).convert("RGBA")
        t_lit = min(1.0, max(0.0, (src_f - 873.0) / 44.0))
        w_paper = 0.5 * (1.0 + math.cos(math.pi * t_lit))
        bg_graded = apply_paper_grade(w0_arr, luts_dive3, sp_dive3, w_paper)
        if src_f < 891:
            w_u = 0.5 * (1.0 + math.cos(math.pi * ((src_f - 873.0) / 18.0)))
            bg_graded = np.clip(u_dive3.astype(np.float32) * w_u + bg_graded.astype(np.float32) * (1.0 - w_u), 0, 255).astype(np.uint8)
        grid_f = dive3_lock[src_f] if src_f >= 903 else np.array(dive3_frames[str(src_f)], dtype=np.float32)
        warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
        Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(OUT_COMP_DIR / f"frame_{out_f:04d}.png", "PNG")
    shutil.copy2(WATCH_HERO, OUT_COMP_DIR / "frame_1002.png")

    tot_sec = round(1002 / 30.0, 3)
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
    print(f"[Composite Unified Silky Transitions -> Watch] Built {OUT_MP4} ({tot_sec:.2f}s, {OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
