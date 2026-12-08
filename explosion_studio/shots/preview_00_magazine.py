"""Preview 00: Luxury Overhead Editorial Magazine Desk with Live 3D Page Curl."""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import bmesh
import bpy
from mathutils import Vector

from lib.materials import (
    mat_brushed_brass,
    mat_emissive,
    mat_image_card,
    mat_matte_dark,
    mat_obsidian_floor,
    mat_travertine_stone,
)
from lib.render_utils import (
    add_area_light,
    assign_material,
    clear_scene,
    configure_cycles,
    set_bsdf_input,
    set_smooth,
    set_world_color,
    setup_camera,
    verify_framing,
)


def _create_uv_grid_page(name: str, nx: int, ny: int, width: float, height: float, side: str, curl_amount: float = 0.0) -> bpy.types.Object:
    """Create a realistic arched editorial magazine page with optional 3D curl."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    verts = []
    for iy in range(ny + 1):
        v = iy / ny
        y = (v - 0.5) * height
        row = []
        for ix in range(nx + 1):
            u = ix / nx
            if side == "left":
                x_flat = -u * width
                # Subtle natural spine arch near u=0
                z_arch = 0.012 * math.sin(min(1.0, u * 1.4) * math.pi)
                co = Vector((x_flat, y, z_arch))
            else:
                x_flat = u * width
                z_arch = 0.012 * math.sin(min(1.0, u * 1.4) * math.pi)
                if curl_amount > 0.0:
                    # Dramatic 3D curl lifting from outer right corner toward spine
                    corner_weight = max(0.0, (u - 0.25) / 0.75) * (0.45 + 0.55 * (1.0 - v))
                    bend_angle = corner_weight * curl_amount * math.pi * 0.65
                    radius_factor = 1.0 - 0.38 * corner_weight * curl_amount
                    x_curled = x_flat * radius_factor - math.sin(bend_angle) * 0.035 * curl_amount
                    z_curled = z_arch + (1.0 - math.cos(bend_angle)) * 0.085 * curl_amount + 0.015 * corner_weight
                    co = Vector((x_curled, y, z_curled))
                else:
                    co = Vector((x_flat, y, z_arch))
            row.append(bm.verts.new(co))
        verts.append(row)

    for iy in range(ny):
        for ix in range(nx):
            v00 = verts[iy][ix]
            v10 = verts[iy][ix + 1]
            v11 = verts[iy + 1][ix + 1]
            v01 = verts[iy + 1][ix]
            if side == "left":
                face = bm.faces.new((v10, v00, v01, v11))
                uvs = [
                    (1.0 - (ix + 1) / nx, iy / ny),
                    (1.0 - ix / nx, iy / ny),
                    (1.0 - ix / nx, (iy + 1) / ny),
                    (1.0 - (ix + 1) / nx, (iy + 1) / ny),
                ]
            else:
                face = bm.faces.new((v00, v10, v11, v01))
                uvs = [
                    (ix / nx, iy / ny),
                    ((ix + 1) / nx, iy / ny),
                    ((ix + 1) / nx, (iy + 1) / ny),
                    (ix / nx, (iy + 1) / ny),
                ]
            for loop, uv in zip(face.loops, uvs):
                loop[uv_layer].uv = uv

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    set_smooth(obj)
    return obj


def _mat_glossy_espresso(name: str = "GlossyEspressoLiquid") -> bpy.types.Material:
    """Velvety Italian espresso crema liquid with fine micro-foam bump (no harsh white glare)."""
    mat = bpy.data.materials.new(name=name)
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    set_bsdf_input(bsdf, "Roughness", 0.26)
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.42)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.28)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.25)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    vec_len = nt.nodes.new("ShaderNodeVectorMath")
    vec_len.operation = "LENGTH"
    div_r = nt.nodes.new("ShaderNodeMath")
    div_r.operation = "DIVIDE"
    div_r.inputs[1].default_value = 0.032

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 48.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Distortion"].default_value = 2.4

    # Fine velvety crema micro-bubble bump to diffuse harsh square area light reflections
    foam_noise = nt.nodes.new("ShaderNodeTexNoise")
    foam_noise.inputs["Scale"].default_value = 260.0
    foam_noise.inputs["Detail"].default_value = 10.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.055
    bump.inputs["Distance"].default_value = 0.0005

    mix_fac = nt.nodes.new("ShaderNodeMath")
    mix_fac.operation = "MULTIPLY_ADD"
    mix_fac.inputs[1].default_value = 0.38

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.30
    ramp.color_ramp.elements[0].color = (0.025, 0.009, 0.003, 1.0)
    mid = ramp.color_ramp.elements.new(0.62)
    mid.color = (0.24, 0.11, 0.03, 1.0)
    ramp.color_ramp.elements[-1].position = 0.88
    ramp.color_ramp.elements[-1].color = (0.48, 0.25, 0.08, 1.0)

    nt.links.new(tex_coord.outputs["Object"], vec_len.inputs[0])
    nt.links.new(vec_len.outputs["Value"], div_r.inputs[0])
    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tex_coord.outputs["Object"], foam_noise.inputs["Vector"])
    nt.links.new(foam_noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(noise.outputs["Fac"], mix_fac.inputs[0])
    nt.links.new(div_r.outputs["Value"], mix_fac.inputs[2])
    nt.links.new(mix_fac.outputs["Value"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def _build_magazine_objects(scene: bpy.types.Scene):
    """Build reusable desk, magazine spread, flickering candle, pen, and fixed espresso cup."""
    tex_dir = ROOT / "textures"
    mat_desk = mat_travertine_stone("DeskTravertine", c1=(0.24, 0.21, 0.19, 1.0), c2=(0.15, 0.13, 0.12, 1.0))
    mat_paper_side = mat_matte_dark("PaperEdgeCream", color=(0.76, 0.72, 0.66, 1.0), roughness=0.75)
    mat_cover = mat_matte_dark("HardcoverCharcoal", color=(0.04, 0.04, 0.045, 1.0), roughness=0.38)
    mat_brass = mat_brushed_brass()
    mat_dark_glass = mat_obsidian_floor("CandleVessel", color=(0.02, 0.02, 0.022, 1.0), roughness=0.06)

    mat_page_left = mat_image_card("PageLeftMat", str(tex_dir / "spread_blank_left.png"), roughness=0.52)
    mat_page_right = mat_image_card("PageRightMat", str(tex_dir / "spread_01_right.png"), roughness=0.52)

    # 1. Round luxury travertine tabletop
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.55, depth=0.05, location=(0, 0, -0.025))
    table = bpy.context.active_object
    assign_material(table, mat_desk)
    set_smooth(table)

    # 2. Magazine Hardcover Base & Stacked Page Block
    page_w = 0.215
    page_h = 0.295
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.004))
    cover = bpy.context.active_object
    cover.scale = (page_w * 2.08, page_h * 1.04, 0.007)
    assign_material(cover, mat_cover)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(-page_w * 0.505, 0.0, 0.013))
    block_l = bpy.context.active_object
    block_l.scale = (page_w * 0.99, page_h * 0.99, 0.014)
    assign_material(block_l, mat_paper_side)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(page_w * 0.505, 0.0, 0.013))
    block_r = bpy.context.active_object
    block_r.scale = (page_w * 0.99, page_h * 0.99, 0.014)
    assign_material(block_r, mat_paper_side)

    # 3. Left & Right Flat Printed Spreads (completely smooth and unwrinkled at rest)
    left_pg = _create_uv_grid_page("SpreadLeft", 28, 36, page_w, page_h, "left", curl_amount=0.0)
    left_pg.location = (-0.002, 0.0, 0.0205)
    assign_material(left_pg, mat_page_left)

    right_pg = _create_uv_grid_page("SpreadRight", 28, 36, page_w, page_h, "right", curl_amount=0.0)
    right_pg.location = (0.002, 0.0, 0.0205)
    assign_material(right_pg, mat_page_right)

    # 4. Luxury Candle Top-Left (amber flame glow)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.044, depth=0.095, location=(-0.155, 0.255, 0.0475))
    candle = bpy.context.active_object
    assign_material(candle, mat_dark_glass)
    set_smooth(candle)
    bev = candle.modifiers.new("Bevel", type="BEVEL")
    bev.width = 0.003
    bev.segments = 3

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.040, depth=0.072, location=(-0.155, 0.255, 0.040))
    wax = bpy.context.active_object
    assign_material(wax, mat_matte_dark("CandleWax", color=(0.82, 0.76, 0.68, 1.0), roughness=0.45))

    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.007, location=(-0.155, 0.255, 0.092))
    flame = bpy.context.active_object
    flame.scale = (0.65, 0.65, 1.7)
    assign_material(flame, mat_emissive("CandleFlame", color=(1.0, 0.56, 0.14, 1.0), strength=22.0))

    # 5. Architectural Brass Pen (cleanly clear) & Real Glossy Espresso Cup (NO saucer, external-only handle)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.0055, depth=0.16, location=(0.175, 0.255, 0.006))
    pen = bpy.context.active_object
    pen.rotation_euler = (math.radians(90), 0.0, math.radians(-18))
    assign_material(pen, mat_brass)
    set_smooth(pen)

    cup_xy = (0.175, -0.255)
    mat_ceramic = mat_matte_dark("CeramicCup", color=(0.065, 0.060, 0.056, 1.0), roughness=0.20)
    mat_espresso = _mat_glossy_espresso()

    # Hollow ceramic espresso cup sitting directly on travertine desk
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.036, depth=0.056, end_fill_type="NGON", location=(cup_xy[0], cup_xy[1], 0.028))
    cup = bpy.context.active_object
    bm_cup = bmesh.new()
    bm_cup.from_mesh(cup.data)
    top_faces = [f for f in bm_cup.faces if f.normal.z > 0.8]
    bmesh.ops.delete(bm_cup, geom=top_faces, context="FACES")
    bm_cup.to_mesh(cup.data)
    bm_cup.free()
    c_sol = cup.modifiers.new("CupWall", type="SOLIDIFY")
    c_sol.thickness = 0.0046
    c_sol.offset = -1.0
    c_bev = cup.modifiers.new("CupRimBev", type="BEVEL")
    c_bev.width = 0.0018
    c_bev.segments = 2
    assign_material(cup, mat_ceramic)
    set_smooth(cup)

    # External-only curved ceramic C-handle (vertices inside outer cup wall deleted cleanly!)
    bpy.ops.mesh.primitive_torus_add(
        major_segments=36,
        minor_segments=14,
        major_radius=0.015,
        minor_radius=0.0042,
        location=(cup_xy[0] + 0.035, cup_xy[1], 0.030),
    )
    cup_handle = bpy.context.active_object
    cup_handle.rotation_euler = (math.radians(90), 0.0, 0.0)
    bm_h = bmesh.new()
    bm_h.from_mesh(cup_handle.data)
    inner_verts = [v for v in bm_h.verts if v.co.x < -0.001]
    bmesh.ops.delete(bm_h, geom=inner_verts, context="VERTS")
    bm_h.to_mesh(cup_handle.data)
    bm_h.free()
    assign_material(cup_handle, mat_ceramic)
    set_smooth(cup_handle)

    # Photoreal glossy wet dark-roast espresso liquid + swirled crema disc cleanly recessed inside cup
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.031, depth=0.010, location=(cup_xy[0], cup_xy[1], 0.042))
    espresso_fill = bpy.context.active_object
    assign_material(espresso_fill, mat_espresso)
    set_smooth(espresso_fill)

    pl_data = bpy.data.lights.new("CandleGlow", type="POINT")
    pl_data.energy = 2.2
    pl_data.color = (1.0, 0.55, 0.16)
    pl_data.shadow_soft_size = 0.025
    pl = bpy.data.objects.new("CandleGlow", pl_data)
    scene.collection.objects.link(pl)
    pl.location = (-0.155, 0.255, 0.105)

    return {
        "cover": cover,
        "left_pg": left_pg,
        "right_pg": right_pg,
        "candle": candle,
        "flame": flame,
        "candle_light": pl,
        "cup": cup,
        "page_w": page_w,
        "page_h": page_h,
    }


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=1080, height=1920, samples=48)
    print(f"[Preview 00] Device: {dev}")
    set_world_color(scene, color=(0.018, 0.016, 0.015, 1.0), strength=0.35)

    objs = _build_magazine_objects(scene)

    # Camera & Lighting (pulled back cleanly so full spread + candle + espresso fit 9:16)
    cam = setup_camera(location=(0.0, -0.22, 1.18), target=(0.0, 0.01, 0.02), lens=46.0, fstop=3.5, use_dof=True)
    verify_framing(scene, cam, [objs["cover"], objs["left_pg"], objs["right_pg"], objs["candle"], objs["cup"]])

    add_area_light("WarmKey", location=(-0.65, -0.45, 0.95), target=(0.0, 0.0, 0.02), energy=36.0, size=0.85, size_y=1.15, color=(1.0, 0.91, 0.78))
    add_area_light("CoolRim", location=(0.75, 0.55, 0.70), target=(0.0, 0.0, 0.02), energy=22.0, size=0.65, size_y=0.9, color=(0.82, 0.92, 1.0))

    out_path = ROOT / "previews" / "00_magazine_desk.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"[Preview 00] Rendered -> {out_path}")


if __name__ == "__main__":
    build_scene()
