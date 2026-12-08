"""Render Shot 1 Reverse Pull-Out (f=552..582) + Real 3D Diagonal Corner Page Curl (f=583..629) + Spread 02 Hold (f=630..650)."""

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

from lib.lookdev import add_area_light, bake_monotone_camera_path, build_realistic_espresso_cup, clear_scene, configure_eevee, mat_pbr_from_folder, set_bsdf_input, setup_camera, setup_desk_candle_and_lights, setup_studio_hdri
from lib.shot1_rig import ASSETS_V2, import_gltf_clean

OUT_FRAMES = V2_ROOT / "renders" / "shot2_curl"
PAGE1_FINAL = V2_ROOT / "stills" / "page1_frames" / "state_3_all.png"
PAGE2_FRONT_STILL = V2_ROOT / "renders" / "shot1_fashion" / "frame_0551.png"
PAGE3_BACK_TEX = V2_ROOT / "stills" / "page2_frames" / "page03_curl_back.png"
PAGE4_TEASER_TEX = V2_ROOT / "stills" / "page2_frames" / "page04_hero_perfume.png"
PULLOUT_GRID_JSON = V2_ROOT / "renders" / "pullout_grid.json"
DIVE2_GRID_JSON = V2_ROOT / "renders" / "dive2_grid.json"


def smooth_step(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / max(1e-6, e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def arch_profile_z(u_frac: float) -> float:
    return 0.010 + 0.011 * math.sin(min(1.0, u_frac * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * u_frac)


def build_static_page_mat(name: str, img_path: Path) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.16)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_framed_portal_page_mats(
    prefix: str,
    win_img_path: Path,
    back_img_path: Path | None = None,
) -> tuple[bpy.types.Material, bpy.types.Material, bpy.types.Node | None]:
    """Archival cream border + tone-matched 9:16 photo quad (with optional Holdout + Backfacing Page 03)."""
    mat_border = bpy.data.materials.new(f"{prefix}CreamBorder")
    mat_border.use_nodes = True
    bsdf_b = mat_border.node_tree.nodes.get("Principled BSDF")
    bsdf_b.inputs["Base Color"].default_value = (0.91, 0.875, 0.815, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bsdf_b, ("Specular IOR Level", "Specular"), 0.16)

    if back_img_path is not None:
        # Backface shader for MagTurnSheet02 (flips UV.x cleanly so Page 03 reads left-to-right when turned onto left spread!)
        nt_b = mat_border.node_tree
        out_b = next(n for n in nt_b.nodes if n.type == "OUTPUT_MATERIAL")
        bsdf_front = bsdf_b
        bsdf_back = nt_b.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf_back.inputs["Roughness"].default_value = 0.88
        set_bsdf_input(bsdf_back, ("Specular IOR Level", "Specular"), 0.16)
        tex_back = nt_b.nodes.new("ShaderNodeTexImage")
        tex_back.image = bpy.data.images.load(str(back_img_path), check_existing=True)
        tex_back.extension = "EXTEND"
        uv_node = nt_b.nodes.new("ShaderNodeTexCoord")
        sep = nt_b.nodes.new("ShaderNodeSeparateXYZ")
        inv_x = nt_b.nodes.new("ShaderNodeMath")
        inv_x.operation = "SUBTRACT"
        inv_x.inputs[0].default_value = 1.0
        comb = nt_b.nodes.new("ShaderNodeCombineXYZ")
        nt_b.links.new(uv_node.outputs["UV"], sep.inputs["Vector"])
        nt_b.links.new(sep.outputs["X"], inv_x.inputs[1])
        nt_b.links.new(inv_x.outputs["Value"], comb.inputs["X"])
        nt_b.links.new(sep.outputs["Y"], comb.inputs["Y"])
        nt_b.links.new(comb.outputs["Vector"], tex_back.inputs["Vector"])
        nt_b.links.new(tex_back.outputs["Color"], bsdf_back.inputs["Base Color"])

        geom = nt_b.nodes.new("ShaderNodeNewGeometry")
        mix_side = nt_b.nodes.new("ShaderNodeMixShader")
        nt_b.links.new(geom.outputs["Backfacing"], mix_side.inputs["Fac"])
        nt_b.links.new(bsdf_front.outputs["BSDF"], mix_side.inputs[1])
        nt_b.links.new(bsdf_back.outputs["BSDF"], mix_side.inputs[2])
        nt_b.links.new(mix_side.outputs["Shader"], out_b.inputs["Surface"])

    mat_win = bpy.data.materials.new(f"{prefix}Window")
    mat_win.use_nodes = True
    nt = mat_win.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.08)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(win_img_path), check_existing=True)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    front_sh = bsdf.outputs["BSDF"]

    mix_hold = None
    if back_img_path is not None:
        # Holdout active only on Front during pull-out f=552..581, while Back shows Page 03 during curl!
        hold = nt.nodes.new("ShaderNodeHoldout")
        mix_hold = nt.nodes.new("ShaderNodeMixShader")
        mix_hold.inputs["Fac"].default_value = 1.0
        nt.links.new(front_sh, mix_hold.inputs[1])
        nt.links.new(hold.outputs["Holdout"], mix_hold.inputs[2])

        # Backface shader maps full-page UVs stored in 'BackUV'
        bsdf_back_w = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf_back_w.inputs["Roughness"].default_value = 0.88
        set_bsdf_input(bsdf_back_w, ("Specular IOR Level", "Specular"), 0.16)
        uv_back = nt.nodes.new("ShaderNodeUVMap")
        uv_back.uv_map = "BackUV"
        tex_back_w = nt.nodes.new("ShaderNodeTexImage")
        tex_back_w.image = bpy.data.images.load(str(back_img_path), check_existing=True)
        tex_back_w.extension = "EXTEND"
        nt.links.new(uv_back.outputs["UV"], tex_back_w.inputs["Vector"])
        nt.links.new(tex_back_w.outputs["Color"], bsdf_back_w.inputs["Base Color"])

        geom_w = nt.nodes.new("ShaderNodeNewGeometry")
        mix_side_w = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(geom_w.outputs["Backfacing"], mix_side_w.inputs["Fac"])
        nt.links.new(mix_hold.outputs["Shader"], mix_side_w.inputs[1])
        nt.links.new(bsdf_back_w.outputs["BSDF"], mix_side_w.inputs[2])
        nt.links.new(mix_side_w.outputs["Shader"], out.inputs["Surface"])
    else:
        # Optional portal Holdout on Page 04 window for Dive into Studio 2 (f=650..666)
        hold = nt.nodes.new("ShaderNodeHoldout")
        mix_hold = nt.nodes.new("ShaderNodeMixShader")
        mix_hold.inputs["Fac"].default_value = 0.0
        nt.links.new(front_sh, mix_hold.inputs[1])
        nt.links.new(hold.outputs["Holdout"], mix_hold.inputs[2])
        nt.links.new(mix_hold.outputs["Shader"], out.inputs["Surface"])

    return mat_border, mat_win, mix_hold


def build_segmented_fracs(breaks: list[float], target_n: int) -> list[float]:
    """Subdivide [0, 1] cleanly so exact boundary coords (u0, u1 / v0, v1) fall directly on grid vertices."""
    pts = [breaks[0]]
    for a, b in zip(breaks[:-1], breaks[1:]):
        n_seg = max(2, int(round((b - a) * target_n)))
        for k in range(1, n_seg + 1):
            pts.append(a + (b - a) * (k / n_seg))
    return pts


def build_arched_page_mesh(
    name: str,
    pw: float,
    ph: float,
    nx: int,
    ny: int,
    u0: float,
    u1: float,
    v0: float,
    v1: float,
    z_lift: float = 0.0,
    is_left: bool = False,
) -> tuple[bpy.types.Object, list[float], list[float]]:
    if is_left:
        u_coords = [ix / nx for ix in range(nx + 1)]
        v_coords = [iy / ny for iy in range(ny + 1)]
    else:
        u_coords = build_segmented_fracs([0.0, u0, u1, 1.0], nx)
        v_coords = build_segmented_fracs([0.0, v0, v1, 1.0], ny)

    bm = bmesh.new()
    grid = []
    for v_frac in v_coords:
        y = (v_frac - 0.5) * ph
        row = []
        for u_frac in u_coords:
            x = (-u_frac if is_left else u_frac) * pw
            z = arch_profile_z(u_frac) + z_lift
            row.append(bm.verts.new((x, y, z)))
        grid.append(row)

    nu = len(u_coords) - 1
    nv = len(v_coords) - 1
    uv_main = bm.loops.layers.uv.new("UVMap")
    uv_back = bm.loops.layers.uv.new("BackUV")
    for iy in range(nv):
        vmid = 0.5 * (v_coords[iy] + v_coords[iy + 1])
        for ix in range(nu):
            umid = 0.5 * (u_coords[ix] + u_coords[ix + 1])
            if is_left:
                f = bm.faces.new((grid[iy][ix + 1], grid[iy][ix], grid[iy + 1][ix], grid[iy + 1][ix + 1]))
                f.material_index = 0
                for l in f.loops:
                    co = l.vert.co
                    l[uv_main].uv = (1.0 - abs(co.x) / pw, (co.y / ph) + 0.5)
                    l[uv_back].uv = (abs(co.x) / pw, (co.y / ph) + 0.5)
            else:
                in_win = (u0 <= umid <= u1) and (v0 <= vmid <= v1)
                f = bm.faces.new((grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]))
                f.material_index = 1 if in_win else 0
                for l in f.loops:
                    co = l.vert.co
                    uu = min(1.0, max(0.0, abs(co.x) / pw))
                    vv = min(1.0, max(0.0, (co.y / ph) + 0.5))
                    l[uv_back].uv = (1.0 - uu, vv)
                    if in_win:
                        u_clamped = min(1.0, max(0.0, (uu - u0) / (u1 - u0)))
                        v_clamped = min(1.0, max(0.0, (vv - v0) / (v1 - v0)))
                        l[uv_main].uv = (u_clamped, v_clamped)
                    else:
                        l[uv_main].uv = (uu, vv)

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj, u_coords, v_coords


def deform_turning_page(
    obj: bpy.types.Object,
    pw: float,
    ph: float,
    u_coords: list[float],
    v_coords: list[float],
    p: float,
) -> None:
    """Exact arc-length cylindrical diagonal corner curl from Right Page 02 over spine onto Left Page 03 (0% stretch, 0% clipping)."""
    nu = len(u_coords) - 1
    nv = len(v_coords) - 1
    verts = obj.data.vertices

    # Precompute exact strip lengths and rest slopes dz/dx on right page so p=0 matches MagPageRight04 + 0.0006
    ds_list = []
    u_mids = []
    rest_ang = []
    for ix in range(nu):
        ua, ub = u_coords[ix], u_coords[ix + 1]
        ds = pw * (ub - ua)
        ds_list.append(ds)
        u_mids.append(0.5 * (ua + ub))
        z_a = arch_profile_z(ua) + 0.00005 + 0.00045 * min(1.0, ua / 0.12)
        z_b = arch_profile_z(ub) + 0.00005 + 0.00045 * min(1.0, ub / 0.12)
        rest_ang.append(math.atan2(z_b - z_a, ds))

    p_clamped = max(0.0, min(1.0, p))
    # Pin spine tightly inside the book binding (+0.05mm) so center crease NEVER lifts or detaches!
    z_spine = arch_profile_z(0.0) + 0.00005

    for iy in range(nv + 1):
        v_frac = v_coords[iy]  # 0 bottom-right leading edge, 1 top-right trailing edge
        y = (v_frac - 0.5) * ph
        corner_lead = (1.0 - v_frac) * 0.22  # bottom-right corner peels noticeably ahead of top!
        p_row = smooth_step(0.0, 1.0, p_clamped * (1.0 + 0.22) - corner_lead * (1.0 - p_clamped))
        swing = p_row * p_row * (3.0 - 2.0 * p_row)

        x_cur = 0.0
        z_cur = z_spine
        v0_idx = iy * (nu + 1)
        verts[v0_idx].co = (x_cur, y, z_cur)

        mid_bell = math.sin(math.pi * swing)
        for ix in range(nu):
            u_mid = u_mids[ix]
            ang_start = rest_ang[ix]
            ang_end = math.pi - rest_ang[ix]
            bow = -0.72 * mid_bell * (u_mid ** 1.15)
            theta = ang_start * (1.0 - swing) + ang_end * swing + bow
            theta = max(ang_start if swing < 0.5 else 0.0, min(math.pi - 0.01 if swing > 0.5 else math.pi, theta))
            if swing <= 0.001:
                theta = ang_start
            elif swing >= 0.999:
                theta = ang_end

            ds = ds_list[ix]
            x_cur += ds * math.cos(theta)
            z_cur += ds * math.sin(theta)
            verts[v0_idx + ix + 1].co = (x_cur, y, z_cur)

    obj.data.update()


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("CURL_START", "552"))
    sc.frame_end = int(os.environ.get("CURL_END", "688"))
    sc.render.film_transparent = True
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.30, rot_z_deg=42.0)

    # 1. Cream Marble Desk (unified glossy lookdev & unwashed Shot-1 candle shadow)
    mat_marble = mat_pbr_from_folder("DeskWarmMarble", "marble_01", uv_scale=(0.38, 0.38), uv_offset=(0.24, 0.22), rough_scale=0.44, normal_strength=0.35)
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    desk = bpy.context.active_object
    desk.data.materials.append(mat_marble)

    # 2. Brass Candlestick + Continuous Flame Phase matching tt = f / 30.0
    candle_root, candle_meshes = import_gltf_clean(
        ASSETS_V2 / "brass_candleholders" / "brass_candleholders_2k.gltf",
        keep_names=("brass_candleholder_01",),
        group_name="HeroBrassCandle",
    )
    candle_root.scale = (0.54, 0.54, 0.54)
    candle_xy = (-0.175, 0.28)
    candle_root.location = (candle_xy[0], candle_xy[1], 0.0)
    bpy.context.view_layer.update()
    setup_desk_candle_and_lights(candle_meshes, candle_xy=candle_xy, f_start=550, f_end=690)

    # 3. Gold Pen & Porcelain Cup Set
    pen_root, _ = import_gltf_clean(ASSETS_V2 / "stationery_supplies" / "stationery_supplies_2k.gltf", keep_names=("stationery_supplies_pen_fancy",), group_name="HeroGoldPen")
    pen_root.scale = (1.42, 1.42, 1.42)
    pen_root.location = (0.175, 0.28, 0.003)
    pen_root.rotation_euler = (0.0, 0.0, math.radians(-128))

    saucer_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_saucer_circular_04",), group_name="HeroSaucer")
    cup_only_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_cup_small_01",), group_name="HeroCup")
    build_realistic_espresso_cup(saucer_root, cup_only_root, location=(0.175, -0.275, 0.0), scale=0.82, cup_rot_deg=-22.0)

    # 4. Book Cover, Base Left Page 01, Underneath Right Page 04, and Double-Sided 3D Turning Page 02->03!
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

    page_l1, _, _ = build_arched_page_mesh("MagPageLeft01", pw, ph, 24, 18, u0, u1, v0, v1, z_lift=0.0, is_left=True)
    page_l1.data.materials.append(build_static_page_mat("Page01FinalMat", PAGE1_FINAL))
    page_l1.parent = mag_root

    mat_b4, mat_w4, mix_hold4 = build_framed_portal_page_mats("Page04", PAGE4_TEASER_TEX, back_img_path=None)
    page_r4, _, _ = build_arched_page_mesh("MagPageRight04", pw, ph, 28, 22, u0, u1, v0, v1, z_lift=0.0, is_left=False)
    page_r4.data.materials.append(mat_b4)
    page_r4.data.materials.append(mat_w4)
    page_r4.parent = mag_root

    nx_turn, ny_turn = 40, 30
    mat_b2, mat_w2, mix_hold = build_framed_portal_page_mats("TurnPage02", PAGE2_FRONT_STILL, back_img_path=PAGE3_BACK_TEX)
    turn_page, turn_u_coords, turn_v_coords = build_arched_page_mesh("MagTurnSheet02", pw, ph, nx_turn, ny_turn, u0, u1, v0, v1, z_lift=0.0005, is_left=False)
    turn_page.data.materials.append(mat_b2)
    turn_page.data.materials.append(mat_w2)
    turn_page.parent = mag_root

    # Holdout active on Page 02 across 45f Pull-Out f=552..596 -> OFF f=597+; Page 04 Holdout ON f=644..688 for 45f Dive into Studio 2!
    mix_hold.inputs["Fac"].default_value = 1.0
    mix_hold.inputs["Fac"].keyframe_insert("default_value", frame=596)
    mix_hold.inputs["Fac"].default_value = 0.0
    mix_hold.inputs["Fac"].keyframe_insert("default_value", frame=597)

    mix_hold4.inputs["Fac"].default_value = 0.0
    mix_hold4.inputs["Fac"].keyframe_insert("default_value", frame=643)
    mix_hold4.inputs["Fac"].default_value = 1.0
    mix_hold4.inputs["Fac"].keyframe_insert("default_value", frame=644)

    # 5. Camera Path: Silky C2-Continuous Pull-Out (552..596) -> 3D Curl (597..638) -> Hold -> Dive (644..688)
    cam = setup_camera((portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), lens=46.0, fstop=2.8, use_dof=True)
    tgt = cam.constraints["Track To"].target

    cam_keys = [
        (552, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
        (566, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (580, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (596, (0.01, -0.72, 0.94), (0.01, 0.02, 0.03), 38.0),
        (618, (-0.04, -0.76, 0.98), (-0.01, 0.02, 0.05), 38.5),
        (638, (0.01, -0.71, 0.93), (0.01, 0.02, 0.03), 39.0),
        (644, (0.01, -0.71, 0.93), (0.01, 0.02, 0.03), 39.0),
        (660, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (674, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (688, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
    ]
    bake_monotone_camera_path(cam, tgt, cam_keys)

    # Export exact 17x13 curved portal grid for f=552..582 reverse composite!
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

    grid_map = {}
    for ff in range(552, 598):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        grid_f = []
        for iv in range(nv_g):
            row_2d = []
            for iu in range(nu_g):
                ndc = world_to_camera_view(sc, cam, pts_3d[iv][iu])
                row_2d.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
            grid_f.append(row_2d)
        grid_map[str(ff)] = grid_f
    PULLOUT_GRID_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": grid_map}), encoding="utf-8")

    # Export exact 17x13 curved portal grid for Dive into Studio 2 Page 04 (f=650..666)!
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
    for ff in range(644, 689):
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
    DIVE2_GRID_JSON.write_text(json.dumps({"nu": nu_g, "nv": nv_g, "frames": dive_map}), encoding="utf-8")

    # Frame handler drives 3D Page Curl across f=597..638
    def update_curl(scene: bpy.types.Scene, depsgraph=None) -> None:
        ff = scene.frame_current
        p = smooth_step(597.0, 638.0, float(ff))
        deform_turning_page(turn_page, pw, ph, turn_u_coords, turn_v_coords, p)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_curl)

    check_only = os.environ.get("CURL_CHECK_FRAMES", "")
    if check_only:
        check_dir = V2_ROOT / "stills" / "curl_check"
        check_dir.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            update_curl(sc)
            sc.render.filepath = str(check_dir / f"curl_f{cf:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("Saved 3D Page Curl check frames.")
        return

    if sc.frame_start <= 552 and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    sc.frame_set(sc.frame_start)
    update_curl(sc)
    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    n_f = sc.frame_end - sc.frame_start + 1
    print(f"[Shot 2 Pullout + Curl] Rendered {n_f} frames in {dt:.1f}s ({dt/n_f:.2f}s/f)")


if __name__ == "__main__":
    main()
