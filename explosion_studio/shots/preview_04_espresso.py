"""Preview 04: Studio 4 — Luxury Portable Espresso Maker (Exploded Assembly)."""

from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import bpy
from mathutils import Vector

from lib.materials import (
    mat_brushed_brass,
    mat_brushed_gold,
    mat_brushed_titanium,
    mat_crystal_glass,
    mat_emissive,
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


def _create_spiral_spring(name: str, radius: float, height: float, turns: int, wire_r: float) -> bpy.types.Object:
    curve_data = bpy.data.curves.new(name, type="CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = wire_r
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new("POLY")
    n_pts = turns * 20
    spline.points.add(n_pts - 1)
    for i in range(n_pts):
        t = i / (n_pts - 1)
        ang = t * turns * 2.0 * math.pi
        spline.points[i].co = (radius * math.cos(ang), radius * math.sin(ang), t * height, 1.0)
    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=1080, height=1920, samples=48)
    print(f"[Preview 04] Device: {dev}")
    set_world_color(scene, color=(0.018, 0.013, 0.010, 1.0), strength=0.28)

    mat_floor = mat_obsidian_floor("EspressoFloor", color=(0.018, 0.013, 0.010, 1.0), roughness=0.07)
    mat_backdrop = mat_matte_dark("EspressoBronzeWall", color=(0.055, 0.038, 0.028, 1.0), roughness=0.72)
    mat_plinth = mat_travertine_stone("EspressoPlinth", c1=(0.28, 0.22, 0.17, 1.0), c2=(0.17, 0.13, 0.10, 1.0))
    mat_glass = mat_crystal_glass("BorosilicateGlass", color=(0.98, 0.99, 1.0, 1.0), ior=1.48, roughness=0.01)
    mat_espresso = mat_matte_dark("EspressoLiquid", color=(0.035, 0.014, 0.006, 1.0), roughness=0.04)
    mat_crema = mat_matte_dark("HazelnutCrema", color=(0.48, 0.26, 0.10, 1.0), roughness=0.22)
    mat_steel = mat_brushed_titanium("StainlessSteel")
    mat_brass = mat_brushed_brass("EspressoBrass")
    mat_gold = mat_brushed_gold("EspressoGold")
    mat_barrel = mat_matte_dark("MatteObsidianBarrel", color=(0.025, 0.025, 0.028, 1.0), roughness=0.38)
    mat_walnut = mat_travertine_stone("DarkWalnutHandle", c1=(0.14, 0.07, 0.035, 1.0), c2=(0.08, 0.04, 0.02, 1.0))
    mat_amber_led = mat_emissive("AmberLedHalo", color=(1.0, 0.68, 0.08, 1.0), strength=6.5)

    # 1. Studio Floor, Backdrop & Travertine Coaster Plinth
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.6, depth=0.08, location=(0, 0, -0.04))
    assign_material(bpy.context.active_object, mat_floor)

    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 1.7, 1.2))
    wall = bpy.context.active_object
    wall.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(wall, mat_backdrop)

    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.25, depth=0.06, location=(0, 0, 0.03))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.006
    bev.segments = 3
    assign_material(plinth, mat_plinth)
    set_smooth(plinth)

    # 2. Layer 0: Double-Wall Glass Cup + Dark Espresso + Golden Crema
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.092, depth=0.14, location=(0, 0, 0.135))
    cup = bpy.context.active_object
    sol = cup.modifiers.new("GlassWall", type="SOLIDIFY")
    sol.thickness = 0.009
    sol.offset = -1.0
    cb = cup.modifiers.new("CupBev", type="BEVEL")
    cb.width = 0.004
    cb.segments = 3
    assign_material(cup, mat_glass)
    set_smooth(cup)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.079, depth=0.075, location=(0, 0, 0.112))
    liquid = bpy.context.active_object
    assign_material(liquid, mat_espresso)
    set_smooth(liquid)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.079, depth=0.014, location=(0, 0, 0.155))
    crema = bpy.context.active_object
    assign_material(crema, mat_crema)
    set_smooth(crema)

    # 3. Layer 1 (z=0.31): Precision Steel Micro-Filter Basket & Brass Bottomless Portafilter + Walnut Handle
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.064, depth=0.042, location=(0, 0, 0.275))
    basket = bpy.context.active_object
    bsol = basket.modifiers.new("BasketWall", type="SOLIDIFY")
    bsol.thickness = 0.003
    assign_material(basket, mat_steel)
    set_smooth(basket)

    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=16, major_radius=0.074, minor_radius=0.011, location=(0, 0, 0.34))
    pf_ring = bpy.context.active_object
    pf_ring.scale = (1.0, 1.0, 1.35)
    assign_material(pf_ring, mat_brass)
    set_smooth(pf_ring)

    # Sculpted walnut handle extending cleanly forward-right
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.017, depth=0.22, location=(0.145, -0.095, 0.34))
    handle = bpy.context.active_object
    handle.rotation_euler = (math.radians(90), 0.0, math.radians(-56))
    hb = handle.modifiers.new("HandleBev", type="BEVEL")
    hb.width = 0.005
    hb.segments = 3
    assign_material(handle, mat_walnut)
    set_smooth(handle)

    # 4. Layer 2 (z=0.45..0.56): Brass Shower Screen + Spring + Stainless Pressure Piston
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.058, depth=0.012, location=(0, 0, 0.435))
    shower = bpy.context.active_object
    assign_material(shower, mat_gold)
    set_smooth(shower)

    spring = _create_spiral_spring("PressureSpring", radius=0.022, height=0.085, turns=6, wire_r=0.0028)
    spring.location = (0.0, 0.0, 0.465)
    assign_material(spring, mat_steel)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.068, depth=0.045, location=(0, 0, 0.585))
    piston = bpy.context.active_object
    pb = piston.modifiers.new("PistonBev", type="BEVEL")
    pb.width = 0.004
    pb.segments = 3
    assign_material(piston, mat_steel)
    set_smooth(piston)

    # 5. Layer 3 (z=0.77): Ribbed Matte-Obsidian Thermal Barrel + Brass Trim Rings + Amber LED Halo
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.088, depth=0.22, location=(0, 0, 0.77))
    barrel = bpy.context.active_object
    bb = barrel.modifiers.new("BarrelBev", type="BEVEL")
    bb.width = 0.005
    bb.segments = 3
    assign_material(barrel, mat_barrel)
    set_smooth(barrel)

    # 24 vertical tactile grip ribs around barrel
    for i in range(24):
        ang = (i / 24.0) * 2.0 * math.pi
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=12,
            radius=0.0045,
            depth=0.17,
            location=(0.087 * math.cos(ang), 0.087 * math.sin(ang), 0.77),
        )
        rib = bpy.context.active_object
        assign_material(rib, mat_barrel)

    # Brushed-brass bottom/top collars & glowing amber temperature halo ring
    for ring_z, ring_mat in [(0.665, mat_brass), (0.875, mat_brass), (0.825, mat_amber_led)]:
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12, major_radius=0.089, minor_radius=0.0045, location=(0, 0, ring_z))
        ring = bpy.context.active_object
        assign_material(ring, ring_mat)
        set_smooth(ring)

    # 6. Layer 4 (z=0.98): Brushed-Brass & Obsidian Twist-Lock Tank Cap
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.082, depth=0.048, location=(0, 0, 0.965))
    cap = bpy.context.active_object
    cpb = cap.modifiers.new("CapBev", type="BEVEL")
    cpb.width = 0.006
    cpb.segments = 3
    assign_material(cap, mat_brass)
    set_smooth(cap)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.068, depth=0.016, location=(0, 0, 0.995))
    cap_top = bpy.context.active_object
    assign_material(cap_top, mat_barrel)
    set_smooth(cap_top)

    # 7. Camera & Warm Bronze/Tungsten Studio Lighting
    cam = setup_camera(location=(0.60, -1.92, 0.74), target=(0.0, 0.0, 0.52), lens=64.0, fstop=3.2, use_dof=True)
    verify_framing(scene, cam, [plinth, cup, pf_ring, handle, barrel, cap_top])

    add_area_light("TungstenKey", location=(-1.20, -1.05, 1.35), target=(0.0, 0.0, 0.52), energy=155.0, size=0.75, size_y=1.6, color=(1.0, 0.91, 0.78))
    add_area_light("CopperRimRight", location=(1.25, 0.55, 0.95), target=(0.0, 0.0, 0.52), energy=125.0, size=0.32, size_y=1.5, color=(1.0, 0.74, 0.42))
    add_area_light("CoolRimLeft", location=(-1.15, 0.65, 1.05), target=(0.0, 0.0, 0.55), energy=95.0, size=0.35, size_y=1.4, color=(0.86, 0.94, 1.0))
    add_area_light("CremaSpot", location=(0.15, -0.45, 0.60), target=(0.0, 0.0, 0.14), energy=22.0, size=0.22, color=(1.0, 0.85, 0.65))
    add_area_light("WallWash", location=(0.0, -0.25, 1.35), target=(0.0, 1.65, 0.70), energy=85.0, size=1.4, size_y=0.9, color=(1.0, 0.80, 0.56))

    out_path = ROOT / "previews" / "04_studio_espresso.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"[Preview 04] Rendered -> {out_path}")


if __name__ == "__main__":
    build_scene()
