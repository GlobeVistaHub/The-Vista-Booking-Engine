"""Procedural Sculpted Bisque-Porcelain Atelier Sprite Figurine (Closing Desk Mascot)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

_V2_ROOT = str(Path(__file__).resolve().parent.parent)
if _V2_ROOT not in sys.path:
    sys.path.insert(0, _V2_ROOT)

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from lib.lookdev import add_area_light, clear_scene, configure_eevee, mat_brushed_gold, set_bsdf_input, setup_camera, setup_studio_hdri


def _smooth_subsurf(obj: bpy.types.Object, levels: int = 2) -> None:
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True
        sub = obj.modifiers.new(name="Subsurf", type="SUBSURF")
        sub.levels = levels
        sub.render_levels = levels


def _mat_porcelain(name: str, color: tuple[float, float, float], rough: float = 0.36, sss: float = 0.12, coat: float = 0.28) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.52)
    set_bsdf_input(bsdf, ("Subsurface Weight", "Subsurface"), sss)
    set_bsdf_input(bsdf, ("Subsurface Radius",), Vector((0.35, 0.45, 0.70)))
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), coat)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.14)
    return mat


def _mat_obsidian_eye(name: str = "SpriteEyeIris") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.015, 0.014, 0.018, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 1.0)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.02)
    return mat


def _build_lathe_mesh(name: str, profile_rz: list[tuple[float, float]], segs: int = 28, mat: bpy.types.Material | None = None) -> bpy.types.Object:
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        if r <= 1e-6:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            row = []
            for k in range(segs):
                a = (2.0 * math.pi * k) / segs
                row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(row)

    for idx in range(len(rings) - 1):
        r0, r1 = rings[idx], rings[idx + 1]
        if len(r0) == 1 and len(r1) > 1:
            for k in range(segs):
                bm.faces.new((r0[0], r1[(k + 1) % segs], r1[k]))
        elif len(r0) > 1 and len(r1) == 1:
            for k in range(segs):
                bm.faces.new((r0[k], r0[(k + 1) % segs], r1[0]))
        else:
            for k in range(segs):
                kn = (k + 1) % segs
                bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    _smooth_subsurf(obj, levels=2)
    return obj


def _build_curved_limb(
    name: str,
    pts_radius: list[tuple[Vector, float]],
    mat: bpy.types.Material,
    ring_segs: int = 16,
) -> bpy.types.Object:
    """Swept organic rounded limb / cap tube with hemispherical ends."""
    curve = bpy.data.curves.new(f"{name}_Curve", type="CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 14
    curve.bevel_resolution = 4
    curve.use_fill_caps = True
    spl = curve.splines.new("NURBS")
    spl.points.add(len(pts_radius) - 1)
    for idx, (pt, rad) in enumerate(pts_radius):
        spl.points[idx].co = (pt.x, pt.y, pt.z, 1.0)
        spl.points[idx].radius = rad
    spl.use_endpoint_u = True
    curve.bevel_depth = 1.0
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _add_capsule_to_bm(bm: bmesh.types.BMesh, p0: Vector, p1: Vector, r0: float, r1: float, segs: int = 16, cap_rings: int = 4) -> None:
    """Append an airtight smooth tapered capsule between p0 and p1 into an existing BMesh."""
    axis = p1 - p0
    length = axis.length
    if length < 1e-6:
        return
    ez = axis.normalized()
    ref = Vector((1.0, 0.0, 0.0)) if abs(ez.x) < 0.85 else Vector((0.0, 1.0, 0.0))
    ex = ez.cross(ref).normalized()
    ey = ez.cross(ex).normalized()

    def ring_at(center: Vector, rad: float, offset_n: float = 0.0) -> list[bmesh.types.BMVert]:
        c = center + ez * offset_n
        return [
            bm.verts.new(c + ex * (rad * math.cos(2.0 * math.pi * k / segs)) + ey * (rad * math.sin(2.0 * math.pi * k / segs)))
            for k in range(segs)
        ]

    # Bottom hemispherical cap -> barrel rings -> top hemispherical cap
    rings = []
    v_bot = bm.verts.new(p0 - ez * r0)
    for ci in range(1, cap_rings):
        ang = -0.5 * math.pi + (0.5 * math.pi * ci) / cap_rings
        rings.append(ring_at(p0, r0 * math.cos(ang), r0 * math.sin(ang)))
    for bi in range(5):
        t = bi / 4.0
        rings.append(ring_at(p0.lerp(p1, t), r0 * (1.0 - t) + r1 * t, 0.0))
    for ci in range(1, cap_rings):
        ang = (0.5 * math.pi * ci) / cap_rings
        rings.append(ring_at(p1, r1 * math.cos(ang), r1 * math.sin(ang)))
    v_top = bm.verts.new(p1 + ez * r1)

    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((v_bot, rings[0][kn], rings[0][k]))
    for ri in range(len(rings) - 1):
        r_a, r_b = rings[ri], rings[ri + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r_a[k], r_a[kn], r_b[kn], r_b[k]))
    for k in range(segs):
        kn = (k + 1) % segs
        bm.faces.new((rings[-1][k], rings[-1][kn], v_top))


def _build_seamless_limb_capsule(
    name: str,
    p0: Vector,
    p1: Vector,
    r0: float,
    r1: float,
    mat: bpy.types.Material,
) -> bpy.types.Object:
    """Explicit quad-capsule limb with hemispherical end sockets (100% solid, zero seams or metaball holes)."""
    bm = bmesh.new()
    _add_capsule_to_bm(bm, p0, p1, r0, r1, segs=18, cap_rings=4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    _smooth_subsurf(obj, levels=1)
    return obj


def _build_skin_hand(
    name: str,
    mat: bpy.types.Material,
    side: str,
    finger_dir: Vector,
    palm_normal: Vector,
) -> bpy.types.Object:
    """Classic cartoon collectible hand: one watertight Skin-modifier mesh (wrist -> palm -> 3 chubby fingers + thumb).

    Canonical frame: fingers along -Z, palm faces -Y, thumb on the lateral side (+X right / -X left).
    The object is then rotated so -Z follows the real forearm direction and the palm faces `palm_normal`.
    Built at 10x scale (Skin modifier is unreliable at sub-millimetre radii) and scaled back down.
    """
    sgn = 1.0 if side == "R" else -1.0
    k = 10.0
    # (position, radius) in canonical frame, metres before the 10x build scale
    nodes = {
        "wrist": ((0.0, 0.0, 0.0006), 0.0021),
        "palm": ((0.0, 0.0, -0.0016), 0.0026),
        "knuckle": ((0.0, 0.0, -0.0032), 0.0024),
        # 3 chubby fingers (cartoon 3 + thumb), gently splayed & slightly curled toward the palm side (-Y)
        "f1a": ((-0.0015 * sgn, -0.0001, -0.0040), 0.00092),
        "f1b": ((-0.0021 * sgn, -0.0003, -0.0058), 0.00084),
        "f2a": ((0.0000, -0.0001, -0.0043), 0.00096),
        "f2b": ((0.0000, -0.0004, -0.0063), 0.00088),
        "f3a": ((0.0015 * sgn, -0.0001, -0.0040), 0.00090),
        "f3b": ((0.0020 * sgn, -0.0003, -0.0055), 0.00080),
        # Thumb springs from the lateral palm edge, angled out and slightly forward
        "t0": ((0.0018 * sgn, -0.0004, -0.0010), 0.00110),
        "t1": ((0.0032 * sgn, -0.0008, -0.0022), 0.00098),
        "t2": ((0.0038 * sgn, -0.0010, -0.0034), 0.00088),
    }
    edges = [
        ("wrist", "palm"), ("palm", "knuckle"),
        ("knuckle", "f1a"), ("f1a", "f1b"),
        ("knuckle", "f2a"), ("f2a", "f2b"),
        ("knuckle", "f3a"), ("f3a", "f3b"),
        ("palm", "t0"), ("t0", "t1"), ("t1", "t2"),
    ]
    keys = list(nodes.keys())
    idx = {key: i for i, key in enumerate(keys)}
    verts = [tuple(c * k for c in nodes[key][0]) for key in keys]
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    mesh.from_pydata(verts, [(idx[a], idx[b]) for a, b in edges], [])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    skin = obj.modifiers.new("Skin", type="SKIN")
    skin.branch_smoothing = 0.6
    skin.use_smooth_shade = True
    sv = mesh.skin_vertices[0].data
    for key in keys:
        r = nodes[key][1] * k
        sv[idx[key]].radius = (r, r)
    sv[idx["wrist"]].use_root = True

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier="Skin")

    # Flatten into a real hand (palm thinner than wide), then back to true scale
    for v in obj.data.vertices:
        v.co.y *= 0.62
        v.co /= k
    obj.data.update()
    for p in obj.data.polygons:
        p.use_smooth = True
    sub = obj.modifiers.new("Subsurf", type="SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    obj.data.materials.append(mat)

    # Orient: canonical -Z -> forearm direction, canonical -Y -> desired palm normal
    z_axis = -finger_dir.normalized()
    n = palm_normal - palm_normal.project(finger_dir)
    if n.length < 1e-6:
        n = Vector((0.0, -1.0, 0.0))
    y_axis = -n.normalized()
    x_axis = y_axis.cross(z_axis).normalized()
    y_axis = z_axis.cross(x_axis).normalized()
    rot = Matrix((x_axis, y_axis, z_axis)).transposed()
    obj.rotation_euler = rot.to_euler()
    return obj


def _build_sculpted_porcelain_hand(name: str, mat: bpy.types.Material, side: str = "R") -> bpy.types.Object:
    """(Legacy) capsule hand - superseded by `_build_skin_hand`."""
    sgn = 1.0 if side == "R" else -1.0
    bm = bmesh.new()

    # Tapered wrist-into-palm core (`z_scale` applied cleanly after building fingers so fingers stay round!)
    _add_capsule_to_bm(bm, Vector((0.0, 0.0012, 0.0)), Vector((0.0, -0.0026, 0.0)), 0.0022, 0.0033, segs=18, cap_rings=4)
    bmesh.ops.scale(bm, vec=Vector((1.12, 1.0, 0.62)), verts=bm.verts[:])

    # 4 friendly open-wave fingers anchored cleanly inside palm core (`smooth curved fingers`)
    fingers = [
        (-0.0022 * sgn, 0.0046, 0.0005, 0.00105),   # Index
        (-0.0007 * sgn, 0.0052, 0.0002, 0.00110),   # Middle
        (0.0009 * sgn, 0.0048, -0.0002, 0.00105),   # Ring
        (0.0023 * sgn, 0.0038, -0.0005, 0.00095),   # Little
    ]
    for fx, flen, fz, fr in fingers:
        p_root = Vector((fx * 0.65, -0.0018, fz * 0.3))
        p_tip = Vector((fx * 1.15, -0.0018 - flen, fz + 0.0005))
        _add_capsule_to_bm(bm, p_root, p_tip, fr * 1.08, fr * 0.85, segs=12, cap_rings=3)

    # Smooth curved opposable thumb anchored inside palm edge
    t_root = Vector((-0.0018 * sgn, -0.0006, 0.0004))
    t_mid = Vector((-0.0034 * sgn, -0.0020, 0.0014))
    t_tip = Vector((-0.0038 * sgn, -0.0034, 0.0022))
    _add_capsule_to_bm(bm, t_root, t_mid, 0.00125, 0.00115, segs=12, cap_rings=3)
    _add_capsule_to_bm(bm, t_mid, t_tip, 0.00115, 0.00092, segs=12, cap_rings=3)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    _smooth_subsurf(obj, levels=1)
    return obj


def build_closing_figurine(
    location: tuple[float, float, float] = (-0.172, -0.252, 0.0),
    rot_z_deg: float = 24.0,
    scale: float = 1.18,
) -> dict:
    """Build ~6.8 cm collectible porcelain Harfen W Laken Sprite ready for waving & blinking choreography."""
    mat_blue = _mat_porcelain("WedgwoodSapphirePorcelain", (0.11, 0.26, 0.56), rough=0.34, sss=0.14, coat=0.30)
    mat_ivory = _mat_porcelain("IvoryCreamBisque", (0.90, 0.85, 0.76), rough=0.40, sss=0.08, coat=0.22)
    mat_sclera = _mat_porcelain("PorcelainEyeWhite", (0.96, 0.94, 0.90), rough=0.08, sss=0.02, coat=0.80)
    mat_iris = _mat_obsidian_eye()
    mat_brass = mat_brushed_gold("SpriteCollectorBrass", color=(0.88, 0.69, 0.31, 1.0), roughness=0.20)

    root = bpy.data.objects.new("ClosingSpriteRoot", None)
    root.location = Vector(location)
    root.rotation_euler = (0.0, 0.0, math.radians(rot_z_deg))
    root.scale = (scale, scale, scale)
    bpy.context.scene.collection.objects.link(root)

    # 1. Chamfered Champagne-Brass Collector Medallion Base (flush z = 0..0.0032 m)
    coin = _build_lathe_mesh(
        "SpriteCoinBase",
        [(0.0, 0.0), (0.0165, 0.0), (0.0176, 0.0012), (0.0172, 0.0030), (0.0155, 0.0034), (0.0, 0.0034)],
        segs=40,
        mat=mat_brass,
    )
    coin.parent = root

    # 2. Body Pivot (centered atop coin for subtle breathe / greeting bow)
    body_pivot = bpy.data.objects.new("SpriteBodyPivot", None)
    body_pivot.location = (0.0, 0.0, 0.0033)
    bpy.context.scene.collection.objects.link(body_pivot)
    body_pivot.parent = root

    # Cute sturdy cream trousers & rounded boots
    for side_s, sx in (("L", -0.0052), ("R", 0.0052)):
        leg = _build_lathe_mesh(
            f"SpriteLeg_{side_s}",
            [(0.0, 0.0), (0.0046, 0.0), (0.0054, 0.0024), (0.0044, 0.0052), (0.0046, 0.0125), (0.0040, 0.0155), (0.0, 0.0155)],
            segs=20,
            mat=mat_ivory,
        )
        leg.location = (sx, 0.0, 0.0)
        leg.scale = (1.0, 1.32, 1.0)
        bpy.context.view_layer.update()
        leg.parent = body_pivot

        # Boot toe extending softly forward (-Y)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.0044, location=(sx * 1.05, -0.0038, 0.0028))
        toe = bpy.context.active_object
        toe.name = f"SpriteToe_{side_s}"
        toe.scale = (0.95, 1.28, 0.65)
        bpy.ops.object.transform_apply(scale=True)
        _smooth_subsurf(toe, levels=2)
        toe.data.materials.append(mat_ivory)
        toe.parent = body_pivot

    # Tailored ivory waist breeches merging smoothly into Wedgwood sapphire torso
    pelvis = _build_lathe_mesh(
        "SpritePelvis",
        [(0.0, 0.0115), (0.0098, 0.0125), (0.0115, 0.0168), (0.0108, 0.0205), (0.0, 0.0210)],
        segs=28,
        mat=mat_ivory,
    )
    pelvis.scale = (1.06, 0.94, 1.0)
    pelvis.parent = body_pivot

    torso = _build_lathe_mesh(
        "SpriteTorso",
        [(0.0, 0.0170), (0.0106, 0.0185), (0.0118, 0.0235), (0.0102, 0.0285), (0.0072, 0.0320), (0.0, 0.0325)],
        segs=28,
        mat=mat_blue,
    )
    torso.scale = (1.04, 0.92, 1.0)
    torso.parent = body_pivot

    # Snug brushed brass waist belt hugging ivory-sapphire waist seam
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.0100,
        minor_radius=0.0009,
        major_segments=32,
        minor_segments=10,
        location=(0.0, 0.0, 0.0192),
    )
    belt = bpy.context.active_object
    belt.name = "SpriteBrassBelt"
    belt.scale = (1.06, 0.94, 1.0)
    _smooth_subsurf(belt, levels=1)
    belt.data.materials.append(mat_brass)
    belt.parent = body_pivot

    # 3. Expressive Head Pivot (`z = 0.0315`) + Cute Bulbous Nose + Blinking Eyes + Phrygian Cap
    head_pivot = bpy.data.objects.new("SpriteHeadPivot", None)
    head_pivot.location = (0.0, -0.0005, 0.0315)
    bpy.context.scene.collection.objects.link(head_pivot)
    head_pivot.parent = body_pivot

    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.0112, location=(0.0, 0.0, 0.0085))
    head = bpy.context.active_object
    head.name = "SpriteHead"
    head.scale = (1.04, 0.98, 0.96)
    bpy.ops.object.transform_apply(scale=True)
    _smooth_subsurf(head, levels=2)
    head.data.materials.append(mat_blue)
    head.parent = head_pivot

    # Subtle gentle cheeks integrated smoothly into head contour
    for s_lbl, cx in (("L", -0.0056), ("R", 0.0056)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.0038, location=(cx, -0.0068, 0.0062))
        chk = bpy.context.active_object
        chk.name = f"SpriteCheek_{s_lbl}"
        _smooth_subsurf(chk, levels=1)
        chk.data.materials.append(mat_blue)
        chk.parent = head_pivot

    # Signature Smurf-proportioned rounded nose (`centered protruding softly -Y`)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=0.0040, location=(0.0, -0.0114, 0.0072))
    nose = bpy.context.active_object
    nose.name = "SpriteNose"
    nose.scale = (1.05, 1.18, 0.92)
    bpy.ops.object.transform_apply(scale=True)
    _smooth_subsurf(nose, levels=2)
    nose.data.materials.append(mat_blue)
    nose.parent = head_pivot

    # Soft welcoming warm smile arc below nose
    smile = _build_curved_limb(
        "SpriteSmile",
        [
            (Vector((-0.0042, -0.0102, 0.0038)), 0.00042),
            (Vector((-0.0020, -0.0108, 0.0029)), 0.00048),
            (Vector((0.0000, -0.0110, 0.0026)), 0.00050),
            (Vector((0.0020, -0.0108, 0.0029)), 0.00048),
            (Vector((0.0042, -0.0102, 0.0038)), 0.00042),
        ],
        mat=_mat_obsidian_eye("SpriteSmileMat"),
    )
    smile.parent = head_pivot

    # Expressive glossy eyes + animated eyelids for crisp natural blinks
    eyelids = []
    for s_lbl, ex, erot in (("L", -0.0034, math.radians(-8)), ("R", 0.0034, math.radians(8))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.0029, location=(ex, -0.0094, 0.0102))
        eyew = bpy.context.active_object
        eyew.name = f"SpriteEyeWhite_{s_lbl}"
        eyew.scale = (0.86, 0.72, 1.18)
        eyew.rotation_euler = (0.0, erot, 0.0)
        _smooth_subsurf(eyew, levels=1)
        eyew.data.materials.append(mat_sclera)
        eyew.parent = head_pivot

        bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.00175, location=(ex * 0.96, -0.0109, 0.0102))
        pupil = bpy.context.active_object
        pupil.name = f"SpritePupil_{s_lbl}"
        pupil.scale = (0.85, 0.68, 1.10)
        _smooth_subsurf(pupil, levels=1)
        pupil.data.materials.append(mat_iris)
        pupil.parent = head_pivot

        # Rotating upper eyelid shell (`x_rot = -48°` open -> `+14°` closed blink!)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.00325, location=(ex, -0.0094, 0.0102))
        lid = bpy.context.active_object
        lid.name = f"SpriteEyelid_{s_lbl}"
        lid.scale = (0.94, 0.80, 1.22)
        lid.rotation_euler = (math.radians(-48.0), erot, 0.0)
        bm_l = bmesh.new()
        bm_l.from_mesh(lid.data)
        del_v = [v for v in bm_l.verts if v.co.z < -0.0002]
        bmesh.ops.delete(bm_l, geom=del_v, context="VERTS")
        bm_l.to_mesh(lid.data)
        bm_l.free()
        _smooth_subsurf(lid, levels=1)
        lid.data.materials.append(mat_blue)
        lid.parent = head_pivot
        eyelids.append((lid, erot))

    # Signature Soft Folded Cream Ivory Phrygian Cap (`swept organic cap silhouette with drooping peak`)
    cap_pts = [
        (Vector((0.0, 0.0008, 0.0125)), 0.0114),
        (Vector((0.0, 0.0012, 0.0158)), 0.0115),
        (Vector((0.0005, 0.0016, 0.0198)), 0.0098),
        (Vector((0.0012, -0.0002, 0.0242)), 0.0072),
        (Vector((0.0018, -0.0046, 0.0265)), 0.0044),
        (Vector((0.0022, -0.0094, 0.0235)), 0.0026),
        (Vector((0.0024, -0.0114, 0.0205)), 0.0016),
    ]
    cap = _build_curved_limb("SpriteIvoryCap", cap_pts, mat=mat_ivory)
    cap.parent = head_pivot

    # Small brass atelier pin on cap brim
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0014, depth=0.0009, location=(-0.0068, -0.0085, 0.0168), rotation=(math.radians(70), 0.0, math.radians(-30)))
    pin = bpy.context.active_object
    pin.name = "SpriteCapBrassPin"
    _smooth_subsurf(pin, levels=1)
    pin.data.materials.append(mat_brass)
    pin.parent = head_pivot

    # 4. Explicit Airtight Quad-Capsule Arms & Symmetrical Open Porcelain Hands (both outside torso/hips)
    uarm_reach = (0.0052, -0.0006, -0.0052)
    farm_reach = (0.0026, -0.0022, -0.0056)

    # Left arm (exact X-mirror of Right arm: anchored at left shoulder, extending cleanly outside body with palm forward)
    sh_l = bpy.data.objects.new("Shoulder_L", None)
    sh_l.location = (-0.0094, -0.0004, 0.0276)
    bpy.context.scene.collection.objects.link(sh_l)
    sh_l.parent = body_pivot

    uarm_l_vec = Vector((-uarm_reach[0], uarm_reach[1], uarm_reach[2]))
    uarm_l = _build_seamless_limb_capsule("UpperArm_L", Vector((0.0, 0.0, 0.0)), uarm_l_vec, 0.0029, 0.0026, mat_blue)
    uarm_l.parent = sh_l

    el_l = bpy.data.objects.new("Elbow_L", None)
    el_l.location = uarm_l_vec
    bpy.context.scene.collection.objects.link(el_l)
    el_l.parent = sh_l

    farm_l_vec = Vector((-farm_reach[0], farm_reach[1], farm_reach[2]))
    farm_l = _build_seamless_limb_capsule("Forearm_L", Vector((0.0, 0.0, 0.0)), farm_l_vec, 0.0026, 0.0023, mat_blue)
    farm_l.parent = el_l

    hand_l_piv = bpy.data.objects.new("HandPivot_L", None)
    hand_l_piv.location = farm_l_vec
    bpy.context.scene.collection.objects.link(hand_l_piv)
    hand_l_piv.parent = el_l

    # Open palm faces forward/outside toward the camera (-Y), symmetric with Hand_R
    hand_l = _build_skin_hand("Hand_L", mat_blue, "L", finger_dir=farm_l_vec, palm_normal=Vector((0.0, -1.0, 0.0)))
    hand_l.location = -farm_l_vec.normalized() * 0.0006
    hand_l.parent = hand_l_piv

    # Right arm (exact X-mirror of Left arm: open goodbye waving hand!)
    sh_r = bpy.data.objects.new("Shoulder_R", None)
    sh_r.location = (0.0094, -0.0004, 0.0276)
    bpy.context.scene.collection.objects.link(sh_r)
    sh_r.parent = body_pivot

    uarm_r_vec = Vector((uarm_reach[0], uarm_reach[1], uarm_reach[2]))
    uarm_r = _build_seamless_limb_capsule("UpperArm_R", Vector((0.0, 0.0, 0.0)), uarm_r_vec, 0.0029, 0.0026, mat_blue)
    uarm_r.parent = sh_r

    el_r = bpy.data.objects.new("Elbow_R", None)
    el_r.location = uarm_r_vec
    bpy.context.scene.collection.objects.link(el_r)
    el_r.parent = sh_r

    farm_r_vec = Vector((farm_reach[0], farm_reach[1], farm_reach[2]))
    farm_r = _build_seamless_limb_capsule("Forearm_R", Vector((0.0, 0.0, 0.0)), farm_r_vec, 0.0026, 0.0023, mat_blue)
    farm_r.parent = el_r

    hand_r_piv = bpy.data.objects.new("HandPivot_R", None)
    hand_r_piv.location = farm_r_vec
    bpy.context.scene.collection.objects.link(hand_r_piv)
    hand_r_piv.parent = el_r

    # Open palm faces the camera (-Y) so the goodbye wave reads instantly
    hand_r = _build_skin_hand("Hand_R", mat_blue, "R", finger_dir=farm_r_vec, palm_normal=Vector((0.0, -1.0, 0.0)))
    hand_r.location = -farm_r_vec.normalized() * 0.0006
    hand_r.parent = hand_r_piv

    return {
        "root": root,
        "body_pivot": body_pivot,
        "head_pivot": head_pivot,
        "eyelids": eyelids,
        "sh_l": sh_l,
        "el_l": el_l,
        "hand_l": hand_l_piv,
        "sh_r": sh_r,
        "el_r": el_r,
        "hand_r": hand_r_piv,
    }


def _sstep(t: float) -> float:
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def apply_figurine_pose(rig: dict, sf: int) -> None:
    """Apply symmetrical open-arms idle during cta_1 (0..192), then open-palm welcoming + rhythmic goodbye wave during cta_2 (193..466)."""
    tt = sf / 30.0
    body_pivot = rig["body_pivot"]
    head_pivot = rig["head_pivot"]
    sh_l, el_l = rig["sh_l"], rig["el_l"]
    hand_l = rig.get("hand_l")
    sh_r, el_r, hand_r = rig["sh_r"], rig["el_r"], rig["hand_r"]

    # Gentle living breath & subtle welcoming sway
    breathe = 1.0 + 0.012 * math.sin(tt * 2.1)
    body_pivot.scale = (1.0, 1.0, breathe)

    # Wave envelope: wakes cleanly right at cta_2 kickoff (sf = 192 -> full wave by sf = 216, holds gracefully through sf = 446, bows softly 446..466)
    w_up = _sstep((sf - 190.0) / 26.0)
    w_dn = _sstep((sf - 442.0) / 20.0)
    w_act = max(0.0, w_up * (1.0 - 0.65 * w_dn))

    # Warm upward eye-contact head tilt toward overhead desk camera + subtle cheerful sway
    head_tilt = math.radians(-5.5 * w_act + 2.5 * math.sin(tt * 1.4))
    head_nod = math.radians(-22.0 + 4.0 * w_dn - 4.0 * w_act + 1.5 * math.sin(tt * 2.1))
    head_yaw = math.radians(5.0 * math.sin(tt * 0.9) * (0.4 + 0.6 * w_act))
    head_pivot.rotation_euler = (head_nod, head_tilt, head_yaw)

    # Natural blink windows (~frames 128, 224, 316, 405 — 5-frame rapid close/open)
    blink = 0.0
    for bf in (128, 224, 316, 405):
        d = abs(sf - bf)
        if d <= 3:
            blink = max(blink, 1.0 - (d / 3.5))
    for lid, erot in rig["eyelids"]:
        lid.rotation_euler = (math.radians(-48.0 + 62.0 * blink), erot, 0.0)

    # Subtle greeting bow on upper body during wave
    body_pivot.rotation_euler = (math.radians(-2.5 * w_act), 0.0, math.radians(4.0 * math.sin(tt * 1.6) * w_act))

    wave_swing = math.sin((max(0, sf - 205) / 30.0) * 5.0) * w_act

    # Left arm (viewer-left): 100% X-mirrored neutral idle, then poised cleanly OUTSIDE body with open palm forward
    sh_l.rotation_euler = (
        math.radians(-5.0 - 3.0 * w_act),
        math.radians(8.0 + 10.0 * w_act - 3.0 * wave_swing),
        math.radians(6.0 + 4.0 * w_act),
    )
    el_l.rotation_euler = (
        math.radians(-5.0 - 4.0 * w_act),
        math.radians(-4.0 * wave_swing),
        math.radians(4.0 + 3.0 * w_act),
    )
    if hand_l is not None:
        hand_l.rotation_euler = (
            math.radians(0.0),
            math.radians(-5.0 * wave_swing),
            math.radians(-3.0 * wave_swing),
        )

    # Right arm (viewer-right): 100% X-mirrored idle at w_act=0, then waves strictly OUTSIDE head/cheek silhouette
    sh_r.rotation_euler = (
        math.radians(-5.0 - 5.0 * w_act),
        math.radians(-8.0 - 88.0 * w_act + 10.0 * wave_swing),
        math.radians(-6.0 - 6.0 * w_act),
    )
    el_r.rotation_euler = (
        math.radians(-5.0 - 7.0 * w_act),
        math.radians(12.0 * wave_swing),
        math.radians(-4.0),
    )
    hand_r.rotation_euler = (
        math.radians(0.0),
        math.radians(18.0 * wave_swing),
        math.radians(10.0 * wave_swing),
    )


def render_isolated_gate1_lookdev() -> None:
    """Render isolated turntable & pose Gate 1 lookdev check frames before touching Spread 05 batch."""
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=720, samples=32)
    sc.render.film_transparent = False
    setup_studio_hdri(sc, strength=0.35, rot_z_deg=42.0)

    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0.0, 0.0, 0.0))
    flr = bpy.context.active_object
    m_flr = _mat_porcelain("StudioStageMarble", (0.78, 0.72, 0.63), rough=0.38, sss=0.0, coat=0.18)
    flr.data.materials.append(m_flr)

    add_area_light("CandleWarmKey", (-0.18, 0.16, 0.22), (0.0, 0.0, 0.03), 3.6, 0.12, 0.12, (1.0, 0.68, 0.30))
    add_area_light("DeskSoftFill", (0.22, -0.25, 0.28), (0.0, 0.0, 0.03), 4.2, 0.28, 0.28, (0.94, 0.96, 1.0))

    rig = build_closing_figurine(location=(0.0, 0.0, 0.0), rot_z_deg=18.0)
    cam = setup_camera((0.02, -0.155, 0.068), (0.0, 0.0, 0.030), lens=50.0, fstop=4.0, use_dof=True)

    out_dir = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2\stills\figurine_lookdev")
    out_dir.mkdir(parents=True, exist_ok=True)
    for label, test_sf in (("idle_f120", 120), ("wave_peak_f235", 235), ("wave_mid_f320", 320)):
        apply_figurine_pose(rig, test_sf)
        bpy.context.view_layer.update()
        sc.render.filepath = str(out_dir / f"gate1_{label}.png")
        bpy.ops.render.render(write_still=True)
    print(f"[Gate 1 Figurine Lookdev] Saved 3 check stills to {out_dir}")


if __name__ == "__main__":
    render_isolated_gate1_lookdev()
