"""Generate Spread 05 Collector Edition 4-across Living Grid left/right editorial page textures + exact 9:16 UV slot bounds."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page5_frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SEALS_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page1_frames"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

FONTS_DIR = ROOT / "public" / "fonts"
CAIRO_AR = (FONTS_DIR / "cairo-arabic.woff2").as_uri()
CAIRO_LAT = (FONTS_DIR / "cairo-latin.woff2").as_uri()

# Exact 9:16 card slot pixel boxes on a 1024x1440 page (432 x 768 -> aspect 9:16 exact!)
SLOT_W, SLOT_H = 432, 768
SLOT_Y0, SLOT_Y1 = 236, 236 + SLOT_H  # 236..1004
LEFT_X0, LEFT_X1 = 56, 56 + SLOT_W     # 56..488
RIGHT_X0, RIGHT_X1 = 536, 536 + SLOT_W # 536..968

PAGE_TMPL = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,600&display=swap" rel="stylesheet" />
<style>
  @font-face {{
    font-family: 'LocalCairo';
    src: url('{cairo_ar}') format('woff2');
    font-weight: 400 900;
    unicode-range: U+0600-06FF, U+0750-077F, U+08A0-08FF, U+FB50-FDFF, U+FE70-FEFF;
  }}
  @font-face {{
    font-family: 'LocalCairo';
    src: url('{cairo_lat}') format('woff2');
    font-weight: 400 900;
    unicode-range: U+0000-00FF;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1024px; height: 1440px; background: #EBE3D3; color: #161311; overflow: hidden;
    position: relative;
  }}
  .top-bar {{
    position: absolute; left: 56px; right: 56px; top: 44px; height: 68px;
    border-bottom: 2px solid #C2B49A;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'Playfair Display', Georgia, serif; font-size: 20px; font-weight: 700;
    letter-spacing: 0.16em; color: #463A2E;
  }}
  .brand-lockup {{ display: flex; align-items: center; gap: 14px; }}
  .brand-seal {{ width: 58px; height: 58px; object-fit: contain; }}
  .issue-tag {{ font-weight: 600; font-size: 16px; letter-spacing: 0.20em; color: #7B684E; }}
  .sub-header {{
    position: absolute; left: 56px; right: 56px; top: 136px; height: 74px;
    display: flex; align-items: center; justify-content: space-between;
  }}
  .chap-title {{
    font-family: 'Playfair Display', Georgia, serif; font-size: 36px; font-weight: 700; color: #161311;
  }}
  .chap-title em {{ font-style: italic; color: #7C5C2C; font-weight: 600; }}
  .lang-pill {{
    font-family: 'LocalCairo', sans-serif; font-size: 20px; font-weight: 700;
    color: #5A4523; border: 2px solid #B08B42; padding: 6px 18px; border-radius: 999px;
    background: #F4EEE2;
  }}
  .slot-frame {{
    position: absolute; top: 232px; width: 440px; height: 776px;
    border: 3px solid #B08B42; background: #0C0A09; border-radius: 6px;
  }}
  .slot-l {{ left: 52px; }}
  .slot-r {{ left: 532px; }}
  .caption-row {{
    position: absolute; top: 1024px; width: 432px;
    display: flex; flex-direction: column; gap: 4px;
  }}
  .cap-l {{ left: 56px; }}
  .cap-r {{ left: 536px; }}
  .cap-num {{
    font-family: 'Playfair Display', Georgia, serif; font-size: 17px; font-weight: 700;
    letter-spacing: 0.18em; color: #8A6832;
  }}
  .cap-name {{
    font-family: 'LocalCairo', sans-serif; font-size: 27px; font-weight: 800; color: #161311;
  }}
  .cap-lang {{
    font-family: 'LocalCairo', sans-serif; font-size: 20px; font-weight: 600; color: #54493F;
  }}
  .cta-foot-note {{
    position: absolute; left: 56px; right: 56px; top: 1146px; height: 148px;
    border-top: 1px solid #C8BA9F; padding-top: 20px;
    display: flex; flex-direction: column; justify-content: center;
    font-family: 'LocalCairo', sans-serif;
  }}
  .cta-foot-note.ar {{ direction: rtl; text-align: right; }}
  .cta-big {{ font-size: 36px; font-weight: 800; color: #161311; line-height: 1.26; }}
  .cta-sm {{ font-size: 23px; font-weight: 600; color: #524538; margin-top: 6px; }}
  .bottom-bar {{
    position: absolute; left: 56px; right: 56px; bottom: 44px; height: 64px;
    border-top: 2px solid #C2B49A;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'Playfair Display', Georgia, serif; font-size: 19px; font-weight: 700;
    letter-spacing: 0.16em; color: #463A2E;
  }}
</style>
</head>
<body>
  <div class="top-bar">
    <div class="brand-lockup">
      <img class="brand-seal" src="{harfen_seal}" alt="Harfen W Laken" />
      <span>HARFEN W LAKEN</span>
    </div>
    <span class="issue-tag">{issue_tag}</span>
  </div>

  <div class="sub-header">
    <div class="chap-title">{chap_html}</div>
    <div class="lang-pill">{pill_text}</div>
  </div>

  <div class="slot-frame slot-l"></div>
  <div class="slot-frame slot-r"></div>

  <div class="caption-row cap-l">
    <div class="cap-num">{c1_num}</div>
    <div class="cap-name">{c1_name}</div>
    <div class="cap-lang">{c1_lang}</div>
  </div>
  <div class="caption-row cap-r">
    <div class="cap-num">{c2_num}</div>
    <div class="cap-name">{c2_name}</div>
    <div class="cap-lang">{c2_lang}</div>
  </div>

  <div class="cta-foot-note {cta_cls}">
    <div class="cta-big">{cta_big}</div>
    <div class="cta-sm">{cta_sm}</div>
  </div>

  <div class="bottom-bar">
    <span>{page_num}</span>
    <div class="brand-lockup">
      <span>SPONSORED BY GOODBRAINS</span>
      <img class="brand-seal" src="{goodbrains_seal}" alt="Goodbrains" />
    </div>
  </div>
</body>
</html>
"""


def render_html(html: str, out_png: Path, w: int = 1024, h: int = 1440) -> None:
    hp = out_png.with_suffix(".html")
    hp.write_text(html, encoding="utf-8")
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--virtual-time-budget=3500",
            f"--window-size={w},{h}",
            f"--screenshot={out_png}",
            hp.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Saved Spread 05 texture: {out_png.name}")


def main() -> None:
    h_seal = (SEALS_DIR / "harfen_seal.png").as_uri()
    g_seal = (SEALS_DIR / "goodbrains_seal.png").as_uri()

    # Left Page 09 (Card 01 Couture Hoodie + Card 02 Amber Oud)
    render_html(
        PAGE_TMPL.format(
            cairo_ar=CAIRO_AR,
            cairo_lat=CAIRO_LAT,
            harfen_seal=h_seal,
            goodbrains_seal=g_seal,
            issue_tag="COLLECTOR INDEX · I–II",
            chap_html="Apparel &amp; <em>Parfumerie</em>",
            pill_text="EN · عربي · FR",
            c1_num="01 · STREETWEAR STUDIO",
            c1_name="Couture Heavyweight Hoodie",
            c1_lang="English · Precision Cloth & Stride",
            c2_num="02 · HAUTE PARFUMERIE",
            c2_name="عطر العنبر والعود الفاخر",
            c2_lang="العربية · زجاج كريستال حقيقي",
            cta_cls="",
            cta_big="Any Script. Zero Distortion.",
            cta_sm="English · العربية · Français · Multi-Language",
            page_num="09",
        ),
        OUT_DIR / "page09_grid_left.png",
    )

    # Right Page 10 (Card 03 Titanium Watch + Card 04 Morning Espresso)
    render_html(
        PAGE_TMPL.format(
            cairo_ar=CAIRO_AR,
            cairo_lat=CAIRO_LAT,
            harfen_seal=h_seal,
            goodbrains_seal=g_seal,
            issue_tag="COLLECTOR INDEX · III–IV",
            chap_html="Horology &amp; <em>9-Bar Crema</em>",
            pill_text="100% PURE CODE",
            c1_num="03 · CALIBRE 04 CHRONO",
            c1_name="Chronographe Titane & Saphir",
            c1_lang="Français · Optique IOR 1.77 AR",
            c2_num="04 · BOTANICA BARISTA",
            c2_name="إسبريسو ٩ بار · إضاءة نهارية",
            c2_lang="كله بالكود ١٠٠٪ · جاهز لمنتجك",
            cta_cls="ar",
            cta_big="منتجك مش في الأربعة دول؟",
            cta_sm="اكتب اسمه في كومنت 👇 وهبعتلك التفاصيل الكاملة.",
            page_num="10",
        ),
        OUT_DIR / "page10_grid_right.png",
    )

    # Export exact normalized Blender UV slot bounds (u horizontal left->right, v bottom->top)
    W, H = 1024.0, 1440.0
    slots = {
        "slot_l_uv": [LEFT_X0 / W, LEFT_X1 / W, 1.0 - SLOT_Y1 / H, 1.0 - SLOT_Y0 / H],
        "slot_r_uv": [RIGHT_X0 / W, RIGHT_X1 / W, 1.0 - SLOT_Y1 / H, 1.0 - SLOT_Y0 / H],
    }
    (OUT_DIR / "spread5_slots.json").write_text(json.dumps(slots, indent=2), encoding="utf-8")
    print(f"Exported Spread 05 card UV slots: {slots}")


if __name__ == "__main__":
    main()
