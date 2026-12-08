"""Blender 5.2 EEVEE Next Look-Dev, HDRI, PBR Texture Loaders & Cinema Lighting."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Optional

import bpy
from mathutils import Vector

ASSETS_V2 = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2\assets")


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for col in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras, bpy.data.armatures):
        for item in list(col):
            if item.users == 0:
                col.remove(item)


def configure_eevee(scene: bpy.types.Scene, width: int = 720, height: int = 1280, samples: int = 32) -> None:
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    eevee = scene.eevee
    if hasattr(eevee, "taa_render_samples"):
        eevee.taa_render_samples = samples
    if hasattr(eevee, "use_raytracing"):
        eevee.use_raytracing = True
    if hasattr(eevee, "use_shadows"):
        eevee.use_shadows = True
    if hasattr(eevee, "shadow_ray_count"):
        eevee.shadow_ray_count = 2
    if hasattr(eevee, "shadow_step_count"):
        eevee.shadow_step_count = 6

    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def setup_studio_hdri(scene: bpy.types.Scene, strength: float = 0.45, rot_z_deg: float = 20.0) -> None:
    hdri_path = ASSETS_V2 / "hdri" / "brown_photostudio_01_2k.exr"
    world = bpy.data.worlds.new("StudioHDRI")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    if hdri_path.exists():
        tex = nt.nodes.new("ShaderNodeTexEnvironment")
        tex.image = bpy.data.images.load(str(hdri_path), check_existing=True)
        mapping = nt.nodes.new("ShaderNodeMapping")
        mapping.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(rot_z_deg))
        coord = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(coord.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
        nt.links.new(tex.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.03, 0.025, 0.022, 1.0)

    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])


def setup_camera(
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    lens: float = 50.0,
    fstop: float = 3.2,
    use_dof: bool = True,
) -> bpy.types.Object:
    cam_data = bpy.data.cameras.new("CinemaCam")
    cam_data.lens = lens
    cam_data.clip_start = 0.02
    cam_data.clip_end = 50.0

    tgt = bpy.data.objects.new("CamTarget", None)
    tgt.location = Vector(target)
    bpy.context.scene.collection.objects.link(tgt)

    if use_dof:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_object = tgt

    cam_obj = bpy.data.objects.new("CinemaCam", cam_data)
    cam_obj.location = Vector(location)
    bpy.context.scene.collection.objects.link(cam_obj)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = tgt
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_area_light(
    name: str,
    location: tuple[float, float, float],
    target: tuple[float, float, float],
    energy: float,
    size: float = 1.0,
    size_y: Optional[float] = None,
    color: tuple[float, float, float] = (1.0, 0.95, 0.88),
) -> bpy.types.Object:
    ldata = bpy.data.lights.new(name=name, type="AREA")
    ldata.energy = energy
    ldata.color = color
    if size_y is not None:
        ldata.shape = "RECTANGLE"
        ldata.size = size
        ldata.size_y = size_y
    else:
        ldata.shape = "DISK"
        ldata.size = size

    lobj = bpy.data.objects.new(name=name, object_data=ldata)
    lobj.location = Vector(location)
    bpy.context.scene.collection.objects.link(lobj)

    tgt = bpy.data.objects.new(f"{name}_Tgt", None)
    tgt.location = Vector(target)
    bpy.context.scene.collection.objects.link(tgt)
    tr = lobj.constraints.new(type="TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    return lobj


def set_bsdf_input(bsdf: bpy.types.Node, names: tuple[str, ...], val) -> None:
    for n in names:
        if n in bsdf.inputs:
            bsdf.inputs[n].default_value = val
            return


def mat_pbr_from_folder(
    name: str,
    tex_id: str,
    uv_scale: tuple[float, float] = (1.0, 1.0),
    uv_offset: tuple[float, float] = (0.0, 0.0),
    sheen: float = 0.0,
    rough_scale: float = 1.0,
    normal_strength: float = 0.85,
    hue_shift: float = 0.5,
    sat_scale: float = 1.0,
    val_scale: float = 1.0,
) -> bpy.types.Material:
    tdir = ASSETS_V2 / "textures" / tex_id
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Location"].default_value = (uv_offset[0], uv_offset[1], 0.0)
    mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], 1.0)
    nt.links.new(coord.outputs["UV"], mapping.inputs["Vector"])

    diff_file = next(tdir.glob("*diff*.jpg"), None)
    nor_file = next(tdir.glob("*nor_gl*.jpg"), None)
    rough_file = next(tdir.glob("*rough*.jpg"), None)

    if diff_file:
        td = nt.nodes.new("ShaderNodeTexImage")
        td.image = bpy.data.images.load(str(diff_file), check_existing=True)
        nt.links.new(mapping.outputs["Vector"], td.inputs["Vector"])
        if abs(hue_shift - 0.5) > 1e-4 or abs(sat_scale - 1.0) > 1e-4 or abs(val_scale - 1.0) > 1e-4:
            hsv = nt.nodes.new("ShaderNodeHueSaturation")
            hsv.inputs["Hue"].default_value = hue_shift
            hsv.inputs["Saturation"].default_value = sat_scale
            hsv.inputs["Value"].default_value = val_scale
            nt.links.new(td.outputs["Color"], hsv.inputs["Color"])
            nt.links.new(hsv.outputs["Color"], bsdf.inputs["Base Color"])
        else:
            nt.links.new(td.outputs["Color"], bsdf.inputs["Base Color"])

    if rough_file:
        tr = nt.nodes.new("ShaderNodeTexImage")
        tr.image = bpy.data.images.load(str(rough_file), check_existing=True)
        tr.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mapping.outputs["Vector"], tr.inputs["Vector"])
        if abs(rough_scale - 1.0) > 1e-4:
            mult = nt.nodes.new("ShaderNodeMath")
            mult.operation = "MULTIPLY"
            mult.inputs[1].default_value = rough_scale
            nt.links.new(tr.outputs["Color"], mult.inputs[0])
            nt.links.new(mult.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(tr.outputs["Color"], bsdf.inputs["Roughness"])

    if nor_file:
        tn = nt.nodes.new("ShaderNodeTexImage")
        tn.image = bpy.data.images.load(str(nor_file), check_existing=True)
        tn.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mapping.outputs["Vector"], tn.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(tn.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    if sheen > 0.0:
        set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), sheen)
    return mat


def mat_brushed_gold(name: str = "BrushedGold", color=(0.86, 0.67, 0.30, 1.0), roughness: float = 0.20) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = 1.0
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def mat_image_paper(name: str, image_path: str, roughness: float = 0.86) -> bpy.types.Material:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.18)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path, check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def build_realistic_espresso_cup(
    saucer_root: bpy.types.Object,
    cup_only_root: bpy.types.Object,
    location: tuple[float, float, float] = (0.175, -0.275, 0.0),
    scale: float = 0.82,
    cup_rot_deg: float = -22.0,
) -> bpy.types.Object:
    """Assemble concentric porcelain cup + zero-gap concave espresso meniscus + tiger-stripe crema shader."""
    import bmesh

    rot_rad = math.radians(cup_rot_deg)
    # tea_set_01_cup_small_01 bowl bore center sits at (0.0, -0.01302) in cup local space
    cup_cy = -0.01302
    cup_only_root.rotation_euler = (0.0, 0.0, rot_rad)
    # Offset cup root so bowl center (0, cup_cy) rotated by rot_rad sits concentric on saucer center (0, 0)
    cup_only_root.location = (cup_cy * math.sin(rot_rad), -cup_cy * math.cos(rot_rad), 0.008)

    cup_set_root = bpy.data.objects.new("HeroPorcelainCupSet", None)
    bpy.context.scene.collection.objects.link(cup_set_root)
    saucer_root.parent = cup_set_root
    cup_only_root.parent = cup_set_root

    # Concave circular espresso + capillary wall meniscus extending cleanly into cup inner porcelain wall (r=0.0472 > 0.0459)
    r_max = 0.0472
    n_rings, n_seg = 14, 64
    bm = bmesh.new()
    v_ctr = bm.verts.new((0.0, 0.0, -0.0008))
    ring_verts = []
    for ir in range(1, n_rings + 1):
        tr = ir / n_rings
        rad = r_max * tr
        # Gently dipped center rising slightly into a wet capillary meniscus against the porcelain wall
        dz = -0.0008 * (1.0 - tr * tr) + 0.0014 * (tr ** 5)
        row = []
        for iseg in range(n_seg):
            ang = 2.0 * math.pi * iseg / n_seg
            row.append(bm.verts.new((rad * math.cos(ang), rad * math.sin(ang), dz)))
        ring_verts.append(row)
    for iseg in range(n_seg):
        nxt = (iseg + 1) % n_seg
        bm.faces.new((v_ctr, ring_verts[0][iseg], ring_verts[0][nxt]))
    for ir in range(n_rings - 1):
        for iseg in range(n_seg):
            nxt = (iseg + 1) % n_seg
            bm.faces.new((ring_verts[ir][iseg], ring_verts[ir + 1][iseg], ring_verts[ir + 1][nxt], ring_verts[ir][nxt]))

    coffee_mesh = bpy.data.meshes.new("EspressoLiquidMesh")
    bm.to_mesh(coffee_mesh)
    bm.free()
    coffee = bpy.data.objects.new("EspressoCremaSurface", coffee_mesh)
    bpy.context.scene.collection.objects.link(coffee)
    for poly in coffee.data.polygons:
        poly.use_smooth = True
    coffee.parent = cup_only_root
    coffee.location = (0.0, cup_cy, 0.0485)

    # Procedural Swirled Tiger-Stripe Hazelnut Crema + Mirror-Wet Dark Espresso Rim Shader
    mat = bpy.data.materials.new("EspressoCremaMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    coord = nt.nodes.new("ShaderNodeTexCoord")
    # Normalized radial factor 0..1 across r_max
    vmath_len = nt.nodes.new("ShaderNodeVectorMath")
    vmath_len.operation = "LENGTH"
    # Mask Z by scaling XY only
    mapping_r = nt.nodes.new("ShaderNodeMapping")
    mapping_r.inputs["Scale"].default_value = (1.0 / r_max, 1.0 / r_max, 0.0)
    nt.links.new(coord.outputs["Object"], mapping_r.inputs["Vector"])
    nt.links.new(mapping_r.outputs["Vector"], vmath_len.inputs[0])

    # Crema swirl pattern (warped macro tiger-stripes + fine foam micro-fleck)
    noise_macro = nt.nodes.new("ShaderNodeTexNoise")
    noise_macro.inputs["Scale"].default_value = 3.8
    noise_macro.inputs["Detail"].default_value = 7.0
    noise_macro.inputs["Roughness"].default_value = 0.62
    noise_macro.inputs["Distortion"].default_value = 1.65
    nt.links.new(mapping_r.outputs["Vector"], noise_macro.inputs["Vector"])

    ramp_crema = nt.nodes.new("ShaderNodeValToRGB")
    elems = ramp_crema.color_ramp.elements
    elems[0].position = 0.24
    elems[0].color = (0.032, 0.011, 0.003, 1.0)    # Dark roasted espresso extract
    elems[1].position = 0.72
    elems[1].color = (0.43, 0.20, 0.062, 1.0)     # Rich golden hazelnut crema
    e_mid = elems.new(0.46)
    e_mid.color = (0.19, 0.072, 0.018, 1.0)       # Mahogany tiger-stripe swirl
    e_hi = elems.new(0.88)
    e_hi.color = (0.56, 0.31, 0.125, 1.0)         # Warm golden micro-foam crest
    nt.links.new(noise_macro.outputs["Fac"], ramp_crema.inputs["Fac"])

    # Outer glossy wet espresso rim blend (r > 0.78 -> dark mirror espresso edge)
    rim_ramp = nt.nodes.new("ShaderNodeValToRGB")
    rim_ramp.color_ramp.elements[0].position = 0.76
    rim_ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    rim_ramp.color_ramp.elements[1].position = 0.94
    rim_ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)
    nt.links.new(vmath_len.outputs["Value"], rim_ramp.inputs["Fac"])

    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    nt.links.new(rim_ramp.outputs["Color"], mix_col.inputs[0])
    nt.links.new(ramp_crema.outputs["Color"], mix_col.inputs[6])
    mix_col.inputs[7].default_value = (0.022, 0.007, 0.002, 1.0)
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    # Roughness: velvet crema 0.34 transitioning to mirror-wet espresso rim 0.05
    mix_r = nt.nodes.new("ShaderNodeMapRange")
    mix_r.inputs["To Min"].default_value = 0.34
    mix_r.inputs["To Max"].default_value = 0.05
    nt.links.new(rim_ramp.outputs["Color"], mix_r.inputs["Value"])
    nt.links.new(mix_r.outputs["Result"], bsdf.inputs["Roughness"])
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.85)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.045)

    # Micro-bubble crema texture bump
    noise_bub = nt.nodes.new("ShaderNodeTexNoise")
    noise_bub.inputs["Scale"].default_value = 55.0
    noise_bub.inputs["Detail"].default_value = 4.0
    nt.links.new(mapping_r.outputs["Vector"], noise_bub.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = 0.0003
    nt.links.new(noise_bub.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    coffee.data.materials.append(mat)

    cup_set_root.scale = (scale, scale, scale)
    cup_set_root.location = location
    return cup_set_root


def setup_desk_candle_and_lights(
    candle_meshes: list[bpy.types.Object],
    candle_xy: tuple[float, float] = (-0.175, 0.28),
    f_start: int = 1,
    f_end: int = 267,
    flame_shadow: bool = True,
    candle_energy: float = 7.4,
    candle_color: tuple[float, float, float] = (1.0, 0.60, 0.22),
    candle_soft_size: float = 0.036,
    key_energy: float = 17.5,
    key_size: tuple[float, float] = (0.45, 0.65),
    key_color: tuple[float, float, float] = (1.0, 0.90, 0.78),
    rim_energy: float = 4.8,
    rim_color: tuple[float, float, float] = (0.94, 0.90, 0.84),
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build Shot-1-matched lively candle flame (~4.2-4.4 Hz flicker, unwashed candlestick shadow) + glossy key/rim."""
    all_pts = [m.matrix_world @ Vector(c) for m in candle_meshes for c in m.bound_box]
    flame_z = max(p.z for p in all_pts) - 0.012 if all_pts else 0.198

    mat_flame = bpy.data.materials.new("LiveCandleFlameMat")
    mat_flame.use_nodes = True
    nt_f = mat_flame.node_tree
    nt_f.nodes.clear()
    out_f = nt_f.nodes.new("ShaderNodeOutputMaterial")
    lw_f = nt_f.nodes.new("ShaderNodeLayerWeight")
    lw_f.inputs["Blend"].default_value = 0.45
    ramp_f = nt_f.nodes.new("ShaderNodeValToRGB")
    ramp_f.color_ramp.elements[0].position = 0.0
    ramp_f.color_ramp.elements[0].color = (1.0, 0.92, 0.68, 1.0)
    ramp_f.color_ramp.elements[1].position = 0.82
    ramp_f.color_ramp.elements[1].color = (1.0, 0.36, 0.04, 1.0)
    em_f = nt_f.nodes.new("ShaderNodeEmission")
    em_f.inputs["Strength"].default_value = 26.0
    nt_f.links.new(lw_f.outputs["Facing"], ramp_f.inputs["Fac"])
    nt_f.links.new(ramp_f.outputs["Color"], em_f.inputs["Color"])
    nt_f.links.new(em_f.outputs["Emission"], out_f.inputs["Surface"])

    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=20, ring_count=14, radius=0.0068, location=(candle_xy[0], candle_xy[1], flame_z + 0.011)
    )
    flame_mesh = bpy.context.active_object
    for v in flame_mesh.data.vertices:
        if v.co.z > 0.0:
            t = v.co.z / 0.0068
            pinch = max(0.18, 1.0 - 0.78 * (t ** 1.3))
            v.co.x *= pinch
            v.co.y *= pinch
            v.co.z *= 1.35
    flame_mesh.data.update()
    flame_mesh.scale = (0.76, 0.76, 2.25)
    for p in flame_mesh.data.polygons:
        p.use_smooth = True
    flame_mesh.visible_shadow = flame_shadow
    flame_mesh.data.materials.append(mat_flame)

    pl_data = bpy.data.lights.new("CandleFlickerLight", type="POINT")
    pl_data.energy = candle_energy
    pl_data.color = candle_color
    pl_data.shadow_soft_size = candle_soft_size
    pl_obj = bpy.data.objects.new("CandleFlickerLight", pl_data)
    pl_obj.location = Vector((candle_xy[0], candle_xy[1], flame_z + 0.036))
    bpy.context.scene.collection.objects.link(pl_obj)

    for ff in range(f_start, f_end + 3, 2):
        tt = ff / 30.0
        # Exact Shot-1 lively candle dance & shadow breathe (~4.2-4.4 Hz continuous across all 5 desk shots)
        flame_mesh.location = (
            candle_xy[0] + 0.0014 * math.sin(tt * 4.2),
            candle_xy[1] + 0.0011 * math.cos(tt * 3.7),
            flame_z + 0.011,
        )
        flame_mesh.scale = (
            0.76 + 0.055 * math.sin(tt * 5.1),
            0.76 + 0.045 * math.cos(tt * 4.5),
            2.25 + 0.18 * math.sin(tt * 6.0),
        )
        flame_mesh.rotation_euler = (0.05 * math.sin(tt * 3.9), 0.06 * math.cos(tt * 4.4), 0.0)
        flame_mesh.keyframe_insert("location", frame=ff)
        flame_mesh.keyframe_insert("scale", frame=ff)
        flame_mesh.keyframe_insert("rotation_euler", frame=ff)
        pl_data.energy = candle_energy + 1.45 * math.sin(tt * 4.4) + 0.65 * math.cos(tt * 6.8)
        pl_data.keyframe_insert("energy", frame=ff)

    add_area_light("DeskSoftKeyLeft", (-0.80, -0.45, 0.88), (0.0, 0.0, 0.02), key_energy, key_size[0], key_size[1], key_color)
    add_area_light("DeskRimRight", (0.85, 0.65, 0.72), (0.0, 0.0, 0.05), rim_energy, 0.55, 0.85, rim_color)
    return flame_mesh, pl_obj


def _pchip_eval(ts: list[float], ys: list[float], t_q: float) -> float:
    """Fritsch-Carlson monotone piecewise cubic Hermite interpolation (0 overshoot, 0 lateral camera roll)."""
    n = len(ts)
    if t_q <= ts[0]:
        return ys[0]
    if t_q >= ts[-1]:
        return ys[-1]
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    delta = [(ys[i + 1] - ys[i]) / max(1e-9, h[i]) for i in range(n - 1)]
    d = [0.0] * n
    for i in range(1, n - 1):
        if delta[i - 1] * delta[i] > 0.0:
            w1 = 2.0 * h[i] + h[i - 1]
            w2 = h[i] + 2.0 * h[i - 1]
            d[i] = (w1 + w2) / (w1 / delta[i - 1] + w2 / delta[i])
    d[0] = 0.0
    d[-1] = 0.0
    k = max(0, min(n - 2, next((i for i in range(n - 1) if ts[i] <= t_q <= ts[i + 1]), n - 2)))
    u = (t_q - ts[k]) / max(1e-9, h[k])
    u2, u3 = u * u, u * u * u
    h00 = 2.0 * u3 - 3.0 * u2 + 1.0
    h10 = u3 - 2.0 * u2 + u
    h01 = -2.0 * u3 + 3.0 * u2
    h11 = u3 - u2
    return h00 * ys[k] + h10 * h[k] * d[k] + h01 * ys[k + 1] + h11 * h[k] * d[k + 1]


def bake_monotone_camera_path(
    cam: bpy.types.Object,
    tgt: bpy.types.Object,
    cam_keys: list[tuple[int, tuple[float, float, float], tuple[float, float, float], float]],
) -> None:
    """Bake per-frame Fritsch-Carlson monotone C1 camera/target/lens keyframes (0 overshoot, 0 snap)."""
    ts = [float(k[0]) for k in cam_keys]
    vals = [
        [k[1][0] for k in cam_keys],
        [k[1][1] for k in cam_keys],
        [k[1][2] for k in cam_keys],
        [k[2][0] for k in cam_keys],
        [k[2][1] for k in cam_keys],
        [k[2][2] for k in cam_keys],
        [float(k[3]) for k in cam_keys],
    ]
    for ff in range(int(ts[0]), int(ts[-1]) + 1):
        ev = [_pchip_eval(ts, v, float(ff)) for v in vals]
        cam.location = Vector((ev[0], ev[1], ev[2]))
        tgt.location = Vector((ev[3], ev[4], ev[5]))
        cam.data.lens = ev[6]
        cam.keyframe_insert("location", frame=ff)
        tgt.keyframe_insert("location", frame=ff)
        cam.data.keyframe_insert("lens", frame=ff)
