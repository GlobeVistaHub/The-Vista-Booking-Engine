"""Composite Full Flagship Harfen W Laken 9:16 Reel: Studios 1..4 + Persistent Candlelit 4-Card Living Grid Desk CTA."""

from __future__ import annotations

import json
import math
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from scipy.ndimage import map_coordinates

from composite_shot1 import apply_persp_uv, find_perspective_coeffs
from composite_shot1_to_watch_curl import (
    apply_paper_grade,
    apply_pullout_curl_blend,
    build_region_paper_grade,
    estimate_pullout_curl_alignment,
    sample_with_grid,
)

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
BASE_COMP_DIR = V2_ROOT / "renders" / "shot1_to_shot3_comp"
FASH_DIR = V2_ROOT / "renders" / "shot1_fashion"
PERFUME_DIR = V2_ROOT / "renders" / "shot2_perfume"
WATCH_DIR = V2_ROOT / "renders" / "shot3_watch"
CURL4_DIR = V2_ROOT / "renders" / "shot4_curl"
ESP_DIR = V2_ROOT / "renders" / "shot4_espresso"
CLOSING_DIR = V2_ROOT / "renders" / "shot5_closing"
OUT_FINAL_DIR = V2_ROOT / "renders" / "final_full_v2_frames"
V2_AUDIO_MP3 = V2_ROOT / "audio" / "v2_watch_patched.m4a"
OUT_MP4 = V2_ROOT / "preview_full_v3.mp4"

PULL4_GRID_JSON = V2_ROOT / "renders" / "pullout4_grid.json"
DIVE4_GRID_JSON = V2_ROOT / "renders" / "dive4_grid.json"
PULL5_GRID_JSON = V2_ROOT / "renders" / "pull5_grid.json"
CARDS5_GRIDS_JSON = V2_ROOT / "renders" / "spread5_cards_grids.json"
SEALS_DIR = V2_ROOT / "stills" / "page1_frames"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def pingpong_idx(t_i: int, a: int, b: int) -> int:
    span = b - a
    if span <= 0:
        return a
    m = t_i % (2 * span)
    return a + m if m <= span else b - (m - span)


def build_hermite_dive_grids(frames_dict: dict, f_lock: int, f_end: int, flat_grid: np.ndarray) -> dict[int, np.ndarray]:
    g0 = np.array(frames_dict[str(f_lock)], dtype=np.float32)
    g_prev = np.array(frames_dict[str(f_lock - 1)], dtype=np.float32)
    w0 = float(g0[-1, -1, 0] - g0[0, 0, 0])
    dw = max(1.0, w0 - float(g_prev[-1, -1, 0] - g_prev[0, 0, 0]))
    span = float(f_end - f_lock)
    m0 = min(2.8, (dw / max(1.0, 719.0 - w0)) * span)
    out = {}
    for fk in range(f_lock, f_end + 1):
        u = (fk - f_lock) / span
        s = (-2.0 * u ** 3 + 3.0 * u ** 2) + m0 * (u ** 3 - 2.0 * u ** 2 + u)
        out[fk] = g0 * (1.0 - s) + flat_grid * s
    return out


def build_comment_cta_pill() -> Image.Image:
    """Render ultra-crisp bilingual comment CTA pill with transparent margin via Chromium."""
    pill_png = V2_ROOT / "stills" / "page5_frames" / "cta_comment_pill.png"
    fonts_dir = Path(r"e:\Projects\the-vista_booking_engine\public\fonts")
    cairo_ar = (fonts_dir / "cairo-arabic.woff2").as_uri()
    cairo_lat = (fonts_dir / "cairo-latin.woff2").as_uri()
    h_seal = (SEALS_DIR / "harfen_seal.png").as_uri()

    html = f"""<!doctype html><html><head><meta charset="utf-8" />
    <style>
      @font-face {{ font-family:'LocalCairo'; src:url('{cairo_ar}') format('woff2'); font-weight:400 900; unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF; }}
      @font-face {{ font-family:'LocalCairo'; src:url('{cairo_lat}') format('woff2'); font-weight:400 900; unicode-range:U+0000-00FF; }}
      * {{ box-sizing:border-box; margin:0; padding:0; }}
      html,body {{ width:660px; height:128px; background:transparent; display:flex; align-items:center; justify-content:center; }}
      .pill {{
        width:632px; height:106px; border-radius:26px;
        background: rgba(20, 16, 13, 0.90);
        border: 2.5px solid #D9B467;
        box-shadow: 0 12px 32px rgba(0,0,0,0.45);
        padding: 0 24px; display:flex; align-items:center; justify-content:space-between; gap:18px;
      }}
      .seal {{ width:58px; height:58px; object-fit:contain; filter:brightness(1.35) sepia(0.35); }}
      .txt {{ flex:1; direction:rtl; text-align:right; font-family:'LocalCairo',sans-serif; }}
      .ar {{ font-size:27px; font-weight:800; color:#FBF3E4; line-height:1.2; }}
      .en {{ direction:ltr; font-size:16px; font-weight:600; color:#D9B467; letter-spacing:0.06em; margin-top:2px; text-align:right; }}
    </style></head><body>
      <div class="pill">
        <img class="seal" src="{h_seal}" />
        <div class="txt">
          <div class="ar">اكتب اسم منتجك في كومنت 👇</div>
          <div class="en">COMMENT YOUR PRODUCT · FULL 3D CODE DETAILS SENT</div>
        </div>
      </div>
    </body></html>"""
    hp = pill_png.with_suffix(".html")
    hp.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            "--virtual-time-budget=2500",
            "--window-size=660,128",
            f"--screenshot={pill_png}",
            hp.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return Image.open(pill_png).convert("RGBA")


def build_script_pills() -> list[Image.Image]:
    """Render 4 crisp synced multilingual badge pills for cta_1 kinetic typography."""
    fonts_dir = Path(r"e:\Projects\the-vista_booking_engine\public\fonts")
    cairo_ar = (fonts_dir / "cairo-arabic.woff2").as_uri()
    cairo_lat = (fonts_dir / "cairo-latin.woff2").as_uri()
    out_dir = V2_ROOT / "stills" / "page5_frames"
    specs = [
        ("pill_0_ar.png", "العربية · RTL", "عربي"),
        ("pill_1_en.png", "GLOBAL · LTR", "ENGLISH"),
        ("pill_2_fr.png", "HAUTE COUTURE · LTR", "FRANÇAIS"),
        ("pill_3_all.png", "MULTI-SCRIPT · CODE", "أو أي لغة 🌍"),
    ]
    pills = []
    for fname, tag, title in specs:
        p_png = out_dir / fname
        html = f"""<!doctype html><html><head><meta charset="utf-8" />
        <style>
          @font-face {{ font-family:'LocalCairo'; src:url('{cairo_ar}') format('woff2'); font-weight:400 900; unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF; }}
          @font-face {{ font-family:'LocalCairo'; src:url('{cairo_lat}') format('woff2'); font-weight:400 900; unicode-range:U+0000-00FF; }}
          * {{ box-sizing:border-box; margin:0; padding:0; }}
          html,body {{ width:320px; height:82px; background:transparent; display:flex; align-items:center; justify-content:center; }}
          .chip {{
            min-width:250px; padding:10px 26px; border-radius:999px;
            background: rgba(20, 16, 13, 0.90); border: 2px solid #D9B467;
            box-shadow: 0 8px 24px rgba(0,0,0,0.38);
            text-align:center; font-family:'LocalCairo',sans-serif;
          }}
          .tag {{ font-size:11px; font-weight:700; letter-spacing:0.18em; color:#D9B467; }}
          .ttl {{ font-size:24px; font-weight:800; color:#FBF3E4; line-height:1.18; }}
        </style></head><body>
          <div class="chip"><div class="tag">{tag}</div><div class="ttl">{title}</div></div>
        </body></html>"""
        hp = p_png.with_suffix(".html")
        hp.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                str(CHROME),
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--default-background-color=00000000",
                "--virtual-time-budget=2000",
                "--window-size=320,82",
                f"--screenshot={p_png}",
                hp.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        pills.append(Image.open(p_png).convert("RGBA"))
    return pills


def apply_specular_shimmer_sweep(pill_rgba: Image.Image, sweep_progress: float, pulse: float) -> Image.Image:
    """Apply diagonal brushed-gold light sweep & gentle breathing highlight across CTA pill."""
    arr = np.asarray(pill_rgba, dtype=np.float32).copy()
    h, w, _ = arr.shape
    a_mask = (arr[:, :, 3] > 30).astype(np.float32)

    # Gentle warm luminance pulse across border/text
    if pulse > 0.0:
        arr[:, :, :3] += a_mask[:, :, None] * (8.0 * pulse)

    if 0.0 <= sweep_progress <= 1.0:
        yy, xx = np.mgrid[0:h, 0:w]
        cx = -90.0 + (w + 180.0) * sweep_progress
        dist = np.abs((xx - cx) + 0.55 * (yy - h * 0.5))
        beam = np.exp(-((dist / 32.0) ** 2)) * a_mask * (arr[:, :, 3] / 255.0)
        arr[:, :, 0] += beam * 120.0
        arr[:, :, 1] += beam * 96.0
        arr[:, :, 2] += beam * 46.0

    return Image.fromarray(np.clip(arr, 0.0, 255.0).astype(np.uint8), mode="RGBA")


def sample_patch_with_grid(
    img_arr: np.ndarray,
    grid_pts: np.ndarray,
    sub_x: np.ndarray,
    sub_y: np.ndarray,
) -> np.ndarray:
    """Sample only inside a tight screen bbox (bh x bw x 3) without allocating 1280x720 intermediates."""
    nv, nu, _ = grid_pts.shape
    h_src, w_src = img_arr.shape[:2]
    src_quad = [
        [0.0, 0.0],
        [float(w_src - 1), 0.0],
        [float(w_src - 1), float(h_src - 1)],
        [0.0, float(h_src - 1)],
    ]
    dst_quad = [
        grid_pts[0, 0].tolist(),
        grid_pts[0, -1].tolist(),
        grid_pts[-1, -1].tolist(),
        grid_pts[-1, 0].tolist(),
    ]
    coeffs = find_perspective_coeffs(dst_quad, src_quad)
    u_base, v_base = apply_persp_uv(coeffs, sub_x, sub_y)

    gx = grid_pts[:, :, 0].ravel()
    gy = grid_pts[:, :, 1].ravel()
    u_true = (np.ones((nv, 1)) * np.linspace(0.0, float(w_src - 1), nu)[None, :]).ravel()
    v_true = (np.linspace(0.0, float(h_src - 1), nv)[:, None] * np.ones((1, nu))).ravel()
    u_pred, v_pred = apply_persp_uv(coeffs, gx, gy)
    pts = np.column_stack([gx, gy])
    lin_du = LinearNDInterpolator(pts, u_true - u_pred)
    lin_dv = LinearNDInterpolator(pts, v_true - v_pred)
    near_du = NearestNDInterpolator(pts, u_true - u_pred)
    near_dv = NearestNDInterpolator(pts, v_true - v_pred)

    r_du = lin_du(sub_x, sub_y)
    r_dv = lin_dv(sub_x, sub_y)
    nan_m = np.isnan(r_du)
    if np.any(nan_m):
        r_du[nan_m] = near_du(sub_x[nan_m], sub_y[nan_m])
        r_dv[nan_m] = near_dv(sub_x[nan_m], sub_y[nan_m])
    u_map = u_base + r_du
    v_map = v_base + r_dv

    out = np.empty((sub_x.shape[0], sub_x.shape[1], 3), dtype=np.uint8)
    for ch in range(3):
        warped = map_coordinates(img_arr[:, :, ch].astype(np.float32), [v_map, u_map], order=3, mode="nearest")
        out[:, :, ch] = np.clip(np.rint(warped), 0, 255).astype(np.uint8)
    return out


def warp_card_into_canvas(
    canvas_rgb: np.ndarray,
    src_rgb: np.ndarray,
    grid_pts: list,
    screen_xy: tuple[np.ndarray, np.ndarray],
    pop_scale: float = 1.0,
    gold_glow: float = 0.0,
) -> None:
    """Warp src_rgb (720x1280) fast within card bbox onto canvas_rgb with optional spotlight pop & gold aura."""
    g = np.array(grid_pts, dtype=np.float32)
    if pop_scale > 1.001:
        cx = 0.5 * (g[:, :, 0].min() + g[:, :, 0].max())
        cy = 0.5 * (g[:, :, 1].min() + g[:, :, 1].max())
        g[:, :, 0] = cx + (g[:, :, 0] - cx) * pop_scale
        g[:, :, 1] = cy + (g[:, :, 1] - cy) * pop_scale

    xs_scr, ys_scr = screen_xy
    nv, nu, _ = g.shape
    x0 = max(0, int(math.floor(g[:, :, 0].min())) - 2)
    x1 = min(719, int(math.ceil(g[:, :, 0].max())) + 2)
    y0 = max(0, int(math.floor(g[:, :, 1].min())) - 2)
    y1 = min(1279, int(math.ceil(g[:, :, 1].max())) + 2)
    if x1 <= x0 or y1 <= y0:
        return

    patch_rgb = sample_patch_with_grid(src_rgb, g, xs_scr[y0 : y1 + 1, x0 : x1 + 1], ys_scr[y0 : y1 + 1, x0 : x1 + 1])
    poly_pts = []
    for iu in range(nu):
        poly_pts.append((float(g[0, iu, 0]), float(g[0, iu, 1])))
    for iv in range(1, nv):
        poly_pts.append((float(g[iv, -1, 0]), float(g[iv, -1, 1])))
    for iu in range(nu - 2, -1, -1):
        poly_pts.append((float(g[-1, iu, 0]), float(g[-1, iu, 1])))
    for iv in range(nv - 2, 0, -1):
        poly_pts.append((float(g[iv, 0, 0]), float(g[iv, 0, 1])))

    mask_im = Image.new("L", (720, 1280), 0)
    # Pad +3px under Blender's anti-aliased Holdout edge so dark card border never aliases or leaks!
    ImageDraw.Draw(mask_im).polygon(poly_pts, fill=255, outline=255, width=6)
    m = (np.asarray(mask_im, dtype=np.float32) / 255.0)[y0 : y1 + 1, x0 : x1 + 1, None]

    patch = patch_rgb.astype(np.float32)
    canvas_rgb[y0 : y1 + 1, x0 : x1 + 1] = np.clip(
        canvas_rgb[y0 : y1 + 1, x0 : x1 + 1] * (1.0 - m) + patch * m, 0.0, 255.0
    ).astype(np.uint8)

    if gold_glow > 0.05:
        glow_im = Image.new("RGBA", (720, 1280), (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow_im)
        gd.line(poly_pts + [poly_pts[0]], fill=(242, 198, 102, int(215 * gold_glow)), width=3)
        base_rgba = Image.fromarray(canvas_rgb, mode="RGB").convert("RGBA")
        canvas_rgb[:] = np.asarray(Image.alpha_composite(base_rgba, glow_im).convert("RGB"), dtype=np.uint8)


def frame_card_04_hero(src_rgb: np.ndarray) -> np.ndarray:
    """Keep full E61 machine width & I ♥ COFFEE readable with smooth warm vignette (no hard pixel border staircase)."""
    yy = np.linspace(-1.0, 1.0, 1280, dtype=np.float32)[:, None]
    xx = np.linspace(-1.0, 1.0, 720, dtype=np.float32)[None, :]
    im = Image.fromarray(src_rgb, mode="RGB").crop((28, 50, 692, 1230)).resize((720, 1280), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    edge_y = np.clip((np.abs(yy) - 0.62) / 0.38, 0.0, 1.0) ** 1.4
    edge_x = np.clip((np.abs(xx) - 0.68) / 0.32, 0.0, 1.0) ** 1.5
    falloff = np.clip(0.38 * edge_y + 0.18 * edge_x, 0.0, 0.42)[:, :, None]
    target_dark = np.array([28.0, 22.0, 17.0], dtype=np.float32)[None, None, :]
    arr = arr * (1.0 - falloff) + target_dark * falloff
    return np.clip(arr, 0.0, 255.0).astype(np.uint8)


def main() -> None:
    import os
    partial = os.environ.get("CLOSING_CARDS_ONLY", "0") == "1" and (OUT_FINAL_DIR / "frame_1598.png").exists()
    if not partial:
        if OUT_FINAL_DIR.exists():
            shutil.rmtree(OUT_FINAL_DIR)
        OUT_FINAL_DIR.mkdir(parents=True, exist_ok=True)

        # 1. Frames 1..1247 (Updated Shot 1 clean orbit -> clean Perfume -> Watch Cycles)
        for f in range(1, 1248):
            fn = f"frame_{f:04d}.png"
            shutil.copy2(BASE_COMP_DIR / fn, OUT_FINAL_DIR / fn)

    xs_scr = np.ones((1280, 1), dtype=np.float32) * np.arange(720, dtype=np.float32)[None, :]
    ys_scr = np.arange(1280, dtype=np.float32)[:, None] * np.ones((1, 720), dtype=np.float32)
    screen_xy = (xs_scr, ys_scr)

    p4_data = json.loads(PULL4_GRID_JSON.read_text(encoding="utf-8"))
    nv, nu = p4_data["nv"], p4_data["nu"]
    pull4_frames = p4_data["frames"]
    dive4_frames = json.loads(DIVE4_GRID_JSON.read_text(encoding="utf-8"))["frames"]
    pull5_frames = json.loads(PULL5_GRID_JSON.read_text(encoding="utf-8"))["frames"]
    cards5_frames = json.loads(CARDS5_GRIDS_JSON.read_text(encoding="utf-8"))["frames"]

    flat_u = np.ones((nv, 1), dtype=np.float32) * np.linspace(0.0, 719.0, nu, dtype=np.float32)[None, :]
    flat_v = np.linspace(0.0, 1279.0, nv, dtype=np.float32)[:, None] * np.ones((1, nu), dtype=np.float32)
    flat_grid = np.stack([flat_u, flat_v], axis=2)

    dive4_lock = build_hermite_dive_grids(dive4_frames, 141, 155, flat_grid)

    w245_arr = np.asarray(Image.open(WATCH_DIR / "frame_0245.png").convert("RGB"), dtype=np.uint8)
    esp0_arr = np.asarray(Image.open(ESP_DIR / "frame_0000.png").convert("RGB"), dtype=np.uint8)
    esp149_arr = np.asarray(Image.open(ESP_DIR / "frame_0149.png").convert("RGB"), dtype=np.uint8)

    luts_pull4, sp_pull4, shift_pull4 = estimate_pullout_curl_alignment(CURL4_DIR / "frame_0044.png", CURL4_DIR / "frame_0045.png", WATCH_DIR / "frame_0245.png", np.array(pull4_frames["44"], dtype=np.float32), grid_45=pull4_frames.get("45"))
    u_pull4 = None
    # Use exact same-frame 110 grid (0.00px alignment -> zero double-vision ghosting into Dive 4!)
    dive4_lock_ref = np.array(dive4_frames.get("110", dive4_frames["111"]), dtype=np.float32)
    luts_dive4, sp_dive4, u_dive4 = build_region_paper_grade(CURL4_DIR / "frame_0110.png", ESP_DIR / "frame_0000.png", dive4_lock_ref)
    luts_pull5, sp_pull5, shift_pull5 = estimate_pullout_curl_alignment(CLOSING_DIR / "frame_0044.png", CLOSING_DIR / "frame_0045.png", ESP_DIR / "frame_0149.png", np.array(pull5_frames["44"], dtype=np.float32), grid_45=pull5_frames.get("45"))
    u_pull5 = None

    # Exact TurnPage08 warm brown paper tone calibration so Cards 01 & 02 never snap brown -> grey at sf=87!
    luts_c01, sp_c01, _ = build_region_paper_grade(CLOSING_DIR / "frame_0086.png", FASH_DIR / "frame_0321.png", np.array(cards5_frames["87"]["c01"], dtype=np.float32))
    luts_c02, sp_c02, _ = build_region_paper_grade(CLOSING_DIR / "frame_0086.png", PERFUME_DIR / "frame_0709.png", np.array(cards5_frames["87"]["c02"], dtype=np.float32))

    # 2. Spread 04 Bridge (Watch -> Espresso): local 0..155 -> out 1248..1403
    if not partial:
        for sf in range(0, 156):
            out_p = OUT_FINAL_DIR / f"frame_{1248 + sf:04d}.png"
            src_p = CURL4_DIR / f"frame_{sf:04d}.png"
            if sf <= 44:
                fg = Image.open(src_p).convert("RGBA")
                bg_graded = apply_pullout_curl_blend(w245_arr, luts_pull4, sp_pull4, u_pull4, shift_pull4, sf, n_pull=44)
                grid_f = np.array(pull4_frames[str(sf)], dtype=np.float32)
                if sf <= 14:
                    t_lock = 0.5 * (1.0 + math.cos(math.pi * (sf / 14.0)))
                    grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
                warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
                Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")
            elif sf <= 110:
                Image.open(src_p).convert("RGB").save(out_p, "PNG")
            else:
                fg = Image.open(src_p).convert("RGBA")
                t_lit = (sf - 111.0) / 44.0
                w_paper = 0.5 * (1.0 + math.cos(math.pi * t_lit))
                bg_graded = apply_paper_grade(esp0_arr, luts_dive4, sp_dive4, w_paper)
                if sf < 129:
                    w_u = 0.5 * (1.0 + math.cos(math.pi * ((sf - 111.0) / 18.0)))
                    bg_graded = np.clip(u_dive4.astype(np.float32) * w_u + bg_graded.astype(np.float32) * (1.0 - w_u), 0, 255).astype(np.uint8)
                grid_f = dive4_lock[sf] if sf >= 141 else np.array(dive4_frames[str(sf)], dtype=np.float32)
                warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
                Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")

        # 3. Studio 4 Espresso (src 0..149 -> out 1404..1553)
        for sf in range(0, 150):
            shutil.copy2(ESP_DIR / f"frame_{sf:04d}.png", OUT_FINAL_DIR / f"frame_{1404 + sf:04d}.png")

    # 4. Spread 05 Closing Desk Pull-Out + 4-Card Living Collector Grid CTA (src 0..466 -> out 1554..2020)
    cta_pill = build_comment_cta_pill()
    script_pills = build_script_pills()
    script_spans = [(95, 123, 0), (124, 143, 1), (144, 161, 2), (162, 204, 3)]

    for sf in range(45 if partial else 0, 467):
        out_f = 1554 + sf
        out_p = OUT_FINAL_DIR / f"frame_{out_f:04d}.png"
        src_p = CLOSING_DIR / f"frame_{sf:04d}.png"
        fg = Image.open(src_p).convert("RGBA")

        if sf <= 44:
            bg_graded = apply_pullout_curl_blend(esp149_arr, luts_pull5, sp_pull5, u_pull5, shift_pull5, sf, n_pull=44)
            grid_f = np.array(pull5_frames[str(sf)], dtype=np.float32)
            if sf <= 14:
                t_lock = 0.5 * (1.0 + math.cos(math.pi * (sf / 14.0)))
                grid_f = grid_f * (1.0 - t_lock) + flat_grid * t_lock
            warped_arr = sample_with_grid(bg_graded, grid_f, screen_xy)
            Image.alpha_composite(Image.fromarray(warped_arr, mode="RGBA"), fg).convert("RGB").save(out_p, "PNG")
        else:
            # All 4 hero product clips running LIVE simultaneously inside the collector cards!
            c_info = cards5_frames[str(sf)]
            canvas = np.zeros((1280, 720, 3), dtype=np.uint8)

            # Sync sequential spotlight card highlight directly to spoken language windows (sf=95..204)
            card_glows = [0.0, 0.0, 0.0, 0.0]
            active_pill = None
            for s_a, s_b, k_idx in script_spans:
                if s_a <= sf <= s_b:
                    u_s = (sf - s_a) / max(1.0, float(s_b - s_a))
                    card_glows[k_idx] = math.sin(min(1.0, max(0.0, u_s)) * math.pi)
                    active_pill = (k_idx, sf - s_a, s_b - sf)
                    break

            f_hood = pingpong_idx(sf - 45, 280, 465)
            f_perf = pingpong_idx(sf - 45, 668, 764)
            f_watc = pingpong_idx(sf - 45, 25, 240)
            f_espr = pingpong_idx(sf - 45, 12, 138)

            card_specs = [
                ("c01", FASH_DIR / f"frame_{f_hood:04d}.png", 0),
                ("c02", PERFUME_DIR / f"frame_{f_perf:04d}.png", 1),
                ("c03", WATCH_DIR / f"frame_{f_watc:04d}.png", 2),
                ("c04", ESP_DIR / f"frame_{f_espr:04d}.png", 3),
            ]
            for key, clip_p, k_idx in card_specs:
                g_pts = c_info.get(key)
                if g_pts is None:
                    continue
                clip_rgb = np.asarray(Image.open(clip_p).convert("RGB"), dtype=np.uint8)
                if k_idx == 0:
                    clip_rgb = apply_paper_grade(clip_rgb, luts_c01, sp_c01, 1.0)
                elif k_idx == 1:
                    clip_rgb = apply_paper_grade(clip_rgb, luts_c02, sp_c02, 1.0)
                elif k_idx == 2:
                    clip_rgb = np.clip(clip_rgb.astype(np.float32) * 0.94 + 5.0, 0.0, 255.0).astype(np.uint8)
                elif k_idx == 3:
                    clip_rgb = np.clip(frame_card_04_hero(clip_rgb).astype(np.float32) * 0.95 + 4.0, 0.0, 255.0).astype(np.uint8)
                glow = card_glows[k_idx]
                warp_card_into_canvas(canvas, clip_rgb, g_pts, screen_xy, pop_scale=1.0, gold_glow=glow)

            comp_im = Image.alpha_composite(Image.fromarray(canvas, mode="RGB").convert("RGBA"), fg).convert("RGBA")

            # Synced Kinetic Script Pill (cta_1: عربي -> ENGLISH -> FRANÇAIS -> ANY LANGUAGE) above open spread
            if active_pill is not None:
                k_idx, age, rem = active_pill
                # Crisp 5-frame spring pop in + gentle 6-frame fade out at very end of ANY LANGUAGE
                t_pop = min(1.0, age / 6.0)
                sc_p = 0.92 * (0.86 + 0.14 * (1.0 - (1.0 - t_pop) ** 3) + 0.045 * math.sin(t_pop * math.pi))
                al_p = min(1.0, age / 3.0) * (min(1.0, rem / 6.0) if k_idx == 3 else 1.0)
                p_im = script_pills[k_idx]
                pw_s, ph_s = int(round(p_im.width * sc_p)), int(round(p_im.height * sc_p))
                p_scaled = p_im.resize((pw_s, ph_s), Image.Resampling.LANCZOS)
                if al_p < 0.999:
                    p_scaled.putalpha(p_scaled.split()[3].point(lambda v: int(v * al_p)))
                px_x = 366 - pw_s // 2  # centered cleanly between candle, figurine, pen & spread top edge
                px_y = 498 - ph_s // 2
                comp_im.alpha_composite(p_scaled, dest=(px_x, px_y))

            # Lifted to universal 9:16 Safe Header Zone (y=204..322: clear below top 15% UI, 50px above candle flame, 100% clear of bottom captions!)
            if sf >= 205:
                a_pill = min(1.0, (sf - 205.0) / 16.0)
                sweep_p = -1.0
                if 216 <= sf <= 248:
                    sweep_p = (sf - 216.0) / 32.0
                elif 340 <= sf <= 372:
                    sweep_p = (sf - 340.0) / 32.0
                pulse = 0.5 + 0.5 * math.sin((sf - 205.0) * 0.16)
                pill_copy = apply_specular_shimmer_sweep(cta_pill, sweep_p, pulse * a_pill)
                if a_pill < 0.999:
                    pill_copy.putalpha(pill_copy.split()[3].point(lambda v: int(v * a_pill)))
                y_slide = int(204 - (1.0 - a_pill) * 16)
                comp_im.alpha_composite(pill_copy, dest=(30, y_slide))

            # Subtle gentle candle warmth fade-out on final 18 frames
            if sf >= 448:
                fade_w = max(0.0, 1.0 - (sf - 448.0) / 18.0)
                arr_f = (np.asarray(comp_im.convert("RGB"), dtype=np.float32) * fade_w).astype(np.uint8)
                Image.fromarray(arr_f, mode="RGB").save(out_p, "PNG")
            else:
                comp_im.convert("RGB").save(out_p, "PNG")

    total_frames = 2020
    tot_sec = round(total_frames / 30.0, 3)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y", "-framerate", "30",
        "-i", str(OUT_FINAL_DIR / "frame_%04d.png"),
        "-t", f"{tot_sec:.3f}",
        "-i", str(V2_AUDIO_MP3),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium",
        "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    subprocess.run(cmd, check=True)
    print(f"[Composite Full Master v2] Built {OUT_MP4} ({tot_sec:.2f}s, {OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
