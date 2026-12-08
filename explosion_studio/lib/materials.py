"""Procedural luxury PBR materials for Blender 5.2 Cycles."""

from __future__ import annotations

import bpy
from lib.render_utils import set_bsdf_input


def _new_bsdf_mat(name: str):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    out = nt.nodes.get("Material Output")
    return mat, nt, bsdf, out


def mat_cashmere_wool(
    name: str = "CashmereWool",
    color=(0.13, 0.095, 0.075, 1.0),
    sheen_tint=(0.82, 0.72, 0.62, 1.0),
) -> bpy.types.Material:
    """Rich camel-espresso luxury cashmere/wool with diagonal twill + sheen fuzz."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Roughness", 0.84)
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.25)
    set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), 0.78)
    set_bsdf_input(bsdf, "Sheen Roughness", 0.34)
    set_bsdf_input(bsdf, "Sheen Tint", sheen_tint)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Rotation"].default_value = (0.0, 0.0, 0.785)
    mapping.inputs["Scale"].default_value = (140.0, 140.0, 140.0)

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.wave_profile = "SIN"
    wave.inputs["Scale"].default_value = 3.2
    wave.inputs["Distortion"].default_value = 1.4
    wave.inputs["Detail"].default_value = 4.0

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 420.0
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65

    mix_val = nt.nodes.new("ShaderNodeMath")
    mix_val.operation = "MULTIPLY_ADD"
    mix_val.inputs[1].default_value = 0.45

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.22
    bump.inputs["Distance"].default_value = 0.002

    # Slight weave darkening in valleys
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (
        color[0] * 0.78,
        color[1] * 0.78,
        color[2] * 0.78,
        1.0,
    )
    ramp.color_ramp.elements[1].color = color

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix_val.inputs[0])
    nt.links.new(noise.outputs["Fac"], mix_val.inputs[2])
    nt.links.new(mix_val.outputs["Value"], bump.inputs["Height"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def mat_draped_silk(
    name: str = "ChampagneSilk",
    color=(0.76, 0.60, 0.36, 1.0),
) -> bpy.types.Material:
    """Lustrous champagne silk with fine weave anisotropy and warm sheen."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Metallic", 0.08)
    set_bsdf_input(bsdf, "Roughness", 0.28)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.22)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.18)
    set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), 0.55)
    set_bsdf_input(bsdf, "Sheen Roughness", 0.22)
    set_bsdf_input(bsdf, "Sheen Tint", (0.98, 0.86, 0.65, 1.0))

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 260.0
    wave.inputs["Distortion"].default_value = 0.5
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.06
    bump.inputs["Distance"].default_value = 0.0005

    nt.links.new(tex_coord.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def mat_brushed_gold(
    name: str = "BrushedGold",
    color=(0.86, 0.67, 0.30, 1.0),
    roughness: float = 0.19,
) -> bpy.types.Material:
    """Warm 18k brushed gold / architectural brass."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Metallic", 1.0)
    set_bsdf_input(bsdf, "Roughness", roughness)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (12.0, 220.0, 12.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 45.0
    noise.inputs["Detail"].default_value = 6.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.0004

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def mat_brushed_brass(name: str = "BrushedBrass") -> bpy.types.Material:
    return mat_brushed_gold(name=name, color=(0.78, 0.59, 0.28, 1.0), roughness=0.22)


def mat_brushed_titanium(name: str = "BrushedTitanium") -> bpy.types.Material:
    """Grade-5 brushed aerospace titanium."""
    return mat_brushed_gold(name=name, color=(0.56, 0.59, 0.64, 1.0), roughness=0.22)


def mat_copper_coil(name: str = "CopperCoil") -> bpy.types.Material:
    return mat_brushed_gold(name=name, color=(0.85, 0.44, 0.20, 1.0), roughness=0.18)


def mat_crystal_glass(
    name: str = "CrystalGlass",
    color=(0.98, 0.99, 1.0, 1.0),
    ior: float = 1.54,
    roughness: float = 0.012,
) -> bpy.types.Material:
    """Optical cut-crystal glass."""
    mat, _, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Metallic", 0.0)
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, "IOR", ior)
    set_bsdf_input(bsdf, ("Transmission Weight", "Transmission"), 0.98)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.35)
    return mat


def mat_sapphire_glass(name: str = "SapphireGlass") -> bpy.types.Material:
    return mat_crystal_glass(name=name, color=(0.95, 0.98, 1.0, 1.0), ior=1.77, roughness=0.008)


def mat_amber_oud_liquid(name: str = "AmberOudLiquid") -> bpy.types.Material:
    """Warm translucent amber oud parfum liquid."""
    mat, _, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", (0.85, 0.42, 0.06, 1.0))
    set_bsdf_input(bsdf, "Roughness", 0.02)
    set_bsdf_input(bsdf, "IOR", 1.38)
    set_bsdf_input(bsdf, ("Transmission Weight", "Transmission"), 0.90)
    set_bsdf_input(bsdf, ("Emission Color", "Emission"), (0.88, 0.44, 0.05, 1.0))
    set_bsdf_input(bsdf, "Emission Strength", 0.35)
    return mat


def mat_pcb_gold_dark(name: str = "PcbGoldDark") -> bpy.types.Material:
    """Dark obsidian-emerald PCB substrate with fine gold micro-traces."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Roughness", 0.35)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 32.0
    brick.inputs["Mortar Size"].default_value = 0.08
    brick.inputs["Color1"].default_value = (0.02, 0.07, 0.06, 1.0)
    brick.inputs["Color2"].default_value = (0.03, 0.09, 0.08, 1.0)
    brick.inputs["Mortar"].default_value = (0.86, 0.67, 0.25, 1.0)

    # Metallic on mortar gold traces
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(brick.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Red"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Metallic"])
    return mat


def mat_obsidian_floor(name: str = "ObsidianFloor", color=(0.015, 0.017, 0.022, 1.0), roughness: float = 0.09) -> bpy.types.Material:
    """Mirror-dark architectural obsidian floor with controlled specular reflection."""
    mat, _, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.65)
    set_bsdf_input(bsdf, ("Coat Weight", "Clearcoat"), 0.65)
    set_bsdf_input(bsdf, ("Coat Roughness", "Clearcoat Roughness"), 0.05)
    return mat


def mat_travertine_stone(
    name: str = "TravertineStone",
    c1=(0.76, 0.70, 0.62, 1.0),
    c2=(0.60, 0.53, 0.45, 1.0),
) -> bpy.types.Material:
    """Warm veined architectural travertine stone."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Roughness", 0.52)

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1.5, 5.5, 2.0)

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.8
    noise.inputs["Detail"].default_value = 9.0
    noise.inputs["Distortion"].default_value = 1.6

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = c2
    ramp.color_ramp.elements[1].position = 0.68
    ramp.color_ramp.elements[1].color = c1

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.003

    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def mat_matte_dark(name: str = "MatteObsidian", color=(0.03, 0.035, 0.04, 1.0), roughness: float = 0.45) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, "Roughness", roughness)
    return mat


def mat_emissive(name: str, color=(1.0, 1.0, 1.0, 1.0), strength: float = 5.0) -> bpy.types.Material:
    mat, _, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Base Color", color)
    set_bsdf_input(bsdf, ("Emission Color", "Emission"), color)
    set_bsdf_input(bsdf, "Emission Strength", strength)
    set_bsdf_input(bsdf, "Roughness", 0.2)
    return mat


def mat_image_card(name: str, image_path: str, roughness: float = 0.58) -> bpy.types.Material:
    """Crisp editorial printed paper material backed by a high-res PIL texture."""
    mat, nt, bsdf, _ = _new_bsdf_mat(name)
    set_bsdf_input(bsdf, "Roughness", roughness)
    set_bsdf_input(bsdf, ("Specular IOR Level", "Specular"), 0.28)
    set_bsdf_input(bsdf, ("Sheen Weight", "Sheen"), 0.15)

    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat
