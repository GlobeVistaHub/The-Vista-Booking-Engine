"""Render 3 Shot 1 v2 stills: 1:1 Invisible-Man Front, 360° Orbit Back View, and Cream Marble Desk w/ Trilingual Page 01."""

from __future__ import annotations

import math
import sys
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bpy
import numpy as np
from mathutils import Vector

from lib.lookdev import add_area_light, clear_scene, configure_eevee, mat_pbr_from_folder, setup_camera, setup_studio_hdri
from lib.shot1_rig import build_clean_sneaker_pair, build_desk_stage, build_hinged_spectacles, build_rigged_hoodie

OUT = V2_ROOT / "stills"
OUT.mkdir(parents=True, exist_ok=True)
TRILINGUAL_PAGE1 = OUT / "page1_frames" / "state_3_all.png"


def make_right_page_spread(assembled_img_path: Path) -> Path:
    w, h = 1024, 1440
    right_p = OUT / "spread_right_02.png"
    arr_r = np.full((h, w, 4), [244 / 255, 239 / 255, 229 / 255, 1.0], dtype=np.float32)
    arr_r[96:98, 84 : w - 84, :3] = [200 / 255, 190 / 255, 169 / 255]
    arr_r[h - 98 : h - 96, 84 : w - 84, :3] = [200 / 255, 190 / 255, 169 / 255]

    if assembled_img_path.exists():
        src = bpy.data.images.load(str(assembled_img_path))
        sw, sh = src.size
        buf = np.empty(sw * sh * 4, dtype=np.float32)
        src.pixels.foreach_get(buf)
        buf = buf.reshape((sh, sw, 4))
        bpy.data.images.remove(src)

        pad_x, top_m, bot_m = 84, 132, 160
        tw, th = w - pad_x * 2, h - top_m - bot_m
        crop_h = min(sh, int(sw * (th / tw)))
        y0 = (sh - crop_h) // 2
        cropped = buf[y0 : y0 + crop_h, :, :]
        ys = np.linspace(0, cropped.shape[0] - 1, th).astype(np.int32)
        xs = np.linspace(0, cropped.shape[1] - 1, tw).astype(np.int32)
        arr_r[bot_m : bot_m + th, pad_x : pad_x + tw, :] = cropped[np.ix_(ys, xs)]

    img_r = bpy.data.images.new("TmpPageR", width=w, height=h)
    img_r.pixels.foreach_set(arr_r.ravel())
    img_r.filepath_raw = str(right_p)
    img_r.file_format = "PNG"
    img_r.save()
    bpy.data.images.remove(img_r)
    return right_p


def set_pose_bone_euler(rig: bpy.types.Object, name: str, rx_deg: float, ry_deg: float, rz_deg: float) -> None:
    pb = rig.pose.bones.get(name)
    if not pb:
        return
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))


def setup_fashion_stage():
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=32)
    setup_studio_hdri(sc, strength=0.38, rot_z_deg=28.0)

    mat_floor = mat_pbr_from_folder("StudioWarmFloor", "marble_01", uv_scale=(0.20, 0.20), uv_offset=(0.36, 0.36), rough_scale=1.1, normal_strength=0.32, val_scale=0.88)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=5.0, depth=0.10, location=(0, 0, -0.05))
    floor = bpy.context.active_object
    floor.data.materials.append(mat_floor)

    # Smooth wrap-around cyclorama wall (so 360-degree camera orbit NEVER sees an empty background edge!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=4.8, depth=4.0, location=(0, 0, 1.9))
    cyc = bpy.context.active_object
    # Keep inside faces smooth
    mat_wall = bpy.data.materials.new("WarmAtelierBackdrop")
    mat_wall.use_nodes = True
    bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
    bsdf_w.inputs["Base Color"].default_value = (0.19, 0.165, 0.14, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.88
    cyc.data.materials.append(mat_wall)

    mat_plinth = mat_pbr_from_folder("HeroMarblePlinth", "marble_01", uv_scale=(0.18, 0.18), uv_offset=(0.38, 0.38), rough_scale=0.78, normal_strength=0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=84, radius=0.42, depth=0.10, location=(0.0, 0.0, 0.05))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.008
    bev.segments = 4
    for p in plinth.data.polygons:
        p.use_smooth = True
    plinth.data.materials.append(mat_plinth)

    # TRUE 1:1 INVISIBLE MAN PROPORTIONS:
    # Shoes standing naturally hip-width at Z=0.10 on plinth (28cm US10.5)
    shoes = build_clean_sneaker_pair()
    shoes["L"].location = (-0.115, -0.02, 0.10)
    shoes["L"].rotation_euler = (0.0, 0.0, math.radians(10))
    shoes["R"].location = (0.115, -0.03, 0.10)
    shoes["R"].rotation_euler = (0.0, 0.0, math.radians(-14))

    # Hoodie upright at Z=0.82 (hem ~0.46m above ground = natural leg clearance, 0deg upright spine!)
    hoodie = build_rigged_hoodie()
    rig = hoodie["rig"]
    rig.location = (0.0, 0.0, 0.82)

    # Gentle relaxed natural gravity sleeve drop (no sharp elbow kinks)
    set_pose_bone_euler(rig, "Shoulder_L", 0.0, 6.0, 0.0)
    set_pose_bone_euler(rig, "UpperArm_L", 3.0, 14.0, -3.0)
    set_pose_bone_euler(rig, "Forearm_L", -6.0, 5.0, -4.0)
    set_pose_bone_euler(rig, "Shoulder_R", 0.0, -6.0, 0.0)
    set_pose_bone_euler(rig, "UpperArm_R", 3.0, -14.0, 3.0)
    set_pose_bone_euler(rig, "Forearm_R", -6.0, -5.0, 4.0)

    # 1:1 14.5cm Round Spectacles sitting cleanly inside the hood eye slot!
    specs = build_hinged_spectacles()
    specs["root"].location = (0.0, -0.055, 1.07)
    specs["root"].rotation_euler = (math.radians(2), 0.0, 0.0)

    # Sculpted 360-ready studio lighting (Warm key, golden rim, soft rear kicker for back 360 view)
    add_area_light("WarmSoftboxKey", location=(-1.45, -1.75, 1.65), target=(0.0, 0.0, 0.72), energy=145.0, size=1.1, size_y=1.9, color=(1.0, 0.92, 0.82))
    add_area_light("GoldenRimBack", location=(1.25, 1.65, 1.65), target=(0.0, 0.0, 0.75), energy=125.0, size=0.65, size_y=1.8, color=(1.0, 0.86, 0.62))
    add_area_light("CoolFillBackLeft", location=(-1.35, 1.55, 1.45), target=(0.0, 0.0, 0.72), energy=75.0, size=0.75, size_y=1.6, color=(0.86, 0.93, 1.0))

    cam = setup_camera(location=(0.0, -2.55, 0.78), target=(0.0, 0.0, 0.68), lens=50.0, fstop=3.5, use_dof=True)
    return sc, rig, shoes, specs, cam


def main() -> None:
    sc, rig, shoes, specs, cam = setup_fashion_stage()
    sc.render.filepath = str(OUT / "still_01_invisible_man_front.png")
    bpy.ops.render.render(write_still=True)

    # Still 02: Exploded + 360° Orbit Back-Quarter View (hood back drape, specs lifted cleanly above hood crown, shoe heels!)
    rig.location = (0.0, 0.0, 0.89)
    set_pose_bone_euler(rig, "UpperArm_L", 2.0, 8.0, -4.0)
    set_pose_bone_euler(rig, "Forearm_L", -8.0, 3.0, -4.0)
    set_pose_bone_euler(rig, "UpperArm_R", 2.0, -8.0, 4.0)
    set_pose_bone_euler(rig, "Forearm_R", -8.0, -3.0, 4.0)
    for side in ("L", "R"):
        set_pose_bone_euler(rig, f"String_{side}_1", -5.0, 4.0 if side == "L" else -4.0, 0.0)
        set_pose_bone_euler(rig, f"String_{side}_2", -7.0, 6.0 if side == "L" else -6.0, 0.0)
    specs["root"].location = (0.0, -0.06, 1.32)
    specs["root"].rotation_euler = (math.radians(6), math.radians(-10), math.radians(-18))
    shoes["L"].location = (-0.125, -0.05, 0.22)
    shoes["L"].rotation_euler = (math.radians(10), 0.0, math.radians(14))
    shoes["R"].location = (0.125, 0.03, 0.16)
    shoes["R"].rotation_euler = (math.radians(-6), 0.0, math.radians(-14))

    # Camera orbited ~160 deg around to inspect back of hoodie & sneakers!
    cam.location = Vector((-0.85, 2.38, 0.88))
    sc.render.filepath = str(OUT / "still_02_360_back_view.png")
    bpy.ops.render.render(write_still=True)

    # Still 03: Warm Cream Marble Desk with English+Arabic+Français editorial Page 01 & Exact Invisible-Man Page 02!
    right_png = make_right_page_spread(OUT / "still_01_invisible_man_front.png")
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=32)
    setup_studio_hdri(sc, strength=0.35, rot_z_deg=42.0)

    build_desk_stage(str(right_png), str(TRILINGUAL_PAGE1))
    add_area_light("DeskSoftKeyLeft", location=(-0.85, -0.45, 0.72), target=(0.0, 0.0, 0.02), energy=22.0, size=0.65, size_y=0.95, color=(1.0, 0.92, 0.80))
    add_area_light("DeskRimRight", location=(0.95, 0.75, 0.55), target=(0.0, 0.0, 0.05), energy=12.0, size=0.45, size_y=0.75, color=(0.86, 0.92, 1.0))

    setup_camera(location=(0.0, -0.78, 1.04), target=(0.0, 0.02, 0.04), lens=38.0, fstop=2.8, use_dof=True)
    sc.render.filepath = str(OUT / "still_03_desk_trilingual.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED 3 INVISIBLE-MAN & TRILINGUAL STILLS SUCCESSFULLY.")


if __name__ == "__main__":
    main()
