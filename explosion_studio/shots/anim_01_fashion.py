"""Animated Studio 01: Luxury Fashion Ensemble (Assembled -> 3D Explosion -> Magnetic Snap-Back + Spatial Arc)."""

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
    mat_cashmere_wool,
    mat_crystal_glass,
    mat_draped_silk,
    mat_travertine_stone,
)
from lib.render_utils import (
    add_area_light,
    assign_material,
    clear_scene,
    configure_cycles,
    set_bsdf_input,
    set_smooth,
    set_world_color,
    setup_camera,
)
from shots.preview_01_garment import _build_silk_ribbon, _import_glb_group


def _kf_loc_rot(obj, frame: int, loc=None, rot_deg=None) -> None:
    if loc is not None:
        obj.location = Vector(loc)
        obj.keyframe_insert(data_path="location", frame=frame)
    if rot_deg is not None:
        obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        obj.keyframe_insert(data_path="rotation_euler", frame=frame)


def build_and_render() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=720, height=1280, samples=12)
    scene.render.use_persistent_data = True
    scene.cycles.adaptive_threshold = 0.05
    scene.cycles.max_bounces = 6
    scene.render.fps = 24
    scene.frame_start = 1
    scene.frame_end = 48
    print(f"[Anim 01 Fashion] Device: {dev} | 720x1280 | 48 frames @ 24fps")
    set_world_color(scene, color=(0.055, 0.048, 0.042, 1.0), strength=0.35)

    assets_dir = ROOT / "assets"
    mat_cashmere = mat_cashmere_wool("CashmereHoodie", color=(0.14, 0.10, 0.075, 1.0), sheen_tint=(0.90, 0.78, 0.64, 1.0))
    mat_silk = mat_draped_silk("ChampagneSilk", color=(0.82, 0.67, 0.42, 1.0))
    mat_gold = mat_brushed_gold()
    mat_cyc = mat_travertine_stone("WarmSandCyc", c1=(0.44, 0.39, 0.34, 1.0), c2=(0.34, 0.30, 0.26, 1.0))
    mat_plinth = mat_travertine_stone("PedestalStone", c1=(0.22, 0.18, 0.15, 1.0), c2=(0.14, 0.11, 0.09, 1.0))
    mat_amber_lens = mat_crystal_glass("SmokedAmberLens", color=(0.16, 0.09, 0.035, 1.0), ior=1.52, roughness=0.015)
    set_bsdf_input(mat_amber_lens.node_tree.nodes.get("Principled BSDF"), ("Transmission Weight", "Transmission"), 0.72)

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.6, depth=0.14, location=(0, 0, -0.07))
    floor = bpy.context.active_object
    assign_material(floor, mat_plinth)
    set_smooth(floor)

    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 1.85, 1.4))
    wall = bpy.context.active_object
    wall.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(wall, mat_cyc)

    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.46, depth=0.10, location=(0, 0, 0.05))
    plinth = bpy.context.active_object
    p_bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    p_bev.width = 0.008
    p_bev.segments = 3
    assign_material(plinth, mat_plinth)
    set_smooth(plinth)

    # 1. Hoodie (.glb)
    hoodie_root, hoodie_meshes = _import_glb_group(assets_dir / "hoodie.glb", "HoodieHero")
    hoodie_root.scale = (0.76, 0.76, 0.76)
    for hm in hoodie_meshes:
        assign_material(hm, mat_cashmere)

    # 2. Silk Ribbon
    scarf = _build_silk_ribbon(mat_silk)

    # 3. Sneakers (.glb harmonized)
    shoe_l_root, shoe_l_meshes = _import_glb_group(assets_dir / "sneaker.glb", "SneakerLeft")
    shoe_l_root.scale = (1.18, 1.18, 1.18)
    shoe_r_root, shoe_r_meshes = _import_glb_group(assets_dir / "sneaker.glb", "SneakerRight")
    shoe_r_root.scale = (1.18, -1.18, 1.18)
    for smesh in shoe_l_meshes + shoe_r_meshes:
        for slot in smesh.material_slots:
            smat = slot.material
            if not smat or not smat.node_tree or smat.get("_tinted"):
                continue
            smat["_tinted"] = True
            nt = smat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            bc_sock = bsdf.inputs["Base Color"]
            if bc_sock.is_linked:
                src_out = bc_sock.links[0].from_socket
                nt.links.remove(bc_sock.links[0])
                hsv = nt.nodes.new("ShaderNodeHueSaturation")
                hsv.inputs["Hue"].default_value = 0.56
                hsv.inputs["Saturation"].default_value = 0.28
                hsv.inputs["Value"].default_value = 0.62
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 0.65
                mix.inputs[7].default_value = (0.58, 0.44, 0.34, 1.0)
                nt.links.new(src_out, hsv.inputs["Color"])
                nt.links.new(hsv.outputs["Color"], mix.inputs[6])
                nt.links.new(mix.outputs[2], bc_sock)
                set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), 0.45)

    # 4. Sunglasses (.glb, gold + smoked amber)
    shades_root, shades_meshes = _import_glb_group(assets_dir / "sunglasses.glb", "SunglassesAccent")
    shades_root.scale = (1.72, 1.72, 1.72)
    ext_lenses, l_temples, r_temples = [], [], []
    for sm in shades_meshes:
        nlow = sm.name.lower()
        if "lens" in nlow:
            assign_material(sm, mat_amber_lens)
            if "exterior" in nlow:
                ext_lenses.append(sm)
        elif "frame" in nlow or "temple" in nlow or "earhook" in nlow or "nose" in nlow:
            assign_material(sm, mat_gold)
            if "templeleft" in nlow or "earhookleft" in nlow:
                l_temples.append(sm)
            elif "templeright" in nlow or "earhookright" in nlow:
                r_temples.append(sm)

    # 5. Gold drawstring aglets
    aglets = []
    for sx in (-0.055, 0.055):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.008, depth=0.048, location=(sx, -0.14, 0.89))
        ag = bpy.context.active_object
        assign_material(ag, mat_gold)
        set_smooth(ag)
        aglets.append((sx, ag))

    # --- KEYFRAMES: Assembled (1..6 & 42..48) <-> Exploded Peak (18..28) ---
    for f_pose in (1, 6, 42, 48):
        _kf_loc_rot(hoodie_root, f_pose, (0.0, -0.02, -0.25), (0, 0, -10))
        _kf_loc_rot(shoe_l_root, f_pose, (-0.15, -0.06, 0.105), (0, 0, 18))
        _kf_loc_rot(shoe_r_root, f_pose, (0.16, -0.04, 0.105), (0, 0, -158))
        _kf_loc_rot(shades_root, f_pose, (0.14, -0.14, 1.07), (4, -6, -12))
        _kf_loc_rot(scarf, f_pose, (0.0, 0.05, 0.0), (0, 0, 0))
        for m in ext_lenses:
            _kf_loc_rot(m, f_pose, (m.location.x, 0.0, m.location.z))
        for m in l_temples:
            _kf_loc_rot(m, f_pose, (0.0, m.location.y, m.location.z))
        for m in r_temples:
            _kf_loc_rot(m, f_pose, (0.0, m.location.y, m.location.z))
        for sx, ag in aglets:
            _kf_loc_rot(ag, f_pose, (sx, -0.13, 0.89), (6, sx * 45, 0))

    for f_exp in (18, 28):
        _kf_loc_rot(hoodie_root, f_exp, (0.0, -0.02, -0.21), (0, 0, -18))
        _kf_loc_rot(shoe_l_root, f_exp, (-0.19, -0.15, 0.24), (10, -14, 34))
        _kf_loc_rot(shoe_r_root, f_exp, (0.21, -0.10, 0.19), (-8, 12, -142))
        _kf_loc_rot(shades_root, f_exp, (0.17, -0.24, 1.16), (16, -18, -28))
        _kf_loc_rot(scarf, f_exp, (0.0, -0.02, 0.04), (4, 0, 8))
        for m in ext_lenses:
            _kf_loc_rot(m, f_exp, (m.location.x, -0.024, m.location.z))
        for m in l_temples:
            _kf_loc_rot(m, f_exp, (0.018, m.location.y, m.location.z))
        for m in r_temples:
            _kf_loc_rot(m, f_exp, (-0.018, m.location.y, m.location.z))
        for sx, ag in aglets:
            _kf_loc_rot(ag, f_exp, (sx * 1.15, -0.26, 0.90), (22, sx * 95, 0))

    # Spatial Camera Arc (38-deg studio sweep!)
    cam = setup_camera(location=(0.56, -2.85, 0.94), target=(0.0, -0.04, 0.72), lens=58.0, fstop=3.5, use_dof=True)
    _kf_loc_rot(cam, 1, (0.56, -2.85, 0.94))
    _kf_loc_rot(cam, 24, (-0.42, -2.42, 0.88))
    _kf_loc_rot(cam, 48, (0.52, -2.78, 0.94))

    add_area_light("EditorialKey", location=(-1.55, -1.85, 1.85), target=(0.0, 0.0, 0.76), energy=160.0, size=1.5, size_y=2.3, color=(1.0, 0.93, 0.84))
    add_area_light("SilkRimLeft", location=(-1.65, 0.85, 1.55), target=(0.0, 0.0, 0.80), energy=115.0, size=0.45, size_y=2.0, color=(1.0, 0.88, 0.68))
    add_area_light("CoolEdgeRight", location=(1.55, 0.65, 1.45), target=(0.0, 0.0, 0.80), energy=90.0, size=0.45, size_y=2.0, color=(0.86, 0.93, 1.0))
    add_area_light("BackdropWash", location=(0.0, 0.35, 2.2), target=(0.0, 1.85, 1.1), energy=52.0, size=2.6, size_y=1.1, color=(1.0, 0.94, 0.86))

    out_dir = ROOT / "renders" / "anim_01_fashion"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_dir / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    shutil.copy2(out_dir / "frame_0001.png", ROOT / "previews" / "assembled_01.png")
    print(f"[Anim 01 Fashion] Rendered 48 frames in {dt:.1f}s ({dt/48.0:.2f}s/f)")


if __name__ == "__main__":
    build_and_render()
