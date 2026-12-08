"""Render Studio 2 Reverse Pull-Out (f=781..811) + Flush-Spine 3D Curl onto Spread 03 (f=812..850) + Spread 03 Hold (851..856) + Page 06 Watch Portal Dive (857..873)."""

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

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from lib.lookdev import bake_monotone_camera_path, build_realistic_espresso_cup, clear_scene, configure_eevee, mat_pbr_from_folder, setup_camera, setup_desk_candle_and_lights, setup_studio_hdri
from lib.shot1_rig import ASSETS_V2, import_gltf_clean
from render_shot2_pullout_curl import (
    arch_profile_z,
    build_arched_page_mesh,
    build_framed_portal_page_mats,
    build_static_page_mat,
    deform_turning_page,
    smooth_step,
)

OUT_FRAMES = V2_ROOT / "renders" / "shot3_curl"
PAGE3_LEFT_TEX = V2_ROOT / "stills" / "page2_frames" / "page03_curl_back.png"
PAGE4_FRONT_STILL = V2_ROOT / "renders" / "shot2_perfume" / "frame_0780.png"
PAGE5_BACK_TEX = V2_ROOT / "stills" / "page3_frames" / "page05_curl_back.png"
PAGE6_HERO_TEX = V2_ROOT / "stills" / "page3_frames" / "page06_hero_watch.png"
PULLOUT3_GRID_JSON = V2_ROOT / "renders" / "pullout3_grid.json"
DIVE3_GRID_JSON = V2_ROOT / "renders" / "dive3_grid.json"


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("SHOT3_CURL_START", "781"))
    sc.frame_end = int(os.environ.get("SHOT3_CURL_END", "917"))
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.30, rot_z_deg=42.0)

    # 1. Cream Marble Desk (unified glossy lookdev & unwashed Shot-1 candle shadow)
    mat_marble = mat_pbr_from_folder("DeskWarmMarble", "marble_01", uv_scale=(0.38, 0.38), uv_offset=(0.24, 0.22), rough_scale=0.44, normal_strength=0.35)
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    desk = bpy.context.active_object
    desk.data.materials.append(mat_marble)

    # 2. Brass Candlestick + Continuous Flame Phase
    candle_root, candle_meshes = import_gltf_clean(
        ASSETS_V2 / "brass_candleholders" / "brass_candleholders_2k.gltf",
        keep_names=("brass_candleholder_01",),
        group_name="HeroBrassCandle",
    )
    candle_root.scale = (0.54, 0.54, 0.54)
    candle_xy = (-0.175, 0.28)
    candle_root.location = (candle_xy[0], candle_xy[1], 0.0)
    bpy.context.view_layer.update()
    setup_desk_candle_and_lights(candle_meshes, candle_xy=candle_xy, f_start=778, f_end=920)

    # 3. Gold Pen & Porcelain Cup Set
    pen_root, _ = import_gltf_clean(ASSETS_V2 / "stationery_supplies" / "stationery_supplies_2k.gltf", keep_names=("stationery_supplies_pen_fancy",), group_name="HeroGoldPen")
    pen_root.scale = (1.42, 1.42, 1.42)
    pen_root.location = (0.175, 0.28, 0.003)
    pen_root.rotation_euler = (0.0, 0.0, math.radians(-128))

    saucer_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_saucer_circular_04",), group_name="HeroSaucer")
    cup_only_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_cup_small_01",), group_name="HeroCup")
    build_realistic_espresso_cup(saucer_root, cup_only_root, location=(0.175, -0.275, 0.0), scale=0.82, cup_rot_deg=-22.0)

    # 4. Book Cover, Base Left Page 03, Underneath Right Page 06 (Watch), Turning Page 04->05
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

    page_l3, _, _ = build_arched_page_mesh("MagPageLeft03", pw, ph, 24, 18, u0, u1, v0, v1, z_lift=0.0, is_left=True)
    page_l3.data.materials.append(build_static_page_mat("Page03FinalMat", PAGE3_LEFT_TEX))
    page_l3.parent = mag_root

    mat_b6, mat_w6, mix_hold6 = build_framed_portal_page_mats("Page06", PAGE6_HERO_TEX, back_img_path=None)
    page_r6, _, _ = build_arched_page_mesh("MagPageRight06", pw, ph, 28, 22, u0, u1, v0, v1, z_lift=0.0, is_left=False)
    page_r6.data.materials.append(mat_b6)
    page_r6.data.materials.append(mat_w6)
    page_r6.parent = mag_root

    nx_turn, ny_turn = 40, 30
    mat_b4, mat_w4, mix_hold4 = build_framed_portal_page_mats("TurnPage04", PAGE4_FRONT_STILL, back_img_path=PAGE5_BACK_TEX)
    turn_page, turn_u_coords, turn_v_coords = build_arched_page_mesh("MagTurnSheet04", pw, ph, nx_turn, ny_turn, u0, u1, v0, v1, z_lift=0.0005, is_left=False)
    turn_page.data.materials.append(mat_b4)
    turn_page.data.materials.append(mat_w4)
    turn_page.parent = mag_root

    # Holdout active on Page 04 across 45f Pull-Out f=781..825 -> OFF f=826+; Page 06 Holdout ON f=873..917 for 45f Dive into Studio 3!
    mix_hold4.inputs["Fac"].default_value = 1.0
    mix_hold4.inputs["Fac"].keyframe_insert("default_value", frame=825)
    mix_hold4.inputs["Fac"].default_value = 0.0
    mix_hold4.inputs["Fac"].keyframe_insert("default_value", frame=826)

    mix_hold6.inputs["Fac"].default_value = 0.0
    mix_hold6.inputs["Fac"].keyframe_insert("default_value", frame=872)
    mix_hold6.inputs["Fac"].default_value = 1.0
    mix_hold6.inputs["Fac"].keyframe_insert("default_value", frame=873)

    # 5. Camera Path: Silky C2-Continuous Pull-Out (781..825) -> 3D Curl (826..867) -> Hold -> Watch Dive (873..917)
    cam = setup_camera((portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), lens=46.0, fstop=2.8, use_dof=True)
    tgt = cam.constraints["Track To"].target

    cam_keys = [
        (781, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
        (795, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (809, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (825, (0.01, -0.72, 0.94), (0.01, 0.02, 0.03), 38.0),
        (847, (-0.03, -0.75, 0.96), (-0.01, 0.02, 0.04), 38.5),
        (867, (0.01, -0.71, 0.93), (0.01, 0.02, 0.03), 39.0),
        (873, (0.01, -0.71, 0.93), (0.01, 0.02, 0.03), 39.0),
        (889, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (903, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (917, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
    ]
    bake_monotone_camera_path(cam, tgt, cam_keys)

    # Export exact 17x13 curved portal grids for Reverse Pull-Out (781..811) & Forward Dive (857..873)!
    nu_g, nv_g = 17, 13
    pts_3d = []
    for iv in range(nv_g):
        tv = iv / (nv_g - 1)
        vf = v1 * (1.0 - tv) + v0 * tv
        py = (vf - 0.5) * ph
        row = []
        for iu in range(nu_g):
            su = iu / (nu_g - 1)
            uf = u0 * (1.0 - su) + u1 * su
            px = uf * pw
            pz = arch_profile_z(uf) + 0.0006
            row.append(Vector((px, py, pz)))
        pts_3d.append(row)

    pull_map = {}
    for ff in range(781, 827):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        grid_f = []
        for iv in range(nv_g):
            row_2d = []
            for iu in range(nu_g):
                ndc = world_to_camera_view(sc, cam, pts_3d[iv][iu])
                row_2d.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
            grid_f.append(row_2d)
        pull_map[str(ff)] = grid_f
    PULLOUT3_GRID_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": pull_map}), encoding="utf-8")

    dive_pts = []
    for iv in range(nv_g):
        tv = iv / (nv_g - 1)
        vf = v1 * (1.0 - tv) + v0 * tv
        py = (vf - 0.5) * ph
        row = []
        for iu in range(nu_g):
            su = iu / (nu_g - 1)
            uf = u0 * (1.0 - su) + u1 * su
            px = uf * pw
            pz = arch_profile_z(uf)
            row.append(Vector((px, py, pz)))
        dive_pts.append(row)

    dive_map = {}
    for ff in range(873, 918):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        grid_f = []
        for iv in range(nv_g):
            row_2d = []
            for iu in range(nu_g):
                ndc = world_to_camera_view(sc, cam, dive_pts[iv][iu])
                row_2d.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
            grid_f.append(row_2d)
        dive_map[str(ff)] = grid_f
    DIVE3_GRID_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": dive_map}), encoding="utf-8")

    def update_curl(scene: bpy.types.Scene, depsgraph=None) -> None:
        ff = scene.frame_current
        p = smooth_step(826.0, 867.0, float(ff))
        deform_turning_page(turn_page, pw, ph, turn_u_coords, turn_v_coords, p)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_curl)

    check_only = os.environ.get("CURL3_CHECK_FRAMES", "")
    if check_only:
        check_dir = V2_ROOT / "stills" / "curl3_check"
        check_dir.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            update_curl(sc)
            sc.render.filepath = str(check_dir / f"curl3_f{cf:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("Saved Spread 03 pullout/curl check frames.")
        return

    if sc.frame_start <= 781 and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    sc.frame_set(sc.frame_start)
    update_curl(sc)
    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    n_f = sc.frame_end - sc.frame_start + 1
    print(f"[Shot 3 Pullout + Curl] Rendered {n_f} frames in {dt:.1f}s ({dt/n_f:.2f}s/f)")


if __name__ == "__main__":
    main()
