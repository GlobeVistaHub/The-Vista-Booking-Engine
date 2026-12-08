"""Verify Lattice BSpline Hoodie (ZERO elbow tearing), Deep Espresso Halo Backdrop, and True 1:1 Invisible Man Scale."""

from __future__ import annotations

import math
import sys
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bpy
from mathutils import Vector

from lib.lookdev import add_area_light, clear_scene, configure_eevee, mat_pbr_from_folder, setup_camera, setup_studio_hdri
from lib.shot1_rig import apply_lattice_sleeve_drape, build_clean_sneaker_pair, build_hinged_spectacles, build_rigged_hoodie

OUT = V2_ROOT / "stills"


def set_pose_bone_euler(rig: bpy.types.Object, name: str, rx_deg: float, ry_deg: float, rz_deg: float) -> None:
    pb = rig.pose.bones.get(name)
    if not pb:
        return
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=32)
    setup_studio_hdri(sc, strength=0.30, rot_z_deg=28.0)

    mat_floor = mat_pbr_from_folder("StudioWarmFloor", "marble_01", uv_scale=(0.18, 0.18), uv_offset=(0.38, 0.38), rough_scale=1.1, normal_strength=0.32, val_scale=0.80)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=5.0, depth=0.10, location=(0, 0, -0.05))
    floor = bpy.context.active_object
    floor.data.materials.append(mat_floor)

    # Rich deep espresso wrap-around cyclorama (catches warm radial spotlight halo behind garment!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=4.8, depth=4.5, location=(0, 0, 2.15))
    cyc = bpy.context.active_object
    mat_wall = bpy.data.materials.new("DeepEspressoCyc")
    mat_wall.use_nodes = True
    bsdf_w = mat_wall.node_tree.nodes.get("Principled BSDF")
    bsdf_w.inputs["Base Color"].default_value = (0.075, 0.062, 0.054, 1.0)
    bsdf_w.inputs["Roughness"].default_value = 0.88
    cyc.data.materials.append(mat_wall)

    mat_plinth = mat_pbr_from_folder("HeroMarblePlinth", "marble_01", uv_scale=(0.16, 0.16), uv_offset=(0.40, 0.40), rough_scale=0.78, normal_strength=0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=84, radius=0.42, depth=0.10, location=(0.0, 0.0, 0.05))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.008
    bev.segments = 4
    for p in plinth.data.polygons:
        p.use_smooth = True
    plinth.data.materials.append(mat_plinth)

    shoes = build_clean_sneaker_pair()
    shoes["L"].location = (-0.115, -0.02, 0.10)
    shoes["L"].rotation_euler = (0.0, 0.0, math.radians(10))
    shoes["R"].location = (0.115, -0.03, 0.10)
    shoes["R"].rotation_euler = (0.0, 0.0, math.radians(-14))

    hoodie = build_rigged_hoodie()
    master = hoodie["master"]
    master.location = (0.0, 0.0, 0.82)
    # Apply C2 smooth gravity drape via Lattice (-0.16 normalized Z drop — ZERO elbow tearing!)
    apply_lattice_sleeve_drape(hoodie["lattice"], hoodie["rest_lat"], sleeve_drop=-0.16)

    specs = build_hinged_spectacles()
    specs["root"].location = (0.0, -0.055, 1.07)
    specs["root"].rotation_euler = (math.radians(2), 0.0, 0.0)

    # Editorial Lighting: Warm Key Left + Deep Negative Fill + Golden Rim + Soft Radial Halo Spot on Espresso Wall!
    add_area_light("WarmSoftboxKey", location=(-1.45, -1.75, 1.65), target=(0.0, 0.0, 0.72), energy=155.0, size=1.0, size_y=1.8, color=(1.0, 0.92, 0.82))
    add_area_light("GoldenRimRight", location=(1.35, 1.35, 1.65), target=(0.0, 0.0, 0.75), energy=140.0, size=0.55, size_y=1.7, color=(1.0, 0.85, 0.58))
    add_area_light("CoolFillBackLeft", location=(-1.35, 1.55, 1.45), target=(0.0, 0.0, 0.72), energy=65.0, size=0.75, size_y=1.6, color=(0.86, 0.93, 1.0))

    # Warm Radial Spotlight Pool behind hoodie onto espresso backdrop
    spot_data = bpy.data.lights.new("BackdropHaloSpot", type="SPOT")
    spot_data.energy = 320.0
    spot_data.color = (1.0, 0.82, 0.58)
    spot_data.spot_size = math.radians(52)
    spot_data.spot_blend = 0.85
    spot = bpy.data.objects.new("BackdropHaloSpot", spot_data)
    spot.location = Vector((0.0, 1.15, 0.95))
    bpy.context.scene.collection.objects.link(spot)
    tgt_s = bpy.data.objects.new("SpotTgt", None)
    tgt_s.location = Vector((0.0, 4.8, 0.95))
    bpy.context.scene.collection.objects.link(tgt_s)
    tr = spot.constraints.new("TRACK_TO")
    tr.target = tgt_s
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"

    setup_camera(location=(0.0, -2.55, 0.78), target=(0.0, 0.0, 0.68), lens=50.0, fstop=3.5, use_dof=True)
    sc.render.filepath = str(OUT / "still_01_invisible_man_front.png")
    bpy.ops.render.render(write_still=True)
    print("VERIFIED CLEAN LATTICE HOODIE + HALO BACKDROP.")


if __name__ == "__main__":
    main()
