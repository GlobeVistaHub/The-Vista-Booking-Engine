"""Generate crisp Spread 02 textures (Back-of-Page-02 = Page 03, Revealed Page 04 Perfume editorial teaser) using locked local Cairo."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page2_frames"
OUT_DIR.mkdir(parents=True, exist_ok=True)
SEALS_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "page1_frames"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

FONTS_DIR = ROOT / "public" / "fonts"
CAIRO_AR = (FONTS_DIR / "cairo-arabic.woff2").as_uri()
CAIRO_LAT = (FONTS_DIR / "cairo-latin.woff2").as_uri()

PAGE03_HTML = """<!doctype html>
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
  .kicker {{ font-family: 'Playfair Display', Georgia, serif; font-size: 19px; letter-spacing: 0.24em; color: #8A6D35; font-weight: 700; }}
  .title {{ font-family: 'Playfair Display', Georgia, serif; font-size: 74px; line-height: 1.08; font-weight: 700; color: #161311; }}
  .title em {{ font-style: italic; font-weight: 600; color: #524231; }}
  .ar-block {{
    direction: rtl; text-align: right; border-right: 5px solid #B08B42; padding-right: 24px;
    font-family: 'LocalCairo', sans-serif;
  }}
  .ar-head {{ font-size: 56px; font-weight: 800; line-height: 1.28; color: #161311; }}
  .ar-sub {{ font-size: 28px; font-weight: 600; color: #3D352E; margin-top: 8px; }}
  .specs {{ display: flex; gap: 40px; border-top: 1px solid #CFC3AC; padding-top: 24px; font-family: 'Playfair Display', Georgia, serif; font-size: 20px; color: #5A4E41; letter-spacing: 0.08em; }}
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
    <span class="issue-tag">CHAPTER N° 02</span>
  </div>
  <div class="body">
    <div class="kicker">HAUTE PARFUMERIE · 3D OPTICS</div>
    <div class="title">Cut Crystal.<br/><em>Amber Oud</em><br/>Refraction.</div>
    <div class="ar-block">
      <div class="ar-head">تاني ترند…<br/>العطور الفاخرة!</div>
      <div class="ar-sub">الإزاز والعود والأتومايزر بلمعة استوديو حقيقية.</div>
    </div>
    <div class="specs">
      <span>IOR 1.54 CRYSTAL</span>
      <span>·</span>
      <span>BRUSHED BRASS</span>
      <span>·</span>
      <span>CODE CONTROLLED</span>
    </div>
  </div>
  <div class="bottom-bar">
    <span>03</span>
    <div class="brand-lockup">
      <span>SPONSORED BY GOODBRAINS</span>
      <img class="brand-seal" src="{goodbrains_seal}" alt="Goodbrains" />
    </div>
  </div>
</body>
</html>
"""

# Rich placeholder teaser plate for Page 04 window until user picks final Studio 2 lighting direction
PAGE04_WIN_HTML = """<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500&display=swap" rel="stylesheet" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 720px; height: 1280px; overflow: hidden;
    background: radial-gradient(circle at 50% 42%, #3D2B1D 0%, #1F1610 56%, #0F0B08 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    font-family: 'Playfair Display', Georgia, serif; color: #EFE5D3; position: relative;
  }
  .floor {
    position: absolute; bottom: 0; left: 0; right: 0; height: 39%;
    background: linear-gradient(180deg, #4A3828 0%, #2B2017 35%, #16100C 100%);
    border-top: 1px solid rgba(212, 175, 106, 0.25);
  }
  .plinth {
    position: relative; z-index: 2; margin-top: 140px;
    display: flex; flex-direction: column; align-items: center;
  }
  .flacon-wrap {
    position: relative; width: 230px; height: 380px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end;
    margin-bottom: -10px;
  }
  .cap {
    width: 74px; height: 82px; border-radius: 8px 8px 3px 3px;
    background: linear-gradient(90deg, #8B6B35 0%, #DFC07D 38%, #A27E3E 75%, #5C431C 100%);
    box-shadow: 0 12px 24px rgba(0,0,0,0.45);
  }
  .collar {
    width: 46px; height: 26px;
    background: linear-gradient(90deg, #9C793D, #EBD090, #7A5C27);
  }
  .bottle {
    width: 196px; height: 245px; border-radius: 18px;
    background: linear-gradient(135deg, rgba(255,244,226,0.28) 0%, rgba(212,155,68,0.16) 45%, rgba(255,255,255,0.12) 100%);
    border: 2px solid rgba(242,216,162,0.55);
    padding: 18px; display: flex; align-items: center; justify-content: center;
    box-shadow: 0 28px 60px rgba(0,0,0,0.65), inset 0 0 32px rgba(240,180,82,0.22);
  }
  .oud {
    width: 100%; height: 100%; border-radius: 10px;
    background: radial-gradient(circle at 38% 30%, #F4B956 0%, #B86B1A 55%, #592B07 100%);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    border: 1px solid rgba(255,222,158,0.45);
  }
  .plaque {
    width: 108px; height: 132px; background: #14100D; border: 2px solid #D4B26A;
    display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px;
    text-align: center; box-shadow: 0 8px 20px rgba(0,0,0,0.5);
  }
  .plaque .k { font-size: 9px; letter-spacing: 0.25em; color: #C9A45A; }
  .plaque .n { font-size: 20px; font-weight: 700; letter-spacing: 0.14em; color: #F4E9D4; }
  .plaque .s { font-size: 9px; letter-spacing: 0.18em; color: #A68D64; font-style: italic; }
  .pedestal {
    width: 380px; height: 68px; border-radius: 50% / 22px;
    background: linear-gradient(90deg, #544030 0%, #8A6F56 45%, #463527 100%);
    border-top: 2px solid rgba(235,214,179,0.35);
    box-shadow: 0 24px 50px rgba(0,0,0,0.65);
  }
  .caption {
    position: relative; z-index: 3; margin-top: 64px; text-align: center;
    letter-spacing: 0.26em; font-size: 13px; color: #C4A978; opacity: 0.85;
  }
</style>
</head>
<body>
  <div class="floor"></div>
  <div class="plinth">
    <div class="flacon-wrap">
      <div class="cap"></div>
      <div class="collar"></div>
      <div class="bottle">
        <div class="oud">
          <div class="plaque">
            <div class="k">STUDIO N° 02</div>
            <div class="n">AMBER<br/>OUD</div>
            <div class="s">Extrait</div>
          </div>
        </div>
      </div>
    </div>
    <div class="pedestal"></div>
  </div>
  <div class="caption">CUT CRYSTAL · BRUSHED GOLD</div>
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
    print(f"Saved crisp editorial Spread 02 asset: {out_png.name}")


def main() -> None:
    h_seal = (SEALS_DIR / "harfen_seal.png").as_uri()
    g_seal = (SEALS_DIR / "goodbrains_seal.png").as_uri()
    render_html(
        PAGE03_HTML.format(cairo_ar=CAIRO_AR, cairo_lat=CAIRO_LAT, harfen_seal=h_seal, goodbrains_seal=g_seal),
        OUT_DIR / "page03_curl_back.png",
        1024,
        1440,
    )
    render_html(PAGE04_WIN_HTML, OUT_DIR / "page04_studio2_teaser.png", 720, 1280)


if __name__ == "__main__":
    main()
