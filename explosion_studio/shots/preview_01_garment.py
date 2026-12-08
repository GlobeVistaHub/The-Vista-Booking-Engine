"""Preview 01: Studio 1 — Full 4-Piece Exploded Luxury Fashion Ensemble (Real .glb Meshes)."""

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
    mat_brushed_gold,
    mat_cashmere_wool,
    mat_crystal_glass,
    mat_draped_silk,
    mat_emissive,
    mat_matte_dark,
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


def _import_glb_group(glb_path: Path, group_name: str) -> tuple[bpy.types.Object, list[bpy.types.Object]]:
    """Import a .glb file, wrap all imported root nodes under a clean parent Empty."""
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb_path))
    after = set(bpy.context.scene.objects)
    new_objs = list(after - before)

    root = bpy.data.objects.new(group_name, None)
    bpy.context.scene.collection.objects.link(root)

    roots = [o for o in new_objs if o.parent is None or o.parent not in new_objs]
    for r in roots:
        r.parent = root
    meshes = [o for o in new_objs if o.type == "MESH"]
    for m in meshes:
        set_smooth(m)
    return root, meshes


def _build_silk_ribbon(mat_silk) -> bpy.types.Object:
    """Create a flowing champagne silk ribbon sweeping smoothly behind the fashion ensemble."""
    mesh = bpy.data.meshes.new("SilkBackdropRibbon")
    bm = bmesh.new()
    n_samples = 56
    n_w = 12
    rows = []
    for s in range(n_samples):
        t = s / (n_samples - 1)
        x = -0.52 + t * 1.04
        y = 0.24 + 0.14 * math.sin(t * math.pi * 1.4)
        z = 0.62 + 0.56 * t + 0.10 * math.sin(t * math.pi * 2.0)
        tangent = Vector((1.0, 0.2 * math.cos(t * 4.0), 0.55)).normalized()
        side = tangent.cross(Vector((0.0, -1.0, 0.0))).normalized()
        half_w = 0.085 + 0.03 * math.sin(t * math.pi)
        row = []
        for iw in range(n_w):
            v = (iw / (n_w - 1)) * 2.0 - 1.0
            ripple = 0.012 * math.sin(v * 3.5 + t * 8.0)
            row.append(bm.verts.new(Vector((x, y + ripple, z)) + side * (v * half_w)))
        rows.append(row)

    for s in range(n_samples - 1):
        for iw in range(n_w - 1):
            bm.faces.new((rows[s][iw], rows[s][iw + 1], rows[s + 1][iw + 1], rows[s + 1][iw]))

    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("SilkBackdropRibbon", mesh)
    bpy.context.scene.collection.objects.link(obj)
    set_smooth(obj)
    sol = obj.modifiers.new("RibbonThick", type="SOLIDIFY")
    sol.thickness = 0.0025
    sub = obj.modifiers.new("RibbonSub", type="SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    assign_material(obj, mat_silk)
    return obj


def build_scene() -> None:
    clear_scene()
    scene = bpy.context.scene
    dev = configure_cycles(scene, width=1080, height=1920, samples=48)
    print(f"[Preview 01] Device: {dev}")
    set_world_color(scene, color=(0.055, 0.048, 0.042, 1.0), strength=0.35)

    assets_dir = ROOT / "assets"
    mat_cashmere = mat_cashmere_wool("CashmereHoodie", color=(0.14, 0.10, 0.075, 1.0), sheen_tint=(0.90, 0.78, 0.64, 1.0))
    mat_silk = mat_draped_silk("ChampagneSilk", color=(0.82, 0.67, 0.42, 1.0))
    mat_brass = mat_brushed_brass()
    mat_gold = mat_brushed_gold()
    mat_cyc = mat_travertine_stone("WarmSandCyc", c1=(0.44, 0.39, 0.34, 1.0), c2=(0.34, 0.30, 0.26, 1.0))
    mat_plinth = mat_travertine_stone("PedestalStone", c1=(0.22, 0.18, 0.15, 1.0), c2=(0.14, 0.11, 0.09, 1.0))
    mat_amber_lens = mat_crystal_glass("SmokedAmberLens", color=(0.16, 0.09, 0.035, 1.0), ior=1.52, roughness=0.015)
    from lib.render_utils import set_bsdf_input
    set_bsdf_input(mat_amber_lens.node_tree.nodes.get("Principled BSDF"), ("Transmission Weight", "Transmission"), 0.72)

    # 1. Warm Editorial Cyclorama Floor, Wall & Sculpted Travertine Riser
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.6, depth=0.14, location=(0, 0, -0.07))
    floor = bpy.context.active_object
    assign_material(floor, mat_plinth)
    set_smooth(floor)

    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0, 1.85, 1.4))
    wall = bpy.context.active_object
    wall.rotation_euler = (math.radians(90), 0.0, 0.0)
    assign_material(wall, mat_cyc)

    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=0.46, depth=0.10, location=(0, 0, 0.05))
    plinth = bpy.context.active_object
    p_bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    p_bev.width = 0.008
    p_bev.segments = 3
    assign_material(plinth, mat_plinth)
    set_smooth(plinth)

    # 2. HERO PIECE 1: Real Sculpted Marvelous-Designer Heavyweight Hoodie (.glb)
    hoodie_root, hoodie_meshes = _import_glb_group(assets_dir / "hoodie.glb", "HoodieHero")
    # Native bounds: Z=(0.961, 1.757), X=(-0.639, 0.638) -> recenter around Z~0.96 and angle slightly
    hoodie_root.scale = (0.76, 0.76, 0.76)
    hoodie_root.location = (0.0, -0.02, -0.22)
    hoodie_root.rotation_euler = (0.0, 0.0, math.radians(-14))
    for hm in hoodie_meshes:
        assign_material(hm, mat_cashmere)

    # 3. HERO PIECE 2: Draped Champagne Silk Ribbon sweeping gracefully behind shoulder
    scarf = _build_silk_ribbon(mat_silk)

    # 4. HERO PIECE 3: Floating Luxury Sneakers Pair (.glb harmonized into camel-espresso suede, keeping knit normals!)
    shoe_l_root, shoe_l_meshes = _import_glb_group(assets_dir / "sneaker.glb", "SneakerLeft")
    shoe_l_root.scale = (1.18, 1.18, 1.18)
    shoe_l_root.location = (-0.18, -0.14, 0.22)
    shoe_l_root.rotation_euler = (math.radians(8), math.radians(-12), math.radians(28))

    shoe_r_root, shoe_r_meshes = _import_glb_group(assets_dir / "sneaker.glb", "SneakerRight")
    shoe_r_root.scale = (1.18, -1.18, 1.18)  # mirrored cleanly for left/right pair feel
    shoe_r_root.location = (0.20, -0.09, 0.16)
    shoe_r_root.rotation_euler = (math.radians(-6), math.radians(10), math.radians(-148))

    for smesh in shoe_l_meshes + shoe_r_meshes:
        for slot in smesh.material_slots:
            smat = slot.material
            if not smat or not smat.node_tree or smat.get("_tinted"):
                continue
            smat["_tinted"] = True
            nt = smat.node_tree
            bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not bsdf:
                continue
            bc_sock = bsdf.inputs["Base Color"]
            if bc_sock.is_linked:
                src_out = bc_sock.links[0].from_socket
                nt.links.remove(bc_sock.links[0])
                hsv = nt.nodes.new("ShaderNodeHueSaturation")
                hsv.inputs["Hue"].default_value = 0.56
                hsv.inputs["Saturation"].default_value = 0.28
                hsv.inputs["Value"].default_value = 0.62
                mix = nt.nodes.new("ShaderNodeMix")
                mix.data_type = "RGBA"
                mix.blend_type = "MULTIPLY"
                mix.inputs["Factor"].default_value = 0.65
                mix.inputs[7].default_value = (0.58, 0.44, 0.34, 1.0)
                nt.links.new(src_out, hsv.inputs["Color"])
                nt.links.new(hsv.outputs["Color"], mix.inputs[6])
                nt.links.new(mix.outputs[2], bc_sock)
                set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), 0.45)

    # 5. HERO PIECE 4: Exploded Gold & Smoked-Amber Sunglasses (.glb, zero pink, lowered inside portrait box)
    shades_root, shades_meshes = _import_glb_group(assets_dir / "sunglasses.glb", "SunglassesAccent")
    shades_root.scale = (1.72, 1.72, 1.72)
    shades_root.location = (0.16, -0.22, 1.13)
    shades_root.rotation_euler = (math.radians(14), math.radians(-16), math.radians(-26))
    for sm in shades_meshes:
        nlow = sm.name.lower()
        if "lens" in nlow:
            assign_material(sm, mat_amber_lens)
            if "exterior" in nlow:
                sm.location.y -= 0.015
        elif "frame" in nlow or "temple" in nlow or "earhook" in nlow or "nose" in nlow:
            assign_material(sm, mat_gold)
            if "templeleft" in nlow or "earhookleft" in nlow:
                sm.location.x += 0.012
            elif "templeright" in nlow or "earhookright" in nlow:
                sm.location.x -= 0.012

    # 6. EXPLODED COUTURE HARDWARE: 2 Brushed Gold Drawstring Aglets floating forward
    for sx in (-0.055, 0.055):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.008, depth=0.048, location=(sx, -0.24, 0.89))
        aglet = bpy.context.active_object
        aglet.rotation_euler = (math.radians(18), math.radians(sx * 90), 0.0)
        assign_material(aglet, mat_gold)
        set_smooth(aglet)

    # 7. Camera & Editorial Softbox Lighting
    cam = setup_camera(location=(0.54, -2.72, 0.92), target=(0.0, -0.04, 0.72), lens=58.0, fstop=3.5, use_dof=True)
    verify_framing(scene, cam, hoodie_meshes + shoe_l_meshes + shoe_r_meshes + shades_meshes + [plinth])

    add_area_light("EditorialKey", location=(-1.55, -1.85, 1.85), target=(0.0, 0.0, 0.76), energy=160.0, size=1.5, size_y=2.3, color=(1.0, 0.93, 0.84))
    add_area_light("SilkRimLeft", location=(-1.65, 0.85, 1.55), target=(0.0, 0.0, 0.80), energy=115.0, size=0.45, size_y=2.0, color=(1.0, 0.88, 0.68))
    add_area_light("CoolEdgeRight", location=(1.55, 0.65, 1.45), target=(0.0, 0.0, 0.80), energy=90.0, size=0.45, size_y=2.0, color=(0.86, 0.93, 1.0))
    add_area_light("BackdropWash", location=(0.0, 0.35, 2.2), target=(0.0, 1.85, 1.1), energy=52.0, size=2.6, size_y=1.1, color=(1.0, 0.94, 0.86))

    out_path = ROOT / "previews" / "01_studio_garment.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(out_path)
    bpy.ops.render.render(write_still=True)
    print(f"[Preview 01] Rendered -> {out_path}")


if __name__ == "__main__":
    build_scene()
