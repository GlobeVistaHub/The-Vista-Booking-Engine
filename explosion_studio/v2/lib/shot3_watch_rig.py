"""Studio 3 Procedural 3D Rig: Precision Grade-5 Titanium Smartwatch/Chronograph, Exposed Copper Qi Coil, 6-Gear Escapement Train, Ruby Jewels, OLED Dial & Curved Sapphire."""

from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

from lib.lookdev import mat_brushed_gold, set_bsdf_input

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
WATCH_TEX_DIR = V2_ROOT / "stills" / "watch_tex"


def _smooth(obj: bpy.types.Object) -> None:
    for p in obj.data.polygons:
        p.use_smooth = True


def _mat_gunmetal_studio() -> bpy.types.Material:
    mat = bpy.data.materials.new("WatchGunmetalCyc")
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.011, 0.013, 0.016, 1.0)
    bs.inputs["Roughness"].default_value = 0.88
    set_bsdf_input(bs, ("Specular IOR Level", "Specular"), 0.06)
    return mat


def _mat_basalt_plinth() -> bpy.types.Material:
    """Dark machined architectural slate/basalt pedestal with subtle micro-grain anisotropy."""
    mat = bpy.data.materials.new("WatchBasaltPlinth")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(bs, ("Specular IOR Level", "Specular"), 0.42)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 18.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.72
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.30
    ramp_c.color_ramp.elements[0].color = (0.018, 0.020, 0.025, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.72
    ramp_c.color_ramp.elements[1].color = (0.042, 0.046, 0.054, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], bs.inputs["Base Color"])

    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.2
    ramp_r.color_ramp.elements[0].color = (0.36, 0.36, 0.36, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.8
    ramp_r.color_ramp.elements[1].color = (0.58, 0.58, 0.58, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bs.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    nt.links.new(bs.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _mat_suede_cradle() -> bpy.types.Material:
    mat = bpy.data.materials.new("WatchVelvetCradle")
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.022, 0.024, 0.029, 1.0)
    bs.inputs["Roughness"].default_value = 0.92
    set_bsdf_input(bs, ("Specular IOR Level", "Specular"), 0.08)
    set_bsdf_input(bs, ("Sheen Weight", "Sheen"), 0.45)
    return mat


def _mat_metal(name: str, color: tuple[float, float, float, float], roughness: float = 0.20) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = color
    bs.inputs["Metallic"].default_value = 1.0
    bs.inputs["Roughness"].default_value = roughness
    set_bsdf_input(bs, ("Anisotropic",), 0.35)
    return mat


def _mat_sapphire() -> bpy.types.Material:
    """Real Physical Corundum Refraction (IOR 1.77) + Clean AR Coating + Transparent Shadow/Diffuse Bypass (zero caustic smudge)."""
    mat = bpy.data.materials.new("SapphireCrystalAR")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    refr = nt.nodes.new("ShaderNodeBsdfRefraction")
    refr.inputs["Color"].default_value = (0.98, 0.99, 1.0, 1.0)
    refr.inputs["Roughness"].default_value = 0.0
    refr.inputs["IOR"].default_value = 1.77

    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (0.88, 0.95, 1.0, 1.0)
    gloss.inputs["Roughness"].default_value = 0.003

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.14
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.005, 0.005, 0.005, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.65)
    e_mid.color = (0.035, 0.035, 0.035, 1.0)
    ramp.color_ramp.elements[-1].position = 0.95
    ramp.color_ramp.elements[-1].color = (0.36, 0.36, 0.36, 1.0)
    nt.links.new(lw.outputs["Fresnel"], ramp.inputs["Fac"])

    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(refr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])

    lp = nt.nodes.new("ShaderNodeLightPath")
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    transp.inputs["Color"].default_value = (0.99, 0.995, 1.0, 1.0)
    math_sd = nt.nodes.new("ShaderNodeMath")
    math_sd.operation = "MAXIMUM"
    nt.links.new(lp.outputs["Is Shadow Ray"], math_sd.inputs[0])
    nt.links.new(lp.outputs["Is Diffuse Ray"], math_sd.inputs[1])
    mix_bp = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(math_sd.outputs["Value"], mix_bp.inputs["Fac"])
    nt.links.new(mix.outputs["Shader"], mix_bp.inputs[1])
    nt.links.new(transp.outputs["BSDF"], mix_bp.inputs[2])
    nt.links.new(mix_bp.outputs["Shader"], out.inputs["Surface"])
    return mat


def _mat_ruby_jewel() -> bpy.types.Material:
    mat = bpy.data.materials.new("SyntheticRubyJewel")
    mat.use_nodes = True
    bs = mat.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.82, 0.04, 0.22, 1.0)
    bs.inputs["Roughness"].default_value = 0.025
    bs.inputs["IOR"].default_value = 1.77
    set_bsdf_input(bs, ("Transmission Weight", "Transmission"), 0.82)
    set_bsdf_input(bs, ("Coat Weight", "Clearcoat"), 0.9)
    set_bsdf_input(bs, ("Emission Color", "Emission"), (0.85, 0.04, 0.20, 1.0))
    set_bsdf_input(bs, ("Emission Strength",), 0.45)
    return mat


def _mat_planar_tex(name: str, png_path: Path, roughness: float = 0.22, emission_str: float = 0.0, spec: float = 0.45) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes.get("Principled BSDF")
    bs.inputs["Roughness"].default_value = roughness
    set_bsdf_input(bs, ("Specular IOR Level", "Specular"), spec)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(png_path), check_existing=True)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bs.inputs["Base Color"])
    if emission_str > 0.0:
        nt.links.new(tex.outputs["Color"], bs.inputs["Emission Color"])
        set_bsdf_input(bs, ("Emission Strength",), emission_str)
    return mat


def _make_gear_mesh(
    name: str,
    outer_r: float,
    inner_r: float,
    hub_r: float,
    thickness: float,
    n_teeth: int,
    n_spokes: int = 5,
) -> bpy.types.Mesh:
    """Build precision CNC machined involute-profile gear wheel with hollowed spokes."""
    bm = bmesh.new()
    tooth_h = max(0.00055, outer_r * 0.145)
    root_r = outer_r - tooth_h
    ring_w = max(0.0009, root_r - inner_r)

    # 1. Precision Gear Tooth Crown Ring
    steps_per_tooth = 4
    n_tot = n_teeth * steps_per_tooth
    bot_out, top_out, bot_in, top_in = [], [], [], []
    hz = thickness * 0.5
    for k in range(n_tot):
        phase = k % steps_per_tooth
        ang = (2.0 * math.pi * k) / n_tot
        if phase in (0, 1):
            r = root_r if phase == 0 else root_r + tooth_h * 0.92
        else:
            r = outer_r if phase == 2 else root_r + tooth_h * 0.08
        # Symmetric involute trapezoid tooth shaping
        tooth_idx = k // steps_per_tooth
        sub = k % steps_per_tooth
        base_ang = (2.0 * math.pi * tooth_idx) / n_teeth
        half_p = math.pi / n_teeth
        offsets = (-half_p * 0.72, -half_p * 0.28, half_p * 0.28, half_p * 0.72)
        radii = (root_r, outer_r, outer_r, root_r)
        a_pt = base_ang + offsets[sub]
        r_pt = radii[sub]
        x_o, y_o = r_pt * math.cos(a_pt), r_pt * math.sin(a_pt)
        x_i, y_i = inner_r * math.cos(a_pt), inner_r * math.sin(a_pt)
        bot_out.append(bm.verts.new((x_o, y_o, -hz)))
        top_out.append(bm.verts.new((x_o, y_o, hz)))
        bot_in.append(bm.verts.new((x_i, y_i, -hz)))
        top_in.append(bm.verts.new((x_i, y_i, hz)))

    for k in range(n_tot):
        kn = (k + 1) % n_tot
        bm.faces.new((bot_out[k], bot_out[kn], top_out[kn], top_out[k]))
        bm.faces.new((top_in[k], top_in[kn], bot_in[kn], bot_in[k]))
        bm.faces.new((top_out[k], top_out[kn], top_in[kn], top_in[k]))
        bm.faces.new((bot_in[k], bot_in[kn], bot_out[kn], bot_out[k]))

    # 2. Central Hub Collar + Raised Pinion Bore
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=24, radius1=hub_r, radius2=hub_r, depth=thickness * 1.35
    )
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=16, radius1=hub_r * 0.42, radius2=hub_r * 0.42, depth=thickness * 2.1
    )

    # 3. Radial Skeleton Spokes
    spoke_len = max(0.001, (inner_r + ring_w * 0.15) - hub_r * 0.7)
    spoke_ctr = hub_r * 0.7 + spoke_len * 0.5
    spoke_w = max(0.00075, outer_r * 0.085)
    for s in range(n_spokes):
        sa = (2.0 * math.pi * s) / n_spokes
        m = Matrix.Rotation(sa, 4, "Z") @ Matrix.Translation((spoke_ctr, 0.0, 0.0)) @ Matrix.Diagonal((spoke_len, spoke_w, thickness * 0.85, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = False
    return mesh


def _make_spiral_coil(
    name: str,
    r_start: float,
    r_end: float,
    turns: float,
    wire_r: float,
    z_off: float = 0.0,
) -> bpy.types.Mesh:
    """Build genuine wound flat-plane spiral copper wire coil (Qi wireless / induction board)."""
    n_steps = int(turns * 36)
    n_ring = 8
    bm = bmesh.new()
    rings = []
    z_axis = Vector((0.0, 0.0, 1.0))
    for i in range(n_steps + 1):
        u = i / n_steps
        theta = u * turns * 2.0 * math.pi
        r = r_start + (r_end - r_start) * u
        dr = (r_end - r_start)
        dtheta = turns * 2.0 * math.pi
        tan = Vector((dr * math.cos(theta) - r * dtheta * math.sin(theta), dr * math.sin(theta) + r * dtheta * math.cos(theta), 0.0)).normalized()
        n1 = z_axis
        n2 = tan.cross(n1).normalized()
        c = Vector((r * math.cos(theta), r * math.sin(theta), z_off))
        row = []
        for j in range(n_ring):
            phi = (2.0 * math.pi * j) / n_ring
            p = c + n1 * (wire_r * math.cos(phi)) + n2 * (wire_r * math.sin(phi))
            row.append(bm.verts.new((p.x, p.y, p.z)))
        rings.append(row)

    for i in range(n_steps):
        r0, r1 = rings[i], rings[i + 1]
        for j in range(n_ring):
            jn = (j + 1) % n_ring
            bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def _build_planar_disc(name: str, radius: float, thickness: float, mat: bpy.types.Material, parent: bpy.types.Object) -> bpy.types.Object:
    """Circular disc with exact top-face planar [0,1] UV mapping matching 1536x1536 SVG dial/bezel/PCB textures."""
    bm = bmesh.new()
    n = 64
    hz = thickness * 0.5
    top_v, bot_v = [], []
    for k in range(n):
        ang = (2.0 * math.pi * k) / n
        x, y = radius * math.cos(ang), radius * math.sin(ang)
        top_v.append(bm.verts.new((x, y, hz)))
        bot_v.append(bm.verts.new((x, y, -hz)))
    for k in range(n):
        kn = (k + 1) % n
        bm.faces.new((bot_v[k], bot_v[kn], top_v[kn], top_v[k]))
    f_top = bm.faces.new(top_v)
    bm.faces.new(bot_v[::-1])

    uv_layer = bm.loops.layers.uv.new("UVMap")
    for lp in f_top.loops:
        v = lp.vert.co
        lp[uv_layer].uv = (0.5 + (v.x / (2.0 * radius)), 0.5 + (v.y / (2.0 * radius)))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    _smooth(obj)
    obj.data.materials.append(mat)
    obj.parent = parent
    return obj


def build_studio3_environment() -> tuple[bpy.types.Object, bpy.types.Object, float]:
    """Build 360-degree gunmetal cyclorama bowl + dark basalt stone plinth."""
    bm = bmesh.new()
    prof_rz = [
        (0.0, 0.0), (0.45, 0.0), (1.05, 0.0), (1.38, 0.06),
        (1.68, 0.24), (1.92, 0.58), (2.08, 1.05), (2.15, 1.65), (2.16, 2.35),
    ]
    n_seg = 64
    rings = []
    for r, z in prof_rz:
        if r == 0.0:
            rings.append([bm.verts.new((0.0, 0.0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / n_seg), r * math.sin(2 * math.pi * k / n_seg), z)) for k in range(n_seg)])
    for k in range(n_seg):
        bm.faces.new((rings[0][0], rings[1][k], rings[1][(k + 1) % n_seg]))
    for ri in range(1, len(rings) - 1):
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((rings[ri][k], rings[ri][kn], rings[ri + 1][kn], rings[ri + 1][k]))
    m = bpy.data.meshes.new("Studio3Cyc_Mesh")
    bm.to_mesh(m)
    bm.free()
    cyc = bpy.data.objects.new("Studio3Cyc360", m)
    bpy.context.scene.collection.objects.link(cyc)
    _smooth(cyc)
    cyc.data.materials.append(_mat_gunmetal_studio())

    plinth_h = 0.042
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.145, depth=plinth_h, location=(0.0, 0.0, plinth_h * 0.5))
    plinth = bpy.context.active_object
    plinth.name = "WatchBasaltPlinth"
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.005
    bev.segments = 4
    _smooth(plinth)
    plinth.data.materials.append(_mat_basalt_plinth())

    bpy.ops.mesh.primitive_torus_add(major_radius=0.1445, minor_radius=0.0010, major_segments=72, minor_segments=12, location=(0.0, 0.0, plinth_h * 0.5 - 0.007))
    inlay = bpy.context.active_object
    inlay.name = "PlinthTitaniumInlay"
    _smooth(inlay)
    inlay.data.materials.append(_mat_metal("BrushedTitaniumInlay", (0.64, 0.67, 0.72, 1.0), 0.18))
    inlay.parent = plinth
    return cyc, plinth, plinth_h


def build_watch_rig(plinth_top_z: float) -> dict:
    """Assemble full 7-layer Grade-5 Titanium Watch, Copper PCB, Meshing Escapement Gears, OLED Dial & Sapphire."""
    root = bpy.data.objects.new("WatchHeroRig", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = Vector((0.0, 0.0, plinth_top_z))

    mat_ti = _mat_metal("Grade5Titanium", (0.58, 0.61, 0.66, 1.0), 0.22)
    mat_ti_dark = _mat_metal("DLCGunmetal", (0.14, 0.16, 0.19, 1.0), 0.26)
    mat_steel = _mat_metal("PolishedSteelPinion", (0.86, 0.88, 0.91, 1.0), 0.10)
    mat_brass = mat_brushed_gold("SwissWatchBrass", color=(0.88, 0.71, 0.35, 1.0), roughness=0.16)
    mat_rosegold = _mat_metal("RoseGoldWheel", (0.88, 0.56, 0.40, 1.0), 0.15)
    mat_copper = _mat_metal("PureInductionCopper", (0.91, 0.43, 0.17, 1.0), 0.14)
    mat_sapphire = _mat_sapphire()
    mat_ruby = _mat_ruby_jewel()
    mat_suede = _mat_suede_cradle()
    mat_crimson = _mat_metal("CrimsonChronoHand", (0.85, 0.12, 0.14, 1.0), 0.18)

    # 1. Sleek Architectural Brushed-Gunmetal T-Stand & Suede Rear Saddle (ZERO overlap inside watch case cylinder!)
    # Sits strictly at z=0.0..0.055 behind the lower bracelet curve so all 7 axial horology layers stay 100% unobstructed!
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.025, depth=0.005, location=(0.0, 0.018, 0.0025))
    stand_foot = bpy.context.active_object
    stand_foot.name = "WatchStand_FootPlate"
    bf1 = stand_foot.modifiers.new("FootBev", type="BEVEL")
    bf1.width = 0.0012
    bf1.segments = 3
    _smooth(stand_foot)
    stand_foot.data.materials.append(mat_ti_dark)
    stand_foot.parent = root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.020, 0.035))
    stand_stem = bpy.context.active_object
    stand_stem.name = "WatchStand_BladeStem"
    stand_stem.scale = (0.011, 0.0065, 0.062)
    stand_stem.rotation_euler = Euler((math.radians(-6.0), 0.0, 0.0), "XYZ")
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bf2 = stand_stem.modifiers.new("StemBev", type="BEVEL")
    bf2.width = 0.0015
    bf2.segments = 3
    _smooth(stand_stem)
    stand_stem.data.materials.append(mat_ti_dark)
    stand_stem.parent = root

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=36, radius=0.0095, depth=0.020, rotation=(0.0, math.radians(90.0), 0.0), location=(0.0, 0.020, 0.068)
    )
    cuff = bpy.context.active_object
    cuff.name = "WatchCushion_Cuff"
    b2 = cuff.modifiers.new("CuffBev", type="BEVEL")
    b2.width = 0.0022
    b2.segments = 3
    _smooth(cuff)
    cuff.data.materials.append(mat_suede)
    cuff.parent = root

    # Tilted axial horology coordinate anchor: faces camera cleanly with full bracelet arc clearance!
    axial = bpy.data.objects.new("WatchAxialAnchor", None)
    bpy.context.scene.collection.objects.link(axial)
    axial.location = Vector((0.0, -0.004, 0.094))
    axial.rotation_euler = Euler((math.radians(58.0), 0.0, 0.0), "XYZ")
    axial.parent = root

    # Complete 360-deg Split Grade-5 Titanium Bracelet Halves (Top & Bottom) + Double-Pusher Deployment Clasp Locker!
    bracelet_top = bpy.data.objects.new("Watch_Bracelet_Top", None)
    bracelet_bot = bpy.data.objects.new("Watch_Bracelet_Bot", None)
    clasp_grp = bpy.data.objects.new("Watch_Deployment_Clasp", None)
    for b_obj in (bracelet_top, bracelet_bot, clasp_grp):
        bpy.context.scene.collection.objects.link(b_obj)
        b_obj.parent = axial

    # Closed 360-deg Split Grade-5 Titanium Bracelet Halves (symmetrical above 12h + below 6h) & Deployment Clasp Locker!
    n_links_side = 10
    for end_sgn, grp_b in ((-1.0, bracelet_bot), (1.0, bracelet_top)):
        for idx in range(n_links_side):
            t_b = (idx + 0.35) / n_links_side
            ang = t_b * math.pi
            y_pos = end_sgn * (0.031 * math.cos(ang * 0.5) + 0.024 * math.sin(ang))
            z_pos = -0.003 - 0.044 * (0.5 * (1.0 - math.cos(ang)))
            dy_da = end_sgn * (-0.0155 * math.sin(ang * 0.5) + 0.024 * math.cos(ang))
            dz_da = -0.022 * math.sin(ang)
            tang_angle = math.atan2(dz_da, dy_da)
            w_link = 0.0216 - t_b * 0.0030
            for col_i, (xo, cw) in enumerate([(-w_link * 0.34, w_link * 0.30), (0.0, w_link * 0.34), (w_link * 0.34, w_link * 0.30)]):
                bpy.ops.mesh.primitive_cube_add(size=1.0, location=(xo, y_pos, z_pos))
                lk = bpy.context.active_object
                lk.name = f"TiLink_{int(end_sgn)}_{idx}_{col_i}"
                lk.scale = (cw, 0.0068, 0.0030)
                lk.rotation_euler = Euler((tang_angle, 0.0, 0.0), "XYZ")
                bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
                bv = lk.modifiers.new("LBev", type="BEVEL")
                bv.width = 0.00042
                bv.segments = 2
                _smooth(lk)
                lk.data.materials.append(mat_steel if col_i == 1 else mat_ti)
                lk.parent = grp_b

    # Machined Brushed-Titanium Double-Pusher Deployment Clasp ("Locker") closing the rear loop cleanly!
    clasp_grp.location = Vector((0.0, 0.0, -0.0472))
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    clasp_body = bpy.context.active_object
    clasp_body.name = "Clasp_Lock_Bridge"
    clasp_body.scale = (0.0195, 0.0180, 0.0042)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bc_cl = clasp_body.modifiers.new("ClaspBev", type="BEVEL")
    bc_cl.width = 0.00065
    bc_cl.segments = 3
    _smooth(clasp_body)
    clasp_body.data.materials.append(mat_ti_dark)
    clasp_body.parent = clasp_grp

    # Safety Fold-Over Lock Latch + Dual Brass/Gold Micro Release Pushers
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, -0.0020))
    clasp_latch = bpy.context.active_object
    clasp_latch.name = "Clasp_Safety_Latch"
    clasp_latch.scale = (0.0135, 0.0085, 0.0022)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bl_c = clasp_latch.modifiers.new("LatchBev", type="BEVEL")
    bl_c.width = 0.00045
    bl_c.segments = 2
    _smooth(clasp_latch)
    clasp_latch.data.materials.append(mat_brass)
    clasp_latch.parent = clasp_grp

    for sx_p in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx_p * 0.0108, 0.0, 0.0))
        btn = bpy.context.active_object
        btn.name = f"Clasp_Pusher_{int(sx_p)}"
        btn.scale = (0.0028, 0.0052, 0.0024)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bp_c = btn.modifiers.new("BtnBev", type="BEVEL")
        bp_c.width = 0.00035
        bp_c.segments = 2
        _smooth(btn)
        btn.data.materials.append(mat_steel)
        btn.parent = clasp_grp

    # --- LAYER 1 (z=-0.008): Titanium Caseback Ring + Rear IOR 1.77 Sapphire + 4 Explodable CNC Screws ---
    caseback_grp = bpy.data.objects.new("Watch_Caseback_Group", None)
    bpy.context.scene.collection.objects.link(caseback_grp)
    caseback_grp.parent = axial

    bpy.ops.mesh.primitive_torus_add(major_radius=0.0245, minor_radius=0.0024, major_segments=72, minor_segments=16, location=(0.0, 0.0, 0.0))
    cb_ring = bpy.context.active_object
    cb_ring.name = "Caseback_TitaniumRing"
    _smooth(cb_ring)
    cb_ring.data.materials.append(mat_ti)
    cb_ring.parent = caseback_grp

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0226, depth=0.0022, location=(0.0, 0.0, 0.0))
    cb_glass = bpy.context.active_object
    cb_glass.name = "Caseback_SapphireWindow"
    _smooth(cb_glass)
    cb_glass.data.materials.append(mat_sapphire)
    cb_glass.parent = caseback_grp

    caseback_screws = []
    for k in range(4):
        sa = math.radians(45.0 + k * 90.0)
        sx, sy = 0.0245 * math.cos(sa), 0.0245 * math.sin(sa)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.00175, depth=0.0028, location=(sx, sy, -0.0012))
        scw = bpy.context.active_object
        scw.name = f"Caseback_Screw_{k}"
        bs_cb = scw.modifiers.new("ScBev", type="BEVEL")
        bs_cb.width = 0.0003
        bs_cb.segments = 2
        _smooth(scw)
        scw.data.materials.append(mat_steel)
        scw.parent = caseback_grp
        caseback_screws.append((scw, Vector((sx, sy, -0.0012)), sa))

    # --- LAYER 2: Copper Qi Wireless Induction Coil + ENIG PCB Board ("والبوردة النحاس") ---
    pcb_grp = bpy.data.objects.new("Watch_CopperPCB_Group", None)
    bpy.context.scene.collection.objects.link(pcb_grp)
    pcb_grp.parent = axial

    _build_planar_disc("Copper_PCB_Plate", 0.0255, 0.0018, _mat_planar_tex("WatchPCBMat", WATCH_TEX_DIR / "watch_pcb_traces.png", 0.28, spec=0.65), pcb_grp)

    coil_mesh = _make_spiral_coil("Qi_Copper_Coil_Mesh", r_start=0.0055, r_end=0.0155, turns=10.5, wire_r=0.00046, z_off=0.0014)
    coil_obj = bpy.data.objects.new("Watch_Copper_Qi_Coil", coil_mesh)
    bpy.context.scene.collection.objects.link(coil_obj)
    coil_obj.data.materials.append(mat_copper)
    coil_obj.parent = pcb_grp

    # Raised Copper IC Shield + Gold Micro-Capacitors
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0024))
    ic_chip = bpy.context.active_object
    ic_chip.name = "PCB_IC_Module"
    ic_chip.scale = (0.009, 0.009, 0.0014)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ic_chip.data.materials.append(mat_ti_dark)
    ic_chip.parent = pcb_grp

    # --- LAYER 3: 6-Gear Meshing Mechanical Escapement Train ---
    gears_grp = bpy.data.objects.new("Watch_GearTrain_Group", None)
    bpy.context.scene.collection.objects.link(gears_grp)
    gears_grp.parent = axial

    gear_specs = [
        ("Gear_MainBarrel", 0.0145, 0.0102, 0.0030, 0.0018, 36, 5, mat_brass, (0.0, 0.0, 0.0), 1.0),
        ("Gear_CenterPinion", 0.0098, 0.0068, 0.0022, 0.0016, 24, 5, mat_steel, (0.0152, 0.0085, 0.0012), -1.5),
        ("Gear_ThirdWheel", 0.0108, 0.0074, 0.0024, 0.0016, 28, 5, mat_rosegold, (-0.0154, 0.0068, 0.0012), -36.0 / 28.0),
        ("Gear_EscapeWheel", 0.0082, 0.0056, 0.0018, 0.0014, 18, 3, mat_brass, (-0.0068, -0.0152, 0.0015), 2.0),
        ("Gear_ChronoClutch", 0.0086, 0.0058, 0.0020, 0.0015, 20, 4, mat_ti, (0.0, 0.0168, 0.0015), 1.8),
    ]
    gear_objs = []
    for gname, ro, ri, rh, thk, nt, nsp, gmat, loc, ratio in gear_specs:
        gm = _make_gear_mesh(f"{gname}_Mesh", ro, ri, rh, thk, nt, nsp)
        go = bpy.data.objects.new(gname, gm)
        bpy.context.scene.collection.objects.link(go)
        go.location = Vector(loc)
        go.data.materials.append(gmat)
        go.parent = gears_grp
        gear_objs.append((go, ratio, Vector(loc)))

    # Oscillating Balance Wheel + Spiral Bronze Hairspring!
    bal_mesh = _make_gear_mesh("BalanceWheel_Mesh", 0.0094, 0.0072, 0.0022, 0.0015, 16, 4)
    bal_obj = bpy.data.objects.new("Watch_Balance_Wheel", bal_mesh)
    bpy.context.scene.collection.objects.link(bal_obj)
    bal_obj.location = Vector((0.0105, -0.0140, 0.0022))
    bal_obj.data.materials.append(mat_rosegold)
    bal_obj.parent = gears_grp

    hspring_m = _make_spiral_coil("Balance_Hairspring_Mesh", 0.0014, 0.0056, turns=5.5, wire_r=0.00018, z_off=0.0012)
    hspring = bpy.data.objects.new("Watch_Hairspring", hspring_m)
    bpy.context.scene.collection.objects.link(hspring)
    hspring.data.materials.append(mat_copper)
    hspring.parent = bal_obj

    # --- LAYER 4: Skeleton Titanium Bridge Plate + 6 Synthetic Ruby Jewels + 6 Micro-Screws ---
    bridge_grp = bpy.data.objects.new("Watch_BridgeJewels_Group", None)
    bpy.context.scene.collection.objects.link(bridge_grp)
    bridge_grp.parent = axial

    # Three-arm skeletonized horology bridge
    for arm_a in (math.radians(30.0), math.radians(150.0), math.radians(270.0)):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.012 * math.cos(arm_a), 0.012 * math.sin(arm_a), 0.0))
        arm = bpy.context.active_object
        arm.name = f"BridgeArm_{int(math.degrees(arm_a))}"
        arm.scale = (0.022, 0.0058, 0.0018)
        arm.rotation_euler = Euler((0.0, 0.0, arm_a), "XYZ")
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bv = arm.modifiers.new("ArmBev", type="BEVEL")
        bv.width = 0.0004
        bv.segments = 2
        _smooth(arm)
        arm.data.materials.append(mat_ti)
        arm.parent = bridge_grp

    bpy.ops.mesh.primitive_torus_add(major_radius=0.0195, minor_radius=0.0014, major_segments=48, minor_segments=10, location=(0.0, 0.0, 0.0))
    br_rim = bpy.context.active_object
    br_rim.name = "BridgeOuterRing"
    _smooth(br_rim)
    br_rim.data.materials.append(mat_ti_dark)
    br_rim.parent = bridge_grp

    jewel_coords = [(0.0, 0.0), (0.0152, 0.0085), (-0.0154, 0.0068), (-0.0068, -0.0152), (0.0105, -0.0140), (0.0, 0.0168)]
    for ji, (jx, jy) in enumerate(jewel_coords):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0018, minor_radius=0.00045, major_segments=24, minor_segments=8, location=(jx, jy, 0.0008))
        chaton = bpy.context.active_object
        chaton.name = f"GoldChaton_{ji}"
        _smooth(chaton)
        chaton.data.materials.append(mat_brass)
        chaton.parent = bridge_grp

        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.00135, depth=0.0012, location=(jx, jy, 0.0009))
        ruby = bpy.context.active_object
        ruby.name = f"RubyJewel_{ji}"
        _smooth(ruby)
        ruby.data.materials.append(mat_ruby)
        ruby.parent = bridge_grp

    bridge_screws = []
    for si in range(6):
        sa = math.radians(si * 60.0 + 15.0)
        sx, sy = 0.0195 * math.cos(sa), 0.0195 * math.sin(sa)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.00145, depth=0.0024, location=(sx, sy, 0.0022))
        bsw = bpy.context.active_object
        bsw.name = f"BridgeScrew_{si}"
        bs_br = bsw.modifiers.new("BrScBev", type="BEVEL")
        bs_br.width = 0.00028
        bs_br.segments = 2
        _smooth(bsw)
        bsw.data.materials.append(mat_brass if si % 2 == 0 else mat_steel)
        bsw.parent = bridge_grp
        bridge_screws.append((bsw, Vector((sx, sy, 0.0022)), sa))

    # --- LAYER 5: Crisp Matte Self-Illuminated OLED Chrono Screen + High-Contrast 3D Faceted Hands ("والشاشة") ---
    dial_grp = bpy.data.objects.new("Watch_OLED_Dial_Group", None)
    bpy.context.scene.collection.objects.link(dial_grp)
    dial_grp.parent = axial

    # True deep-black velvet OLED substrate (r=0.0241 tucked neatly behind inner bezel lip so zero perimeter gap/crack!)
    _build_planar_disc("OLED_Chrono_Dial", 0.0241, 0.0016, _mat_planar_tex("WatchOLEDDialMat", WATCH_TEX_DIR / "watch_oled_dial.png", 0.42, emission_str=1.08, spec=0.14), dial_grp)

    # 3 High-Contrast 3D Metallic Watch Hands + Central Super-LumiNova Luminous Spine Inlays
    mat_lume = bpy.data.materials.new("WatchHandSuperLumiNova")
    mat_lume.use_nodes = True
    bs_lm = mat_lume.node_tree.nodes.get("Principled BSDF")
    bs_lm.inputs["Base Color"].default_value = (0.94, 0.98, 0.92, 1.0)
    bs_lm.inputs["Roughness"].default_value = 0.25
    set_bsdf_input(bs_lm, ("Emission Color", "Emission"), (0.94, 0.98, 0.90, 1.0))
    set_bsdf_input(bs_lm, ("Emission Strength",), 1.65)

    mat_hand_satin = _mat_metal("SatinRhodiumHand", (0.74, 0.77, 0.82, 1.0), 0.25)
    hands_spec = [
        ("Hand_Hour", 0.0135, 0.0026, 0.0014, mat_brass, math.radians(-58.0), True),
        ("Hand_Minute", 0.0195, 0.0020, 0.0019, mat_hand_satin, math.radians(66.0), True),
        ("Hand_ChronoSec", 0.0215, 0.0008, 0.0024, mat_crimson, math.radians(-145.0), False),
    ]
    hand_objs = {}
    for hname, hlen, hw, hz_off, hmat, rest_a, has_lume in hands_spec:
        bm_h = bmesh.new()
        m_h = Matrix.Translation((0.0, hlen * 0.38, 0.0)) @ Matrix.Diagonal((hw, hlen, 0.0005, 1.0))
        bmesh.ops.create_cube(bm_h, size=1.0, matrix=m_h)
        hm = bpy.data.meshes.new(f"{hname}_Mesh")
        bm_h.to_mesh(hm)
        bm_h.free()
        ho = bpy.data.objects.new(hname, hm)
        bpy.context.scene.collection.objects.link(ho)
        ho.location = Vector((0.0, 0.0, hz_off))
        ho.rotation_euler = Euler((0.0, 0.0, rest_a), "XYZ")
        bv_h = ho.modifiers.new("HandBev", type="BEVEL")
        bv_h.width = 0.00018
        bv_h.segments = 2
        ho.data.materials.append(hmat)
        ho.parent = dial_grp
        hand_objs[hname] = (ho, rest_a)
        if has_lume:
            bm_l = bmesh.new()
            m_l = Matrix.Translation((0.0, hlen * 0.42, 0.00028)) @ Matrix.Diagonal((hw * 0.46, hlen * 0.68, 0.00025, 1.0))
            bmesh.ops.create_cube(bm_l, size=1.0, matrix=m_l)
            lm_m = bpy.data.meshes.new(f"{hname}_LumeMesh")
            bm_l.to_mesh(lm_m)
            bm_l.free()
            lo = bpy.data.objects.new(f"{hname}_Lume", lm_m)
            bpy.context.scene.collection.objects.link(lo)
            lo.data.materials.append(mat_lume)
            lo.parent = ho

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0019, depth=0.0028, location=(0.0, 0.0, 0.0018))
    pin_cap = bpy.context.active_object
    pin_cap.name = "Dial_Pinion_Cap"
    _smooth(pin_cap)
    pin_cap.data.materials.append(mat_brass)
    pin_cap.parent = dial_grp

    # --- LAYER 6: Grade-5 Brushed Titanium Unibody Case + Sculpted Lugs + Knurled Crown + Tachymeter Bezel ---
    case_grp = bpy.data.objects.new("Watch_TitaniumCase_Group", None)
    bpy.context.scene.collection.objects.link(case_grp)
    case_grp.parent = axial

    # Hollow Octagonal/Cylindrical Titanium Case Barrel (top flush at z=+0.0050 leaving clean 0.1mm clearance below Bezel!)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.0290, depth=0.0100, location=(0.0, 0.0, 0.0))
    case_outer = bpy.context.active_object
    case_outer.name = "Titanium_Case_Shell"
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.0244, depth=0.0150, location=(0.0, 0.0, 0.0))
    case_cut = bpy.context.active_object
    bm_bool = case_outer.modifiers.new("CaseHollow", type="BOOLEAN")
    bm_bool.operation = "DIFFERENCE"
    bm_bool.object = case_cut
    bpy.context.view_layer.objects.active = case_outer
    bpy.ops.object.modifier_apply(modifier=bm_bool.name)
    bpy.data.objects.remove(case_cut, do_unlink=True)
    case_outer.data.materials.clear()
    bev_co = case_outer.modifiers.new("CaseBev", type="BEVEL")
    bev_co.width = 0.0012
    bev_co.segments = 3
    _smooth(case_outer)
    case_outer.data.materials.append(mat_ti)
    case_outer.parent = case_grp

    # Sculpted Angled Titanium Lugs (4 lugs cradling top/bottom bracelet bars)
    for sy_s in (-1.0, 1.0):
        for sx_s in (-1.0, 1.0):
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx_s * 0.0135, sy_s * 0.0285, -0.0018))
            lug = bpy.context.active_object
            lug.name = f"TiLug_{int(sx_s)}_{int(sy_s)}"
            lug.scale = (0.0062, 0.0145, 0.0068)
            lug.rotation_euler = Euler((sy_s * math.radians(-16.0), 0.0, sx_s * sy_s * math.radians(10.0)), "XYZ")
            bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
            bl = lug.modifiers.new("LugBev", type="BEVEL")
            bl.width = 0.0008
            bl.segments = 2
            _smooth(lug)
            lug.data.materials.append(mat_ti)
            lug.parent = case_grp

    # Fluted Knurled Titanium/Brass Crown + Machined Winding Stem Shaft (at +X 3 o'clock!) + Dual Pushers
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=28, radius=0.0044, depth=0.0055, rotation=(0.0, math.radians(90.0), 0.0), location=(0.0320, 0.0, 0.0)
    )
    crown = bpy.context.active_object
    crown.name = "Watch_Knurled_Crown"
    bc_cr = crown.modifiers.new("CrBev", type="BEVEL")
    bc_cr.width = 0.0007
    bc_cr.segments = 2
    _smooth(crown)
    crown.data.materials.append(mat_brass)
    crown.parent = case_grp

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=0.0012, depth=0.015, rotation=(0.0, 0.0, 0.0), location=(0.0, 0.0, -0.0075)
    )
    stem = bpy.context.active_object
    stem.name = "Watch_Winding_Stem"
    _smooth(stem)
    stem.data.materials.append(mat_steel)
    stem.parent = crown

    pushers = []
    for py_a in (math.radians(28.0), math.radians(-28.0)):
        ploc = Vector((0.0308 * math.cos(py_a), 0.0308 * math.sin(py_a), 0.0))
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=24,
            radius=0.0024,
            depth=0.0050,
            rotation=(0.0, math.radians(90.0), py_a),
            location=ploc,
        )
        psh = bpy.context.active_object
        psh.name = f"Watch_Pusher_{int(math.degrees(py_a))}"
        _smooth(psh)
        psh.data.materials.append(mat_ti)
        psh.parent = case_grp
        pushers.append((psh, ploc, py_a))

    # Precision 96-seg Stepped Quad-Annular Ceramic Tachymeter Bezel Ring (seals 360° perimeter cleanly over dial, zero Z-fighting!)
    bm_bz = bmesh.new()
    n_bz = 96
    r_in, r_out, bz_z0, bz_z1 = 0.0234, 0.0288, 0.0051, 0.0082
    rb0, rb1, rt0, rt1 = [], [], [], []
    for k in range(n_bz):
        a = (2.0 * math.pi * k) / n_bz
        ca, sa = math.cos(a), math.sin(a)
        rb0.append(bm_bz.verts.new((r_in * ca, r_in * sa, bz_z0)))
        rb1.append(bm_bz.verts.new((r_out * ca, r_out * sa, bz_z0)))
        rt0.append(bm_bz.verts.new((r_in * ca, r_in * sa, bz_z1)))
        rt1.append(bm_bz.verts.new((r_out * ca, r_out * sa, bz_z1)))
    uv_bz = bm_bz.loops.layers.uv.new("UVMap")
    for k in range(n_bz):
        kn = (k + 1) % n_bz
        f_top = bm_bz.faces.new((rt0[k], rt1[k], rt1[kn], rt0[kn]))
        for lp in f_top.loops:
            v = lp.vert.co
            lp[uv_bz].uv = (0.5 + (v.x / (2.0 * r_out)), 0.5 + (v.y / (2.0 * r_out)))
        bm_bz.faces.new((rb1[k], rb1[kn], rt1[kn], rt1[k]))
        bm_bz.faces.new((rt0[k], rt0[kn], rb0[kn], rb0[k]))
        bm_bz.faces.new((rb0[k], rb0[kn], rb1[kn], rb1[k]))
    bmesh.ops.recalc_face_normals(bm_bz, faces=bm_bz.faces)
    bez_m = bpy.data.meshes.new("Watch_Tachymeter_Bezel_Mesh")
    bm_bz.to_mesh(bez_m)
    bm_bz.free()
    bezel = bpy.data.objects.new("Watch_Tachymeter_Bezel", bez_m)
    bpy.context.scene.collection.objects.link(bezel)
    es_bz = bezel.modifiers.new("BezSplit", type="EDGE_SPLIT")
    es_bz.split_angle = math.radians(32.0)
    _smooth(bezel)
    bezel.data.materials.append(_mat_planar_tex("TachymeterMat", WATCH_TEX_DIR / "watch_tachymeter_bezel.png", 0.24, emission_str=0.22, spec=0.35))
    bezel.parent = case_grp

    # --- LAYER 7: 128-seg Smooth Domed Optical Meniscus AR Sapphire Crystal (Real IOR 1.77 Glass + Rounded Bevel) ---
    bm_sap = bmesh.new()
    n_sap = 128
    r_glass = 0.0233
    # Concentric top + bottom dome profile points (r_frac, z_top, z_bot) with rounded 4-step chamfered edge
    prof = [
        (0.20, 0.0019, 0.0005),
        (0.55, 0.0017, 0.0003),
        (0.84, 0.0013, -0.0001),
        (0.95, 0.0010, -0.0005),
        (0.985, 0.00072, -0.00072),
        (1.000, 0.00032, -0.00078),
    ]
    v_tc = bm_sap.verts.new((0.0, 0.0, 0.0020))
    v_bc = bm_sap.verts.new((0.0, 0.0, 0.0006))
    top_rings, bot_rings = [], []
    for rf, zt, zb in prof:
        rr = r_glass * rf
        tr, br = [], []
        for k in range(n_sap):
            a = (2.0 * math.pi * k) / n_sap
            ca, sa = math.cos(a), math.sin(a)
            tr.append(bm_sap.verts.new((rr * ca, rr * sa, zt)))
            br.append(bm_sap.verts.new((rr * ca, rr * sa, zb)))
        top_rings.append(tr)
        bot_rings.append(br)
    for k in range(n_sap):
        kn = (k + 1) % n_sap
        bm_sap.faces.new((v_tc, top_rings[0][k], top_rings[0][kn]))
        bm_sap.faces.new((v_bc, bot_rings[0][kn], bot_rings[0][k]))
        for ri in range(len(prof) - 1):
            bm_sap.faces.new((top_rings[ri][k], top_rings[ri + 1][k], top_rings[ri + 1][kn], top_rings[ri][kn]))
            bm_sap.faces.new((bot_rings[ri][kn], bot_rings[ri + 1][kn], bot_rings[ri + 1][k], bot_rings[ri][k]))
        bm_sap.faces.new((bot_rings[-1][k], bot_rings[-1][kn], top_rings[-1][kn], top_rings[-1][k]))
    bmesh.ops.recalc_face_normals(bm_sap, faces=bm_sap.faces)
    sap_mesh = bpy.data.meshes.new("Watch_Sapphire_Mesh")
    bm_sap.to_mesh(sap_mesh)
    bm_sap.free()
    sap_obj = bpy.data.objects.new("Watch_Sapphire_Crystal", sap_mesh)
    bpy.context.scene.collection.objects.link(sap_obj)
    _smooth(sap_obj)
    sap_obj.data.materials.append(mat_sapphire)
    sap_obj.parent = axial

    # Rest axial Z offsets: Sapphire sits cleanly atop inner bezel plane at z=0.0090 (zero bezel-glass intersection!)
    rest_z = {
        "caseback": -0.0068,
        "pcb": -0.0042,
        "gears": -0.0018,
        "bridge": 0.0006,
        "dial": 0.0034,
        "case": 0.0,
        "crown_x": 0.0320,
        "sapphire": 0.0090,
        "clasp_z": -0.0472,
    }
    caseback_grp.location.z = rest_z["caseback"]
    pcb_grp.location.z = rest_z["pcb"]
    gears_grp.location.z = rest_z["gears"]
    bridge_grp.location.z = rest_z["bridge"]
    dial_grp.location.z = rest_z["dial"]
    case_grp.location.z = rest_z["case"]
    sap_obj.location.z = rest_z["sapphire"]

    return {
        "root": root,
        "axial": axial,
        "bracelet_top": bracelet_top,
        "bracelet_bot": bracelet_bot,
        "clasp": clasp_grp,
        "caseback": caseback_grp,
        "caseback_screws": caseback_screws,
        "pcb": pcb_grp,
        "gears_grp": gears_grp,
        "gear_objs": gear_objs,
        "balance_wheel": bal_obj,
        "bridge": bridge_grp,
        "bridge_screws": bridge_screws,
        "dial": dial_grp,
        "hands": hand_objs,
        "case": case_grp,
        "crown": crown,
        "pushers": pushers,
        "sapphire": sap_obj,
        "rest_z": rest_z,
    }
