"""Generate high-resolution brushed matte obsidian & champagne-gold engraved label texture for Studio 2 AMBER OUD Extrait."""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
V2_ROOT = ROOT / "explosion_studio" / "v2"
OUT_PNG = V2_ROOT / "stills" / "perfume_label.png"
SEALS_DIR = V2_ROOT / "stills" / "page1_frames"
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")

HTML_TMPL = """<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,500;1,600&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1536px; height: 1872px; overflow: hidden;
    background: radial-gradient(circle at 50% 34%, #1A1613 0%, #0E0B09 68%, #070504 100%);
    color: #F6ECD8;
    font-family: 'Playfair Display', Georgia, serif;
    display: flex; align-items: center; justify-content: center;
    padding: 58px;
  }}
  .frame {{
    width: 100%; height: 100%;
    border: 7px solid #D9B462;
    outline: 2px solid rgba(217, 180, 98, 0.45);
    outline-offset: -26px;
    padding: 86px 76px;
    display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    text-align: center;
    background: linear-gradient(160deg, rgba(255,255,255,0.035) 0%, rgba(0,0,0,0.0) 55%, rgba(217,180,98,0.05) 100%);
  }}
  .seal-wrap {{
    display: flex; flex-direction: column; align-items: center; gap: 22px;
  }}
  .seal {{
    width: 146px; height: 146px; object-fit: contain;
    filter: invert(88%) sepia(32%) saturate(650%) hue-rotate(356deg) brightness(102%) contrast(98%);
  }}
  .maison {{
    font-size: 50px; font-weight: 700; letter-spacing: 0.24em; color: #F2D794;
  }}
  .rule {{
    width: 380px; height: 3px; background: linear-gradient(90deg, transparent, #DFB968, transparent);
  }}
  .hero {{
    display: flex; flex-direction: column; align-items: center; gap: 16px;
  }}
  .kicker {{
    font-size: 38px; letter-spacing: 0.28em; color: #E2BE74; font-weight: 700;
  }}
  .name {{
    font-size: 212px; line-height: 0.94; font-weight: 700; letter-spacing: 0.12em;
    color: #FBF3E4;
    text-shadow: 0 3px 16px rgba(0,0,0,0.72);
  }}
  .extrait {{
    margin-top: 12px;
    font-size: 66px; font-style: italic; font-weight: 600; letter-spacing: 0.14em; color: #EED089;
  }}
  .footer {{
    display: flex; flex-direction: column; align-items: center; gap: 20px;
  }}
  .notes {{
    font-size: 38px; font-weight: 700; letter-spacing: 0.18em; color: #EDD294;
  }}
  .vol {{
    font-size: 36px; font-weight: 700; letter-spacing: 0.22em; color: #DFC07D;
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="seal-wrap">
      <img class="seal" src="{harfen_seal}" alt="Harfen W Laken" />
      <div class="maison">HARFEN W LAKEN</div>
    </div>
    <div class="rule"></div>
    <div class="hero">
      <div class="kicker">N° 02 · HAUTE PARFUMERIE</div>
      <div class="name">AMBER<br/>OUD</div>
      <div class="extrait">Extrait de Parfum</div>
    </div>
    <div class="rule"></div>
    <div class="footer">
      <div class="notes">SMOKED OUD · SAFFRON · RESIN</div>
      <div class="vol">100 ML · 3.4 FL. OZ.</div>
    </div>
  </div>
</body>
</html>
"""


def main() -> None:
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    h_seal = (SEALS_DIR / "harfen_seal.png").as_uri()
    html_path = OUT_PNG.with_suffix(".html")
    html_path.write_text(HTML_TMPL.format(harfen_seal=h_seal), encoding="utf-8")
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--virtual-time-budget=3500",
            "--window-size=1536,1872",
            f"--screenshot={OUT_PNG}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Saved Studio 2 engraved label texture: {OUT_PNG}")


if __name__ == "__main__":
    main()
