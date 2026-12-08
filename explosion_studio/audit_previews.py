"""Programmatic Exposure & Resolution Audit for Explosion Studio Preview Frames."""

from __future__ import annotations

import sys
from pathlib import Path
import numpy as np
from PIL import Image


PREVIEW_DIR = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\previews")
EXPECTED_FILES = [
    "00_magazine_desk.png",
    "01_studio_garment.png",
    "02_studio_perfume.png",
    "03_studio_watch.png",
    "04_studio_espresso.png",
]


def audit_image(path: Path) -> tuple[bool, dict]:
    img = Image.open(path).convert("RGB")
    w, h = img.size
    arr = np.asarray(img, dtype=np.float32)
    luma = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    clipped_pct = float((luma >= 252.0).mean() * 100.0)
    crushed_pct = float((luma <= 4.0).mean() * 100.0)
    median_luma = float(np.median(luma))
    p95_luma = float(np.percentile(luma, 95))

    ok = (
        w == 1080
        and h == 1920
        and clipped_pct < 3.5
        and 8.0 <= median_luma <= 185.0
    )
    stats = {
        "file": path.name,
        "res": f"{w}x{h}",
        "median_luma": round(median_luma, 1),
        "p95_luma": round(p95_luma, 1),
        "clipped_pct": round(clipped_pct, 2),
        "crushed_pct": round(crushed_pct, 2),
        "pass": ok,
    }
    return ok, stats


def main() -> int:
    all_ok = True
    for name in EXPECTED_FILES:
        p = PREVIEW_DIR / name
        if not p.exists():
            print(f"[FAIL] Missing: {p}")
            all_ok = False
            continue
        ok, stats = audit_image(p)
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] {stats}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
