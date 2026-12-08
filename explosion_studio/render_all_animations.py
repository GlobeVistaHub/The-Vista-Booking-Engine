"""Sequential Step 2 Orchestrator: Render all 5 Blender 5.2 3D animations strictly sequentially & encode MP4s."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

import imageio_ffmpeg


ROOT = Path(r"e:\Projects\the-vista_booking_engine")
EXP_ROOT = ROOT / "explosion_studio"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
VIDEO_OUT = ROOT / "public" / "explosion_studio" / "video"


def run_blender(script_rel: str) -> None:
    cmd = [
        BLENDER,
        "--background",
        "--factory-startup",
        "--python",
        str(EXP_ROOT / script_rel),
    ]
    print(f"\n[Blender Queue] Running {script_rel}...", flush=True)
    t0 = time.time()
    subprocess.run(cmd, check=True)
    print(f"[Blender Queue] Finished {script_rel} in {time.time()-t0:.1f}s", flush=True)


def encode_mp4(seq_dir: Path, out_mp4: Path) -> None:
    cmd = [
        FFMPEG,
        "-y",
        "-framerate",
        "24",
        "-i",
        str(seq_dir / "frame_%04d.png"),
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-crf",
        "18",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    sz = out_mp4.stat().st_size
    print(f"  [Encoded MP4] {out_mp4.name} -> {sz:,} bytes", flush=True)
    if sz < 200_000:
        raise RuntimeError(f"Encoded MP4 unexpectedly small: {out_mp4} ({sz} bytes)")


def main() -> None:
    VIDEO_OUT.mkdir(parents=True, exist_ok=True)
    t_all = time.time()

    # 1. Render Studios 01..04 strictly sequentially first (so assembled_01..04.png are saved!)
    studio_jobs = [
        ("shots/anim_01_fashion.py", "anim_01_fashion"),
        ("shots/anim_02_perfume.py", "anim_02_perfume"),
        ("shots/anim_03_watch.py", "anim_03_watch"),
        ("shots/anim_04_espresso.py", "anim_04_espresso"),
    ]
    for script_rel, name in studio_jobs:
        run_blender(script_rel)
        encode_mp4(EXP_ROOT / "renders" / name, VIDEO_OUT / f"{name}.mp4")

    # 2. Bake Assembled Frame-1 studio stills cleanly onto Magazine Spreads (02, 04, 06, 08)
    print("\n[Textures] Embedding assembled_01..04 onto Magazine Pages...", flush=True)
    subprocess.run([sys.executable, str(EXP_ROOT / "lib" / "magazine_textures.py")], check=True)

    # 3. Render Magazine Desk animation + encode MP4
    run_blender("shots/anim_00_magazine_desk.py")
    encode_mp4(EXP_ROOT / "renders" / "anim_00_desk", VIDEO_OUT / "anim_00_desk.mp4")

    print(f"\n=== ALL 5 ANIMATED 3D CLIPS COMPLETE IN {time.time()-t_all:.1f}s ===", flush=True)


if __name__ == "__main__":
    main()
