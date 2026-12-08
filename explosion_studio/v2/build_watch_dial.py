"""Generate sharp 1536x1536 horology textures for Studio 3 Watch: OLED chrono dial, ceramic tachymeter bezel & ENIG copper PCB."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "watch_tex"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def build_dial_svg() -> str:
    ticks = []
    for i in range(60):
        ang = math.radians(i * 6.0 - 90.0)
        is_hr = (i % 5 == 0)
        r_out = 684.0
        r_in = 636.0 if is_hr else 662.0
        w = 8.0 if is_hr else 3.0
        col = "#EED59B" if is_hr else "#7A8799"
        x1, y1 = 768 + r_in * math.cos(ang), 768 + r_in * math.sin(ang)
        x2, y2 = 768 + r_out * math.cos(ang), 768 + r_out * math.sin(ang)
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')

    # Crisp applied metallic baton markers at 12, 2, 4, 6, 8, 10 (skipping 3 & 9 subdial crowns nicely)
    batons = []
    for h in range(12):
        ang = math.radians(h * 30.0 - 90.0)
        r_c = 568.0
        cx, cy = 768 + r_c * math.cos(ang), 768 + r_c * math.sin(ang)
        deg = h * 30.0
        if h == 0:
            batons.append(
                f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({deg})">'
                '<rect x="-24" y="-44" width="18" height="88" rx="4" fill="url(#goldGrad)" stroke="#FFF0C8" stroke-width="2"/>'
                '<rect x="6" y="-44" width="18" height="88" rx="4" fill="url(#goldGrad)" stroke="#FFF0C8" stroke-width="2"/>'
                '<rect x="-18" y="-36" width="6" height="72" rx="2" fill="#E8FFF8"/>'
                '<rect x="12" y="-36" width="6" height="72" rx="2" fill="#E8FFF8"/>'
                '</g>'
            )
        elif h in (3, 9):
            batons.append(
                f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({deg})">'
                '<rect x="-10" y="-26" width="20" height="52" rx="3" fill="url(#goldGrad)" stroke="#FFF0C8" stroke-width="1.5"/>'
                '</g>'
            )
        else:
            batons.append(
                f'<g transform="translate({cx:.1f},{cy:.1f}) rotate({deg})">'
                '<rect x="-13" y="-42" width="26" height="84" rx="4" fill="url(#goldGrad)" stroke="#FFF0C8" stroke-width="2"/>'
                '<rect x="-5" y="-33" width="10" height="66" rx="2" fill="#E8FFF8"/>'
                '</g>'
            )

    subdials = []
    for sx, sy, lbl, vals in [
        (518, 768, "60 MIN", ("60", "15", "30", "45")),
        (1018, 768, "24 HRS", ("24", "6", "12", "18")),
        (768, 1028, "CAL 04", ("60", "15", "30", "45")),
    ]:
        sub_ticks = []
        for k in range(24):
            a = math.radians(k * 15.0 - 90.0)
            ro, ri = 148.0, 128.0 if k % 6 == 0 else 138.0
            sw = 4.0 if k % 6 == 0 else 2.0
            sub_ticks.append(
                f'<line x1="{sx + ri*math.cos(a):.1f}" y1="{sy + ri*math.sin(a):.1f}" '
                f'x2="{sx + ro*math.cos(a):.1f}" y2="{sy + ro*math.sin(a):.1f}" stroke="#D9B76E" stroke-width="{sw}"/>'
            )
        subdials.append(
            f'<circle cx="{sx}" cy="{sy}" r="162" fill="#070B11" stroke="#D9B76E" stroke-width="5"/>'
            f'<circle cx="{sx}" cy="{sy}" r="153" fill="none" stroke="#1E2B3A" stroke-width="2.5"/>'
            + "".join(sub_ticks)
            + f'<text x="{sx}" y="{sy - 84}" text-anchor="middle" fill="#EAECEF" font-size="28" font-weight="700">{vals[0]}</text>'
            + f'<text x="{sx + 92}" y="{sy + 9}" text-anchor="middle" fill="#EAECEF" font-size="28" font-weight="700">{vals[1]}</text>'
            + f'<text x="{sx}" y="{sy + 106}" text-anchor="middle" fill="#EAECEF" font-size="28" font-weight="700">{vals[2]}</text>'
            + f'<text x="{sx - 92}" y="{sy + 9}" text-anchor="middle" fill="#EAECEF" font-size="28" font-weight="700">{vals[3]}</text>'
            + f'<circle cx="{sx}" cy="{sy}" r="15" fill="url(#goldGrad)"/>'
            + f'<line x1="{sx}" y1="{sy}" x2="{sx + 70}" y2="{sy - 84}" stroke="#F3D89A" stroke-width="7" stroke-linecap="round"/>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536" viewBox="0 0 1536 1536">
  <defs>
    <radialGradient id="dialBg" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="#141E2B"/>
      <stop offset="68%" stop-color="#0A0F17"/>
      <stop offset="100%" stop-color="#05070B"/>
    </radialGradient>
    <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#FFF0C2"/>
      <stop offset="45%" stop-color="#D7AF63"/>
      <stop offset="100%" stop-color="#8A6627"/>
    </linearGradient>
    <linearGradient id="oledArc" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#48B8E8" stop-opacity="0.95"/>
      <stop offset="55%" stop-color="#E5BC68" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#48B8E8" stop-opacity="0.35"/>
    </linearGradient>
  </defs>
  <rect width="1536" height="1536" fill="#05070B"/>
  <circle cx="768" cy="768" r="752" fill="url(#dialBg)" stroke="#232D3B" stroke-width="6"/>
  <circle cx="768" cy="768" r="712" fill="none" stroke="url(#oledArc)" stroke-width="8" stroke-dasharray="1850 600" transform="rotate(-140 768 768)"/>
  <circle cx="768" cy="768" r="698" fill="none" stroke="#314154" stroke-width="3"/>
  {''.join(ticks)}
  {''.join(batons)}
  {''.join(subdials)}
  <g font-family="'Segoe UI', Arial, sans-serif" text-anchor="middle">
    <text x="768" y="420" fill="#F2D795" font-size="50" font-weight="700" letter-spacing="11">HARFEN W LAKEN</text>
    <text x="768" y="470" fill="#77C6EB" font-size="28" font-weight="600" letter-spacing="8">CALIBRE 04</text>
  </g>
</svg>"""


def build_bezel_svg() -> str:
    # Tactile ceramic tachymeter ring with bold 6-numeral Swiss spacing (zero sub-pixel aliasing!)
    marks = []
    nums = [(0, "TACHY"), (45, "400"), (90, "240"), (135, "160"), (180, "120"), (240, "85"), (300, "65")]
    for i in range(60):
        ang = math.radians(i * 6.0 - 90.0)
        ro, ri = 724.0, 698.0 if i % 5 == 0 else 710.0
        w = 4.5 if i % 5 == 0 else 3.0
        marks.append(f'<line x1="{768+ri*math.cos(ang):.1f}" y1="{768+ri*math.sin(ang):.1f}" x2="{768+ro*math.cos(ang):.1f}" y2="{768+ro*math.sin(ang):.1f}" stroke="#E5C882" stroke-width="{w}"/>')
    labels = []
    for deg, txt in nums:
        ang = math.radians(deg - 90.0)
        r = 668.0
        tx, ty = 768 + r * math.cos(ang), 768 + r * math.sin(ang)
        labels.append(f'<text x="{tx:.1f}" y="{ty + 13:.1f}" text-anchor="middle" fill="#F5E2B4" font-family="Georgia, serif" font-size="38" font-weight="700" letter-spacing="3" transform="rotate({deg} {tx:.1f} {ty:.1f})">{txt}</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536" viewBox="0 0 1536 1536">
  <rect width="1536" height="1536" fill="#090B0E"/>
  <circle cx="768" cy="768" r="754" fill="#0B0D11"/>
  <circle cx="768" cy="768" r="630" fill="#090B0E" stroke="#B6944E" stroke-width="4"/>
  {''.join(marks)}
  {''.join(labels)}
</svg>"""


def build_pcb_svg() -> str:
    traces = []
    for k in range(36):
        ang = math.radians(k * 10.0)
        r0, r1 = 440.0, 680.0
        x0, y0 = 768 + r0 * math.cos(ang), 768 + r0 * math.sin(ang)
        xm, ym = 768 + (r0 + 110) * math.cos(ang + 0.08), 768 + (r0 + 110) * math.sin(ang + 0.08)
        x1, y1 = 768 + r1 * math.cos(ang + 0.08), 768 + r1 * math.sin(ang + 0.08)
        traces.append(f'<polyline points="{x0:.1f},{y0:.1f} {xm:.1f},{ym:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="#D97C3A" stroke-width="7" stroke-linecap="round"/>')
        traces.append(f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="13" fill="#F0B866" stroke="#18120C" stroke-width="3"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1536" height="1536" viewBox="0 0 1536 1536">
  <rect width="1536" height="1536" fill="#090A0D"/>
  <circle cx="768" cy="768" r="730" fill="#0D0F14" stroke="#D98B48" stroke-width="8"/>
  <circle cx="768" cy="768" r="445" fill="#121419" stroke="#C97336" stroke-width="6"/>
  {''.join(traces)}
  <rect x="650" y="650" width="236" height="236" rx="18" fill="#17191E" stroke="#D6A656" stroke-width="6"/>
  <text x="768" y="758" text-anchor="middle" fill="#F0CA7A" font-family="monospace" font-size="30" font-weight="700">HW-C04</text>
  <text x="768" y="800" text-anchor="middle" fill="#7AC6EB" font-family="monospace" font-size="22">REV 2.8</text>
</svg>"""


def render_svg_png(svg_str: str, out_png: Path, size: int = 2048) -> None:
    html_p = out_png.with_suffix(".html")
    html_p.write_text(
        f'<!doctype html><html><body style="margin:0;padding:0;overflow:hidden;background:#000">{svg_str.replace("width=\"1536\" height=\"1536\"", f"width=\"{size}\" height=\"{size}\"")}</body></html>',
        encoding="utf-8",
    )
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={size},{size}",
            f"--screenshot={out_png}",
            html_p.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Saved Studio 3 watch texture: {out_png.name}")


def main() -> None:
    render_svg_png(build_dial_svg(), OUT_DIR / "watch_oled_dial.png")
    render_svg_png(build_bezel_svg(), OUT_DIR / "watch_tachymeter_bezel.png")
    render_svg_png(build_pcb_svg(), OUT_DIR / "watch_pcb_traces.png")


if __name__ == "__main__":
    main()
