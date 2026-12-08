"""Render Shot 1 v2 Part A: Warm Cream Marble Desk + Progressive Trilingual Page 01 + Real Flame + Holdout 9:16 Portal (f=1..266 @ 30fps)."""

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

from lib.lookdev import add_area_light, build_realistic_espresso_cup, clear_scene, configure_eevee, mat_pbr_from_folder, set_bsdf_input, setup_camera, setup_desk_candle_and_lights, setup_studio_hdri
from lib.shot1_rig import ASSETS_V2, import_gltf_clean

OUT_FRAMES = V2_ROOT / "renders" / "shot1_desk"
PAGE1_DIR = V2_ROOT / "stills" / "page1_frames"
ASSEMBLED_STILL = V2_ROOT / "stills" / "still_01_portal_exact.png"
CORNERS_JSON = V2_ROOT / "renders" / "portal_corners.json"


def _math_node(nt: bpy.types.NodeTree, op: str, a=None, b=None, clamp: bool = False) -> bpy.types.Node:
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    if a is not None:
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = float(a)
        else:
            nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = float(b)
        else:
            nt.links.new(b, n.inputs[1])
    return n


def build_trilingual_paper_mat() -> tuple[bpy.types.Material, list[bpy.types.Node]]:
    """Shader sweeping top/bottom gold hairlines+seals center-out, EN LTR, Arabic RTL, and FR LTR (0% crossfade)."""
    layout = json.loads((PAGE1_DIR / "page1_layout.json").read_text(encoding="utf-8"))

    mat = bpy.data.materials.new("TrilingualPage01Mat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.16)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_pure = nt.nodes.new("ShaderNodeTexImage")
    tex_pure.image = bpy.data.images.load(str(PAGE1_DIR / "state_pure_paper.png"), check_existing=True)
    tex_all = nt.nodes.new("ShaderNodeTexImage")
    tex_all.image = bpy.data.images.load(str(PAGE1_DIR / "state_3_all.png"), check_existing=True)

    uv_node = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv_node.outputs["UV"], sep.inputs["Vector"])
    x_soc, y_soc = sep.outputs["X"], sep.outputs["Y"]

    def band(bounds: list[float]):
        g = _math_node(nt, "GREATER_THAN", y_soc, bounds[0])
        l = _math_node(nt, "LESS_THAN", y_soc, bounds[1])
        return _math_node(nt, "MULTIPLY", g.outputs["Value"], l.outputs["Value"]).outputs["Value"]

    progs = []
    for name in ("ProgChrome", "ProgEN", "ProgAR", "ProgFR"):
        vn = nt.nodes.new("ShaderNodeValue")
        vn.label = name
        vn.outputs[0].default_value = 0.0
        progs.append(vn)

    # 1. Center-outward draw for Harfen W Laken + Goodbrains hairlines & seals
    dx = _math_node(nt, "ABSOLUTE", _math_node(nt, "SUBTRACT", x_soc, 0.5).outputs["Value"]).outputs["Value"]
    span = _math_node(nt, "SUBTRACT", _math_node(nt, "MULTIPLY", progs[0].outputs[0], 0.55).outputs["Value"], 0.02).outputs["Value"]
    sw_chrome = _math_node(nt, "DIVIDE", _math_node(nt, "SUBTRACT", span, dx).outputs["Value"], 0.025, clamp=True).outputs["Value"]
    chrome_band = _math_node(nt, "MAXIMUM", band(layout["top_chrome"]), band(layout["bot_chrome"])).outputs["Value"]
    m_chrome = _math_node(nt, "MULTIPLY", chrome_band, sw_chrome).outputs["Value"]

    # 2. LTR fountain sweep for EN
    edge_en = _math_node(nt, "SUBTRACT", _math_node(nt, "MULTIPLY", progs[1].outputs[0], 1.06).outputs["Value"], 0.03).outputs["Value"]
    sw_en = _math_node(nt, "DIVIDE", _math_node(nt, "SUBTRACT", edge_en, x_soc).outputs["Value"], 0.025, clamp=True).outputs["Value"]
    m_en = _math_node(nt, "MULTIPLY", band(layout["en"]), sw_en).outputs["Value"]

    # 3. RTL fountain sweep for Arabic
    inv_x = _math_node(nt, "SUBTRACT", 1.0, x_soc).outputs["Value"]
    edge_ar = _math_node(nt, "SUBTRACT", _math_node(nt, "MULTIPLY", progs[2].outputs[0], 1.06).outputs["Value"], 0.03).outputs["Value"]
    sw_ar = _math_node(nt, "DIVIDE", _math_node(nt, "SUBTRACT", edge_ar, inv_x).outputs["Value"], 0.025, clamp=True).outputs["Value"]
    m_ar = _math_node(nt, "MULTIPLY", band(layout["ar"]), sw_ar).outputs["Value"]

    # 4. LTR fountain sweep for FR
    edge_fr = _math_node(nt, "SUBTRACT", _math_node(nt, "MULTIPLY", progs[3].outputs[0], 1.06).outputs["Value"], 0.03).outputs["Value"]
    sw_fr = _math_node(nt, "DIVIDE", _math_node(nt, "SUBTRACT", edge_fr, x_soc).outputs["Value"], 0.025, clamp=True).outputs["Value"]
    m_fr = _math_node(nt, "MULTIPLY", band(layout["fr"]), sw_fr).outputs["Value"]

    tot_1 = _math_node(nt, "MAXIMUM", m_chrome, m_en).outputs["Value"]
    tot_2 = _math_node(nt, "MAXIMUM", m_ar, m_fr).outputs["Value"]
    tot_mask = _math_node(nt, "MAXIMUM", tot_1, tot_2, clamp=True).outputs["Value"]

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(tot_mask, mix.inputs[0])
    nt.links.new(tex_pure.outputs["Color"], mix.inputs[6])
    nt.links.new(tex_all.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    return mat, progs


def build_portal_page_mats(assembled_path: str) -> tuple[bpy.types.Material, bpy.types.Material, bpy.types.Node]:
    """Border cream archival paper + Inner 9:16 window calibrated to match Studio 1 native brightness/contrast cleanly at dive-in."""
    mat_border = bpy.data.materials.new("RightPageCreamBorder")
    mat_border.use_nodes = True
    bsdf_b = mat_border.node_tree.nodes.get("Principled BSDF")
    bsdf_b.inputs["Base Color"].default_value = (0.91, 0.875, 0.815, 1.0)
    bsdf_b.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bsdf_b, ("Specular IOR Level", "Specular"), 0.16)

    mat_win = bpy.data.materials.new("RightPagePortalWindow")
    mat_win.use_nodes = True
    nt = mat_win.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.86
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.12)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(assembled_path, check_existing=True)

    # Slight paper ink absorption + subtle emission match keeps printed photo tonal continuity across Desk -> Holdout handoff!
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 0.92
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])

    mix_lit = nt.nodes.new("ShaderNodeMixShader")
    mix_lit.inputs["Fac"].default_value = 0.72  # 28% desk lighting response (paper feel) + 72% exact studio tone match!
    nt.links.new(bsdf.outputs["BSDF"], mix_lit.inputs[1])
    nt.links.new(em.outputs["Emission"], mix_lit.inputs[2])

    hold = nt.nodes.new("ShaderNodeHoldout")
    mix_sh = nt.nodes.new("ShaderNodeMixShader")
    mix_sh.inputs["Fac"].default_value = 0.0
    nt.links.new(mix_lit.outputs["Shader"], mix_sh.inputs[1])
    nt.links.new(hold.outputs["Holdout"], mix_sh.inputs[2])
    nt.links.new(mix_sh.outputs["Shader"], out.inputs["Surface"])
    return mat_border, mat_win, mix_sh


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("DESK_START", "1"))
    sc.frame_end = int(os.environ.get("DESK_END", "266"))
    sc.render.film_transparent = True  # Holdout portal quad renders clean Alpha=0 for Studio 1 composite!
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.30, rot_z_deg=42.0)

    # 1. Cream Marble Desk (unified glossy lookdev & unwashed Shot-1 candle shadow)
    mat_marble = mat_pbr_from_folder("DeskWarmMarble", "marble_01", uv_scale=(0.38, 0.38), uv_offset=(0.24, 0.22), rough_scale=0.44, normal_strength=0.35)
    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    desk = bpy.context.active_object
    desk.data.materials.append(mat_marble)

    # 2. Antique Brass Candlestick + Live Multi-Hue Candle Flame
    candle_root, candle_meshes = import_gltf_clean(
        ASSETS_V2 / "brass_candleholders" / "brass_candleholders_2k.gltf",
        keep_names=("brass_candleholder_01",),
        group_name="HeroBrassCandle",
    )
    candle_root.scale = (0.54, 0.54, 0.54)
    candle_xy = (-0.175, 0.28)
    candle_root.location = (candle_xy[0], candle_xy[1], 0.0)
    bpy.context.view_layer.update()
    setup_desk_candle_and_lights(candle_meshes, candle_xy=candle_xy, f_start=1, f_end=267)

    # 3. Black/Gold Luxury Pen & Porcelain Cup Set
    pen_root, _ = import_gltf_clean(ASSETS_V2 / "stationery_supplies" / "stationery_supplies_2k.gltf", keep_names=("stationery_supplies_pen_fancy",), group_name="HeroGoldPen")
    pen_root.scale = (1.42, 1.42, 1.42)
    pen_root.location = (0.175, 0.28, 0.003)
    pen_root.rotation_euler = (0.0, 0.0, math.radians(-128))

    saucer_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_saucer_circular_04",), group_name="HeroSaucer")
    cup_only_root, _ = import_gltf_clean(ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf", keep_names=("tea_set_01_cup_small_01",), group_name="HeroCup")
    build_realistic_espresso_cup(saucer_root, cup_only_root, location=(0.175, -0.275, 0.0), scale=0.82, cup_rot_deg=-22.0)

    # 4. Open Curved Magazine with Progressive Left Page 01 & Exact 9:16 Portal Window on Right Page 02
    mag_root = bpy.data.objects.new("LuxuryMagazine", None)
    bpy.context.scene.collection.objects.link(mag_root)
    pw, ph = 0.240, 0.340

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

    # Left Page 01 (Curved Paper w/ Animated Trilingual Progression)
    mat_l, progs = build_trilingual_paper_mat()
    bm_l = bmesh.new()
    nx, ny = 24, 18
    grid_l = []
    for iy in range(ny + 1):
        row = []
        y = (iy / ny - 0.5) * ph
        for ix in range(nx + 1):
            u_frac = ix / nx
            x = -u_frac * pw
            arch_z = 0.010 + 0.011 * math.sin(min(1.0, u_frac * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * u_frac)
            row.append(bm_l.verts.new((x, y, arch_z)))
        grid_l.append(row)
    uv_l = bm_l.loops.layers.uv.new("UVMap")
    for iy in range(ny):
        for ix in range(nx):
            f = bm_l.faces.new((grid_l[iy][ix + 1], grid_l[iy][ix], grid_l[iy + 1][ix], grid_l[iy + 1][ix + 1]))
            for l in f.loops:
                co = l.vert.co
                l[uv_l].uv = (1.0 - abs(co.x) / pw, (co.y / ph) + 0.5)
    mesh_l = bpy.data.meshes.new("MagPageLeft01_Mesh")
    bm_l.to_mesh(mesh_l)
    bm_l.free()
    page_l = bpy.data.objects.new("MagPageLeft01", mesh_l)
    bpy.context.scene.collection.objects.link(page_l)
    for p in page_l.data.polygons:
        p.use_smooth = True
    page_l.data.materials.append(mat_l)
    page_l.parent = mag_root

    # Directional ink wipes (0% crossfade): Center-out Chrome/Seals (f=4..20) -> EN LTR (f=22..40) -> AR RTL (f=112..132) -> FR LTR (f=168..186)
    for idx, (f0, f1) in enumerate(((4, 20), (22, 40), (112, 132), (168, 186))):
        progs[idx].outputs[0].default_value = 0.0
        progs[idx].outputs[0].keyframe_insert("default_value", frame=f0)
        progs[idx].outputs[0].default_value = 1.0
        progs[idx].outputs[0].keyframe_insert("default_value", frame=f1)

    # Right Page 02 (Curved Border + Exact 9:16 Center Portal Quad for Dive-In)
    # Center of portal window: X = 0.125 (centered in right page), Y = 0.0, size W = 0.162, H = 0.288 (exact 9:16 = 0.5625!)
    mat_border, mat_win, mix_hold = build_portal_page_mats(str(ASSEMBLED_STILL))
    u0, u1 = 0.18, 0.855  # 0.675 * 0.240 = 0.162m wide
    v0, v1 = 0.0765, 0.9235  # 0.847 * 0.340 = 0.288m tall (exact 9:16 ratio!)
    portal_cx = 0.5 * (u0 + u1) * pw  # 0.1242m
    portal_cz = 0.017

    bm_r = bmesh.new()
    nx_r, ny_r = 28, 22
    grid_r = []
    for iy in range(ny_r + 1):
        row = []
        v_frac = iy / ny_r
        y = (v_frac - 0.5) * ph
        for ix in range(nx_r + 1):
            u_frac = ix / nx_r
            x = u_frac * pw
            arch_z = 0.010 + 0.011 * math.sin(min(1.0, u_frac * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * u_frac)
            row.append(bm_r.verts.new((x, y, arch_z)))
        grid_r.append(row)
    uv_r = bm_r.loops.layers.uv.new("UVMap")
    for iy in range(ny_r):
        vmid = (iy + 0.5) / ny_r
        for ix in range(nx_r):
            umid = (ix + 0.5) / nx_r
            in_win = (u0 <= umid <= u1) and (v0 <= vmid <= v1)
            f = bm_r.faces.new((grid_r[iy][ix], grid_r[iy][ix + 1], grid_r[iy + 1][ix + 1], grid_r[iy + 1][ix]))
            f.material_index = 1 if in_win else 0
            for l in f.loops:
                co = l.vert.co
                uu = abs(co.x) / pw
                vv = (co.y / ph) + 0.5
                if in_win:
                    l[uv_r].uv = ((uu - u0) / (u1 - u0), (vv - v0) / (v1 - v0))
                else:
                    l[uv_r].uv = (uu, vv)
    mesh_r = bpy.data.meshes.new("MagPageRight02_Mesh")
    bm_r.to_mesh(mesh_r)
    bm_r.free()
    page_r = bpy.data.objects.new("MagPageRight02", mesh_r)
    bpy.context.scene.collection.objects.link(page_r)
    for p in page_r.data.polygons:
        p.use_smooth = True
    page_r.data.materials.append(mat_border)
    page_r.data.materials.append(mat_win)
    page_r.parent = mag_root

    # Portal Holdout awakens cleanly at f=235 (no partial alpha ghosting over differing studio scale)
    mix_hold.inputs["Fac"].default_value = 0.0
    mix_hold.inputs["Fac"].keyframe_insert("default_value", frame=234)
    mix_hold.inputs["Fac"].default_value = 1.0
    mix_hold.inputs["Fac"].keyframe_insert("default_value", frame=235)

    # 5. Steadicam Slider (desk lights already set up by setup_desk_candle_and_lights)

    # 6. Steadicam Slider -> Smooth Dive Landing EXACTLY at 720x1280 Portal Match on f=266 (0px overshoot!)
    cam = setup_camera((0.0, -0.78, 1.00), (0.0, 0.02, 0.03), lens=38.0, fstop=2.8, use_dof=True)
    tgt = cam.constraints["Track To"].target

    # Frame 253 earlier had Z ~ 0.37m -> exact 720x1280 edge match! So f=266 settles gently onto (portal_cx, -0.002, 0.376), lens=46.0!
    cam_keys = [
        (1, (-0.08, -0.74, 0.96), (-0.04, 0.02, 0.03), 38.0),
        (165, (0.01, -0.72, 0.94), (0.01, 0.02, 0.03), 38.0),
        (225, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (248, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (266, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
    ]
    for kf, loc, tloc, fl in cam_keys:
        cam.location = Vector(loc)
        cam.keyframe_insert("location", frame=kf)
        tgt.location = Vector(tloc)
        tgt.keyframe_insert("location", frame=kf)
        cam.data.lens = fl
        cam.data.keyframe_insert("lens", frame=kf)

    if sc.frame_start == 1 and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)

    # Export exact screen-space 2D pixel corners (TL, TR, BR, BL) of Right Page 02 portal window for f=234..266
    # Matching the exact arch_z curvature formula of Right Page 02!
    def win_pt_world(uf: float, vf: float) -> Vector:
        px = uf * pw
        py = (vf - 0.5) * ph
        pz = 0.010 + 0.011 * math.sin(min(1.0, uf * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * uf)
        return mag_root.matrix_world @ Vector((px, py, pz))

    corners_3d = [
        win_pt_world(u0, v1),  # TL (u0, max Y)
        win_pt_world(u1, v1),  # TR (u1, max Y)
        win_pt_world(u1, v0),  # BR (u1, min Y)
        win_pt_world(u0, v0),  # BL (u0, min Y)
    ]
    corners_map: dict[str, list[list[float]]] = {}
    for ff in range(234, 267):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        pts_2d = []
        for c3 in corners_3d:
            ndc = world_to_camera_view(sc, cam, c3)
            # PIL image coords: origin top-left (x in [0..720], y in [0..1280])
            pts_2d.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
        corners_map[str(ff)] = pts_2d
    CORNERS_JSON.parent.mkdir(parents=True, exist_ok=True)
    CORNERS_JSON.write_text(json.dumps(corners_map, indent=2), encoding="utf-8")

    check_only = os.environ.get("DESK_CHECK_FRAMES", "")
    if check_only:
        check_dir = V2_ROOT / "stills" / "desk_check"
        check_dir.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            sc.render.filepath = str(check_dir / f"desk_f{cf:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("DESK CHECK CORNERS[266]:", corners_map.get("266"))
        return

    sc.frame_set(sc.frame_start)
    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    print(f"[Shot 1 Desk v2] Rendered 266 frames in {dt:.1f}s ({dt/266:.2f}s/f)")


if __name__ == "__main__":
    main()
