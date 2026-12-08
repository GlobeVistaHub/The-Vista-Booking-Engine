"""Generate crisp 1400x1900 editorial magazine spreads featuring REAL rendered 3D studio images.

Layout:
- LEFT page (`spread_blank_left.png`): Clean minimalist cream canvas for live kinetic typography (AR / EN / FR).
- RIGHT page (`spread_01_right.png` .. `spread_04_right.png`): All 4 Product Studios on the same consistent right side.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


TEX_DIR = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\textures")
PREVIEWS_DIR = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\previews")
WIDTH = 1400
HEIGHT = 1900


def _load_font(size: int, bold: bool = False, serif: bool = False):
    candidates = []
    if serif:
        candidates += [
            r"C:\Windows\Fonts\georgiab.ttf" if bold else r"C:\Windows\Fonts\georgia.ttf",
            r"C:\Windows\Fonts\timesbd.ttf" if bold else r"C:\Windows\Fonts\times.ttf",
        ]
    candidates += [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def _paste_cover_fit(base: Image.Image, src_path: Path, box: tuple[int, int, int, int]) -> bool:
    """Paste a studio render centered/cropped cleanly to fill an editorial box."""
    if not src_path.exists():
        return False
    src = Image.open(src_path).convert("RGB")
    bw = box[2] - box[0]
    bh = box[3] - box[1]
    target_ratio = bw / bh
    sw, sh = src.size
    src_ratio = sw / sh
    if src_ratio > target_ratio:
        new_w = int(sh * target_ratio)
        left = (sw - new_w) // 2
        src = src.crop((left, 0, left + new_w, sh))
    else:
        new_h = int(sw / target_ratio)
        top = (sh - new_h) // 2
        src = src.crop((0, top, sw, top + new_h))
    src = src.resize((bw, bh), Image.Resampling.LANCZOS)
    base.paste(src, (box[0], box[1]))
    return True


def _build_right_studio_page(
    out_path: Path,
    issue_kicker: str,
    studio_title: str,
    studio_sub: str,
    page_num: str,
    studio_img: Path,
) -> None:
    paper = (242, 237, 229)
    ink = (18, 19, 22)
    muted = (86, 82, 76)
    rule = (205, 198, 188)

    f_kicker = _load_font(26, bold=True)
    f_sub = _load_font(33, bold=True)
    f_body = _load_font(25, bold=False)
    f_num = _load_font(30, bold=True)

    img = Image.new("RGB", (WIDTH, HEIGHT), paper)
    d = ImageDraw.Draw(img)
    d.text((110, 95), issue_kicker, fill=muted, font=f_kicker)
    d.line((110, 145, WIDTH - 110, 145), fill=rule, width=3)

    hero_box = (195, 200, WIDTH - 195, 1545)
    if not _paste_cover_fit(img, studio_img, hero_box):
        d.rectangle(hero_box, fill=(32, 26, 22))
    d.rectangle(hero_box, outline=(185, 165, 138), width=3)

    d.text((110, 1570), studio_title, fill=ink, font=f_sub)
    d.text((110, 1622), studio_sub, fill=muted, font=f_body)
    d.line((110, 1765, WIDTH - 110, 1765), fill=rule, width=2)
    d.text((110, 1790), "GOOD BRAINS", fill=muted, font=f_kicker)
    d.text((WIDTH - 155, 1790), page_num, fill=ink, font=f_num)
    img.save(out_path)


def generate_spread_textures() -> dict[str, str]:
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    right_01 = TEX_DIR / "spread_01_right.png"
    right_02 = TEX_DIR / "spread_02_right.png"
    right_03 = TEX_DIR / "spread_03_right.png"
    right_04 = TEX_DIR / "spread_04_right.png"
    left_blank = TEX_DIR / "spread_blank_left.png"
    watch_face_path = TEX_DIR / "watch_oled_face.png"

    def _pick_img(assembled_name: str, fallback_name: str) -> Path:
        p = PREVIEWS_DIR / assembled_name
        return p if p.exists() else (PREVIEWS_DIR / fallback_name)

    _build_right_studio_page(
        right_01,
        "HARFEN ATELIER  //  ISSUE NO. 01",
        "01 · COUTURE ATELIER — EXPLODED LOOK",
        "Cashmere knit, draped silk ribbon, footwear & gold eyewear in 4K 3D.",
        "02",
        _pick_img("assembled_01.png", "01_studio_garment.png"),
    )
    _build_right_studio_page(
        right_02,
        "HARFEN ATELIER  //  ISSUE NO. 02",
        "02 · NICHE OUD CRYSTAL FLACON",
        "Refractive cut-crystal, amber oud core, micro-spring & fluted brass.",
        "04",
        _pick_img("assembled_02.png", "02_studio_perfume.png"),
    )
    _build_right_studio_page(
        right_03,
        "HARFEN ATELIER  //  ISSUE NO. 03",
        "03 · TITANIUM CHRONOGRAPH 3D",
        "Sapphire glass, OLED dial, 3-link titanium bracelet & copper coil.",
        "06",
        _pick_img("assembled_03.png", "03_studio_watch.png"),
    )
    _build_right_studio_page(
        right_04,
        "HARFEN ATELIER  //  ISSUE NO. 04",
        "04 · PORTABLE LUXURY ESPRESSO",
        "Double-wall borosilicate crema cup, brass portafilter & piston.",
        "08",
        _pick_img("assembled_04.png", "04_studio_espresso.png"),
    )

    # ---------------- CLEAN LEFT PAGE: MINIMALIST KINETIC TEXT CANVAS ----------------
    paper = (242, 237, 229)
    ink = (18, 19, 22)
    muted = (98, 92, 84)
    rule = (205, 198, 188)
    f_kicker = _load_font(25, bold=True)
    f_num = _load_font(30, bold=True)

    img_l = Image.new("RGB", (WIDTH, HEIGHT), paper)
    dl = ImageDraw.Draw(img_l)
    dl.text((110, 95), "HARFEN W LAKEN  //  EDITABLE: AR · EN · FR", fill=muted, font=f_kicker)
    dl.line((110, 145, WIDTH - 110, 145), fill=rule, width=3)
    dl.line((110, 1765, WIDTH - 110, 1765), fill=rule, width=2)
    dl.text((110, 1790), "01", fill=ink, font=f_num)
    dl.text((WIDTH - 460, 1790), "THE EXPLOSION STUDIO", fill=muted, font=f_kicker)
    img_l.save(left_blank)

    # ---------------- WATCH OLED DIAL TEXTURE ----------------
    w_size = 1024
    img_w = Image.new("RGB", (w_size, w_size), (4, 6, 9))
    dw = ImageDraw.Draw(img_w)
    wc = w_size // 2
    dw.ellipse((48, 48, w_size - 48, w_size - 48), outline=(0, 194, 212), width=6)
    dw.ellipse((96, 96, w_size - 96, w_size - 96), outline=(45, 62, 72), width=3)
    dw.ellipse((180, 180, w_size - 180, w_size - 180), outline=(255, 180, 0), width=4)
    for deg in range(0, 360, 6):
        rad = math.radians(deg)
        r_out = 438
        r_in = 400 if deg % 30 == 0 else 422
        col = (0, 212, 232) if deg % 30 == 0 else (110, 130, 142)
        w = 6 if deg % 30 == 0 else 2
        dw.line(
            (
                wc + math.cos(rad) * r_in,
                wc + math.sin(rad) * r_in,
                wc + math.cos(rad) * r_out,
                wc + math.sin(rad) * r_out,
            ),
            fill=col,
            width=w,
        )
    f_wbig = _load_font(84, bold=True)
    f_wsm = _load_font(32, bold=True)
    dw.text((wc - 130, wc - 65), "10:08", fill=(242, 248, 252), font=f_wbig)
    dw.text((wc - 108, wc + 45), "HARFEN 3D", fill=(0, 194, 212), font=f_wsm)
    dw.text((wc - 72, wc - 140), "4K  ·  SYS", fill=(255, 180, 0), font=f_wsm)
    img_w.save(watch_face_path)

    return {
        "left_blank": str(left_blank),
        "right_01": str(right_01),
        "right_02": str(right_02),
        "right_03": str(right_03),
        "right_04": str(right_04),
        "watch_face": str(watch_face_path),
    }


if __name__ == "__main__":
    paths = generate_spread_textures()
    print("Generated textures:", paths)
