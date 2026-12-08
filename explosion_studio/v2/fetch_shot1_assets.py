"""Download verified PolyHaven CC0 & Khronos assets for Shot 1 (v2) at 2K resolution."""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

BASE = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2\assets")
BASE.mkdir(parents=True, exist_ok=True)


def download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 100:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": "HarfenStudio/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        dest.write_bytes(resp.read())
    print(f"  [DL] {dest.relative_to(BASE)} ({dest.stat().st_size // 1024} KB)")


def fetch_ph_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "HarfenStudio/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_ph_gltf(asset_id: str) -> None:
    print(f"[PolyHaven Model] {asset_id}")
    data = fetch_ph_json(f"https://api.polyhaven.com/files/{asset_id}")
    entry = data["gltf"]["2k"]["gltf"]
    out_dir = BASE / asset_id
    download(entry["url"], out_dir / f"{asset_id}_2k.gltf")
    for rel, info in entry.get("include", {}).items():
        download(info["url"], out_dir / rel)


def fetch_ph_texture(tex_id: str) -> None:
    print(f"[PolyHaven Texture] {tex_id}")
    data = fetch_ph_json(f"https://api.polyhaven.com/files/{tex_id}")
    out_dir = BASE / "textures" / tex_id
    for ch in ("Diffuse", "nor_gl", "Rough"):
        if ch in data and "2k" in data[ch] and "jpg" in data[ch]["2k"]:
            url = data[ch]["2k"]["jpg"]["url"]
            fname = Path(url).name
            download(url, out_dir / fname)


def main() -> None:
    for mid in ("round_spectacles", "brass_candleholders", "stationery_supplies", "tea_set_01"):
        fetch_ph_gltf(mid)

    for tid in ("marble_01", "cotton_jersey"):
        fetch_ph_texture(tid)

    print("[PolyHaven HDRI] brown_photostudio_01 (2k EXR)")
    h = fetch_ph_json("https://api.polyhaven.com/files/brown_photostudio_01")
    h_url = h["hdri"]["2k"]["exr"]["url"]
    download(h_url, BASE / "hdri" / "brown_photostudio_01_2k.exr")

    print("[Khronos GLB] MaterialsVariantsShoe.glb")
    shoe_url = "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/MaterialsVariantsShoe/glTF-Binary/MaterialsVariantsShoe.glb"
    download(shoe_url, BASE / "MaterialsVariantsShoe.glb")
    print("DONE fetching Shot 1 v2 assets.")


if __name__ == "__main__":
    main()
