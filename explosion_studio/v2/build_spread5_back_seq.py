"""Bake live Card 01 (Hoodie) + Card 02 (Perfume) frames into the back of curling Sheet 08 (Spread 05, sf 45..86).

Without this, the back of the turning page shows the static grid texture with black slot frames
until the left page takes over at sf=87 (~53.4s..54.9s in the master).
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
PAGE9_LEFT_TEX = V2_ROOT / "stills" / "page5_frames" / "page09_grid_left.png"
SLOTS_JSON = V2_ROOT / "stills" / "page5_frames" / "spread5_slots.json"
FASH_DIR = V2_ROOT / "renders" / "shot1_fashion"
PERFUME_DIR = V2_ROOT / "renders" / "shot2_perfume"
OUT_DIR = V2_ROOT / "stills" / "page5_frames" / "back_seq"

SF_START, SF_END = 45, 86


def pingpong_idx(t_i: int, a: int, b: int) -> int:
    span = b - a
    if span <= 0:
        return a
    m = t_i % (2 * span)
    return a + m if m <= span else b - (m - span)


def uv_to_px_box(uv: list[float], w: int, h: int) -> tuple[int, int, int, int]:
    u0, u1, v0, v1 = uv
    return round(u0 * w), round((1.0 - v1) * h), round(u1 * w), round((1.0 - v0) * h)


def graded_clip(path: Path, size: tuple[int, int]) -> Image.Image:
    im = Image.open(path).convert("RGB").resize(size, Image.Resampling.LANCZOS)
    # Same paper-print grade the composite applies to live cards (x * 0.94 + 5)
    return im.point(lambda v: min(255, int(v * 0.94 + 5)))


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    base = Image.open(PAGE9_LEFT_TEX).convert("RGB")
    w, h = base.size
    slots = json.loads(SLOTS_JSON.read_text(encoding="utf-8"))
    box_l = uv_to_px_box(slots["slot_l_uv"], w, h)  # Card 01 Hoodie
    box_r = uv_to_px_box(slots["slot_r_uv"], w, h)  # Card 02 Perfume

    for sf in range(SF_START, SF_END + 1):
        page = base.copy()
        f_hood = pingpong_idx(sf - 45, 280, 465)
        f_perf = pingpong_idx(sf - 45, 668, 764)
        for box, clip in ((box_l, FASH_DIR / f"frame_{f_hood:04d}.png"), (box_r, PERFUME_DIR / f"frame_{f_perf:04d}.png")):
            x0, y0, x1, y1 = box
            page.paste(graded_clip(clip, (x1 - x0, y1 - y0)), (x0, y0))
        page.save(OUT_DIR / f"back_{sf:04d}.png")
    print(f"[Spread 05 Back Seq] Wrote {SF_END - SF_START + 1} frames to {OUT_DIR} (slots L={box_l} R={box_r})")


if __name__ == "__main__":
    main()
