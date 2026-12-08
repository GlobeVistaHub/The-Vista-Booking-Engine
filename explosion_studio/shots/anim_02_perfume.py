"""Animated Studio 02: Luxury Niche Oud Perfume (Assembled -> Vertical + Plaque Explosion -> Snap-Back)."""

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
from mathutils import Vector

from lib.materials import (
    mat_amber_oud_liquid,
    mat_brushed_brass,
    mat_brushed_gold,
    mat_crystal_glass,
    mat_emissive,
    mat_matte_dark,
    mat_obsidian_floor,
    mat_travertine_stone,
)
from lib.render_utils import (
    add_area_light,
    assign_material,
    clear_scene,
    configure_cycles,
    set_smooth,
    set_world_color,
    setup_camera,
)
from shots.preview_02_perfume import _create_spiral_spring


def _kf_loc(obj, frame: int, loc) -> None:
    obj.location = Vector(loc)
    obj.keyframe_insert(data_path="location", frame=frame)


def build_and_render() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=720, height=1280, samples=12)
    scene.render.use_persistent_data = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.max_bounces = 6
    scene.cycles.transmission_bounces = 6
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 48
    print(f"[Anim 02 Perfume] Device: {dev} | 720x1280 | 48 frames @ 24fps")
    set_world_color(scene, color=(0.014, 0.012, 0.010, 1.0), strength=0.25)

    mat_glass = mat_crystal_glass(ior=1.54, roughness=0.01)
    mat_liquid = mat_amber_oud_liquid()
    mat_gold = mat_brushed_gold()
    mat_brass = mat_brushed_brass()
    mat_floor = mat_obsidian_floor("PerfumeFloor", color=(0.014, 0.012, 0.011, 1.0), roughness=0.14)
    mat_plinth = mat_travertine_stone("WarmWalnutTravertine", c1=(0.30, 0.24, 0.19, 1.0), c2=(0.18, 0.14, 0.11, 1.0))
    mat_plaque = mat_matte_dark("OudPlaque", color=(0.025, 0.02, 0.018, 1.0), roughness=0.25)

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.4, depth=0.1, location=(0, 0, -0.05))
    assign_material(bpy.context.active_object, mat_floor)

    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 1.65, 1.2))
    cyc = bpy.context.active_object
    cyc.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(cyc, mat_matte_dark("WalnutBackdrop", color=(0.055, 0.040, 0.030, 1.0), roughness=0.72))

    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.26, depth=0.10, location=(0, 0, 0.05))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.008
    bev.segments = 4
    assign_material(plinth, mat_plinth)
    set_smooth(plinth)

    # Cut-crystal Flacon + Base + Liquid Core
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.28))
    flacon = bpy.context.active_object
    flacon.scale = (0.24, 0.15, 0.34)
    bev_f = flacon.modifiers.new("CrystalChamfer", type="BEVEL")
    bev_f.width = 0.032
    bev_f.segments = 2
    sol_f = flacon.modifiers.new("GlassWall", type="SOLIDIFY")
    sol_f.thickness = 0.018
    sol_f.offset = -1.0
    assign_material(flacon, mat_glass)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.135))
    base_glass = bpy.context.active_object
    base_glass.scale = (0.238, 0.148, 0.055)
    bev_b = base_glass.modifiers.new("BaseChamfer", type="BEVEL")
    bev_b.width = 0.028
    bev_b.segments = 2
    assign_material(base_glass, mat_glass)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.27))
    liquid = bpy.context.active_object
    liquid.scale = (0.195, 0.11, 0.255)
    bev_l = liquid.modifiers.new("LiquidSmooth", type="BEVEL")
    bev_l.width = 0.022
    bev_l.segments = 3
    assign_material(liquid, mat_liquid)
    set_smooth(liquid)

    # Plaque Root (frame + inlay + crest parented cleanly!)
    plaque_root = bpy.data.objects.new("PlaqueRoot", None)
    scene.collection.objects.link(plaque_root)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.28))
    plaque_frame = bpy.context.active_object
    plaque_frame.parent = plaque_root
    plaque_frame.scale = (0.14, 0.008, 0.175)
    bp = plaque_frame.modifiers.new("PlaqueBev", type="BEVEL")
    bp.width = 0.003
    bp.segments = 3
    assign_material(plaque_frame, mat_gold)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.005, 0.28))
    plaque_inlay = bpy.context.active_object
    plaque_inlay.parent = plaque_root
    plaque_inlay.scale = (0.122, 0.004, 0.155)
    assign_material(plaque_inlay, mat_plaque)

    bpy.ops.mesh.primitive_torus_add(major_segments=48, minor_segments=12, major_radius=0.026, minor_radius=0.003, location=(0.0, -0.008, 0.295))
    crest = bpy.context.active_object
    crest.parent = plaque_root
    crest.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(crest, mat_gold)

    # Atomizer Stack
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.006, depth=0.22, location=(0, 0, 0.28))
    dip_tube = bpy.context.active_object
    assign_material(dip_tube, mat_glass)
    set_smooth(dip_tube)

    spring = _create_spiral_spring("AtomizerSpring", radius=0.015, height=0.075, turns=6, wire_r=0.0022)
    assign_material(spring, mat_gold)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.036, depth=0.042, location=(0, 0, 0.47))
    collar = bpy.context.active_object
    cb = collar.modifiers.new("CollarBev", type="BEVEL")
    cb.width = 0.004
    cb.segments = 3
    assign_material(collar, mat_gold)
    set_smooth(collar)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.026, depth=0.035, location=(0, 0, 0.50))
    nozzle = bpy.context.active_object
    assign_material(nozzle, mat_brass)
    set_smooth(nozzle)

    cap_root = bpy.data.objects.new("CapRoot", None)
    scene.collection.objects.link(cap_root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.056, depth=0.11, location=(0, 0, 0.055))
    cap = bpy.context.active_object
    cap.parent = cap_root
    cap_bev = cap.modifiers.new("CapBevel", type="BEVEL")
    cap_bev.width = 0.005
    cap_bev.segments = 3
    assign_material(cap, mat_brass)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.058, depth=0.012, location=(0, 0, 0.005))
    cap_ring = bpy.context.active_object
    cap_ring.parent = cap_root
    assign_material(cap_ring, mat_gold)
    set_smooth(cap_ring)

    # KEYFRAMES: Assembled (1,6,42,48) <-> Exploded Peak (18,28)
    for fp in (1, 6, 42, 48):
        _kf_loc(liquid, fp, (0.0, 0.0, 0.27))
        _kf_loc(plaque_root, fp, (0.0, -0.078, 0.0))
        _kf_loc(dip_tube, fp, (0.0, 0.0, 0.28))
        _kf_loc(spring, fp, (0.0, 0.0, 0.42))
        _kf_loc(collar, fp, (0.0, 0.0, 0.47))
        _kf_loc(nozzle, fp, (0.0, 0.0, 0.50))
        _kf_loc(cap_root, fp, (0.0, 0.0, 0.48))

    for fe in (18, 28):
        _kf_loc(liquid, fe, (0.0, 0.0, 0.30))
        _kf_loc(plaque_root, fe, (0.0, -0.185, 0.0))
        _kf_loc(dip_tube, fe, (0.0, 0.0, 0.56))
        _kf_loc(spring, fe, (0.0, 0.0, 0.69))
        _kf_loc(collar, fe, (0.0, 0.0, 0.80))
        _kf_loc(nozzle, fe, (0.0, 0.0, 0.87))
        _kf_loc(cap_root, fe, (0.0, 0.0, 0.95))

    # Spatial Camera Arc
    cam = setup_camera(location=(0.64, -2.02, 0.72), target=(0.0, -0.02, 0.54), lens=64.0, fstop=3.2, use_dof=True)
    _kf_loc(cam, 1, (0.64, -2.02, 0.72))
    _kf_loc(cam, 24, (-0.54, -1.80, 0.68))
    _kf_loc(cam, 48, (0.60, -1.96, 0.72))

    add_area_light("AmberBacklight", location=(-0.15, 1.05, 0.68), target=(0.0, 0.0, 0.48), energy=90.0, size=0.65, size_y=1.1, color=(1.0, 0.74, 0.36))
    add_area_light("WarmKeyLeft", location=(-1.10, -0.95, 1.15), target=(0.0, 0.0, 0.55), energy=95.0, size=0.75, size_y=1.5, color=(1.0, 0.92, 0.80))
    add_area_light("CrispRimRight", location=(1.15, 0.45, 0.95), target=(0.0, 0.0, 0.55), energy=95.0, size=0.35, size_y=1.4, color=(0.95, 0.98, 1.0))
    add_area_light("TopHalo", location=(0.0, -0.25, 1.85), target=(0.0, 0.0, 0.85), energy=55.0, size=0.75, color=(1.0, 0.90, 0.75))
    add_area_light("WalnutWallWash", location=(0.0, -0.30, 1.45), target=(0.0, 1.50, 0.70), energy=70.0, size=1.4, size_y=0.9, color=(1.0, 0.82, 0.60))

    for sx, col in [(-0.78, (1.0, 0.72, 0.32, 1.0)), (0.78, (1.0, 0.92, 0.78, 1.0))]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, 1.35, 0.70))
        blade = bpy.context.active_object
        blade.scale = (0.014, 0.014, 1.45)
        assign_material(blade, mat_emissive(f"Blade_{sx}", color=col, strength=3.4))

    out_dir = ROOT / "renders" / "anim_02_perfume"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_dir / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    shutil.copy2(out_dir / "frame_0001.png", ROOT / "previews" / "assembled_02.png")
    print(f"[Anim 02 Perfume] Rendered 48 frames in {dt:.1f}s ({dt/48.0:.2f}s/f)")


if __name__ == "__main__":
    build_and_render()
