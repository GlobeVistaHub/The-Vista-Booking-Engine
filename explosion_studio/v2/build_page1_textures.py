"""Generate 100%-locked trilingual editorial Magazine Left Page 01 textures w/ engraved Harfen W Laken + Goodbrains seals & boosted mobile-readable type."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page1_frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

FONTS_DIR = ROOT / "public" / "fonts"
CAIRO_AR = (FONTS_DIR / "cairo-arabic.woff2").as_uri()
CAIRO_LAT = (FONTS_DIR / "cairo-latin.woff2").as_uri()


def extract_engraved_seal(src_path: Path, out_path: Path, clip_circle: float | None = None, ink_rgb=(68, 54, 38)) -> Path:
    """Isolate raised bright/colored metallic seal lines cleanly onto transparent alpha with warm archival ink."""
    im = Image.open(src_path).convert("RGBA")
    arr = np.asarray(im, dtype=np.float32)
    h, w = arr.shape[:2]
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    # Raised metallic seal strokes are bright/saturated relative to the dark slate plate
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    score = np.maximum((lum - 78.0) / 110.0, (sat - 35.0) / 115.0)
    mask = np.clip(score, 0.0, 1.0) * (a / 255.0)

    if clip_circle is not None:
        yy, xx = np.ogrid[:h, :w]
        dist = np.sqrt((xx - w * 0.5) ** 2 + (yy - h * 0.5) ** 2)
        rad = min(h, w) * clip_circle
        feather = np.clip((rad - dist) / 4.0 + 1.0, 0.0, 1.0)
        mask *= feather

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, 0] = ink_rgb[0]
    out[:, :, 1] = ink_rgb[1]
    out[:, :, 2] = ink_rgb[2]
    out[:, :, 3] = np.clip(np.rint(mask * 235.0), 0, 255).astype(np.uint8)
    Image.fromarray(out, mode="RGBA").save(out_path, "PNG")
    return out_path


HTML_TMPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,600&display=swap" rel="stylesheet" />
<style>
  @font-face {{
    font-family: 'LocalCairo';
    src: url('{cairo_ar}') format('woff2');
    font-weight: 400 900;
    font-style: normal;
    unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF;
  }}
  @font-face {{
    font-family: 'LocalCairo';
    src: url('{cairo_lat}') format('woff2');
    font-weight: 400 900;
    font-style: normal;
    unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+2000-206F;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1024px;
    height: 1440px;
    background: #EBE3D3;
    color: #0E0C0B;
    overflow: hidden;
    padding: 58px 68px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
  }}
  .top-bar {{
    border-bottom: 2px solid #C2B49A;
    padding-bottom: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #463A2E;
  }}
  .brand-lockup {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .brand-seal {{
    width: 66px;
    height: 66px;
    object-fit: contain;
    display: block;
  }}
  .issue-tag {{
    font-weight: 500;
    font-size: 17px;
    letter-spacing: 0.20em;
    color: #6B5D4D;
  }}
  .editorial-body {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 48px;
    padding: 20px 0;
  }}
  .lang-block {{
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding-left: 24px;
    border-left: 5px solid #B08B42;
  }}
  .lang-block.ar {{
    direction: rtl;
    text-align: right;
    border-left: none;
    padding-left: 0;
    border-right: 5px solid #B08B42;
    padding-right: 24px;
    font-family: 'LocalCairo', sans-serif;
  }}
  .lang-tag {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #8A6D35;
  }}
  .ar .lang-tag {{
    font-family: 'LocalCairo', sans-serif;
    letter-spacing: 0;
    font-size: 21px;
  }}
  .headline-en {{
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 62px;
    line-height: 1.12;
    font-weight: 700;
    color: #161311;
  }}
  .headline-fr {{
    font-family: 'Playfair Display', Georgia, serif;
    font-style: italic;
    font-size: 58px;
    line-height: 1.14;
    font-weight: 600;
    color: #161311;
  }}
  .headline-ar {{
    font-family: 'LocalCairo', sans-serif;
    font-size: 66px;
    line-height: 1.24;
    font-weight: 800;
    color: #161311;
  }}
  .sub {{
    font-size: 27px;
    line-height: 1.38;
    color: #3D352E;
    font-family: 'Playfair Display', Georgia, serif;
  }}
  .ar .sub {{
    font-family: 'LocalCairo', sans-serif;
    font-weight: 600;
    font-size: 30px;
  }}
  .bottom-bar {{
    border-top: 2px solid #C2B49A;
    padding-top: 16px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 19px;
    font-weight: 700;
    letter-spacing: 0.16em;
    color: #463A2E;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-lockup">
      <img class="brand-seal" src="{harfen_seal}" alt="Harfen W Laken" />
      <span>HARFEN W LAKEN</span>
    </div>
    <span class="issue-tag">ISSUE N° 01</span>
  </div>

  <div class="editorial-body">
    <div id="blk_en" class="lang-block">
      <div class="lang-tag">ENGLISH EDITION</div>
      <div class="headline-en">Engineered AI.<br/>Every Seam Preserved.</div>
      <div class="sub">Deterministic 3D optics, tactile fabrics, real motion control.</div>
    </div>

    <div id="blk_ar" class="lang-block ar">
      <div class="lang-tag">النسخة العربية</div>
      <div class="headline-ar">نهندس الـ AI…<br/>مش هو اللي يهندسنا!</div>
      <div class="sub">منتجك بتفاصيله داخل استوديو ثري دي متكامل.</div>
    </div>

    <div id="blk_fr" class="lang-block">
      <div class="lang-tag">ÉDITION FRANÇAISE</div>
      <div class="headline-fr">Précision Chirurgicale.<br/>Zéro Artefact Vidéo.</div>
      <div class="sub">Lumière directionnelle et géométrie fidèle à la marque.</div>
    </div>
  </div>

  <div class="bottom-bar">
    <span>01</span>
    <div class="brand-lockup">
      <span>SPONSORED BY GOODBRAINS</span>
      <img class="brand-seal" src="{goodbrains_seal}" alt="Goodbrains" />
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    harfen_seal = extract_engraved_seal(ROOT / "public" / "harfen_logo.png", OUT_DIR / "harfen_seal.png", clip_circle=0.455)
    gb_seal = extract_engraved_seal(ROOT / "public" / "goodbrains_logo.png", OUT_DIR / "goodbrains_seal.png", clip_circle=0.485)

    html_path = OUT_DIR / "state_3_all.html"
    master_png = OUT_DIR / "state_3_all.png"
    html_path.write_text(
        HTML_TMPL.format(
            cairo_ar=CAIRO_AR,
            cairo_lat=CAIRO_LAT,
            harfen_seal=harfen_seal.as_uri(),
            goodbrains_seal=gb_seal.as_uri(),
        ),
        encoding="utf-8",
    )

    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--virtual-time-budget=3500",
            "--window-size=1024,1440",
            f"--screenshot={master_png}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    arr = np.asarray(Image.open(master_png).convert("RGB"), dtype=np.uint8)
    paper = arr[210, 512]

    # Detect ink y-bands between top-bar bottom (~155) and bottom-bar top (~1285)
    is_ink = np.abs(arr.astype(np.int16) - paper.astype(np.int16)).max(axis=2).max(axis=1) > 8
    gaps = []
    in_ink = False
    seg_start = 0
    for y in range(210, 1230):
        if is_ink[y] and not in_ink:
            in_ink = True
            seg_start = y
        elif not is_ink[y] and in_ink:
            in_ink = False
            gaps.append((seg_start, y - 1))
    blocks: list[tuple[int, int]] = []
    for y0, y1 in gaps:
        if blocks and (y0 - blocks[-1][1]) <= 30:
            blocks[-1] = (blocks[-1][0], y1)
        else:
            blocks.append((y0, y1))
    assert len(blocks) == 3, f"Expected 3 editorial blocks, detected {blocks}"
    print(f"Detected boosted block y-bands: EN={blocks[0]}, AR={blocks[1]}, FR={blocks[2]}")

    def make_masked(keep_count: int, fname: str) -> None:
        out = arr.copy()
        for b_idx in range(keep_count, 3):
            y0, y1 = blocks[b_idx]
            out[y0 - 6 : y1 + 6, :] = paper
        Image.fromarray(out, mode="RGB").save(OUT_DIR / fname, "PNG")
        print(f"Saved zero-shift derived page state: {fname}")

    make_masked(0, "state_0_blank.png")
    make_masked(1, "state_1_en.png")
    make_masked(2, "state_2_en_ar.png")

    # Pure blank paper state & normalized UV band bounds (Blender UV v=1 at top y=0, v=0 at bottom y=1439)
    pure = np.empty_like(arr)
    pure[:, :] = paper
    Image.fromarray(pure, mode="RGB").save(OUT_DIR / "state_pure_paper.png", "PNG")

    H = float(arr.shape[0])
    top_rows = np.where(is_ink[:215])[0]
    bot_rows = np.where(is_ink[1225:])[0] + 1225
    layout = {
        "top_chrome": [round(1.0 - (int(top_rows.max()) + 12) / H, 4), 1.0],
        "bot_chrome": [0.0, round(1.0 - (int(bot_rows.min()) - 12) / H, 4)],
        "en": [round(1.0 - (blocks[0][1] + 12) / H, 4), round(1.0 - (blocks[0][0] - 12) / H, 4)],
        "ar": [round(1.0 - (blocks[1][1] + 12) / H, 4), round(1.0 - (blocks[1][0] - 12) / H, 4)],
        "fr": [round(1.0 - (blocks[2][1] + 12) / H, 4), round(1.0 - (blocks[2][0] - 12) / H, 4)],
    }
    (OUT_DIR / "page1_layout.json").write_text(json.dumps(layout, indent=2), encoding="utf-8")
    print(f"Master screenshot + layout ready: {layout}")


if __name__ == "__main__":
    main()
