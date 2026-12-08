"""Generate sharp 1024x1024 vintage cream-enamel E61 pressure gauge & brass front plate textures for Studio 4 Espresso."""

from __future__ import annotations

import math
import subprocess
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine")
OUT_DIR = ROOT / "explosion_studio" / "v2" / "stills" / "espresso_tex"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHROME = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def build_gauge_svg() -> str:
    """Italian cream-enamel E61 extraction manometer (0..16 BAR, 8..10 BAR sweet spot in burnished bronze)."""
    cx, cy = 512.0, 512.0
    ticks = []
    labels = []
    # Sweep from 135 deg (0 BAR, lower-left) clockwise +270 deg to 45 deg (16 BAR, lower-right)
    for bar_tenth in range(0, 161, 2):
        bar = bar_tenth / 10.0
        deg = 135.0 + (bar / 16.0) * 270.0
        rad = math.radians(deg)
        is_maj = abs(bar - round(bar)) < 0.05 and (int(round(bar)) % 2 == 0)
        is_half = abs(bar - round(bar)) < 0.05 and not is_maj
        ro = 420.0
        ri = 374.0 if is_maj else (390.0 if is_half else 404.0)
        sw = 6.0 if is_maj else (3.5 if is_half else 2.0)
        col = "#241914" if not (8.0 <= bar <= 10.5) else "#9A5B1F"
        x1, y1 = cx + ri * math.cos(rad), cy + ri * math.sin(rad)
        x2, y2 = cx + ro * math.cos(rad), cy + ro * math.sin(rad)
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>')
        if is_maj:
            lr = 326.0
            lx, ly = cx + lr * math.cos(rad), cy + lr * math.sin(rad)
            labels.append(
                f'<text x="{lx:.1f}" y="{ly + 14:.1f}" text-anchor="middle" fill="#241914" '
                f'font-family="Georgia,serif" font-size="42" font-weight="700">{int(round(bar))}</text>'
            )

    # Optimal 8 -> 10.5 BAR brewing arc (deg 270 -> 312.18)
    a0 = math.radians(135.0 + (8.0 / 16.0) * 270.0)
    a1 = math.radians(135.0 + (10.5 / 16.0) * 270.0)
    r_arc = 408.0
    ax0, ay0 = cx + r_arc * math.cos(a0), cy + r_arc * math.sin(a0)
    ax1, ay1 = cx + r_arc * math.cos(a1), cy + r_arc * math.sin(a1)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <defs>
    <radialGradient id="enamelCream" cx="44%" cy="38%" r="65%">
      <stop offset="0%" stop-color="#FCF8EF"/>
      <stop offset="68%" stop-color="#F2E7D3"/>
      <stop offset="100%" stop-color="#DECEB0"/>
    </radialGradient>
  </defs>
  <rect width="1024" height="1024" fill="url(#enamelCream)"/>
  <circle cx="512" cy="512" r="466" fill="none" stroke="#8C6A3B" stroke-width="6"/>
  <circle cx="512" cy="512" r="444" fill="none" stroke="#C5A46A" stroke-width="2.5"/>
  <path d="M {ax0:.1f} {ay0:.1f} A {r_arc} {r_arc} 0 0 1 {ax1:.1f} {ay1:.1f}" fill="none" stroke="#B66B23" stroke-width="18" stroke-linecap="round" opacity="0.34"/>
  {''.join(ticks)}
  {''.join(labels)}
  <text x="512" y="388" text-anchor="middle" fill="#241914" font-family="Georgia,serif" font-size="34" font-weight="700" letter-spacing="6">HARFEN W LAKEN</text>
  <text x="512" y="426" text-anchor="middle" fill="#8C5926" font-family="Arial,sans-serif" font-size="22" font-weight="700" letter-spacing="8">CREMA CALIBRE</text>
  <text x="512" y="698" text-anchor="middle" fill="#241914" font-family="Georgia,serif" font-size="40" font-weight="700" letter-spacing="7">BAR</text>
  <text x="512" y="742" text-anchor="middle" fill="#7D5C34" font-family="Arial,sans-serif" font-size="20" font-weight="600" letter-spacing="5">BREW PRESSURE</text>
</svg>"""


def build_front_plaque_svg() -> str:
    """Brushed champagne brass brand badge mounted below the E61 grouphead tower."""
    return """<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="256" viewBox="0 0 1024 256">
  <defs>
    <linearGradient id="brassBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#E7CFA0"/>
      <stop offset="50%" stop-color="#C8A25F"/>
      <stop offset="100%" stop-color="#A87E3C"/>
    </linearGradient>
  </defs>
  <rect width="1024" height="256" rx="18" fill="url(#brassBg)"/>
  <rect x="16" y="16" width="992" height="224" rx="12" fill="none" stroke="#4D3518" stroke-width="4" opacity="0.6"/>
  <text x="512" y="114" text-anchor="middle" fill="#1D140B" font-family="Georgia,serif" font-size="52" font-weight="700" letter-spacing="12">HARFEN W LAKEN</text>
  <text x="512" y="176" text-anchor="middle" fill="#3B2915" font-family="Arial,sans-serif" font-size="28" font-weight="700" letter-spacing="10">BOTANICA · 9 BAR E61</text>
</svg>"""


def render_svg_png(svg_str: str, out_png: Path, w: int, h: int) -> None:
    html_p = out_png.with_suffix(".html")
    html_p.write_text(
        f'<!doctype html><html><body style="margin:0;padding:0;overflow:hidden;background:transparent">{svg_str}</body></html>',
        encoding="utf-8",
    )
    subprocess.run(
        [
            str(CHROME),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={w},{h}",
            f"--screenshot={out_png}",
            html_p.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Saved Espresso texture: {out_png.name} ({w}x{h})")


def main() -> None:
    render_svg_png(build_gauge_svg(), OUT_DIR / "espresso_gauge_dial.png", 1024, 1024)
    render_svg_png(build_front_plaque_svg(), OUT_DIR / "espresso_front_plaque.png", 1024, 256)


if __name__ == "__main__":
    main()
