"""Render Spread 05 Closing Desk: Morning Espresso Pull-Out (0..44) -> 3D Curl (45..86) -> Persistent Candlelight 4-Card Living Grid Hover (87..466)."""

from __future__ import annotations

import json
import math
import os
import shutil
import sys
import time
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from lib.closing_figurine_rig import apply_figurine_pose, build_closing_figurine
from lib.lookdev import bake_monotone_camera_path, build_realistic_espresso_cup, clear_scene, configure_eevee, mat_pbr_from_folder, set_bsdf_input, setup_camera, setup_desk_candle_and_lights, setup_studio_hdri
from lib.shot1_rig import ASSETS_V2, import_gltf_clean
from render_shot2_pullout_curl import (
    arch_profile_z,
    build_arched_page_mesh,
    build_framed_portal_page_mats,
    build_segmented_fracs,
    deform_turning_page,
    smooth_step,
)

OUT_FRAMES = V2_ROOT / "renders" / "shot5_closing"
PAGE7_LEFT_TEX = V2_ROOT / "stills" / "page4_frames" / "page07_curl_back.png"
PAGE8_FRONT_STILL = V2_ROOT / "renders" / "shot4_espresso" / "frame_0149.png"
PAGE9_LEFT_TEX = V2_ROOT / "stills" / "page5_frames" / "page09_grid_left.png"
PAGE10_RIGHT_TEX = V2_ROOT / "stills" / "page5_frames" / "page10_grid_right.png"
SLOTS_JSON = V2_ROOT / "stills" / "page5_frames" / "spread5_slots.json"
PULL5_GRID_JSON = V2_ROOT / "renders" / "pull5_grid.json"
CARDS5_GRIDS_JSON = V2_ROOT / "renders" / "spread5_cards_grids.json"


def build_two_slot_collector_page(
    name: str,
    page_tex_path: Path,
    pw: float,
    ph: float,
    slots: dict,
    is_left: bool,
) -> tuple[bpy.types.Object, list[bpy.types.Node]]:
    """Build arched editorial page with two crisp 9:16 Holdout portal windows for live video compositing."""
    u_l0, u_l1, v0, v1 = slots["slot_l_uv"]
    u_r0, u_r1, _, _ = slots["slot_r_uv"]

    # Convert page UV bounds -> structural u_frac breaks (`x = (-u_frac if left else u_frac) * pw`)
    if is_left:
        # u_page = 1.0 - abs(x)/pw -> outer card u_l maps to u_frac [1-u_l1 .. 1-u_l0]; inner card u_r maps to [1-u_r1 .. 1-u_r0]
        xa0, xa1 = 1.0 - u_r1, 1.0 - u_r0  # Card 02 (inner right on Left Page)
        xb0, xb1 = 1.0 - u_l1, 1.0 - u_l0  # Card 01 (outer left on Left Page)
    else:
        xa0, xa1 = u_l0, u_l1  # Card 03 (inner left on Right Page)
        xb0, xb1 = u_r0, u_r1  # Card 04 (outer right on Right Page)

    u_coords = build_segmented_fracs([0.0, xa0, xa1, xb0, xb1, 1.0], 36)
    v_coords = build_segmented_fracs([0.0, v0, v1, 1.0], 28)

    bm = bmesh.new()
    grid = []
    for vf in v_coords:
        y = (vf - 0.5) * ph
        row = []
        for uf in u_coords:
            x = (-uf if is_left else uf) * pw
            z = arch_profile_z(uf) + (0.00025 if is_left else 0.00005)
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    nu = len(u_coords) - 1
    nv = len(v_coords) - 1
    uv_main = bm.loops.layers.uv.new("UVMap")
    for iy in range(nv):
        vmid = 0.5 * (v_coords[iy] + v_coords[iy + 1])
        for ix in range(nu):
            umid = 0.5 * (u_coords[ix] + u_coords[ix + 1])
            in_a = (xa0 <= umid <= xa1) and (v0 <= vmid <= v1)
            in_b = (xb0 <= umid <= xb1) and (v0 <= vmid <= v1)
            if is_left:
                f = bm.faces.new((grid[iy][ix + 1], grid[iy][ix], grid[iy + 1][ix], grid[iy + 1][ix + 1]))
            else:
                f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
            f.material_index = 1 if (in_a or in_b) else 0
            for l in f.loops:
                co = l.vert.co
                uu = (1.0 - abs(co.x) / pw) if is_left else (abs(co.x) / pw)
                vv = (co.y / ph) + 0.5
                l[uv_main].uv = (min(1.0, max(0.0, uu)), min(1.0, max(0.0, vv)))

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for p in obj.data.polygons:
        p.use_smooth = True

    mat_paper = bpy.data.materials.new(f"{name}_PaperMat")
    mat_paper.use_nodes = True
    nt_p = mat_paper.node_tree
    bsdf_p = nt_p.nodes.get("Principled BSDF")
    bsdf_p.inputs["Roughness"].default_value = 0.86
    set_bsdf_input(bsdf_p, ("Specular IOR Level", "Specular"), 0.16)
    tex_p = nt_p.nodes.new("ShaderNodeTexImage")
    tex_p.image = bpy.data.images.load(str(page_tex_path), check_existing=True)
    nt_p.links.new(tex_p.outputs["Color"], bsdf_p.inputs["Base Color"])

    mat_slot = bpy.data.materials.new(f"{name}_HoldSlotMat")
    mat_slot.use_nodes = True
    nt_s = mat_slot.node_tree
    nt_s.nodes.clear()
    out_s = nt_s.nodes.new("ShaderNodeOutputMaterial")
    bsdf_s = nt_s.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf_s.inputs["Base Color"].default_value = (0.04, 0.035, 0.032, 1.0)
    bsdf_s.inputs["Roughness"].default_value = 0.72
    hold = nt_s.nodes.new("ShaderNodeHoldout")
    mix_h = nt_s.nodes.new("ShaderNodeMixShader")
    mix_h.inputs["Fac"].default_value = 0.0
    nt_s.links.new(bsdf_s.outputs["BSDF"], mix_h.inputs[1])
    nt_s.links.new(hold.outputs["Holdout"], mix_h.inputs[2])
    nt_s.links.new(mix_h.outputs["Shader"], out_s.inputs["Surface"])

    obj.data.materials.append(mat_paper)
    obj.data.materials.append(mat_slot)
    return obj, [mix_h]


def sample_uv_quad_3d(pw: float, ph: float, uv_box: list[float], is_left: bool, nu_g: int = 17, nv_g: int = 13) -> list[list[Vector]]:
    u0, u1, v0, v1 = uv_box
    pts = []
    for iv in range(nv_g):
        tv = iv / (nv_g - 1)
        vf = v1 * (1.0 - tv) + v0 * tv  # top -> bottom
        py = (vf - 0.5) * ph
        row = []
        for iu in range(nu_g):
            su = iu / (nu_g - 1)
            u_page = u0 * (1.0 - su) + u1 * su  # left -> right in page texture coords
            uf = (1.0 - u_page) if is_left else u_page
            px = (-uf if is_left else uf) * pw
            pz = arch_profile_z(uf) + 0.0003
            row.append(Vector((px, py, pz)))
        pts.append(row)
    return pts


def project_quad(sc: bpy.types.Scene, cam: bpy.types.Object, pts_3d: list[list[Vector]]) -> list[list[list[float]]]:
    grid_f = []
    for row in pts_3d:
        r2 = []
        for pt in row:
            ndc = world_to_camera_view(sc, cam, pt)
            r2.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
        grid_f.append(r2)
    return grid_f


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    n_total = 467  # 15.57s @ 30fps (0..466)
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("CLOSING_START", "0"))
    sc.frame_end = int(os.environ.get("CLOSING_END", str(n_total - 1)))
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.30, rot_z_deg=42.0)

    # 1. Polished Cream Marble Desk (v2 highlights rough_scale=0.44) + exact Shot-1 candle & candlestick shadow (unwashed)
    mat_marble = mat_pbr_from_folder("DeskWarmMarble", "marble_01", uv_scale=(0.38, 0.38), uv_offset=(0.24, 0.22), rough_scale=0.44, normal_strength=0.35)
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    desk = bpy.context.active_object
    desk.data.materials.append(mat_marble)

    # 2. Brass Candlestick + Shot-1 exact 7.4W / 0.036s candle + unwashed Key/Rim shadow ratio
    candle_root, candle_meshes = import_gltf_clean(
        ASSETS_V2 / "brass_candleholders" / "brass_candleholders_2k.gltf",
        keep_names=("brass_candleholder_01",),
        group_name="HeroBrassCandle",
    )
    candle_root.scale = (0.54, 0.54, 0.54)
    candle_xy = (-0.175, 0.28)
    candle_root.location = (candle_xy[0], candle_xy[1], 0.0)
    bpy.context.view_layer.update()
    setup_desk_candle_and_lights(
        candle_meshes,
        candle_xy=candle_xy,
        f_start=0,
        f_end=n_total,
        flame_shadow=True,
        candle_energy=7.4,
        candle_color=(1.0, 0.60, 0.22),
        candle_soft_size=0.036,
        key_energy=17.5,
        key_size=(0.45, 0.65),
        key_color=(1.0, 0.90, 0.78),
        rim_energy=4.8,
        rim_color=(0.94, 0.90, 0.84),
    )

    # 3. Gold Pen & Espresso Cup Set
    pen_root, _ = import_gltf_clean(ASSETS_V2 / "stationery_supplies" / "stationery_supplies_2k.gltf", keep_names=("stationery_supplies_pen_fancy",), group_name="HeroGoldPen")
    pen_root.scale = (1.42, 1.42, 1.42)
    pen_root.location = (0.175, 0.28, 0.003)
    pen_root.rotation_euler = (0.0, 0.0, math.radians(-128))

    saucer_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_saucer_circular_04",), group_name="HeroSaucer")
    cup_only_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_cup_small_01",), group_name="HeroCup")
    build_realistic_espresso_cup(saucer_root, cup_only_root, location=(0.175, -0.275, 0.0), scale=0.82, cup_rot_deg=-22.0)

    # 3b. Collectible Sculpted Porcelain Atelier Sprite Figurine centered in generous top negative space above candle level
    figurine_rig = build_closing_figurine(location=(-0.012, 0.47, 0.0), rot_z_deg=6.0, scale=1.72)

    # 4. Open Book + Spread 05 4-Card Collector Pages + TurnSheet08
    mag_root = bpy.data.objects.new("LuxuryMagazine", None)
    bpy.context.scene.collection.objects.link(mag_root)
    pw, ph = 0.240, 0.340
    u0, u1 = 0.18, 0.855
    v0, v1 = 0.0765, 0.9235
    portal_cx = 0.5 * (u0 + u1) * pw
    portal_cz = 0.017

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.004))
    cover = bpy.context.active_object
    cover.scale = (pw * 2.06, ph * 1.04, 0.008)
    bev = cover.modifiers.new("CovBev", type="BEVEL")
    bev.width = 0.002
    bev.segments = 3
    mat_cov = bpy.data.materials.new("LeatherCoverMat")
    mat_cov.use_nodes = True
    mat_cov.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (0.045, 0.038, 0.032, 1.0)
    mat_cov.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.55
    cover.data.materials.append(mat_cov)
    cover.parent = mag_root

    slots = json.loads(SLOTS_JSON.read_text(encoding="utf-8"))

    # Left Page 07 stays underneath TurnPage08 until TurnPage08 completes curl at f=86 -> MagPageLeft09 shows Cards 01+02 live from f=87+!
    page_l7, _, _ = build_arched_page_mesh("MagPageLeft07", pw, ph, 24, 18, u0, u1, v0, v1, z_lift=0.0, is_left=True)
    mat_l7 = bpy.data.materials.new("Page07Mat")
    mat_l7.use_nodes = True
    nt7 = mat_l7.node_tree
    nt7.nodes.get("Principled BSDF").inputs["Roughness"].default_value = 0.86
    t7 = nt7.nodes.new("ShaderNodeTexImage")
    t7.image = bpy.data.images.load(str(PAGE7_LEFT_TEX), check_existing=True)
    nt7.links.new(t7.outputs["Color"], nt7.nodes.get("Principled BSDF").inputs["Base Color"])
    page_l7.data.materials.append(mat_l7)
    page_l7.parent = mag_root

    page_l9, [hold_l9] = build_two_slot_collector_page("MagPageLeft09", PAGE9_LEFT_TEX, pw, ph, slots, is_left=True)
    page_l9.parent = mag_root
    page_l9.hide_render = True
    page_l9.keyframe_insert("hide_render", frame=86)
    page_l9.hide_render = False
    page_l9.keyframe_insert("hide_render", frame=87)

    hold_l9.inputs["Fac"].default_value = 0.0
    hold_l9.inputs["Fac"].keyframe_insert("default_value", frame=86)
    hold_l9.inputs["Fac"].default_value = 1.0
    hold_l9.inputs["Fac"].keyframe_insert("default_value", frame=87)

    # Right Page 10 (Cards 03 & 04 live behind curling TurnPage08 from f=45 onward!)
    page_r10, [hold_r10] = build_two_slot_collector_page("MagPageRight10", PAGE10_RIGHT_TEX, pw, ph, slots, is_left=False)
    page_r10.parent = mag_root
    hold_r10.inputs["Fac"].default_value = 0.0
    hold_r10.inputs["Fac"].keyframe_insert("default_value", frame=44)
    hold_r10.inputs["Fac"].default_value = 1.0
    hold_r10.inputs["Fac"].keyframe_insert("default_value", frame=45)

    # Curling Sheet 08 (Espresso Photo front across Pull-Out 0..44 -> flips left across 45..86 -> hides cleanly at 87 when MagPageLeft09 takes over!)
    nx_turn, ny_turn = 40, 30
    mat_b8, mat_w8, mix_hold8 = build_framed_portal_page_mats("TurnPage08", PAGE8_FRONT_STILL, back_img_path=PAGE9_LEFT_TEX)
    # Live Card 01/02 on the back of the curling sheet (sf 45..86) so the left cards never show black slots
    back_seq_first = V2_ROOT / "stills" / "page5_frames" / "back_seq" / "back_0045.png"
    if back_seq_first.exists():
        seq_img = bpy.data.images.load(str(back_seq_first), check_existing=False)
        seq_img.source = "SEQUENCE"
        for mat_x in (mat_b8, mat_w8):
            for node in mat_x.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image is not None and Path(bpy.path.abspath(node.image.filepath)).name == PAGE9_LEFT_TEX.name:
                    node.image = seq_img
                    node.image_user.frame_start = 45
                    node.image_user.frame_offset = 44
                    node.image_user.frame_duration = 42
                    node.image_user.use_auto_refresh = True
    turn_page, turn_u_coords, turn_v_coords = build_arched_page_mesh("MagTurnSheet08", pw, ph, nx_turn, ny_turn, u0, u1, v0, v1, z_lift=0.0005, is_left=False)
    turn_page.data.materials.append(mat_b8)
    turn_page.data.materials.append(mat_w8)
    turn_page.parent = mag_root

    mix_hold8.inputs["Fac"].default_value = 1.0
    mix_hold8.inputs["Fac"].keyframe_insert("default_value", frame=44)
    mix_hold8.inputs["Fac"].default_value = 0.0
    mix_hold8.inputs["Fac"].keyframe_insert("default_value", frame=45)

    turn_page.hide_render = False
    turn_page.keyframe_insert("hide_render", frame=86)
    turn_page.hide_render = True
    turn_page.keyframe_insert("hide_render", frame=87)

    # 5. Camera Path: Silky C2-Continuous 45f Pull-Out (0..44) -> 42f 3D Curl (45..86) -> Slow Breathing Collector Hover (87..466)
    cam = setup_camera((portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), lens=46.0, fstop=3.2, use_dof=True)
    tgt = cam.constraints["Track To"].target

    cam_keys = [
        (0, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
        (14, (portal_cx, -0.09, 0.455), (portal_cx, 0.0, portal_cz), 43.0),
        (28, (0.06, -0.46, 0.66), (portal_cx * 0.5, 0.02, portal_cz), 38.0),
        (44, (-0.02, -0.80, 0.86), (-0.01, 0.05, 0.04), 34.0),
        (86, (-0.05, -0.82, 0.87), (-0.02, 0.06, 0.045), 34.0),
        (210, (-0.01, -0.84, 0.86), (0.00, 0.05, 0.04), 33.5),
        (340, (-0.05, -0.81, 0.83), (-0.02, 0.06, 0.045), 34.0),
        (466, (-0.03, -0.83, 0.85), (-0.01, 0.05, 0.04), 34.0),
    ]
    bake_monotone_camera_path(cam, tgt, cam_keys)

    # Export Pull-Out 5 Grid (0..44) + All 4 Card 3D Perspective Grids (45..466)
    nu_g, nv_g = 17, 13
    p8_pts = sample_uv_quad_3d(pw, ph, [u0, u1, v0, v1], is_left=False, nu_g=nu_g, nv_g=nv_g)
    pull5 = {}
    for ff in range(0, 46):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        pull5[str(ff)] = project_quad(sc, cam, p8_pts)
    PULL5_GRID_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": pull5}), encoding="utf-8")

    c01_pts = sample_uv_quad_3d(pw, ph, slots["slot_l_uv"], is_left=True, nu_g=nu_g, nv_g=nv_g)
    c02_pts = sample_uv_quad_3d(pw, ph, slots["slot_r_uv"], is_left=True, nu_g=nu_g, nv_g=nv_g)
    c03_pts = sample_uv_quad_3d(pw, ph, slots["slot_l_uv"], is_left=False, nu_g=nu_g, nv_g=nv_g)
    c04_pts = sample_uv_quad_3d(pw, ph, slots["slot_r_uv"], is_left=False, nu_g=nu_g, nv_g=nv_g)

    cards_map = {}
    for ff in range(45, n_total):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        cards_map[str(ff)] = {
            "c01": project_quad(sc, cam, c01_pts) if ff >= 87 else None,
            "c02": project_quad(sc, cam, c02_pts) if ff >= 87 else None,
            "c03": project_quad(sc, cam, c03_pts),
            "c04": project_quad(sc, cam, c04_pts),
        }
    CARDS5_GRIDS_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": cards_map}), encoding="utf-8")

    def update_curl(scene: bpy.types.Scene, depsgraph=None) -> None:
        ff = scene.frame_current
        if ff < 87:
            p = smooth_step(45.0, 86.0, float(ff))
            deform_turning_page(turn_page, pw, ph, turn_u_coords, turn_v_coords, p)
        apply_figurine_pose(figurine_rig, ff)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_curl)

    check_only = os.environ.get("CLOSING_CHECK_FRAMES", "")
    if check_only:
        check_dir = V2_ROOT / "stills" / "closing_check"
        check_dir.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            update_curl(sc)
            sc.render.filepath = str(check_dir / f"closing_f{cf:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("Saved Spread 05 Closing Desk check frames.")
        return

    if sc.frame_start <= 0 and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    sc.frame_set(sc.frame_start)
    update_curl(sc)
    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    n_f = sc.frame_end - sc.frame_start + 1
    print(f"[Spread 05 Closing Desk] Rendered {n_f} frames in {dt:.1f}s ({dt/n_f:.2f}s/f)")


if __name__ == "__main__":
    main()
