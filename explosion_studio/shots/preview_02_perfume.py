"""Preview 02: Studio 2 — Luxury Niche Oud Crystal Perfume Bottle (Exploded Assembly)."""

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
    mat_amber_oud_liquid,
    mat_brushed_brass,
    mat_brushed_gold,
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
    set_smooth,
    set_world_color,
    setup_camera,
    verify_framing,
)


def _create_spiral_spring(name: str, radius: float, height: float, turns: int, wire_r: float) -> bpy.types.Object:
    """Create a real 3D helical spring curve for the exploded atomizer pump."""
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
        x = radius * math.cos(ang)
        y = radius * math.sin(ang)
        z = t * height
        spline.points[i].co = (x, y, z, 1.0)

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=1080, height=1920, samples=48)
    print(f"[Preview 02] Device: {dev}")
    set_world_color(scene, color=(0.014, 0.012, 0.010, 1.0), strength=0.25)

    mat_glass = mat_crystal_glass(ior=1.54, roughness=0.01)
    mat_liquid = mat_amber_oud_liquid()
    mat_gold = mat_brushed_gold()
    mat_brass = mat_brushed_brass()
    mat_floor = mat_obsidian_floor("PerfumeFloor", color=(0.014, 0.012, 0.011, 1.0), roughness=0.14)
    mat_plinth = mat_travertine_stone("WarmWalnutTravertine", c1=(0.30, 0.24, 0.19, 1.0), c2=(0.18, 0.14, 0.11, 1.0))
    mat_plaque = mat_matte_dark("OudPlaque", color=(0.025, 0.02, 0.018, 1.0), roughness=0.25)

    # 1. Studio obsidian floor + warm dark-walnut cyclorama wall + travertine plinth
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.4, depth=0.1, location=(0, 0, -0.05))
    floor = bpy.context.active_object
    assign_material(floor, mat_floor)

    # Warm dark-walnut backdrop wall well behind subject (y=+1.65, never blocking camera at y=-2.02)
    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0, 1.65, 1.2))
    cyc = bpy.context.active_object
    cyc.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(cyc, mat_matte_dark("WalnutBackdrop", color=(0.055, 0.040, 0.030, 1.0), roughness=0.72))

    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.26, depth=0.10, location=(0, 0, 0.05))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.008
    bev.segments = 4
    assign_material(plinth, mat_plinth)
    set_smooth(plinth)

    # 2. Faceted Cut-Crystal Flacon (Octagonal chamfered bottle base)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.28))
    flacon = bpy.context.active_object
    flacon.scale = (0.24, 0.15, 0.34)
    bev_f = flacon.modifiers.new("CrystalChamfer", type="BEVEL")
    bev_f.width = 0.032
    bev_f.segments = 2
    sol_f = flacon.modifiers.new("GlassWall", type="SOLIDIFY")
    sol_f.thickness = 0.018
    sol_f.offset = -1.0
    assign_material(flacon, mat_glass)

    # Thick heavy crystal base slab
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.135))
    base_glass = bpy.context.active_object
    base_glass.scale = (0.238, 0.148, 0.055)
    bev_b = base_glass.modifiers.new("BaseChamfer", type="BEVEL")
    bev_b.width = 0.028
    bev_b.segments = 2
    assign_material(base_glass, mat_glass)

    # 3. Glowing Amber Oud Liquid Core (slightly elevated for exploded clarity!)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.30))
    liquid = bpy.context.active_object
    liquid.scale = (0.195, 0.11, 0.255)
    bev_l = liquid.modifiers.new("LiquidSmooth", type="BEVEL")
    bev_l.width = 0.022
    bev_l.segments = 3
    assign_material(liquid, mat_liquid)
    set_smooth(liquid)

    # 4. Exploded Front Embossed Gold Plaque (floating forward toward camera)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.185, 0.28))
    plaque_frame = bpy.context.active_object
    plaque_frame.scale = (0.14, 0.008, 0.175)
    bp = plaque_frame.modifiers.new("PlaqueBev", type="BEVEL")
    bp.width = 0.003
    bp.segments = 3
    assign_material(plaque_frame, mat_gold)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.190, 0.28))
    plaque_inlay = bpy.context.active_object
    plaque_inlay.scale = (0.122, 0.004, 0.155)
    assign_material(plaque_inlay, mat_plaque)

    # Gold crest ring on front plaque
    bpy.ops.mesh.primitive_torus_add(
        major_segments=48,
        minor_segments=12,
        major_radius=0.026,
        minor_radius=0.003,
        location=(0.0, -0.193, 0.295),
    )
    crest = bpy.context.active_object
    crest.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(crest, mat_gold)

    # 5. Exploded Vertical Atomizer Stack (Dip tube -> Helical Spring -> Gold Collar -> Nozzle -> Heavy Brass Cap)
    # Dip tube
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.006, depth=0.22, location=(0.0, 0.0, 0.56))
    dip_tube = bpy.context.active_object
    assign_material(dip_tube, mat_glass)
    set_smooth(dip_tube)

    # Precision Helical Spring
    spring = _create_spiral_spring("AtomizerSpring", radius=0.015, height=0.075, turns=6, wire_r=0.0022)
    spring.location = (0.0, 0.0, 0.69)
    assign_material(spring, mat_gold)

    # Machined Gold Atomizer Collar
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.036, depth=0.042, location=(0.0, 0.0, 0.80))
    collar = bpy.context.active_object
    cb = collar.modifiers.new("CollarBev", type="BEVEL")
    cb.width = 0.004
    cb.segments = 3
    assign_material(collar, mat_gold)
    set_smooth(collar)

    # Spray Nozzle Head
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.026, depth=0.035, location=(0.0, 0.0, 0.87))
    nozzle = bpy.context.active_object
    assign_material(nozzle, mat_brass)
    set_smooth(nozzle)

    # Fluted Heavy Brushed-Brass Magnetic Cap (floating at apex)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.056, depth=0.11, location=(0.0, 0.0, 1.005))
    cap = bpy.context.active_object
    cap_bev = cap.modifiers.new("CapBevel", type="BEVEL")
    cap_bev.width = 0.005
    cap_bev.segments = 3
    assign_material(cap, mat_brass)

    # Subtle golden accent band on cap base
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.058, depth=0.012, location=(0.0, 0.0, 0.955))
    cap_ring = bpy.context.active_object
    assign_material(cap_ring, mat_gold)
    set_smooth(cap_ring)

    # 6. Warm Studio Rim & Caustic Strip Lighting (pulled back for clean full-cap framing)
    cam = setup_camera(location=(0.64, -2.02, 0.72), target=(0.0, -0.02, 0.56), lens=64.0, fstop=3.2, use_dof=True)
    verify_framing(scene, cam, [plinth, flacon, plaque_frame, collar, cap])

    add_area_light("AmberBacklight", location=(-0.15, 1.05, 0.68), target=(0.0, 0.0, 0.48), energy=90.0, size=0.65, size_y=1.1, color=(1.0, 0.74, 0.36))
    add_area_light("WarmKeyLeft", location=(-1.10, -0.95, 1.15), target=(0.0, 0.0, 0.55), energy=95.0, size=0.75, size_y=1.5, color=(1.0, 0.92, 0.80))
    add_area_light("CrispRimRight", location=(1.15, 0.45, 0.95), target=(0.0, 0.0, 0.55), energy=95.0, size=0.35, size_y=1.4, color=(0.95, 0.98, 1.0))
    add_area_light("TopHalo", location=(0.0, -0.25, 1.85), target=(0.0, 0.0, 0.85), energy=55.0, size=0.75, color=(1.0, 0.90, 0.75))
    add_area_light("WalnutWallWash", location=(0.0, -0.30, 1.45), target=(0.0, 1.50, 0.70), energy=70.0, size=1.4, size_y=0.9, color=(1.0, 0.82, 0.60))

    # Visible vertical studio light blades moved wider & softer to prevent clipped white band
    for sx, col in [(-0.78, (1.0, 0.72, 0.32, 1.0)), (0.78, (1.0, 0.92, 0.78, 1.0))]:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sx, 1.35, 0.70))
        blade = bpy.context.active_object
        blade.scale = (0.014, 0.014, 1.45)
        assign_material(blade, mat_emissive(f"Blade_{sx}", color=col, strength=3.4))

    out_path = ROOT / "previews" / "02_studio_perfume.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"[Preview 02] Rendered -> {out_path}")


if __name__ == "__main__":
    build_scene()
