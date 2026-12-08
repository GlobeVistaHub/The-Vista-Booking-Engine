"""Generate crisp Spread 03 textures (Back-of-Page-04 = Page 05 Watch & Tech editorial copy) using locked local Cairo."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page3_frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SEALS_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page1_frames"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

FONTS_DIR = ROOT / "public" / "fonts"
CAIRO_AR = (FONTS_DIR / "cairo-arabic.woff2").as_uri()
CAIRO_LAT = (FONTS_DIR / "cairo-latin.woff2").as_uri()

PAGE05_HTML = """<!doctype html>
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
    padding: 58px 68px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .top-bar {{
    border-bottom: 2px solid #C2B49A; padding-bottom: 16px;
    display: flex; align-items: center; justify-content: space-between;
    font-family: 'Playfair Display', Georgia, serif; font-size: 20px; font-weight: 700;
    letter-spacing: 0.16em; color: #463A2E;
  }}
  .brand-lockup {{ display: flex; align-items: center; gap: 14px; }}
  .brand-seal {{ width: 62px; height: 62px; object-fit: contain; }}
  .issue-tag {{ font-weight: 500; font-size: 17px; letter-spacing: 0.20em; color: #6B5D4D; }}
  .body {{ flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 38px; }}
  .kicker {{ font-family: 'Playfair Display', Georgia, serif; font-size: 19px; letter-spacing: 0.24em; color: #356384; font-weight: 700; }}
  .title {{ font-family: 'Playfair Display', Georgia, serif; font-size: 62px; line-height: 1.08; font-weight: 700; color: #161311; max-width: 100%; }}
  .title em {{ font-style: italic; font-weight: 600; color: #524231; }}
  .ar-block {{
    direction: rtl; text-align: right; border-right: 5px solid #B08B42; padding-right: 24px;
    font-family: 'LocalCairo', sans-serif;
  }}
  .ar-head {{ font-size: 56px; font-weight: 800; line-height: 1.28; color: #161311; }}
  .ar-sub {{ font-size: 28px; font-weight: 600; color: #3D352E; margin-top: 8px; }}
  .specs {{ display: flex; gap: 34px; border-top: 1px solid #CFC3AC; padding-top: 24px; font-family: 'Playfair Display', Georgia, serif; font-size: 20px; color: #5A4E41; letter-spacing: 0.08em; }}
  .bottom-bar {{
    border-top: 2px solid #C2B49A; padding-top: 16px;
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
    <span class="issue-tag">CHAPTER N° 03</span>
  </div>
  <div class="body">
    <div class="kicker">HOROLOGY &amp; TECH · 120 BPM</div>
    <div class="title">Grade-5 Titanium.<br/><em>Copper Qi</em><br/>Precision.</div>
    <div class="ar-block">
      <div class="ar-head">تالت ترند…<br/>الساعات والتيك!</div>
      <div class="ar-sub">التيتانيوم والسافير والشاشة والبوردة النحاس بتتجمع على الإيقاع.</div>
    </div>
    <div class="specs">
      <span>TITANIUM</span>
      <span>·</span>
      <span>SAPPHIRE AR</span>
      <span>·</span>
      <span>COPPER COIL</span>
    </div>
  </div>
  <div class="bottom-bar">
    <span>05</span>
    <div class="brand-lockup">
      <span>SPONSORED BY GOODBRAINS</span>
      <img class="brand-seal" src="{goodbrains_seal}" alt="Goodbrains" />
    </div>
  </div>
</body>
</html>
"""


def render_html(html: str, out_png: Path, w: int, h: int) -> None:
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
    print(f"Saved crisp editorial Spread 03 asset: {out_png.name}")


def main() -> None:
    h_seal = (SEALS_DIR / "harfen_seal.png").as_uri()
    g_seal = (SEALS_DIR / "goodbrains_seal.png").as_uri()
    render_html(
        PAGE05_HTML.format(cairo_ar=CAIRO_AR, cairo_lat=CAIRO_LAT, harfen_seal=h_seal, goodbrains_seal=g_seal),
        OUT_DIR / "page05_curl_back.png",
        1024,
        1440,
    )


if __name__ == "__main__":
    main()
