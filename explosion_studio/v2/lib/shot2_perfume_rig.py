"""Studio 2 Procedural 3D Rig: Heavy Cut-Crystal AMBER OUD Extrait Flacon, Animated Helical Spring, 24-Flute Cap & Atomizer Mist."""

from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

from lib.lookdev import mat_brushed_gold, mat_pbr_from_folder, set_bsdf_input

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
LABEL_PNG = V2_ROOT / "stills" / "perfume_label.png"


def _smooth(obj: bpy.types.Object) -> None:
    for p in obj.data.polygons:
        p.use_smooth = True


def _mat_cut_crystal(name: str = "CutCrystalIOR154") -> bpy.types.Material:
    """True path-traced solid lead crystal (IOR 1.54): authentic 21mm punt refraction, zero flat glare or hollow floor."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "DITHERED"
    mat.use_raytrace_refraction = False
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.90, 0.86, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.010
    bsdf.inputs["IOR"].default_value = 1.54
    bsdf.inputs["Alpha"].default_value = 1.0
    set_bsdf_input(bsdf, ("Transmission Weight", "Transmission"), 1.0)
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.85)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.65)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.008)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _mat_amber_oud(name: str = "AmberOudLiquid") -> bpy.types.Material:
    """Rich backlit cognac-amber elixir with dark perimeter depth and glowing golden heart."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.14, 0.038, 0.003, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.035
    bsdf.inputs["IOR"].default_value = 1.47
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.90)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.70)

    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.48
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.95, 0.38, 0.03, 1.0)  # Glowing golden honey center
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (0.18, 0.04, 0.003, 1.0)  # Rich smoked cognac edge depth
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
    set_bsdf_input(bsdf, ("Emission Strength",), 0.72)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _mat_dark_espresso_studio(name: str = "EspressoBronzeCyc") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.011, 0.008, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.86
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.06)
    return mat


def _mat_obsidian_inner(name: str = "ObsidianCoreMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.022, 0.020, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.38
    return mat


def _mat_label_face(name: str = "AmberOudLabelMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.36
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.35)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(LABEL_PNG), check_existing=True)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _mat_mist_droplets(name: str = "GoldenMistMat") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.92, 0.68, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.03
    bsdf.inputs["Alpha"].default_value = 0.42
    set_bsdf_input(bsdf, ("Emission Color", "Emission"), (1.0, 0.86, 0.48, 1.0))
    set_bsdf_input(bsdf, ("Emission Strength",), 2.8)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _mat_nero_marquina_marble(name: str = "NeroMarquinaPlinthMat") -> bpy.types.Material:
    """Seamless 3D procedural Nero Marquina obsidian stone with ultra-fine hairline gold-bone veins (zero zebra bands)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.45)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.5, 4.5, 4.5)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    # Organic domain warp so stone fissures look naturally fractured (not geometric!)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.65
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    mix_warp = nt.nodes.new("ShaderNodeMix")
    mix_warp.data_type = "VECTOR"
    mix_warp.inputs["Factor"].default_value = 0.24
    nt.links.new(mp.outputs["Vector"], mix_warp.inputs[4])
    nt.links.new(noise.outputs["Color"], mix_warp.inputs[5])

    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 1.65
    nt.links.new(mix_warp.outputs[1], vor.inputs["Vector"])

    # Subtle hairline muted-bronze veins (<1.5% surface area, 98.5% deep obsidian stone)
    ramp_col = nt.nodes.new("ShaderNodeValToRGB")
    ramp_col.color_ramp.elements[0].position = 0.0
    ramp_col.color_ramp.elements[0].color = (0.14, 0.10, 0.055, 1.0)
    e_edge = ramp_col.color_ramp.elements.new(0.012)
    e_edge.color = (0.026, 0.022, 0.019, 1.0)
    ramp_col.color_ramp.elements[-1].position = 0.06
    ramp_col.color_ramp.elements[-1].color = (0.015, 0.013, 0.012, 1.0)
    nt.links.new(vor.outputs["Distance"], ramp_col.inputs["Fac"])
    nt.links.new(ramp_col.outputs["Color"], bsdf.inputs["Base Color"])

    noise_r = nt.nodes.new("ShaderNodeTexNoise")
    noise_r.inputs["Scale"].default_value = 38.0
    noise_r.inputs["Detail"].default_value = 6.0
    nt.links.new(mp.outputs["Vector"], noise_r.inputs["Vector"])

    ramp_r = nt.nodes.new("ShaderNodeValToRGB")
    ramp_r.color_ramp.elements[0].position = 0.25
    ramp_r.color_ramp.elements[0].color = (0.30, 0.30, 0.30, 1.0)
    ramp_r.color_ramp.elements[1].position = 0.78
    ramp_r.color_ramp.elements[1].color = (0.36, 0.36, 0.36, 1.0)
    nt.links.new(noise_r.outputs["Fac"], ramp_r.inputs["Fac"])
    nt.links.new(ramp_r.outputs["Color"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def build_studio2_environment() -> tuple[bpy.types.Object, bpy.types.Object, float]:
    """Build 360-degree seamless Espresso-Bronze cyclorama bowl + Dark Smoked Marble plinth."""
    # 1. Revolved 360° concave studio bowl (guarantees zero horizon edge at every azimuth!)
    bm = bmesh.new()
    prof_rz = [
        (0.0, 0.0),
        (0.45, 0.0),
        (1.05, 0.0),
        (1.38, 0.06),
        (1.68, 0.24),
        (1.92, 0.58),
        (2.08, 1.05),
        (2.15, 1.65),
        (2.16, 2.35),
    ]
    n_seg = 64
    rings = []
    for r, z in prof_rz:
        if r == 0.0:
            v_ctr = bm.verts.new((0.0, 0.0, z))
            rings.append([v_ctr])
        else:
            row = []
            for k in range(n_seg):
                ang = (2.0 * math.pi * k) / n_seg
                row.append(bm.verts.new((r * math.cos(ang), r * math.sin(ang), z)))
            rings.append(row)

    for k in range(n_seg):
        bm.faces.new((rings[0][0], rings[1][k], rings[1][(k + 1) % n_seg]))
    for ri in range(1, len(rings) - 1):
        r0, r1 = rings[ri], rings[ri + 1]
        for k in range(n_seg):
            kn = (k + 1) % n_seg
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))

    cyc_mesh = bpy.data.meshes.new("Studio2Cyc360_Mesh")
    bm.to_mesh(cyc_mesh)
    bm.free()
    cyc = bpy.data.objects.new("Studio2Cyc360", cyc_mesh)
    bpy.context.scene.collection.objects.link(cyc)
    _smooth(cyc)
    cyc.data.materials.append(_mat_dark_espresso_studio())

    # 2. Dark Smoked Marble Plinth (beveled architectural cylinder)
    plinth_h = 0.042
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.145, depth=plinth_h, location=(0.0, 0.0, plinth_h * 0.5))
    plinth = bpy.context.active_object
    plinth.name = "PerfumeDarkMarblePlinth"
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.0055
    bev.segments = 4
    _smooth(plinth)
    plinth.data.materials.append(_mat_nero_marquina_marble())

    # 3. Subtle architectural brass inlay ring around the plinth perimeter
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.1445,
        minor_radius=0.0011,
        major_segments=72,
        minor_segments=12,
        location=(0.0, 0.0, plinth_h * 0.5 - 0.007),
    )
    inlay = bpy.context.active_object
    inlay.name = "PlinthBrassInlay"
    _smooth(inlay)
    inlay.data.materials.append(mat_brushed_gold("ChampagneBrassInlay", color=(0.88, 0.70, 0.34, 1.0), roughness=0.22))
    inlay.parent = plinth

    return cyc, plinth, plinth_h


def update_helical_spring_mesh(
    obj: bpy.types.Object,
    height: float,
    turns: float = 7.5,
    coil_radius: float = 0.0072,
    wire_radius: float = 0.00105,
    n_steps: int = 120,
    n_ring: int = 10,
) -> None:
    """Rebuild clean helical coil spring vertices dynamically without polygon stretching."""
    mesh = obj.data
    expected_verts = (n_steps + 1) * n_ring
    if len(mesh.vertices) != expected_verts:
        bm = bmesh.new()
        rings = []
        for _ in range(n_steps + 1):
            rings.append([bm.verts.new((0.0, 0.0, 0.0)) for _ in range(n_ring)])
        for i in range(n_steps):
            r0, r1 = rings[i], rings[i + 1]
            for j in range(n_ring):
                jn = (j + 1) % n_ring
                bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
        bm.to_mesh(mesh)
        bm.free()
        for p in mesh.polygons:
            p.use_smooth = True

    verts = mesh.vertices
    z_axis = Vector((0.0, 0.0, 1.0))
    for i in range(n_steps + 1):
        u = i / n_steps
        theta = u * turns * 2.0 * math.pi
        z = u * height
        c_pt = Vector((coil_radius * math.cos(theta), coil_radius * math.sin(theta), z))
        # Helix tangent
        tangent = Vector(
            (
                -coil_radius * turns * 2.0 * math.pi * math.sin(theta),
                coil_radius * turns * 2.0 * math.pi * math.cos(theta),
                height,
            )
        ).normalized()
        n1 = tangent.cross(z_axis)
        if n1.length < 1e-4:
            n1 = Vector((1.0, 0.0, 0.0))
        n1.normalize()
        n2 = tangent.cross(n1).normalized()
        base = i * n_ring
        for j in range(n_ring):
            phi = (2.0 * math.pi * j) / n_ring
            off = n1 * (wire_radius * math.cos(phi)) + n2 * (wire_radius * math.sin(phi))
            p = c_pt + off
            verts[base + j].co = (p.x, p.y, p.z)
    mesh.update()


def _build_crystal_flacon(parent: bpy.types.Object, mat_crystal: bpy.types.Material) -> bpy.types.Object:
    """Build beveled crystal square flacon with origin strictly at (0, 0, 0), inner cavity + glass bottle neck."""
    bw, bd, bh = 0.114, 0.070, 0.146
    # Outer glass slab -> apply location+scale so origin sits strictly at bottom center (0, 0, 0)!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, bh * 0.5))
    outer = bpy.context.active_object
    outer.name = "Perfume_Flacon"
    outer.scale = (bw, bd, bh)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)

    bev = outer.modifiers.new("OuterBev", type="BEVEL")
    bev.width = 0.0052
    bev.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev.name)

    # Crystal neck shoulder translated cleanly to z = bh + 0.009 in local space
    bm = bmesh.new()
    bm.from_mesh(outer.data)
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=48,
        radius1=0.0175,
        radius2=0.0175,
        depth=0.020,
        matrix=Matrix.Translation((0.0, 0.0, bh + 0.009)),
    )
    bm.to_mesh(outer.data)
    bm.free()

    # Boolean difference for crisp thick-bottom optical glass cavity (21mm crystal punt base!)
    cw, cd, ch = 0.084, 0.044, 0.114
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.021 + ch * 0.5))
    cutter = bpy.context.active_object
    cutter.scale = (cw, cd, ch)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
    bev_c = cutter.modifiers.new("CutBev", type="BEVEL")
    bev_c.width = 0.004
    bev_c.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev_c.name)

    bool_m = outer.modifiers.new("InnerCavity", type="BOOLEAN")
    bool_m.operation = "DIFFERENCE"
    bool_m.object = cutter
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier=bool_m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

    # Clear Boolean-added empty slot 0 so crystal binds directly to index 0!
    outer.data.materials.clear()
    _smooth(outer)
    outer.data.materials.append(mat_crystal)
    outer.parent = parent
    return outer


def _build_oud_core(parent: bpy.types.Object) -> bpy.types.Object:
    """Inner amber Oud juice volume matching glass cavity + origin at (0, 0, 0)."""
    lw, ld, lh = 0.078, 0.039, 0.108
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.023 + lh * 0.5))
    oud = bpy.context.active_object
    oud.name = "Perfume_Oud_Core"
    oud.scale = (lw, ld, lh)
    bpy.ops.object.transform_apply(location=True, rotation=False, scale=True)
    bev = oud.modifiers.new("OudBev", type="BEVEL")
    bev.width = 0.0035
    bev.segments = 3
    bpy.ops.object.modifier_apply(modifier=bev.name)
    _smooth(oud)
    oud.data.materials.append(_mat_amber_oud())
    oud.parent = parent
    return oud


def _build_label_plaque(parent: bpy.types.Object, mat_gold: bpy.types.Material) -> bpy.types.Object:
    """Champagne-brass beveled frame + planar UV-mapped AMBER OUD matte plaque."""
    pw, ph = 0.062, 0.075
    plaque_z = 0.076
    plaque_y = -0.0358

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, plaque_y, plaque_z))
    bezel = bpy.context.active_object
    bezel.name = "Perfume_Label_Bezel"
    bezel.scale = (pw + 0.005, 0.0026, ph + 0.005)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bev = bezel.modifiers.new("BezBev", type="BEVEL")
    bev.width = 0.0007
    bev.segments = 2
    _smooth(bezel)
    bezel.data.materials.append(mat_gold)
    bezel.parent = parent

    bm = bmesh.new()
    v0 = bm.verts.new((-pw * 0.5, -0.0014, -ph * 0.5))
    v1 = bm.verts.new((pw * 0.5, -0.0014, -ph * 0.5))
    v2 = bm.verts.new((pw * 0.5, -0.0014, ph * 0.5))
    v3 = bm.verts.new((-pw * 0.5, -0.0014, ph * 0.5))
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for lp, uv in zip(face.loops, uvs):
        lp[uv_layer].uv = uv

    mesh = bpy.data.meshes.new("Perfume_Label_Face_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    face_obj = bpy.data.objects.new("Perfume_Label_Face", mesh)
    bpy.context.scene.collection.objects.link(face_obj)
    face_obj.data.materials.append(_mat_label_face())
    face_obj.parent = bezel
    return bezel


def _build_diptube(parent: bpy.types.Object, mat_crystal: bpy.types.Material) -> bpy.types.Object:
    """Slender curved glass tube curving gently to bottom corner of Oud bottle."""
    curve_data = bpy.data.curves.new("DiptubeCurve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.0016
    curve_data.bevel_resolution = 6
    sp = curve_data.splines.new("BEZIER")
    pts = [
        Vector((0.0, 0.0, 0.162)),
        Vector((0.0, 0.0, 0.115)),
        Vector((0.014, 0.0, 0.062)),
        Vector((0.032, 0.0, 0.025)),
    ]
    sp.bezier_points.add(len(pts) - 1)
    for i, pt in enumerate(pts):
        bp = sp.bezier_points[i]
        bp.co = pt
        bp.handle_left_type = "AUTO"
        bp.handle_right_type = "AUTO"

    tube = bpy.data.objects.new("Perfume_Diptube", curve_data)
    bpy.context.scene.collection.objects.link(tube)
    mat_straw = bpy.data.materials.new("CrystalDiptubeStraw")
    mat_straw.use_nodes = True
    bs = mat_straw.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (0.90, 0.92, 0.94, 1.0)
    bs.inputs["Roughness"].default_value = 0.02
    bs.inputs["IOR"].default_value = 1.49
    bs.inputs["Alpha"].default_value = 1.0
    set_bsdf_input(bs, ("Transmission Weight", "Transmission"), 1.0)
    set_bsdf_input(bs, ("Specular IOR Level", "Specular"), 0.85)
    set_bsdf_input(bs, ("Coat Weight", "Clearcoat"), 0.5)
    tube.data.materials.append(mat_straw)
    tube.parent = parent
    return tube


def _build_collar_and_atomizer(parent: bpy.types.Object, mat_gold: bpy.types.Material, mat_dark: bpy.types.Material) -> dict:
    # 1. Crimp Collar resting over bottle neck (z=0.147..0.167)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0205, depth=0.018, location=(0.0, 0.0, 0.156))
    collar = bpy.context.active_object
    collar.name = "Perfume_Collar"
    bev = collar.modifiers.new("ColBev", type="BEVEL")
    bev.width = 0.0018
    bev.segments = 3
    _smooth(collar)
    collar.data.materials.append(mat_gold)
    collar.parent = parent

    # 2. Helical Spring (origin at base of spring seat z=0.158, expands cleanly along +Z!)
    sp_mesh = bpy.data.meshes.new("Perfume_Spring_Mesh")
    spring = bpy.data.objects.new("Perfume_Spring", sp_mesh)
    bpy.context.scene.collection.objects.link(spring)
    spring.location = (0.0, 0.0, 0.158)
    spring.data.materials.append(mat_brushed_gold("SpringSteelGold", color=(0.90, 0.80, 0.56, 1.0), roughness=0.16))
    spring.parent = parent
    update_helical_spring_mesh(spring, height=0.020)

    # 3. Stepped Atomizer Spray Head + Front Micro-Orifice (sits atop collar/spring at rest z=0.175)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0145, depth=0.022, location=(0.0, 0.0, 0.176))
    atom = bpy.context.active_object
    atom.name = "Perfume_Atomizer"
    bev_a = atom.modifiers.new("AtomBev", type="BEVEL")
    bev_a.width = 0.0015
    bev_a.segments = 3
    _smooth(atom)
    atom.data.materials.append(mat_gold)
    atom.parent = parent

    # Recessed dark mist nozzle insert facing -Y (local to atom!)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=24,
        radius=0.0036,
        depth=0.0022,
        rotation=(math.radians(90.0), 0.0, 0.0),
        location=(0.0, -0.0140, 0.001),
    )
    nozzle = bpy.context.active_object
    nozzle.name = "AtomizerOrifice"
    _smooth(nozzle)
    nozzle.data.materials.append(mat_dark)
    nozzle.parent = atom

    return {"collar": collar, "spring": spring, "atomizer": atom}


def _build_fluted_cap(parent: bpy.types.Object, mat_gold: bpy.types.Material, mat_dark: bpy.types.Material) -> bpy.types.Object:
    """Architectural 24-flute heavy brushed gold cap + weighted obsidian inner sleeve."""
    r_cap = 0.0268
    h_cap = 0.056
    n_flutes = 24
    sub_per_flute = 4
    n_circ = n_flutes * sub_per_flute

    bm = bmesh.new()
    bot_ring, top_ring = [], []
    for k in range(n_circ):
        ang = (2.0 * math.pi * k) / n_circ
        flute_wave = math.cos(n_flutes * ang)
        r = r_cap - 0.0013 * max(0.0, -flute_wave)
        x, y = r * math.cos(ang), r * math.sin(ang)
        bot_ring.append(bm.verts.new((x, y, 0.0)))
        top_ring.append(bm.verts.new((x, y, h_cap)))

    for k in range(n_circ):
        kn = (k + 1) % n_circ
        bm.faces.new((bot_ring[k], bot_ring[kn], top_ring[kn], top_ring[k]))

    v_top_c = bm.verts.new((0.0, 0.0, h_cap))
    v_bot_c = bm.verts.new((0.0, 0.0, 0.006))
    for k in range(n_circ):
        kn = (k + 1) % n_circ
        bm.faces.new((top_ring[k], top_ring[kn], v_top_c))
        bm.faces.new((bot_ring[kn], bot_ring[k], v_bot_c))

    cap_mesh = bpy.data.meshes.new("Perfume_Fluted_Cap_Mesh")
    bm.to_mesh(cap_mesh)
    bm.free()
    cap = bpy.data.objects.new("Perfume_Fluted_Cap", cap_mesh)
    bpy.context.scene.collection.objects.link(cap)
    cap.location = (0.0, 0.0, 0.146)  # Rests snugly down over collar & atomizer at rest!
    _smooth(cap)
    es = cap.modifiers.new("CapCrispTop", type="EDGE_SPLIT")
    es.split_angle = math.radians(42.0)
    cap.data.materials.append(mat_gold)
    cap.parent = parent

    # Dark anodized bottom collar ring inside cap perimeter (clears atomizer cylinder cleanly!)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.0230,
        minor_radius=0.0022,
        major_segments=48,
        minor_segments=12,
        location=(0.0, 0.0, 0.0028),
    )
    liner = bpy.context.active_object
    liner.name = "CapInnerRimRing"
    _smooth(liner)
    liner.data.materials.append(mat_dark)
    liner.parent = cap
    return cap


def _build_mist_plume(parent: bpy.types.Object) -> tuple[bpy.types.Object, list[Vector]]:
    """Build 280 sharp, crisp champagne-gold Venturi atomizer droplets erupting cleanly out of the nozzle pinhole."""
    bm = bmesh.new()
    dirs: list[Vector] = []
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    n_drops = 280
    for i in range(n_drops):
        t = (i + 0.5) / n_drops
        radial = math.sqrt(t)
        ang = i * golden_angle
        # Venturi spray profile: razor-tight throat at nozzle widening cleanly to 16 deg mist cone!
        dist_frac = t ** 1.15
        spread = 0.015 + 0.19 * (dist_frac ** 0.78)
        speed = 0.004 + 0.135 * dist_frac + 0.010 * math.sin(i * 1.7)
        dx = spread * math.cos(ang) * radial
        dz = spread * math.sin(ang) * radial
        dy = -1.0
        dv = Vector((dx, dy, dz)).normalized() * speed
        dirs.append(dv)
        r_drop = 0.00021 + 0.00015 * (1.0 - t)
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r_drop, matrix=Matrix.Translation((0.0, 0.0, 0.0)))

    mesh = bpy.data.meshes.new("Perfume_Mist_Plume_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    mist = bpy.data.objects.new("Perfume_Mist_Plume", mesh)
    bpy.context.scene.collection.objects.link(mist)
    mist.data.materials.append(_mat_mist_droplets())
    mist.parent = parent
    mist.hide_render = True
    return mist, dirs


def update_mist_plume(
    mist: bpy.types.Object,
    dirs: list[Vector],
    drop_rest_offsets: list[list[Vector]],
    orifice_local: Vector,
    mist_p: float,
) -> None:
    """Animate expanding golden atomizer droplets from orifice_local without leaving static artifacts."""
    if mist_p <= 0.005 or mist_p >= 0.995:
        mist.hide_render = True
        return
    mist.hide_render = False
    mist.location = orifice_local
    verts = mist.data.vertices
    n_per_drop = len(drop_rest_offsets[0])
    drag = 1.0 - (1.0 - mist_p) ** 2.3
    scale_drop = max(0.05, math.sin(math.pi * mist_p) ** 0.65)
    for idx, dv in enumerate(dirs):
        center = dv * drag + Vector((0.0, 0.0, -0.004 * (mist_p ** 1.35)))
        i0 = idx * n_per_drop
        offs = drop_rest_offsets[idx]
        for k in range(n_per_drop):
            p = center + offs[k] * scale_drop
            verts[i0 + k].co = (p.x, p.y, p.z)
    mist.data.update()


def build_perfume_rig(plinth_top_z: float) -> dict:
    """Assemble full 6-part Studio 2 Cut-Crystal Amber Oud rig seated on plinth_top_z."""
    root = bpy.data.objects.new("PerfumeHeroRig", None)
    bpy.context.scene.collection.objects.link(root)
    root.location = Vector((0.0, 0.0, plinth_top_z))

    mat_crystal = _mat_cut_crystal()
    mat_gold = mat_brushed_gold("ChampagneBrassHero", color=(0.88, 0.70, 0.34, 1.0), roughness=0.18)
    mat_dark = _mat_obsidian_inner()

    flacon = _build_crystal_flacon(root, mat_crystal)
    oud = _build_oud_core(flacon)
    label = _build_label_plaque(flacon, mat_gold)
    diptube = _build_diptube(root, mat_crystal)
    pump = _build_collar_and_atomizer(root, mat_gold, mat_dark)
    cap = _build_fluted_cap(root, mat_gold, mat_dark)
    mist, mist_dirs = _build_mist_plume(root)

    # Record exact rest unit-offsets for each mist droplet vertex so update_mist is 100% pure!
    n_per_drop = len(mist.data.vertices) // len(mist_dirs)
    drop_rest_offsets = []
    for idx in range(len(mist_dirs)):
        i0 = idx * n_per_drop
        drop_rest_offsets.append([mist.data.vertices[vi].co.copy() for vi in range(i0, i0 + n_per_drop)])

    return {
        "root": root,
        "flacon": flacon,
        "oud": oud,
        "label": label,
        "diptube": diptube,
        "collar": pump["collar"],
        "spring": pump["spring"],
        "atomizer": pump["atomizer"],
        "cap": cap,
        "mist": mist,
        "mist_dirs": mist_dirs,
        "drop_rest_offsets": drop_rest_offsets,
        "oud_shards": _build_oud_shards(root),
        "resin_drops": _build_resin_drops(root),
        "bokeh_motes": _build_bokeh_motes(root),
        "rest_z": {
            "flacon": 0.0,
            "diptube": 0.0,
            "collar": 0.156,
            "spring": 0.158,
            "atomizer": 0.176,
            "cap": 0.146,
        },
    }


def build_caustic_gobo_spot() -> tuple[bpy.types.Object, bpy.types.Object, bpy.types.Node]:
    """Projected silky liquid-gold caustic waves hugging plinth & crystal."""
    ldata = bpy.data.lights.new("PerfumeCausticGobo", type="SPOT")
    ldata.energy = 42.0
    ldata.color = (1.0, 0.72, 0.32)
    ldata.spot_size = math.radians(26.0)
    ldata.spot_blend = 0.65
    ldata.shadow_soft_size = 0.018
    ldata.use_nodes = True

    nt = ldata.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputLight")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.0

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 2.4, 2.4)
    nt.links.new(tc.outputs["Normal"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.5
    noise.inputs["Detail"].default_value = 3.0
    noise.inputs["Distortion"].default_value = 2.2
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "RINGS"
    wave.rings_direction = "SPHERICAL"
    wave.inputs["Scale"].default_value = 4.5
    wave.inputs["Distortion"].default_value = 3.8
    wave.inputs["Detail"].default_value = 2.0
    nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])

    mix_g = nt.nodes.new("ShaderNodeMix")
    mix_g.data_type = "FLOAT"
    mix_g.inputs["Factor"].default_value = 0.55
    nt.links.new(noise.outputs["Fac"], mix_g.inputs[2])
    nt.links.new(wave.outputs["Fac"], mix_g.inputs[3])

    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].position = 0.32
    ramp_c.color_ramp.elements[0].color = (0.08, 0.04, 0.015, 1.0)
    ramp_c.color_ramp.elements[1].position = 0.78
    ramp_c.color_ramp.elements[1].color = (1.0, 0.78, 0.36, 1.0)
    nt.links.new(mix_g.outputs[0], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])

    lobj = bpy.data.objects.new("PerfumeCausticGobo", ldata)
    lobj.location = Vector((0.46, -0.34, 0.76))
    bpy.context.scene.collection.objects.link(lobj)

    tgt = bpy.data.objects.new("PerfumeCausticGobo_Tgt", None)
    tgt.location = Vector((0.0, 0.0, 0.09))
    bpy.context.scene.collection.objects.link(tgt)
    tr = lobj.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    return lobj, tgt, mp


def _mat_charred_oud_wood() -> bpy.types.Material:
    mat = bpy.data.materials.new("CharredOudWoodMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.62
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.28)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.0, 2.0, 14.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.5
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 1.6
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.025, 0.014, 0.008, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.34, 0.16, 0.045, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.28
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def _build_oud_shards(parent: bpy.types.Object) -> list[dict]:
    """3 sleek charred agarwood Oud splinters orbiting serenely during explosion."""
    mat_wood = _mat_charred_oud_wood()
    specs = [
        {"r": 0.145, "z": 0.110, "ang0": -0.55, "len": 0.034, "rad": 0.0048, "tilt": (0.45, -0.35, 0.8), "spd": 1.3},
        {"r": 0.158, "z": 0.175, "ang0": 1.65, "len": 0.030, "rad": 0.0042, "tilt": (-0.55, 0.42, 2.1), "spd": -1.1},
        {"r": 0.138, "z": 0.072, "ang0": 3.45, "len": 0.032, "rad": 0.0045, "tilt": (0.28, 0.65, -1.1), "spd": 1.5},
    ]
    out = []
    for idx, sp in enumerate(specs):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            ang = math.atan2(v.co.y, v.co.x)
            flute = 1.0 + 0.18 * math.sin(ang * 5.0 + v.co.z * 3.0) + 0.10 * math.cos(v.co.z * 7.0)
            taper = max(0.18, 1.0 - 0.65 * (v.co.z ** 2))
            v.co.x *= sp["rad"] * flute * taper
            v.co.y *= sp["rad"] * 0.62 * flute * taper
            v.co.z *= sp["len"] * 0.5
        mesh = bpy.data.meshes.new(f"OudShardMesh_{idx}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"OudShard_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat_wood)
        obj.parent = parent
        obj.hide_render = True
        out.append({"obj": obj, **sp})
    return out


def _build_resin_drops(parent: bpy.types.Object) -> list[dict]:
    """5 tiny molten honey-amber Oud resin droplets catching backlight."""
    mat_resin = _mat_amber_oud("SuspendedAmberResin")
    specs = [
        {"r": 0.118, "z": 0.135, "ang0": -0.95, "sz": 0.0038, "rise": 0.030},
        {"r": 0.132, "z": 0.205, "ang0": 0.42, "sz": 0.0030, "rise": 0.036},
        {"r": 0.155, "z": 0.092, "ang0": 1.35, "sz": 0.0040, "rise": 0.025},
        {"r": 0.120, "z": 0.168, "ang0": 2.45, "sz": 0.0028, "rise": 0.040},
        {"r": 0.146, "z": 0.220, "ang0": -2.15, "sz": 0.0034, "rise": 0.028},
    ]
    out = []
    for idx, sp in enumerate(specs):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=sp["sz"])
        for v in bm.verts:
            if v.co.z > 0.0:
                v.co.z *= 1.38
                v.co.x *= 0.85
                v.co.y *= 0.85
        mesh = bpy.data.meshes.new(f"AmberResinMesh_{idx}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"AmberResinDrop_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        _smooth(obj)
        obj.data.materials.append(mat_resin)
        obj.parent = parent
        obj.hide_render = True
        out.append({"obj": obj, **sp})
    return out


def _build_bokeh_motes(parent: bpy.types.Object) -> list[dict]:
    """48 warm sunlit champagne essence motes drifting into f/2.8 optical bokeh."""
    mat_mote = bpy.data.materials.new("ChampagneBokehMoteMat")
    mat_mote.use_nodes = True
    nt = mat_mote.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.84, 0.45, 1.0)
    set_bsdf_input(bsdf, ("Emission Color", "Emission"), (1.0, 0.78, 0.36, 1.0))
    set_bsdf_input(bsdf, ("Emission Strength",), 2.8)

    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    shared_mesh = bpy.data.meshes.new("BokehMoteUnitMesh")
    bm.to_mesh(shared_mesh)
    bm.free()

    motes = []
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(48):
        t = (i + 0.5) / 48.0
        r = 0.12 + 0.24 * math.sqrt(t)
        ang = i * golden_angle
        z0 = 0.02 + 0.34 * ((i * 0.37) % 1.0)
        rad = 0.00045 + 0.00065 * ((i * 0.61) % 1.0)
        obj = bpy.data.objects.new(f"GoldBokehMote_{i:02d}", shared_mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj.data.materials.append(mat_mote)
        obj.parent = parent
        obj.hide_render = True
        motes.append({"obj": obj, "r": r, "ang0": ang, "z0": z0, "rad": rad, "spd": 0.45 + 0.35 * (t)})
    return motes


def update_ambience(rig: dict, caustic_map: bpy.types.Node, ff: float, exp_amb: float) -> None:
    """Update golden caustics, floating Oud shards, amber drops, and bokeh motes cleanly."""
    # Lock caustics at t=0.0 across rest frames (ff<=666) so zero shadow ghosts move before bottle lifts!
    t_orig = max(0.0, (ff - 650.0) / 30.0)
    if ff <= 666.0:
        t_eff = 0.0
    elif ff >= 682.0:
        t_eff = t_orig
    else:
        u_c = (ff - 666.0) / 16.0
        w_c = u_c * u_c * (3.0 - 2.0 * u_c)
        t_eff = t_orig * w_c
    caustic_map.inputs["Location"].default_value = (0.14 * math.sin(t_eff * 0.85), 0.12 * t_eff, 0.08 * math.cos(t_eff * 0.65))
    t_sec = t_orig

    show = exp_amb > 0.015
    for idx, sp in enumerate(rig["oud_shards"]):
        o = sp["obj"]
        o.hide_render = not show
        if not show:
            continue
        ang = sp["ang0"] + sp["spd"] * t_sec * 0.48
        r = sp["r"] * (0.78 + 0.22 * exp_amb)
        z = sp["z"] + 0.014 * math.sin(t_sec * 1.9 + idx)
        o.location = (r * math.cos(ang), r * math.sin(ang), z)
        tx, ty, tz = sp["tilt"]
        o.rotation_euler = (tx + 0.45 * t_sec, ty + 0.32 * t_sec, tz + 0.65 * t_sec)
        sc = exp_amb
        o.scale = (sc, sc, sc)

    for idx, sp in enumerate(rig["resin_drops"]):
        o = sp["obj"]
        o.hide_render = not show
        if not show:
            continue
        ang = sp["ang0"] + 0.55 * t_sec
        r = sp["r"] * (0.82 + 0.18 * exp_amb)
        z = sp["z"] + sp["rise"] * (0.35 * exp_amb) + 0.010 * math.sin(t_sec * 2.3 + idx * 1.2)
        o.location = (r * math.cos(ang), r * math.sin(ang), z)
        sc = exp_amb
        o.scale = (sc, sc, sc)

    for idx, mt in enumerate(rig["bokeh_motes"]):
        o = mt["obj"]
        o.hide_render = not show
        if not show:
            continue
        ang = mt["ang0"] + mt["spd"] * t_sec * 0.40
        z = mt["z0"] + 0.045 * t_sec * mt["spd"] + 0.008 * math.sin(t_sec * 2.5 + idx)
        o.location = (mt["r"] * math.cos(ang), mt["r"] * math.sin(ang), z)
        sc = mt["rad"] * exp_amb
        o.scale = (sc, sc, sc)
