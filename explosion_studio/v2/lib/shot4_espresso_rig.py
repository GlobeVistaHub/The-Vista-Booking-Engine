"""Procedural Italian E61 Espresso Machine & Live 9-Bar Tiger-Crema Extraction Rig (Studio 4 - Zero Explosion)."""

from __future__ import annotations

import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector

from lib.lookdev import mat_brushed_gold, mat_pbr_from_folder, set_bsdf_input

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
TEX_DIR = V2_ROOT / "stills" / "espresso_tex"


def _smooth(obj: bpy.types.Object) -> None:
    if obj.type == "MESH":
        for p in obj.data.polygons:
            p.use_smooth = True


def _add_bevel(obj: bpy.types.Object, width: float = 0.0025, segments: int = 3) -> None:
    bev = obj.modifiers.new(name="Bevel", type="BEVEL")
    bev.width = width
    bev.segments = segments
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(32.0)


def _add_weighted_normals(obj: bpy.types.Object) -> None:
    """Lock flat apron face normals perpendicular to prevent diagonal bevel corner smudging."""
    wn = obj.modifiers.new(name="WeightedNormal", type="WEIGHTED_NORMAL")
    wn.mode = "FACE_AREA"
    wn.weight = 100
    wn.keep_sharp = False


def _mat_chrome_steel(name: str = "BrushedChampagneSteel", tint=(0.86, 0.84, 0.80, 1.0), rough: float = 0.14) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = tint
    bsdf.inputs["Metallic"].default_value = 1.0
    set_bsdf_input(bsdf, ("Anisotropic",), 0.55)

    # Fine isotropic-XY brushed micro-grain preventing broad blotchy smudges on horizontal trays
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (260.0, 260.0, 260.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 14.0
    nz.inputs["Detail"].default_value = 8.0
    map_r = nt.nodes.new("ShaderNodeMapRange")
    map_r.inputs["To Min"].default_value = max(0.05, rough - 0.018)
    map_r.inputs["To Max"].default_value = min(0.32, rough + 0.018)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], map_r.inputs["Value"])
    nt.links.new(map_r.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def _mat_cream_enamel(name: str = "ObsidianEspressoChassis") -> bpy.types.Material:
    """Rich satin matte warm-obsidian powder coat contrasting warmly against brushed chrome & sunlit travertine."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.042, 0.034, 0.029, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.25
    bsdf.inputs["Roughness"].default_value = 0.26
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.35)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.12)
    return mat


def _mat_dark_walnut(name: str = "DarkWalnutWood") -> bpy.types.Material:
    """Procedural American dark smoked walnut woodgrain with rich longitudinal fibers."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (14.0, 2.2, 14.0)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 6.5
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Roughness"].default_value = 0.68
    nz.inputs["Distortion"].default_value = 1.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (0.035, 0.015, 0.006, 1.0)
    e1 = ramp.color_ramp.elements.new(0.55)
    e1.color = (0.095, 0.042, 0.016, 1.0)
    ramp.color_ramp.elements[-1].position = 0.85
    ramp.color_ramp.elements[-1].color = (0.165, 0.078, 0.030, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.34
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.25)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.18)
    return mat


def _mat_matte_espresso_iron(name: str = "MatteWarmGraphite") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.045, 0.038, 0.034, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.65
    bsdf.inputs["Roughness"].default_value = 0.44
    return mat


def _mat_image_plane(name: str, img_path: Path, metallic: float = 0.0, rough: float = 0.28) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(img_path), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _mat_borosilicate_glass(name: str = "BorosilicateCupGlass", ior: float = 1.50) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    refr = nt.nodes.new("ShaderNodeBsdfRefraction")
    refr.inputs["Color"].default_value = (0.975, 0.985, 0.992, 1.0)
    refr.inputs["Roughness"].default_value = 0.012
    refr.inputs["IOR"].default_value = ior
    gloss = nt.nodes.new("ShaderNodeBsdfGlossy")
    gloss.inputs["Color"].default_value = (1.0, 0.99, 0.97, 1.0)
    gloss.inputs["Roughness"].default_value = 0.018
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.22
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = 0.04
    mr.inputs["To Max"].default_value = 0.65
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"])
    nt.links.new(refr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(gloss.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def _mat_espresso_body(name: str = "DarkEspressoLiquid") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.018, 0.006, 0.002, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.04
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.90)
    set_bsdf_input(bsdf, ("Subsurface Weight", "Subsurface"), 0.08)
    return mat


def _mat_tiger_crema(name: str = "GoldenTigerCrema") -> bpy.types.Material:
    """Rich amber-hazelnut silky crema foam with marble tiger-stripes & warm subsurface depth."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (9.0, 9.0, 26.0)
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.rings_direction = "Z"
    wv.inputs["Scale"].default_value = 5.5
    wv.inputs["Distortion"].default_value = 7.5
    wv.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.20
    ramp.color_ramp.elements[0].color = (0.14, 0.048, 0.010, 1.0)  # deep roasted mahogany tiger streak
    e1 = ramp.color_ramp.elements.new(0.54)
    e1.color = (0.44, 0.19, 0.042, 1.0)  # rich caramelized hazelnut crema
    ramp.color_ramp.elements[-1].position = 0.88
    ramp.color_ramp.elements[-1].color = (0.70, 0.38, 0.11, 1.0)  # silky amber gold microfoam
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
    nt.links.new(wv.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.24
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.55)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.08)
    set_bsdf_input(bsdf, ("Subsurface Weight", "Subsurface"), 0.35)
    set_bsdf_input(bsdf, ("Subsurface Radius",), Vector((0.65, 0.32, 0.10)))
    return mat


def _mat_crema_stream(name: str = "AmberCremaStream") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 24.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.26
    ramp.color_ramp.elements[0].color = (0.09, 0.028, 0.005, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (0.50, 0.22, 0.05, 1.0)
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.06
    set_bsdf_input(bsdf, ("Transmission Weight", "Transmission"), 0.14)
    bsdf.inputs["IOR"].default_value = 1.35
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.90)
    return mat


def _mat_morning_steam(name: str = "MorningSteamWisp") -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (1.0, 0.97, 0.92, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.85

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    # Soft horizontal + vertical edge fade so wisps look like pure sunlit micro-vapor
    dx = nt.nodes.new("ShaderNodeMath")
    dx.operation = "ABSOLUTE"
    sub_x = nt.nodes.new("ShaderNodeMath")
    sub_x.operation = "SUBTRACT"
    sub_x.inputs[1].default_value = 0.5
    nt.links.new(sep.outputs["X"], sub_x.inputs[0])
    nt.links.new(sub_x.outputs["Value"], dx.inputs[0])

    mx = nt.nodes.new("ShaderNodeMapRange")
    mx.inputs["From Min"].default_value = 0.05
    mx.inputs["From Max"].default_value = 0.46
    mx.inputs["To Min"].default_value = 1.0
    mx.inputs["To Max"].default_value = 0.0
    nt.links.new(dx.outputs["Value"], mx.inputs["Value"])

    my = nt.nodes.new("ShaderNodeMapRange")
    my.inputs["From Min"].default_value = 0.05
    my.inputs["From Max"].default_value = 0.96
    my.inputs["To Min"].default_value = 0.34
    my.inputs["To Max"].default_value = 0.0
    nt.links.new(sep.outputs["Y"], my.inputs["Value"])

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 5.5
    nz.inputs["Detail"].default_value = 4.0
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (2.4, 0.9, 1.0)
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])

    m1 = nt.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    m2 = nt.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    nt.links.new(mx.outputs["Result"], m1.inputs[0])
    nt.links.new(my.outputs["Result"], m1.inputs[1])
    nt.links.new(m1.outputs["Value"], m2.inputs[0])
    nt.links.new(nz.outputs["Fac"], m2.inputs[1])
    nt.links.new(m2.outputs["Value"], bsdf.inputs["Alpha"])
    return mat


def _mat_coffee_bean(name: str = "RoastedCoffeeBean") -> bpy.types.Material:
    """Velvety matte roasted coffee-bean skin with fine micro-roast bump and lighter central chaff seam (zero wet plastic shine)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])

    # Highlight the central roasted S-seam lightly with warm golden-caramel parchment vs velvety dark cocoa body
    abs_x = nt.nodes.new("ShaderNodeMath")
    abs_x.operation = "ABSOLUTE"
    nt.links.new(sep.outputs["X"], abs_x.inputs[0])

    mr_seam = nt.nodes.new("ShaderNodeMapRange")
    mr_seam.inputs["From Min"].default_value = 0.0002
    mr_seam.inputs["From Max"].default_value = 0.0020
    mr_seam.inputs["To Min"].default_value = 0.0
    mr_seam.inputs["To Max"].default_value = 1.0
    nt.links.new(abs_x.outputs["Value"], mr_seam.inputs["Value"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[6].default_value = (0.24, 0.125, 0.052, 1.0)  # warm caramel chaff seam
    mix_col.inputs[7].default_value = (0.088, 0.036, 0.013, 1.0)  # velvety medium-dark roasted bean skin
    nt.links.new(mr_seam.outputs["Result"], mix_col.inputs[0])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    bsdf.inputs["Roughness"].default_value = 0.68
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.24)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.0)

    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 120.0
    nz.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.0008
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _build_uv_disc_y(name: str, radius: float, segs: int = 64, mat: bpy.types.Material | None = None) -> bpy.types.Object:
    """Create circular dial disc in X-Z plane facing -Y with exact upright U=[0..1], V=[0..1]."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    v_center = bm.verts.new((0.0, 0.0, 0.0))
    ring = []
    for i in range(segs):
        a = (2.0 * math.pi * i) / segs
        ring.append(bm.verts.new((radius * math.cos(a), 0.0, radius * math.sin(a))))
    for i in range(segs):
        v1 = ring[i]
        v2 = ring[(i + 1) % segs]
        face = bm.faces.new((v_center, v2, v1))
        face.smooth = True
        for lp in face.loops:
            co = lp.vert.co
            lp[uv_layer].uv = (0.5 + co.x / (2.0 * radius), 0.5 + co.z / (2.0 * radius))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(mat)
    return obj


def _build_uv_plate_y(name: str, w: float, h: float, mat: bpy.types.Material) -> bpy.types.Object:
    """Create crisp UV plaque rectangle in X-Z plane facing -Y."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    hw, hh = w * 0.5, h * 0.5
    v0 = bm.verts.new((-hw, 0.0, -hh))
    v1 = bm.verts.new((hw, 0.0, -hh))
    v2 = bm.verts.new((hw, 0.0, hh))
    v3 = bm.verts.new((-hw, 0.0, hh))
    f = bm.faces.new((v0, v1, v2, v3))
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for lp, uv in zip(f.loops, uvs):
        lp[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _build_double_wall_glass(cup_x: float, cup_y: float, cup_z: float, mat_glass: bpy.types.Material) -> bpy.types.Object:
    """Spun lathe borosilicate double-walled espresso glass cup seated flush at cup_z."""
    mesh = bpy.data.meshes.new("CrystalDoubleWallGlass")
    bm = bmesh.new()
    segs = 72
    # Cross-section profile (r, z_local) tracing outer wall -> rounded top lip -> inner cavity -> inner base -> back to center
    prof = [
        (0.0, 0.0005),
        (0.024, 0.0005),
        (0.030, 0.004),
        (0.0345, 0.018),
        (0.0375, 0.044),
        (0.0390, 0.068),
        (0.0382, 0.071),
        (0.0355, 0.0715),
        (0.0332, 0.068),
        (0.0305, 0.044),
        (0.0265, 0.020),
        (0.0215, 0.0115),
        (0.0, 0.0105),
    ]
    rings = []
    for r, z in prof:
        if r == 0.0:
            v = bm.verts.new((0.0, 0.0, z))
            rings.append([v] * segs)
        else:
            ring = []
            for i in range(segs):
                a = (2.0 * math.pi * i) / segs
                ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
            rings.append(ring)

    for j in range(len(rings) - 1):
        r0, r1 = rings[j], rings[j + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            pts = [r0[i], r0[ni], r1[ni], r1[i]]
            uniq = []
            for p in pts:
                if p not in uniq:
                    uniq.append(p)
            if len(uniq) >= 3:
                f = bm.faces.new(uniq)
                f.smooth = True

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("CrystalDoubleWallGlass", mesh)
    obj.location = (cup_x, cup_y, cup_z)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat_glass)
    return obj


def _build_stream_cone(name: str, cup_x: float, cup_y: float, z_top: float, z_bot: float, mat: bpy.types.Material) -> bpy.types.Object:
    """Tapered multi-ring laminar coffee extraction stream ready for per-frame radial shaping."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    segs = 28
    rings_n = 24
    rings = []
    for k in range(rings_n + 1):
        t = k / rings_n
        z = z_top - t * (z_top - z_bot)
        r = 0.0052 * (1.0 - 0.65 * (t ** 0.55)) + 0.0014
        ring = []
        for i in range(segs):
            a = (2.0 * math.pi * i) / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        rings.append(ring)
    for k in range(rings_n):
        for i in range(segs):
            ni = (i + 1) % segs
            f = bm.faces.new((rings[k][i], rings[k + 1][i], rings[k + 1][ni], rings[k][ni]))
            f.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = (cup_x, cup_y, 0.0)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def _create_coffee_bean_mesh(radius: float = 0.0029) -> bpy.types.Mesh:
    """Build one shared velvety S-creased coffee-bean mesh (`~4x6mm`) for crisp foreground typography."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=radius, location=(0.0, 0.0, 0.0))
    bean = bpy.context.active_object
    for v in bean.data.vertices:
        v.co.x *= 0.84
        v.co.y *= 1.38
        v.co.z *= 0.64
        if v.co.z < -radius * 0.15:
            v.co.z = -radius * 0.34 + (v.co.z + radius * 0.34) * 0.18
        s_off = (radius * 0.11) * math.sin(v.co.y * (340.0 * (0.0068 / radius)))
        d_groove = abs(v.co.x - s_off)
        w_gr = radius * 0.30
        if v.co.z > 0.0 and d_groove < w_gr:
            v.co.z -= (radius * 0.42) * (1.0 - d_groove / w_gr) ** 1.4
    bean.data.update()
    mesh = bean.data
    bpy.data.objects.remove(bean, do_unlink=True)
    for p in mesh.polygons:
        p.use_smooth = True
    return mesh


def _sample_polyline(pts: list[tuple[float, float]], spacing: float) -> list[tuple[float, float, float]]:
    out: list[tuple[float, float, float]] = []
    for a, b in zip(pts[:-1], pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        seg_len = math.hypot(dx, dy)
        if seg_len < 1e-6:
            continue
        ang = math.atan2(dy, dx) - math.pi * 0.5
        n_steps = max(1, int(round(seg_len / spacing)))
        for k in range(n_steps + 1):
            if k == 0 and out and math.hypot(a[0] - out[-1][0], a[1] - out[-1][1]) < spacing * 0.45:
                continue
            t = k / n_steps
            out.append((a[0] + dx * t, a[1] + dy * t, ang))
    return out


def _draw_coffee_bean_i_love_coffee(mat_bean: bpy.types.Material, parent_root: bpy.types.Object) -> None:
    """Spell crisp 'I ♥' over 'COFFEE' using matte S-creased mocha beans centered strictly inside feet span."""
    mesh = _create_coffee_bean_mesh(radius=0.0023)
    mesh.materials.append(mat_bean)

    def place_glyph(strokes: list[list[tuple[float, float]]], ox: float, oy: float, gw: float, gh: float, step: float):
        placed: list[tuple[float, float, float]] = []
        for st in strokes:
            wpts = [(ox + px * gw, oy + py * gh) for px, py in st]
            for x, y, ang in _sample_polyline(wpts, step):
                if all(math.hypot(x - qx, y - qy) >= step * 0.68 for qx, qy, _ in placed):
                    placed.append((x, y, ang))
        return placed

    # Normalized [0..1]x[0..1] crisp stroke glyphs (x right, y up toward machine)
    glyphs = {
        "I": [[(0.25, 0.95), (0.75, 0.95)], [(0.50, 0.95), (0.50, 0.05)], [(0.25, 0.05), (0.75, 0.05)]],
        "HEART": [[
            (0.50, 0.05), (0.14, 0.46), (0.04, 0.74), (0.20, 0.96), (0.42, 0.88),
            (0.50, 0.70), (0.58, 0.88), (0.80, 0.96), (0.96, 0.74), (0.86, 0.46), (0.50, 0.05),
        ]],
        "C": [[(0.88, 0.86), (0.62, 0.98), (0.26, 0.90), (0.10, 0.50), (0.26, 0.10), (0.62, 0.02), (0.88, 0.14)]],
        "O": [[
            (0.50, 0.98), (0.16, 0.82), (0.08, 0.50), (0.16, 0.18), (0.50, 0.02),
            (0.84, 0.18), (0.92, 0.50), (0.84, 0.82), (0.50, 0.98),
        ]],
        "F": [[(0.88, 0.96), (0.18, 0.96), (0.18, 0.04)], [(0.18, 0.54), (0.74, 0.54)]],
        "E": [[(0.88, 0.96), (0.18, 0.96), (0.18, 0.04), (0.88, 0.04)], [(0.18, 0.52), (0.76, 0.52)]],
    }

    all_beans: list[tuple[float, float, float]] = []
    # Compact centered top row: "I ♥" (`y = -0.140 .. -0.110`)
    all_beans.extend(place_glyph(glyphs["I"], -0.036, -0.138, 0.017, 0.028, 0.0054))
    all_beans.extend(place_glyph(glyphs["HEART"], -0.002, -0.140, 0.034, 0.032, 0.0052))

    # Compact centered bottom row: "C O F F E E" (`x ∈ [-0.079 .. +0.079]`, safely unclipped at EVERY frame!)
    word = "COFFEE"
    gw, gh, gap = 0.020, 0.031, 0.0076
    total_w = len(word) * gw + (len(word) - 1) * gap
    x_cur = -0.5 * total_w
    for ch in word:
        all_beans.extend(place_glyph(glyphs[ch], x_cur, -0.186, gw, gh, 0.0052))
        x_cur += gw + gap

    for idx, (bx, by, ang) in enumerate(all_beans):
        ob = bpy.data.objects.new(f"BeanGlyph_{idx:03d}", mesh)
        ob.location = (bx, by, 0.0012)
        sc_var = 0.94 + 0.14 * ((idx * 37) % 10) / 9.0
        ob.scale = (sc_var, sc_var, sc_var)
        ob.rotation_euler = (-0.22, 0.0, ang + 0.12 * math.sin(idx * 2.1))
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = parent_root


def build_espresso_rig() -> dict:
    """Build complete sunlit Italian E61 espresso machine, bottomless walnut portafilter & live extraction cup."""
    mat_chrome = _mat_chrome_steel("E61ChromeSteel", tint=(0.88, 0.86, 0.83, 1.0), rough=0.11)
    mat_champ = _mat_chrome_steel("E61ChampagneTower", tint=(0.82, 0.76, 0.66, 1.0), rough=0.18)
    mat_gold = mat_brushed_gold("EspressoBrassAccent", color=(0.88, 0.68, 0.30, 1.0), roughness=0.18)
    mat_enamel = _mat_cream_enamel()
    mat_walnut = _mat_dark_walnut()
    mat_iron = _mat_matte_espresso_iron()
    mat_glass = _mat_borosilicate_glass(ior=1.50)
    mat_coffee = _mat_espresso_body()
    mat_crema = _mat_tiger_crema()
    mat_stream = _mat_crema_stream()
    mat_steam = _mat_morning_steam()
    mat_bean = _mat_coffee_bean()
    mat_dial = _mat_image_plane("GaugeDialMat", TEX_DIR / "espresso_gauge_dial.png", metallic=0.0, rough=0.22)
    mat_plaque = _mat_image_plane("FrontPlaqueMat", TEX_DIR / "espresso_front_plaque.png", metallic=0.68, rough=0.26)

    root = bpy.data.objects.new("EspressoRigRoot", None)
    bpy.context.scene.collection.objects.link(root)

    # 1. Grounded 4 Machined Brass Feet (flush z=0.0..0.012)
    for fx, fy in [(-0.118, -0.055), (0.118, -0.055), (-0.118, 0.145), (0.118, 0.145)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.016, depth=0.012, location=(fx, fy, 0.006))
        ft = bpy.context.active_object
        _smooth(ft)
        _add_bevel(ft, 0.0018, 2)
        ft.data.materials.append(mat_gold)
        ft.parent = root

    # 2. Chamfered Drip Tray Base Box (z=0.012..0.044, front overhanging cleanly for cup platform)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.045, 0.028))
    drip = bpy.context.active_object
    drip.scale = (0.285, 0.255, 0.032)
    bpy.ops.object.transform_apply(scale=True)
    _add_bevel(drip, 0.004, 3)
    _smooth(drip)
    _add_weighted_normals(drip)
    drip.data.materials.append(mat_chrome)
    drip.parent = root

    # 2b. Louvered Drip Grille Bars resting cleanly at top of tray (z=0.0445..0.0465)
    z_cup_seat = 0.0465
    for idx in range(11):
        ly = -0.068 + idx * 0.0125
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, ly, 0.0455))
        bar = bpy.context.active_object
        bar.scale = (0.258, 0.0065, 0.0020)
        bpy.ops.object.transform_apply(scale=True)
        bar.data.materials.append(mat_iron if idx % 2 else mat_chrome)
        bar.parent = root

    # 3. Cream Enamel Lower Pedestal + Champagne Chrome Main Boiler Body (y=0.045..0.185)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.112, 0.145))
    body = bpy.context.active_object
    body.scale = (0.278, 0.135, 0.212)
    bpy.ops.object.transform_apply(scale=True)
    _add_bevel(body, 0.008, 4)
    _smooth(body)
    _add_weighted_normals(body)
    body.data.materials.append(mat_enamel)
    body.parent = root

    # Front Stainless Backsplash Panel (`y = 0.0435`)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.044, 0.145))
    front_wall = bpy.context.active_object
    front_wall.scale = (0.254, 0.008, 0.194)
    bpy.ops.object.transform_apply(scale=True)
    _add_bevel(front_wall, 0.002, 2)
    _smooth(front_wall)
    _add_weighted_normals(front_wall)
    front_wall.data.materials.append(mat_champ)
    front_wall.parent = root

    # Brass Cup-Warmer Rail Columns & Top Ring (z=0.251..0.275)
    for rx, ry in [(-0.125, 0.056), (0.125, 0.056), (-0.125, 0.168), (0.125, 0.168)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0042, depth=0.022, location=(rx, ry, 0.262))
        p = bpy.context.active_object
        _smooth(p)
        p.data.materials.append(mat_gold)
        p.parent = root
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.112, 0.272))
    rail = bpy.context.active_object
    rail.scale = (0.254, 0.116, 0.0045)
    bpy.ops.object.transform_apply(scale=True)
    rail_bmesh = bmesh.new()
    # Clean hollow perimeter rail frame
    rail.data.materials.append(mat_gold)
    rail.parent = root
    bpy.data.objects.remove(rail, do_unlink=True)
    for rx, ry, sx, sy in [
        (0.0, 0.056, 0.255, 0.0055),
        (0.0, 0.168, 0.255, 0.0055),
        (-0.125, 0.112, 0.0055, 0.116),
        (0.125, 0.112, 0.0055, 0.116),
    ]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(rx, ry, 0.272))
        rb = bpy.context.active_object
        rb.scale = (sx, sy, 0.0055)
        bpy.ops.object.transform_apply(scale=True)
        _add_bevel(rb, 0.0012, 2)
        rb.data.materials.append(mat_gold)
        rb.parent = root

    # Brushed Brass Heritage Front Plaque mounted on crisp unobstructed drip-tray apron (`y=-0.0835`, `z=0.028`)
    plaque = _build_uv_plate_y("EspressoFrontPlaque", 0.120, 0.024, mat_plaque)
    plaque.location = (0.0, -0.0835, 0.028)
    plaque.parent = root

    # 4. E61 Iconic Stepped Thermosyphon Grouphead Collar centered over Cup (`x=0, y=-0.022`)
    cup_x, cup_y = 0.0, -0.022
    # Horizontal neck bridging backsplash (`y=0.044`) to grouphead (`y=-0.022`)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.026, depth=0.068, location=(cup_x, 0.012, 0.194), rotation=(math.pi * 0.5, 0.0, 0.0))
    neck = bpy.context.active_object
    _smooth(neck)
    neck.data.materials.append(mat_chrome)
    neck.parent = root

    for r_g, h_g, z_g, m_g in [
        (0.031, 0.020, 0.232, mat_gold),
        (0.036, 0.042, 0.204, mat_chrome),
        (0.041, 0.026, 0.172, mat_chrome),
    ]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=r_g, depth=h_g, location=(cup_x, cup_y, z_g))
        gc = bpy.context.active_object
        _smooth(gc)
        _add_bevel(gc, 0.0022, 3)
        gc.data.materials.append(m_g)
        gc.parent = root

    # 4b. Side Brew Lever Pivot (`x = +0.046, y = -0.022, z = 0.194`)
    lever_pivot = bpy.data.objects.new("BrewLeverPivot", None)
    lever_pivot.location = (0.044, cup_y, 0.194)
    bpy.context.scene.collection.objects.link(lever_pivot)
    lever_pivot.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.009, depth=0.016, location=(0.005, 0.0, 0.0), rotation=(0.0, math.pi * 0.5, 0.0))
    lp_hub = bpy.context.active_object
    _smooth(lp_hub)
    lp_hub.data.materials.append(mat_gold)
    lp_hub.parent = lever_pivot

    # Collinear axis: (-Y, -Z) along rot_x = -52° -> zero air gap from hub -> chrome shaft -> walnut knob
    ax_rot = math.radians(-52.0)
    dir_y, dir_z = -math.sin(abs(ax_rot)), -math.cos(abs(ax_rot))
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0038, depth=0.046, location=(0.011, dir_y * 0.021, dir_z * 0.021), rotation=(ax_rot, 0.0, 0.0))
    lp_rod = bpy.context.active_object
    _smooth(lp_rod)
    lp_rod.data.materials.append(mat_chrome)
    lp_rod.parent = lever_pivot

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0095, depth=0.022, location=(0.011, dir_y * 0.045, dir_z * 0.045), rotation=(ax_rot, 0.0, 0.0))
    lp_knob = bpy.context.active_object
    _smooth(lp_knob)
    _add_bevel(lp_knob, 0.0025, 3)
    lp_knob.data.materials.append(mat_walnut)
    lp_knob.parent = lever_pivot

    # 5. Twin Rotary Walnut Steam Valve Knobs & Stainless Steam Wand (`x = -0.088`)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.017, depth=0.018, location=(-0.088, 0.034, 0.215), rotation=(math.pi * 0.5, 0.0, 0.0))
    v_knob = bpy.context.active_object
    _smooth(v_knob)
    _add_bevel(v_knob, 0.0028, 3)
    v_knob.data.materials.append(mat_walnut)
    v_knob.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.006, depth=0.005, location=(-0.088, 0.023, 0.215), rotation=(math.pi * 0.5, 0.0, 0.0))
    v_cap = bpy.context.active_object
    _smooth(v_cap)
    v_cap.data.materials.append(mat_gold)
    v_cap.parent = root

    # Steam wand anchored inside front wall with machined brass swivel ball-joint socket, anti-scald sleeve & tip
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0115, depth=0.008, location=(-0.088, 0.041, 0.188), rotation=(math.pi * 0.5, 0.0, 0.0))
    swivel_collar = bpy.context.active_object
    _smooth(swivel_collar)
    _add_bevel(swivel_collar, 0.0014, 2)
    swivel_collar.data.materials.append(mat_gold)
    swivel_collar.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=0.0078, location=(-0.088, 0.036, 0.188))
    swivel_ball = bpy.context.active_object
    _smooth(swivel_ball)
    swivel_ball.data.materials.append(mat_chrome)
    swivel_ball.parent = root

    curve_data = bpy.data.curves.new("SteamWandCurve", type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = 0.0042
    curve_data.bevel_resolution = 6
    curve_data.use_fill_caps = True
    spl = curve_data.splines.new("NURBS")
    pts_w = [
        (-0.088, 0.044, 0.188, 1.0),
        (-0.095, 0.028, 0.175, 1.0),
        (-0.106, 0.010, 0.156, 1.0),
        (-0.114, -0.012, 0.130, 1.0),
        (-0.118, -0.026, 0.104, 1.0),
    ]
    spl.points.add(len(pts_w) - 1)
    for k, pt in enumerate(pts_w):
        spl.points[k].co = pt
    spl.use_endpoint_u = True
    wand = bpy.data.objects.new("SteamWand", curve_data)
    bpy.context.scene.collection.objects.link(wand)
    wand.data.materials.append(mat_chrome)
    wand.parent = root

    # Machined brass steam nozzle tip (~5.0 cm clearance above drip tray grille for milk pitcher/cup)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0052, depth=0.010, location=(-0.118, -0.026, 0.099))
    steam_tip = bpy.context.active_object
    _smooth(steam_tip)
    _add_bevel(steam_tip, 0.0012, 2)
    steam_tip.data.materials.append(mat_gold)
    steam_tip.parent = root

    # 6. Center Brass Manometer Pressure Gauge (`z = 0.215, y = 0.034`) facing camera cleanly (disc strictly in front of brass bezel!)
    gx, gy, gz = 0.088, 0.034, 0.215
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=0.0272, depth=0.012, location=(gx, gy + 0.005, gz), rotation=(math.pi * 0.5, 0.0, 0.0))
    g_bezel = bpy.context.active_object
    _smooth(g_bezel)
    _add_bevel(g_bezel, 0.0022, 3)
    g_bezel.data.materials.append(mat_gold)
    g_bezel.parent = root

    g_face = _build_uv_disc_y("GaugeDialDisc", 0.0242, 64, mat_dial)
    g_face.location = (gx, gy - 0.0018, gz)
    g_face.parent = root

    # Blued-espresso animated Pressure Needle (`theta_y = 0` points Straight UP = 8 BAR)
    needle_pivot = bpy.data.objects.new("GaugeNeedlePivot", None)
    needle_pivot.location = (gx, gy - 0.0032, gz)
    bpy.context.scene.collection.objects.link(needle_pivot)
    needle_pivot.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=0.0014, radius2=0.00025, depth=0.019, location=(0.0, 0.0, 0.0075))
    needle_ptr = bpy.context.active_object
    needle_ptr.scale = (1.0, 0.35, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    needle_ptr.data.materials.append(mat_iron)
    needle_ptr.parent = needle_pivot

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0026, depth=0.0022, location=(0.0, 0.0, 0.0), rotation=(math.pi * 0.5, 0.0, 0.0))
    needle_cap = bpy.context.active_object
    _smooth(needle_cap)
    needle_cap.data.materials.append(mat_gold)
    needle_cap.parent = needle_pivot

    # 7. Turned Walnut & Brass Bottomless Portafilter (`PortafilterPivot` centered under grouphead `(0, -0.022, 0.151)`)
    pf_pivot = bpy.data.objects.new("PortafilterPivot", None)
    pf_pivot.location = (cup_x, cup_y, 0.151)
    bpy.context.scene.collection.objects.link(pf_pivot)
    pf_pivot.parent = root

    # Exposed brass basket ring + inner perforated chrome bottomless mesh (`z_local = -0.010..0.008`)
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=0.036, depth=0.019, location=(0.0, 0.0, 0.0))
    pf_ring = bpy.context.active_object
    _smooth(pf_ring)
    _add_bevel(pf_ring, 0.0022, 3)
    pf_ring.data.materials.append(mat_gold)
    pf_ring.parent = pf_pivot

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0285, depth=0.004, location=(0.0, 0.0, -0.0092))
    pf_screen = bpy.context.active_object
    _smooth(pf_screen)
    pf_screen.data.materials.append(mat_chrome)
    pf_screen.parent = pf_pivot

    # Brass neck + tapered dark walnut handle angled toward viewer-left (`-Y`, slight `-X`)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.0075, depth=0.024, location=(0.0, -0.044, 0.001), rotation=(math.pi * 0.5, 0.0, 0.0))
    pf_ferrule = bpy.context.active_object
    _smooth(pf_ferrule)
    pf_ferrule.data.materials.append(mat_gold)
    pf_ferrule.parent = pf_pivot

    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.0145, radius2=0.0098, depth=0.095, location=(0.0, -0.098, 0.001), rotation=(math.pi * 0.5, 0.0, 0.0))
    pf_wood = bpy.context.active_object
    _smooth(pf_wood)
    pf_wood.data.materials.append(mat_walnut)
    pf_wood.parent = pf_pivot

    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=14, radius=0.0145, location=(0.0, -0.145, 0.001))
    pf_pommel = bpy.context.active_object
    pf_pommel.scale = (1.0, 0.55, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    _smooth(pf_pommel)
    pf_pommel.data.materials.append(mat_gold)
    pf_pommel.parent = pf_pivot

    # 8. Seated Double-Walled Borosilicate Clear Crystal Cup (`z_cup_seat = 0.0465`)
    cup_glass = _build_double_wall_glass(cup_x, cup_y, z_cup_seat, mat_glass)
    cup_glass.parent = root

    # 9. Animated Dark Espresso Liquid Cylinder + Silky Golden Tiger-Crema Cap Inside Glass
    z_in_bot = z_cup_seat + 0.0112
    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=0.0278, depth=0.042, location=(cup_x, cup_y, z_in_bot + 0.021))
    esp_liquid = bpy.context.active_object
    esp_liquid.name = "EspressoLiquidBody"
    _smooth(esp_liquid)
    esp_liquid.data.materials.append(mat_coffee)
    esp_liquid.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=56, radius=0.0294, depth=0.014, location=(cup_x, cup_y, z_in_bot + 0.044))
    crema_cap = bpy.context.active_object
    crema_cap.name = "EspressoCremaCap"
    _smooth(crema_cap)
    _add_bevel(crema_cap, 0.003, 3)
    crema_cap.data.materials.append(mat_crema)
    crema_cap.parent = root

    # 10. Animated Live Pouring Extraction Cone (`pf_screen` z=0.140 -> cup liquid surface)
    stream_obj = _build_stream_cone("ExtractionStreamCone", cup_x, cup_y, 0.140, z_in_bot + 0.005, mat_stream)
    stream_obj.parent = root

    # 11. Subtle Backlit Sunlit Morning Steam Wisps (soft vertical curved ribbons behind cup & grouphead)
    steam_wisps = []
    for k in range(5):
        ang = (k - 2) * 0.26
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(cup_x + math.sin(ang) * 0.022, cup_y - 0.015 + 0.006 * k, 0.145 + 0.012 * (k % 2)))
        sw = bpy.context.active_object
        sw.name = f"MorningSteam_{k:02d}"
        sw.scale = (0.048, 0.115, 1.0)
        sw.rotation_euler = (math.pi * 0.5, 0.0, ang * 0.6)
        bpy.ops.object.transform_apply(scale=True)
        sw.data.materials.append(mat_steam)
        sw.parent = root
        steam_wisps.append(sw)

    # 12. Artistic 'I ♥ / COFFEE' Coffee-Bean Formation Centered in Foreground Negative Space!
    _draw_coffee_bean_i_love_coffee(mat_bean, root)

    return {
        "root": root,
        "lever_pivot": lever_pivot,
        "needle_pivot": needle_pivot,
        "pf_pivot": pf_pivot,
        "esp_liquid": esp_liquid,
        "crema_cap": crema_cap,
        "stream_obj": stream_obj,
        "steam_wisps": steam_wisps,
        "z_in_bot": z_in_bot,
    }
