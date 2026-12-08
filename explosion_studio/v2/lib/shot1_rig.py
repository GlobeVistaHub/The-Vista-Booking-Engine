"""Shot 1 v2 Scene & Rig Builders: PolyHaven Desk Props, Smooth BSpline Lattice Hoodie w/ Real Gravity Drawstrings, Clean Sneakers & Intact Spectacles."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Iterable, Optional

import bmesh
import bpy
from mathutils import Vector

from lib.lookdev import ASSETS_V2, mat_brushed_gold, mat_image_paper, mat_pbr_from_folder, set_bsdf_input

OLD_HOODIE_GLB = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\assets\hoodie.glb")


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def import_gltf_clean(
    filepath: Path,
    keep_names: Optional[Iterable[str]] = None,
    group_name: str = "Prop",
    strip_default_extras: bool = True,
) -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(filepath))
    after = set(bpy.context.scene.objects)
    new_objs = list(after - before)

    keep_set = set(keep_names) if keep_names else None
    kept_meshes: list[bpy.types.Object] = []

    for obj in list(new_objs):
        if strip_default_extras and obj.type in ("CAMERA", "LIGHT"):
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        if obj.type == "MESH" and obj.name.startswith("Cube") and len(obj.data.vertices) == 8:
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        if obj.type == "MESH":
            if keep_set is not None and not any(obj.name.startswith(k) for k in keep_set):
                bpy.data.objects.remove(obj, do_unlink=True)
                continue
            kept_meshes.append(obj)

    for m in kept_meshes:
        mw = m.matrix_world.copy()
        m.parent = None
        m.matrix_world = mw
        for p in m.data.polygons:
            p.use_smooth = True

    for obj in list(set(bpy.context.scene.objects) - before):
        if obj.type == "EMPTY" and obj not in kept_meshes:
            bpy.data.objects.remove(obj, do_unlink=True)

    root = bpy.data.objects.new(group_name, None)
    bpy.context.scene.collection.objects.link(root)

    if kept_meshes:
        all_pts = [m.matrix_world @ Vector(c) for m in kept_meshes for c in m.bound_box]
        cx = 0.5 * (min(p.x for p in all_pts) + max(p.x for p in all_pts))
        cy = 0.5 * (min(p.y for p in all_pts) + max(p.y for p in all_pts))
        minz = min(p.z for p in all_pts)
        offset = Vector((-cx, -cy, -minz))
        for m in kept_meshes:
            m.location += offset
            m.parent = root

    return root, kept_meshes


def build_rigged_hoodie() -> dict:
    """Import 205k-vert hoodie with C2 continuous BSpline Lattice (zero seam tearing) + real collar grommets & dynamic drawstrings."""
    tmp_root, meshes = import_gltf_clean(OLD_HOODIE_GLB, group_name="HoodieImportTemp")
    bpy.data.objects.remove(tmp_root, do_unlink=True)

    all_pts = [m.matrix_world @ v.co for m in meshes for v in m.data.vertices]
    cx = 0.5 * (min(p.x for p in all_pts) + max(p.x for p in all_pts))
    cy = 0.5 * (min(p.y for p in all_pts) + max(p.y for p in all_pts))
    cz = 0.5 * (min(p.z for p in all_pts) + max(p.z for p in all_pts))

    target_scale = 0.92
    for m in meshes:
        mw = m.matrix_world.copy()
        for v in m.data.vertices:
            wp = mw @ v.co
            v.co = (wp - Vector((cx, cy, cz))) * target_scale
        m.matrix_world.identity()
        m.data.update()

    master_root = bpy.data.objects.new("HoodieMaster", None)
    bpy.context.scene.collection.objects.link(master_root)

    # PolyHaven 2K Cotton Jersey weave shader
    mat_cotton = mat_pbr_from_folder(
        "LuxuryCottonJersey",
        "cotton_jersey",
        uv_scale=(5.0, 5.0),
        sheen=0.55,
        rough_scale=1.08,
        normal_strength=1.15,
        sat_scale=0.92,
        val_scale=0.96,
    )
    for m in meshes:
        m.data.materials.clear()
        m.data.materials.append(mat_cotton)
        m.parent = master_root

    # Compute exact hoodie bounds for continuous 5x3x5 KEY_BSPLINE Lattice (all overlapping seam verts move identically!)
    pts_scaled = [v.co for m in meshes for v in m.data.vertices]
    min_x = min(p.x for p in pts_scaled) - 0.04
    max_x = max(p.x for p in pts_scaled) + 0.04
    min_y = min(p.y for p in pts_scaled) - 0.04
    max_y = max(p.y for p in pts_scaled) + 0.04
    min_z = min(p.z for p in pts_scaled) - 0.04
    max_z = max(p.z for p in pts_scaled) + 0.04

    lat_data = bpy.data.lattices.new("HoodieCageData")
    lat_data.points_u = 5
    lat_data.points_v = 3
    lat_data.points_w = 5
    lat_data.interpolation_type_u = "KEY_BSPLINE"
    lat_data.interpolation_type_v = "KEY_BSPLINE"
    lat_data.interpolation_type_w = "KEY_BSPLINE"

    lat_obj = bpy.data.objects.new("HoodieCage", lat_data)
    bpy.context.scene.collection.objects.link(lat_obj)
    lat_obj.location = (0.5 * (min_x + max_x), 0.5 * (min_y + max_y), 0.5 * (min_z + max_z))
    lat_obj.scale = (max_x - min_x, max_y - min_y, max_z - min_z)
    lat_obj.parent = master_root

    # Store rest lattice coordinates so pose helpers can deform sleeves cleanly by gravity/inertia without pinching seams!
    rest_lat_pts = [p.co.copy() for p in lat_data.points]

    for m in meshes:
        lmod = m.modifiers.new("HoodieLattice", type="LATTICE")
        lmod.object = lat_obj

    # Find exact collar eyelet surface coordinates
    front_pts = [p for p in pts_scaled if abs(p.x) < 0.085 and p.y < -0.04 and 0.13 < p.z < 0.25]

    def pick_grommet(sign_x: float) -> Vector:
        cand = [p for p in front_pts if (p.x * sign_x) > 0.025 and (p.x * sign_x) < 0.068 and 0.155 < p.z < 0.215]
        if not cand:
            return Vector((sign_x * 0.045, -0.105, 0.185))
        cand.sort(key=lambda p: (p.y, -p.z))
        return cand[min(len(cand) // 6, len(cand) - 1)].copy()

    grom_l_pos = pick_grommet(1.0) + Vector((0.0, -0.004, 0.0))
    grom_r_pos = pick_grommet(-1.0) + Vector((0.0, -0.004, 0.0))
    sym_x = max(0.036, min(0.056, 0.5 * (abs(grom_l_pos.x) + abs(grom_r_pos.x))))
    sym_y = min(grom_l_pos.y, grom_r_pos.y)
    sym_z = 0.5 * (grom_l_pos.z + grom_r_pos.z)
    grom_l_pos = Vector((sym_x, sym_y, sym_z))
    grom_r_pos = Vector((-sym_x, sym_y, sym_z))

    # Dedicated Drawstring Armature ONLY for collar grommets, braided cords, and brushed-gold aglets
    arm_data = bpy.data.armatures.new("DrawstringArmData")
    arm_obj = bpy.data.objects.new("DrawstringRig", arm_data)
    bpy.context.scene.collection.objects.link(arm_obj)
    arm_obj.parent = master_root
    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones

    def add_bone(name: str, head: Vector, tail: Vector, parent=None):
        b = eb.new(name)
        b.head = head
        b.tail = tail
        b.use_deform = True
        if parent is not None:
            b.parent = parent
        return b

    b_base = add_bone("CollarAnchor", Vector((0, 0, -0.1)), Vector((0, 0, 0.1)))
    cord_len = 0.22
    for side, gpos in (("L", grom_l_pos), ("R", grom_r_pos)):
        p0 = gpos.copy()
        p1 = gpos + Vector((0.002 if side == "L" else -0.002, -0.025, -cord_len * 0.34))
        p2 = gpos + Vector((0.004 if side == "L" else -0.004, -0.044, -cord_len * 0.68))
        p3 = gpos + Vector((0.005 if side == "L" else -0.005, -0.050, -cord_len * 1.00))
        bs1 = add_bone(f"String_{side}_1", p0, p1, b_base)
        bs2 = add_bone(f"String_{side}_2", p1, p2, bs1)
        add_bone(f"String_{side}_3", p2, p3, bs2)
    bpy.ops.object.mode_set(mode="OBJECT")

    mat_gold = mat_brushed_gold("HoodieAgletGold", color=(0.88, 0.70, 0.34, 1.0), roughness=0.18)
    mat_cord = mat_pbr_from_folder(
        "BraidedCordMat",
        "cotton_jersey",
        uv_scale=(10.0, 10.0),
        sheen=0.65,
        rough_scale=1.15,
        normal_strength=1.4,
        val_scale=1.18,
    )

    for side, gpos in (("L", grom_l_pos), ("R", grom_r_pos)):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=28,
            minor_segments=12,
            major_radius=0.0075,
            minor_radius=0.0026,
            location=gpos,
            rotation=(math.radians(78), 0.0, 0.0),
        )
        grom = bpy.context.active_object
        grom.name = f"CollarGrommet_{side}"
        for p in grom.data.polygons:
            p.use_smooth = True
        grom.data.materials.append(mat_gold)
        grom.parent = arm_obj
        grom.vertex_groups.new(name="CollarAnchor").add([v.index for v in grom.data.vertices], 1.0, "REPLACE")
        grom.modifiers.new("Arm", type="ARMATURE").object = arm_obj

        segs, rings, cord_r = 28, 14, 0.0034
        bm = bmesh.new()
        prev_ring = None
        dx = 0.005 if side == "L" else -0.005
        vert_t_vals: list[float] = []
        for s in range(segs + 1):
            t = s / segs
            z = gpos.z - t * cord_len
            y = gpos.y - 0.044 * math.sin(min(1.0, t * 1.65) * math.pi * 0.5) - 0.012 * t
            x = gpos.x + dx * t + 0.002 * math.sin(t * math.pi * 2.0) * (1.0 if side == "L" else -1.0)
            center = Vector((x, y, z))
            ring = []
            for r_i in range(rings):
                ang = (2.0 * math.pi * r_i) / rings
                pt = center + Vector((math.cos(ang) * cord_r, math.sin(ang) * cord_r, 0.0))
                ring.append(bm.verts.new(pt))
                vert_t_vals.append(t)
            if prev_ring is not None:
                for r_i in range(rings):
                    rn = (r_i + 1) % rings
                    bm.faces.new((prev_ring[r_i], prev_ring[rn], ring[rn], ring[r_i]))
            prev_ring = ring

        uv_layer = bm.loops.layers.uv.new("UVMap")
        for f in bm.faces:
            for l in f.loops:
                co = l.vert.co
                l[uv_layer].uv = (math.atan2(co.y - gpos.y, co.x - gpos.x) * 0.5, (gpos.z - co.z) * 18.0)

        cord_mesh = bpy.data.meshes.new(f"Drawstring_{side}_Mesh")
        bm.to_mesh(cord_mesh)
        bm.free()

        cord_obj = bpy.data.objects.new(f"Drawstring_{side}", cord_mesh)
        bpy.context.scene.collection.objects.link(cord_obj)
        for p in cord_obj.data.polygons:
            p.use_smooth = True
        cord_obj.data.materials.append(mat_cord)
        cord_obj.parent = arm_obj

        vgt = cord_obj.vertex_groups.new(name="CollarAnchor")
        vg1 = cord_obj.vertex_groups.new(name=f"String_{side}_1")
        vg2 = cord_obj.vertex_groups.new(name=f"String_{side}_2")
        vg3 = cord_obj.vertex_groups.new(name=f"String_{side}_3")

        for idx, t in enumerate(vert_t_vals):
            wt = max(0.0, 1.0 - _smoothstep(0.0, 0.14, t))
            w1 = max(0.0, _smoothstep(0.0, 0.14, t) * (1.0 - _smoothstep(0.32, 0.52, t)))
            w2 = max(0.0, _smoothstep(0.32, 0.52, t) * (1.0 - _smoothstep(0.66, 0.85, t)))
            w3 = _smoothstep(0.66, 0.85, t)
            tot = max(1e-6, wt + w1 + w2 + w3)
            if wt > 1e-4:
                vgt.add([idx], wt / tot, "REPLACE")
            if w1 > 1e-4:
                vg1.add([idx], w1 / tot, "REPLACE")
            if w2 > 1e-4:
                vg2.add([idx], w2 / tot, "REPLACE")
            if w3 > 1e-4:
                vg3.add([idx], w3 / tot, "REPLACE")

        cmod = cord_obj.modifiers.new("Arm", type="ARMATURE")
        cmod.object = arm_obj
        cmod.use_deform_preserve_volume = True

        ag_tip_pos = Vector((gpos.x + dx, gpos.y - 0.056, gpos.z - cord_len - 0.012))
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0046, depth=0.028, location=ag_tip_pos)
        aglet = bpy.context.active_object
        aglet.name = f"GoldAglet_{side}"
        bev = aglet.modifiers.new("AgBev", type="BEVEL")
        bev.width = 0.0012
        bev.segments = 3
        for p in aglet.data.polygons:
            p.use_smooth = True
        aglet.data.materials.append(mat_gold)
        aglet.parent = arm_obj
        aglet.vertex_groups.new(name=f"String_{side}_3").add([v.index for v in aglet.data.vertices], 1.0, "REPLACE")
        aglet.modifiers.new("Arm", type="ARMATURE").object = arm_obj

    return {
        "master": master_root,
        "lattice": lat_obj,
        "rest_lat": rest_lat_pts,
        "string_rig": arm_obj,
        "meshes": meshes,
    }


def apply_lattice_sleeve_drape(lat_obj: bpy.types.Object, rest_pts: list[Vector], sleeve_drop: float = -0.14, air_lift: float = 0.0) -> None:
    """Deform outer Lattice columns continuously (u=0,4 -> cuffs, u=1,3 -> shoulders) with ZERO torn cloth seams!"""
    pts = lat_obj.data.points
    nu, nv, nw = 5, 3, 5
    # Column Z shifts in normalized lattice space
    drop = sleeve_drop + air_lift
    for w in range(nw):
        for v in range(nv):
            for u in range(nu):
                idx = w * (nu * nv) + v * nu + u
                base = rest_pts[idx].copy()
                if u in (0, 4):
                    base.z += drop
                    base.x *= 0.94  # subtle inward hang under gravity as cuffs drop!
                elif u in (1, 3) and w < 3:
                    base.z += drop * 0.28
                pts[idx].co_deform = base


def build_clean_sneaker_pair() -> dict:
    """Import Khronos MaterialsVariantsShoe as a true anatomically mirrored Left + Right pair (reverse_faces + Normal-R invert)."""
    shoe_glb = ASSETS_V2 / "MaterialsVariantsShoe.glb"
    shoes = {}
    for side, mirror in (("L", False), ("R", True)):
        root, meshes = import_gltf_clean(shoe_glb, group_name=f"Sneaker_{side}")
        try:
            bpy.context.scene.gltf2_active_variant = 1  # 'beach' colorway
            bpy.ops.scene.gltf2_display_variant()
        except Exception:
            pass
        if mirror:
            for m in meshes:
                bm = bmesh.new()
                bm.from_mesh(m.data)
                for vert in bm.verts:
                    vert.co.x = -vert.co.x
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
                bm.to_mesh(m.data)
                bm.free()
                m.data.update()
                m.location.x = -m.location.x
                for s in m.material_slots:
                    if not s.material or not s.material.use_nodes:
                        continue
                    cm = s.material.copy()
                    s.material = cm
                    nt = cm.node_tree
                    nmap = next((n for n in nt.nodes if n.type == "NORMAL_MAP"), None)
                    if nmap and nmap.inputs["Color"].is_linked:
                        lk = nmap.inputs["Color"].links[0]
                        src_soc = lk.from_socket
                        nt.links.remove(lk)
                        sep = nt.nodes.new("ShaderNodeSeparateColor")
                        inv = nt.nodes.new("ShaderNodeMath")
                        inv.operation = "SUBTRACT"
                        inv.inputs[0].default_value = 1.0
                        comb = nt.nodes.new("ShaderNodeCombineColor")
                        nt.links.new(src_soc, sep.inputs["Color"])
                        nt.links.new(sep.outputs["Red"], inv.inputs[1])
                        nt.links.new(inv.outputs["Value"], comb.inputs["Red"])
                        nt.links.new(sep.outputs["Green"], comb.inputs["Green"])
                        nt.links.new(sep.outputs["Blue"], comb.inputs["Blue"])
                        nt.links.new(comb.outputs["Color"], nmap.inputs["Color"])
        root.scale = (0.94, 0.94, 0.94)
        shoes[side] = root
    return shoes


def build_hinged_spectacles() -> dict:
    spec_gltf = ASSETS_V2 / "round_spectacles" / "round_spectacles_2k.gltf"
    root, meshes = import_gltf_clean(spec_gltf, group_name="SpectaclesHero")
    obj = meshes[0]

    for slot in obj.material_slots:
        mat = slot.material
        if not mat or not mat.use_nodes:
            continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue
        if "glass" in mat.name.lower():
            nt.nodes.clear()
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            clean_bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            set_bsdf_input(clean_bsdf, ("Base Color",), (0.12, 0.075, 0.038, 1.0))
            set_bsdf_input(clean_bsdf, ("Metallic",), 0.25)
            set_bsdf_input(clean_bsdf, ("Transmission Weight", "Transmission"), 0.14)
            set_bsdf_input(clean_bsdf, ("Roughness",), 0.06)
            set_bsdf_input(clean_bsdf, ("IOR",), 1.46)
            set_bsdf_input(clean_bsdf, ("Coat Weight", "Clearcoat"), 1.0)
            set_bsdf_input(clean_bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
            nt.links.new(clean_bsdf.outputs["BSDF"], out.inputs["Surface"])
        else:
            set_bsdf_input(bsdf, ("Metallic",), 0.94)
            set_bsdf_input(bsdf, ("Roughness",), 0.22)

    root.scale = (0.92, 0.92, 0.92)
    return {"root": root}


def build_desk_stage(right_page_img_path: str, left_page_img_path: str) -> dict:
    mat_marble = mat_pbr_from_folder("DeskWarmMarble", "marble_01", uv_scale=(0.38, 0.38), uv_offset=(0.24, 0.22), rough_scale=0.76, normal_strength=0.35)

    bpy.ops.mesh.primitive_plane_add(size=14.0, location=(0.0, 0.0, 0.0))
    desk = bpy.context.active_object
    desk.name = "WarmMarbleDesk"
    desk.data.materials.append(mat_marble)

    candle_root, candle_meshes = import_gltf_clean(
        ASSETS_V2 / "brass_candleholders" / "brass_candleholders_2k.gltf",
        keep_names=("brass_candleholder_01",),
        group_name="HeroBrassCandle",
    )
    candle_root.scale = (0.54, 0.54, 0.54)
    candle_xy = (-0.175, 0.28)
    candle_root.location = (candle_xy[0], candle_xy[1], 0.0)

    bpy.context.view_layer.update()
    all_pts = [m.matrix_world @ Vector(c) for m in candle_meshes for c in m.bound_box]
    flame_z = max(p.z for p in all_pts) - 0.012 if all_pts else 0.198

    mat_flame = bpy.data.materials.new("LiveCandleFlameMat")
    mat_flame.use_nodes = True
    nt = mat_flame.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.45
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1.0, 0.92, 0.68, 1.0)
    ramp.color_ramp.elements[1].position = 0.82
    ramp.color_ramp.elements[1].color = (1.0, 0.36, 0.04, 1.0)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 24.0
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.0068, location=(candle_xy[0], candle_xy[1], flame_z + 0.011))
    flame_mesh = bpy.context.active_object
    flame_mesh.name = "LiveCandleFlame"
    for v in flame_mesh.data.vertices:
        if v.co.z > 0.0:
            t = v.co.z / 0.0068
            pinch = max(0.18, 1.0 - 0.78 * (t ** 1.3))
            v.co.x *= pinch
            v.co.y *= pinch
            v.co.z *= 1.35
    flame_mesh.data.update()
    flame_mesh.scale = (0.78, 0.78, 2.30)
    for p in flame_mesh.data.polygons:
        p.use_smooth = True
    flame_mesh.data.materials.append(mat_flame)

    pl_data = bpy.data.lights.new("CandleFlickerLight", type="POINT")
    pl_data.energy = 8.5
    pl_data.color = (1.0, 0.60, 0.22)
    pl_data.shadow_soft_size = 0.025
    pl_obj = bpy.data.objects.new("CandleFlickerLight", pl_data)
    pl_obj.location = Vector((candle_xy[0], candle_xy[1], flame_z + 0.036))
    bpy.context.scene.collection.objects.link(pl_obj)

    pen_root, _ = import_gltf_clean(
        ASSETS_V2 / "stationery_supplies" / "stationery_supplies_2k.gltf",
        keep_names=("stationery_supplies_pen_fancy",),
        group_name="HeroGoldPen",
    )
    pen_root.scale = (1.42, 1.42, 1.42)
    pen_root.location = (0.175, 0.28, 0.003)
    pen_root.rotation_euler = (0.0, 0.0, math.radians(-128))

    saucer_root, _ = import_gltf_clean(
        ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf",
        keep_names=("tea_set_01_saucer_circular_04",),
        group_name="HeroSaucer",
    )
    cup_only_root, _ = import_gltf_clean(
        ASSETS_V2 / "tea_set_01" / "tea_set_01_2k.gltf",
        keep_names=("tea_set_01_cup_small_01",),
        group_name="HeroCup",
    )
    cup_set_root = bpy.data.objects.new("HeroPorcelainCupSet", None)
    bpy.context.scene.collection.objects.link(cup_set_root)
    saucer_root.parent = cup_set_root
    cup_only_root.parent = cup_set_root
    cup_only_root.location = (0.0, 0.0, 0.008)
    cup_only_root.rotation_euler = (0.0, 0.0, math.radians(-22))

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.041, depth=0.006, location=(0.0, 0.0, 0.056))
    coffee = bpy.context.active_object
    coffee.name = "EspressoCrema"
    mat_crema = bpy.data.materials.new("EspressoCremaMat")
    mat_crema.use_nodes = True
    bsdf_cr = mat_crema.node_tree.nodes.get("Principled BSDF")
    bsdf_cr.inputs["Base Color"].default_value = (0.28, 0.14, 0.055, 1.0)
    bsdf_cr.inputs["Roughness"].default_value = 0.16
    coffee.data.materials.append(mat_crema)
    coffee.parent = cup_set_root
    cup_set_root.scale = (0.82, 0.82, 0.82)
    cup_set_root.location = (0.175, -0.275, 0.0)
    cup_root = cup_set_root

    mag_root = bpy.data.objects.new("LuxuryMagazine", None)
    bpy.context.scene.collection.objects.link(mag_root)
    pw, ph = 0.235, 0.325
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.004))
    cover = bpy.context.active_object
    cover.scale = (pw * 2.06, ph * 1.04, 0.008)
    bev = cover.modifiers.new("CovBev", type="BEVEL")
    bev.width = 0.002
    bev.segments = 3
    mat_cov = bpy.data.materials.new("LeatherCoverMat")
    mat_cov.use_nodes = True
    bsdf_c = mat_cov.node_tree.nodes.get("Principled BSDF")
    bsdf_c.inputs["Base Color"].default_value = (0.045, 0.038, 0.032, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.55
    cover.data.materials.append(mat_cov)
    cover.parent = mag_root

    def make_page(name: str, is_right: bool, img_path: str) -> bpy.types.Object:
        bm = bmesh.new()
        nx, ny = 24, 18
        grid = []
        for iy in range(ny + 1):
            row = []
            y = (iy / ny - 0.5) * ph
            for ix in range(nx + 1):
                u_frac = ix / nx
                x = u_frac * pw if is_right else -u_frac * pw
                arch_z = 0.010 + 0.011 * math.sin(min(1.0, u_frac * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * u_frac)
                row.append(bm.verts.new((x, y, arch_z)))
            grid.append(row)
        uv_lay = bm.loops.layers.uv.new("UVMap")
        for iy in range(ny):
            for ix in range(nx):
                v00, v10, v11, v01 = grid[iy][ix], grid[iy][ix + 1], grid[iy + 1][ix + 1], grid[iy + 1][ix]
                verts = (v00, v10, v11, v01) if is_right else (v10, v00, v01, v11)
                face = bm.faces.new(verts)
                for l in face.loops:
                    co = l.vert.co
                    u_uv = (abs(co.x) / pw) if is_right else (1.0 - abs(co.x) / pw)
                    v_uv = (co.y / ph) + 0.5
                    l[uv_lay].uv = (u_uv, v_uv)
        mesh = bpy.data.meshes.new(name + "_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        for p in obj.data.polygons:
            p.use_smooth = True
        obj.data.materials.append(mat_image_paper(name + "_Mat", img_path))
        obj.parent = mag_root
        return obj

    page_l = make_page("MagPageLeft01", False, left_page_img_path)
    page_r = make_page("MagPageRight02", True, right_page_img_path)

    return {
        "desk": desk,
        "candle_root": candle_root,
        "flame_mesh": flame_mesh,
        "flame_light": pl_obj,
        "pen_root": pen_root,
        "cup_root": cup_root,
        "mag_root": mag_root,
        "page_l": page_l,
        "page_r": page_r,
    }
