"""Phase 2 Animated Shot 00: Living Magazine Desk with Flickering Candle, Dolly-In & Smooth 3D Page Curl (720x1280, 48f @ 24fps)."""

from __future__ import annotations

import math
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import bpy

from lib.materials import mat_image_card
from lib.render_utils import add_area_light, assign_material, clear_scene, configure_cycles, set_world_color, setup_camera
from shots.preview_00_magazine import _build_magazine_objects, _create_uv_grid_page


def build_and_render_anim() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=720, height=1280, samples=12)
    scene.render.use_persistent_data = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.max_bounces = 6
    scene.cycles.transmission_bounces = 4
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 48
    print(f"[Anim 00 Desk] Device: {dev} | 720x1280 | 48 frames @ 24fps")
    set_world_color(scene, color=(0.018, 0.016, 0.015, 1.0), strength=0.35)

    objs = _build_magazine_objects(scene)
    page_w = objs["page_w"]
    page_h = objs["page_h"]
    tex_dir = ROOT / "textures"

    # Base SpreadRight reveals Studio 02 underneath once TurningPage flips right -> left
    right_pg = objs["right_pg"]
    assign_material(right_pg, mat_image_card("PageRight02Under", str(tex_dir / "spread_02_right.png"), roughness=0.52))

    # TurningPage starts flat on right showing Studio 01 Assembled, then curls right -> left over frames 28..48
    turn_page = _create_uv_grid_page("TurningPage", 28, 36, page_w, page_h, "right", curl_amount=0.0)
    turn_page.location = (0.002, 0.0, 0.0212)
    assign_material(turn_page, mat_image_card("TurnPage01Mat", str(tex_dir / "spread_01_right.png"), roughness=0.50))

    bend = turn_page.modifiers.new("PageArc", type="SIMPLE_DEFORM")
    bend.deform_method = "BEND"
    bend.deform_axis = "Y"
    bend.angle = 0.0

    # Camera: Smooth dolly-in frames 1..28, gentle follow during page curl 28..48
    cam = setup_camera(location=(0.0, -0.22, 1.18), target=(0.0, 0.01, 0.02), lens=46.0, fstop=3.5, use_dof=True)
    cam.location = (0.0, -0.22, 1.18)
    cam.keyframe_insert(data_path="location", frame=1)
    cam.location = (0.0, -0.18, 1.02)
    cam.keyframe_insert(data_path="location", frame=28)
    cam.location = (0.02, -0.16, 0.96)
    cam.keyframe_insert(data_path="location", frame=48)

    # Turning page hinge keyframes (1..28 flat on right -> 28..48 curls onto left)
    turn_page.rotation_euler = (0.0, 0.0, 0.0)
    turn_page.keyframe_insert(data_path="rotation_euler", frame=1)
    turn_page.keyframe_insert(data_path="rotation_euler", frame=28)
    turn_page.rotation_euler = (0.0, math.radians(-176.0), 0.0)
    turn_page.keyframe_insert(data_path="rotation_euler", frame=48)

    bend.angle = 0.0
    bend.keyframe_insert(data_path="angle", frame=28)
    bend.angle = math.radians(36.0)
    bend.keyframe_insert(data_path="angle", frame=38)
    bend.angle = 0.0
    bend.keyframe_insert(data_path="angle", frame=48)

    # Organic candle flame sway + warm point light flicker
    flame = objs["flame"]
    pl = objs["candle_light"]
    for f in range(1, 49, 3):
        t = f * 0.25
        flame.scale = (
            0.65 + 0.06 * math.sin(t * 2.7),
            0.65 + 0.05 * math.cos(t * 3.1),
            1.70 + 0.14 * math.sin(t * 4.3),
        )
        flame.location.x = -0.155 + 0.0018 * math.sin(t * 3.5)
        flame.keyframe_insert(data_path="scale", frame=f)
        flame.keyframe_insert(data_path="location", frame=f)

        pl.data.energy = 2.25 + 0.35 * math.sin(t * 4.1) + 0.15 * math.cos(t * 6.3)
        pl.data.keyframe_insert(data_path="energy", frame=f)

    add_area_light("WarmKey", location=(-0.65, -0.45, 0.95), target=(0.0, 0.0, 0.02), energy=36.0, size=0.85, size_y=1.15, color=(1.0, 0.91, 0.78))
    add_area_light("CoolRim", location=(0.75, 0.55, 0.70), target=(0.0, 0.0, 0.02), energy=22.0, size=0.65, size_y=0.9, color=(0.82, 0.92, 1.0))

    out_dir = ROOT / "renders" / "anim_00_desk"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_dir / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    print(f"[Anim 00 Desk] Rendered 48 frames in {dt:.1f}s ({dt/48.0:.2f}s/f)")


if __name__ == "__main__":
    build_and_render_anim()
