"""Animated Studio 03: Titanium Smart Watch (Assembled -> 7-Layer + Clasp Explosion -> Snap-Back)."""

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
    mat_brushed_gold,
    mat_brushed_titanium,
    mat_copper_coil,
    mat_emissive,
    mat_matte_dark,
    mat_obsidian_floor,
    mat_pcb_gold_dark,
    mat_sapphire_glass,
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
from shots.preview_03_watch import _create_oled_screen_mat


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
    print(f"[Anim 03 Watch] Device: {dev} | 720x1280 | 48 frames @ 24fps")
    set_world_color(scene, color=(0.010, 0.013, 0.016, 1.0), strength=0.22)

    tex_dir = ROOT / "textures"
    mat_ti = mat_brushed_titanium()
    mat_gold = mat_brushed_gold()
    mat_copper = mat_copper_coil()
    mat_sapphire = mat_sapphire_glass()
    mat_pcb = mat_pcb_gold_dark()
    mat_oled = _create_oled_screen_mat(str(tex_dir / "watch_oled_face.png"))
    mat_floor = mat_obsidian_floor("WatchObsidianFloor", color=(0.012, 0.014, 0.018, 1.0), roughness=0.07)
    mat_cyan_glow = mat_emissive("CyanSensorGlow", color=(0.0, 0.76, 0.83, 1.0), strength=7.5)
    mat_gold_glow = mat_emissive("GoldSensorGlow", color=(1.0, 0.70, 0.0, 1.0), strength=5.0)
    mat_emerald_glow = mat_emissive("EmeraldLedGlow", color=(0.06, 0.72, 0.50, 1.0), strength=8.0)

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.4, depth=0.08, location=(0, 0, -0.04))
    assign_material(bpy.context.active_object, mat_floor)

    stack_root = bpy.data.objects.new("WatchExplodedRoot", None)
    scene.collection.objects.link(stack_root)
    stack_root.location = (0.0, 0.0, 0.62)
    stack_root.rotation_euler = (math.radians(52), math.radians(-12), math.radians(-22))

    def _attach(obj, local_z: float):
        obj.parent = stack_root
        obj.location = (0.0, 0.0, local_z)
        return obj

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.125, depth=0.016)
    sapphire = _attach(bpy.context.active_object, 0.030)
    sb = sapphire.modifiers.new("SapphireBev", type="BEVEL")
    sb.width = 0.006
    sb.segments = 4
    assign_material(sapphire, mat_sapphire)
    set_smooth(sapphire)

    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=18, major_radius=0.128, minor_radius=0.012)
    bezel = _attach(bpy.context.active_object, 0.024)
    bezel.scale = (1.0, 1.0, 1.45)
    assign_material(bezel, mat_ti)
    set_smooth(bezel)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.118, depth=0.010)
    oled = _attach(bpy.context.active_object, 0.018)
    assign_material(oled, mat_oled)
    set_smooth(oled)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.136, depth=0.048)
    case = _attach(bpy.context.active_object, 0.0)
    cb = case.modifiers.new("CaseBev", type="BEVEL")
    cb.width = 0.008
    cb.segments = 3
    assign_material(case, mat_ti)
    set_smooth(case)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.020, depth=0.024)
    crown = bpy.context.active_object
    crown.parent = case
    crown.location = (0.145, 0.0, 0.0)
    crown.rotation_euler = (0.0, math.radians(90), 0.0)
    assign_material(crown, mat_gold)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    action_btn = bpy.context.active_object
    action_btn.parent = case
    action_btn.location = (0.132 * math.cos(math.radians(-26)), 0.132 * math.sin(math.radians(-26)), 0.0)
    action_btn.rotation_euler = (0.0, 0.0, math.radians(-26))
    action_btn.scale = (0.014, 0.036, 0.016)
    ab_b = action_btn.modifiers.new("ActBtnBev", type="BEVEL")
    ab_b.width = 0.003
    ab_b.segments = 2
    assign_material(action_btn, mat_ti)

    # Articulated 3-Link Bracelet + Deployment Clasp Locker
    wrist_radius = 0.22
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        lug = bpy.context.active_object
        lug.parent = case
        lug.location = (0.0, side * 0.142, -0.008)
        lug.rotation_euler = (math.radians(side * -14), 0.0, 0.0)
        lug.scale = (0.092, 0.040, 0.020)
        lb = lug.modifiers.new("LugBev", type="BEVEL")
        lb.width = 0.004
        lb.segments = 3
        assign_material(lug, mat_ti)

        for idx in range(6):
            theta = math.radians(16.0 + idx * 12.5)
            arc_y = side * (0.145 + wrist_radius * math.sin(theta))
            arc_z = -0.015 - wrist_radius * (1.0 - math.cos(theta))
            taper = 1.0 - idx * 0.035
            for ox in (-0.028 * taper, 0.028 * taper):
                bpy.ops.mesh.primitive_cube_add(size=1.0)
                olink = bpy.context.active_object
                olink.parent = case
                olink.location = (ox, arc_y, arc_z)
                olink.rotation_euler = (math.radians(side * -math.degrees(theta)), 0.0, 0.0)
                olink.scale = (0.024 * taper, 0.034, 0.013)
                ob = olink.modifiers.new("LinkBev", type="BEVEL")
                ob.width = 0.0025
                ob.segments = 2
                assign_material(olink, mat_ti)

            bpy.ops.mesh.primitive_cube_add(size=1.0)
            clink = bpy.context.active_object
            clink.parent = case
            clink.location = (0.0, arc_y, arc_z)
            clink.rotation_euler = (math.radians(side * -math.degrees(theta)), 0.0, 0.0)
            clink.scale = (0.026 * taper, 0.036, 0.015)
            clb = clink.modifiers.new("CenterBev", type="BEVEL")
            clb.width = 0.003
            clb.segments = 2
            assign_material(clink, mat_gold)

        if side < 0.0:
            c_theta = math.radians(16.0 + 6 * 12.2)
            c_y = side * (0.145 + wrist_radius * math.sin(c_theta))
            c_z = -0.015 - wrist_radius * (1.0 - math.cos(c_theta))
            c_rot = (math.radians(side * -math.degrees(c_theta)), 0.0, 0.0)
            bpy.ops.mesh.primitive_cube_add(size=1.0)
            clasp = bpy.context.active_object
            clasp.parent = case
            clasp.location = (0.0, c_y, c_z)
            clasp.rotation_euler = c_rot
            clasp.scale = (0.074, 0.068, 0.020)
            cpb = clasp.modifiers.new("ClaspBev", type="BEVEL")
            cpb.width = 0.003
            cpb.segments = 3
            assign_material(clasp, mat_ti)

            bpy.ops.mesh.primitive_cube_add(size=1.0)
            safety = bpy.context.active_object
            safety.parent = clasp
            safety.location = (0.0, 0.0, 0.56)
            safety.scale = (0.68, 0.34, 0.36)
            sb2 = safety.modifiers.new("SafeBev", type="BEVEL")
            sb2.width = 0.05
            sb2.segments = 2
            assign_material(safety, mat_gold)

            for bx in (-0.54, 0.54):
                bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.006, depth=0.014)
                pbtn = bpy.context.active_object
                pbtn.parent = clasp
                pbtn.location = (bx, 0.0, 0.0)
                pbtn.rotation_euler = (0.0, math.radians(90), 0.0)
                assign_material(pbtn, mat_gold)

            bpy.ops.mesh.primitive_cube_add(size=1.0)
            blade = bpy.context.active_object
            blade.parent = clasp
            blade.location = (0.0, 0.0, -0.62)
            blade.scale = (0.82, 0.72, 0.16)
            assign_material(blade, mat_ti)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.108, depth=0.008)
    pcb = _attach(bpy.context.active_object, -0.008)
    assign_material(pcb, mat_pcb)
    set_smooth(pcb)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    soc = bpy.context.active_object
    soc.parent = pcb
    soc.location = (0.0, 0.0, 0.009)
    soc.scale = (0.056, 0.056, 0.008)
    assign_material(soc, mat_matte_dark("SiliconChip", color=(0.02, 0.022, 0.025, 1.0), roughness=0.22))

    coil_root = _attach(bpy.data.objects.new("CoilRoot", None), -0.014)
    scene.collection.objects.link(coil_root)
    for r_coil in (0.068, 0.078, 0.088):
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=r_coil, minor_radius=0.0038)
        ring = bpy.context.active_object
        ring.parent = coil_root
        assign_material(ring, mat_copper)
        set_smooth(ring)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.118, depth=0.020)
    back_plate = _attach(bpy.context.active_object, -0.024)
    bp_b = back_plate.modifiers.new("BackBev", type="BEVEL")
    bp_b.width = 0.005
    bp_b.segments = 3
    assign_material(back_plate, mat_matte_dark("CeramicBack", color=(0.015, 0.016, 0.02, 1.0), roughness=0.12))
    set_smooth(back_plate)

    for idx in range(4):
        ang = idx * (math.pi / 2.0)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.011, depth=0.008)
        led = bpy.context.active_object
        led.parent = back_plate
        led.location = (0.032 * math.cos(ang), 0.032 * math.sin(ang), 0.010)
        assign_material(led, mat_emerald_glow if idx % 2 == 0 else mat_cyan_glow)

    # KEYFRAMES: Assembled (1,6,42,48) <-> Exploded Peak (18,28)
    for fp in (1, 6, 42, 48):
        _kf_loc(sapphire, fp, (0, 0, 0.030))
        _kf_loc(bezel, fp, (0, 0, 0.024))
        _kf_loc(oled, fp, (0, 0, 0.018))
        _kf_loc(pcb, fp, (0, 0, -0.008))
        _kf_loc(coil_root, fp, (0, 0, -0.014))
        _kf_loc(back_plate, fp, (0, 0, -0.024))

    for fe in (18, 28):
        _kf_loc(sapphire, fe, (0, 0, 0.25))
        _kf_loc(bezel, fe, (0, 0, 0.16))
        _kf_loc(oled, fe, (0, 0, 0.085))
        _kf_loc(pcb, fe, (0, 0, -0.095))
        _kf_loc(coil_root, fe, (0, 0, -0.175))
        _kf_loc(back_plate, fe, (0, 0, -0.26))

    # Spatial Camera Arc
    cam = setup_camera(location=(0.14, -1.78, 0.66), target=(0.0, 0.0, 0.60), lens=62.0, fstop=3.2, use_dof=True)
    _kf_loc(cam, 1, (0.14, -1.78, 0.66))
    _kf_loc(cam, 24, (-0.48, -1.56, 0.72))
    _kf_loc(cam, 48, (0.10, -1.74, 0.66))

    add_area_light("MainKey", location=(-1.1, -1.1, 1.4), target=(0.0, 0.0, 0.62), energy=180.0, size=0.6, size_y=1.6, color=(0.94, 0.98, 1.0))
    add_area_light("CyanStripLeft", location=(-1.05, 0.45, 0.95), target=(0.0, 0.0, 0.60), energy=150.0, size=0.22, size_y=1.6, color=(0.0, 0.85, 0.95))
    add_area_light("GoldRimRight", location=(1.15, 0.35, 0.85), target=(0.0, 0.0, 0.60), energy=125.0, size=0.25, size_y=1.4, color=(1.0, 0.78, 0.35))
    add_area_light("UnderGlow", location=(0.0, -0.45, 0.12), target=(0.0, 0.0, 0.45), energy=55.0, size=0.65, color=(0.0, 0.76, 0.85))

    for sx, col_mat in [(-0.46, mat_cyan_glow), (0.48, mat_gold_glow)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, 1.35, 0.75))
        strip = bpy.context.active_object
        strip.scale = (0.012, 0.012, 1.55)
        assign_material(strip, col_mat)

    out_dir = ROOT / "renders" / "anim_03_watch"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_dir / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    shutil.copy2(out_dir / "frame_0001.png", ROOT / "previews" / "assembled_03.png")
    print(f"[Anim 03 Watch] Rendered 48 frames in {dt:.1f}s ({dt/48.0:.2f}s/f)")


if __name__ == "__main__":
    build_and_render()
