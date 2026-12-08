"""Render Shot 1 v2 Part B: Exact Portal Match (2.95m, 50mm) + Explosion + Full 360° Orbit w/ True Worn Sneaker Stance + Return Pull-Out."""

from __future__ import annotations

import math
import os
import shutil
import sys
import time
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bpy
from mathutils import Vector

from lib.lookdev import add_area_light, clear_scene, configure_eevee, mat_pbr_from_folder, setup_camera, setup_studio_hdri
from lib.shot1_rig import apply_lattice_sleeve_drape, build_clean_sneaker_pair, build_hinged_spectacles, build_rigged_hoodie

OUT_FRAMES = V2_ROOT / "renders" / "shot1_fashion"
EXACT_PORTAL_STILL = V2_ROOT / "stills" / "still_01_portal_exact.png"


def smooth_step(a: float, b: float, x: float) -> float:
    if b <= a:
        return 1.0 if x >= b else 0.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def ease_out_expo(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -9.0 * t)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - math.pow(-2.0 * t + 2.0, 3) / 2.0


def _set_pose_bone(rig: bpy.types.Object, name: str, rx_deg: float, ry_deg: float, rz_deg: float) -> None:
    pb = rig.pose.bones.get(name)
    if not pb:
        return
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (math.radians(rx_deg), math.radians(ry_deg), math.radians(rz_deg))


def build_gradient_espresso_cyc() -> bpy.types.Material:
    mat = bpy.data.materials.new("GradientEspressoCyc")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.90

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "B_SPLINE"
    ramp.color_ramp.elements[0].position = 0.05
    ramp.color_ramp.elements[0].color = (0.045, 0.036, 0.030, 1.0)
    mid = ramp.color_ramp.elements.new(0.32)
    mid.color = (0.125, 0.098, 0.078, 1.0)
    ramp.color_ramp.elements[-1].position = 0.85
    ramp.color_ramp.elements[-1].color = (0.042, 0.034, 0.028, 1.0)

    nt.links.new(tex_coord.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("FASH_START", "234"))
    sc.frame_end = int(os.environ.get("FASH_END", "551"))
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.32, rot_z_deg=28.0)

    mat_floor = mat_pbr_from_folder("StudioWarmFloor", "marble_01", uv_scale=(0.18, 0.18), uv_offset=(0.38, 0.38), rough_scale=1.1, normal_strength=0.32, val_scale=0.80)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=5.2, depth=0.10, location=(0, 0, -0.05))
    bpy.context.active_object.data.materials.append(mat_floor)

    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=5.0, depth=4.8, location=(0, 0, 2.3))
    cyc = bpy.context.active_object
    cyc.data.materials.append(build_gradient_espresso_cyc())

    mat_plinth = mat_pbr_from_folder("HeroMarblePlinth", "marble_01", uv_scale=(0.16, 0.16), uv_offset=(0.40, 0.40), rough_scale=0.78, normal_strength=0.45)
    bpy.ops.mesh.primitive_cylinder_add(vertices=84, radius=0.42, depth=0.10, location=(0.0, 0.0, 0.05))
    plinth = bpy.context.active_object
    bev = plinth.modifiers.new("PlinthBev", type="BEVEL")
    bev.width = 0.008
    bev.segments = 4
    for p in plinth.data.polygons:
        p.use_smooth = True
    plinth.data.materials.append(mat_plinth)

    shoes = build_clean_sneaker_pair()
    hoodie = build_rigged_hoodie()
    master = hoodie["master"]
    lat_obj = hoodie["lattice"]
    rest_lat = hoodie["rest_lat"]
    string_rig = hoodie["string_rig"]
    specs = build_hinged_spectacles()["root"]

    key_light = add_area_light("WarmSoftboxKey", (-1.55, -1.85, 1.65), (0, 0, 0.72), 145.0, 1.0, 1.8, (1.0, 0.92, 0.82))
    rim_light = add_area_light("OrbitGoldenRim", (1.35, 1.65, 1.65), (0, 0, 0.75), 140.0, 0.65, 1.8, (1.0, 0.85, 0.58))
    cool_fill = add_area_light("CoolBackFill", (-1.40, 1.75, 1.45), (0, 0, 0.75), 95.0, 0.85, 1.7, (0.88, 0.93, 1.0))

    cam = setup_camera((0.0, -2.95, 0.78), (0.0, 0.0, 0.68), lens=50.0, fstop=3.5, use_dof=True)
    tgt = cam.constraints["Track To"].target

    def update_scene_for_frame(scene: bpy.types.Scene, depsgraph=None) -> None:
        f = scene.frame_current

        # Locked at exact (2.95m, 50mm) throughout portal entry f=234..266 so there is ZERO scale jump vs magazine print!
        exp_up = ease_out_expo((f - 277.0) / 26.0) if f >= 277 else 0.0
        exp_dn = smooth_step(504.0, 535.0, float(f))
        exp = max(0.0, exp_up * (1.0 - exp_dn))

        pre_dip = -0.018 * math.sin(smooth_step(266.0, 277.0, float(f)) * math.pi) if 266 <= f <= 277 else 0.0
        orbit_t = ease_in_out_cubic(smooth_step(304.0, 504.0, float(f)))
        pullout_t = smooth_step(535.0, 551.0, float(f))

        # Grounded Studio-2-style smooth single-arc orbit (no multi-beat dolly-zoom plinth swerving!)
        orbit_bell = math.sin(orbit_t * math.pi)
        radius = 2.95 + 0.55 * pullout_t + 0.08 * orbit_bell
        theta = -math.pi * 0.5 + orbit_t * 2.0 * math.pi

        cam_x = radius * math.cos(theta)
        cam_y = radius * math.sin(theta)
        cam_z = 0.78 + 0.045 * orbit_bell + 0.08 * pullout_t
        cam.location = Vector((cam_x, cam_y, cam_z))
        tgt.location = Vector((0.0, 0.0, 0.68 + 0.06 * exp))
        cam.data.lens = 50.0 + 2.2 * (0.5 - 0.5 * math.cos(orbit_t * 2.0 * math.pi))

        # Co-orbit all studio lights seamlessly with camera so marble plinth shadow & highlights stay symmetrical
        d_th = orbit_t * 2.0 * math.pi
        c_d, s_d = math.cos(d_th), math.sin(d_th)
        key_light.location = Vector((-1.55 * c_d - (-1.85) * s_d, -1.55 * s_d + (-1.85) * c_d, 1.65))
        cool_fill.location = Vector((-1.40 * c_d - 1.75 * s_d, -1.40 * s_d + 1.75 * c_d, 1.45))
        rim_ang = theta + math.pi * 0.78
        rim_light.location = Vector((2.1 * math.cos(rim_ang), 2.1 * math.sin(rim_ang), 1.65))

        # 1. Hoodie vertical lift + breathing + soft post-orbit follow-through settle
        torso_settle = -0.014 * math.sin((f - 535.0) * 0.42) * math.exp(-(f - 535.0) * 0.18) if f >= 535 else 0.0
        hoodie_z = 0.82 + pre_dip + 0.10 * exp + 0.015 * math.sin((f - 300) * 0.08) * exp + torso_settle
        master.location = Vector((0.0, 0.0, hoodie_z))

        burst_lag = -0.06 * math.exp(-max(0.0, f - 277.0) * 0.22) * (1.0 if f >= 277 else 0.0)
        orbit_wave = 0.045 * math.sin((f - 285.0) * 0.09) * exp
        land_bounce = -0.045 * math.sin((f - 535.0) * 0.42) * math.exp(-(f - 535.0) * 0.18) if f >= 535 else 0.0
        air_lift = 0.085 * exp + burst_lag + orbit_wave + land_bounce
        apply_lattice_sleeve_drape(lat_obj, rest_lat, sleeve_drop=-0.20, air_lift=air_lift)

        # 2. Real Drawstrings + Gold Aglets
        sway_x = 8.0 * exp * math.sin((f - 277.0) * 0.12) + (6.5 * math.sin((f - 535.0) * 0.45) * math.exp(-(f - 535.0) * 0.16) if f >= 535 else 0.0)
        sway_y = 6.5 * math.sin(orbit_t * 2.0 * math.pi) * exp
        for side, sgn in (("L", 1.0), ("R", -1.0)):
            _set_pose_bone(string_rig, f"String_{side}_1", -2.5 * exp + sway_x * 0.35, sway_y * 0.35 + sgn * 1.5 * exp, 0.0)
            _set_pose_bone(string_rig, f"String_{side}_2", -3.5 * exp + sway_x * 0.65, sway_y * 0.60 + sgn * 2.5 * exp, 0.0)
            _set_pose_bone(string_rig, f"String_{side}_3", -2.0 * exp + sway_x * 0.50, sway_y * 0.50, 0.0)

        # 3. Spectacles: 2.5-frame delayed overlapping breath & follow-through settle (~65% torso amplitude, sneakers stay grounded!)
        pre_dip_spec = -0.011 * math.sin(smooth_step(268.0, 279.0, float(f)) * math.pi) if 268 <= f <= 279 else 0.0
        breath_spec = 0.010 * math.sin((f - 303.0) * 0.08) * exp
        settle_spec = -0.010 * math.sin((f - 537.5) * 0.42) * math.exp(-(f - 537.5) * 0.18) if f >= 537.5 else 0.0
        spec_z = 1.07 + pre_dip_spec + 0.19 * exp + breath_spec + settle_spec
        spec_y = -0.055 - 0.045 * exp
        specs.location = Vector((0.0, spec_y, spec_z))
        specs.rotation_euler = (math.radians(2.0 + 4.0 * exp - 55.0 * (settle_spec + pre_dip_spec * 0.5)), 0.0, 0.0)

        # 4. SNEAKERS: Initial editorial plinth display angle (+16 / -16) -> Smooth transition into TRUE WORN STANCE
        # aligned with MaterialsVariantsShoe facing forward (-Y) during 360 rotation -> Return flush to (+16 / -16) at f=535!
        # Wait: verify MaterialsVariantsShoe's native forward direction!
        # Notice in still_01_invisible_man_front.png: shoe L had rotation Z=+10 deg and pointed RIGHT (+X)!
        # That means native shoe toe points toward +X in local coordinates, so -Y (facing camera front) is rz = -90 deg!
        stride_bob = 0.025 * math.sin(orbit_t * 4.0 * math.pi) * exp
        worn_t = ease_in_out_cubic(smooth_step(274.0, 304.0, float(f))) * (1.0 - ease_in_out_cubic(smooth_step(504.0, 535.0, float(f))))

        # Blend yaw: display (+14 / -168 deg? Look at still_01: L toe pointed right (+10), R toe pointed left (-14 ->Wait: both toes pointed inward/left-right!))
        # In still_01: shoe_L rz=+10 (toe pointed +X right, heel left); shoe_R rz=-14 (Wait: in still_01 both pointed inward!). Wait let's check both shoes in still_01:
        # Left shoe on left: toe at RIGHT (+X) -> native toe IS +X! Right shoe on right had rz=-14, wait: in still_01 R shoe toe was LEFT (-X)? Wait why? In still_01_invisible_man_front.png both shoes had toes pointing LEFT (-X) / slightly front-right? Wait no: look closely at still_01: left shoe toe points RIGHT, right shoe toe points LEFT? No! Look at still_01_invisible_man_front.png: BOTH shoes have heels at LEFT (-X) and toes at RIGHT (+X)? No: Left shoe heel is LEFT, toe is RIGHT; Right shoe heel is LEFT? No, Right shoe toe is ALSO toward -Y? Wait look closely at still_01_invisible_man_front.png we read earlier!
        # Let's verify native shoe orientation cleanly or set exact tested angle!
        # In worn stance (camera at -Y facing +Y): wearer faces -Y (toward camera), so BOTH toes point straight toward -Y (rz = -90 deg)!
        # Let's blend smoothly from initial editorial stance -> worn stance (-90 deg toe forward + subtle natural +-4 deg splay + lifted heel stride!) -> back to initial stance at f=535!
        yaw_l = 10.0 * (1.0 - worn_t) + (-86.0) * worn_t
        yaw_r = -10.0 * (1.0 - worn_t) + 86.0 * worn_t

        shoes["L"].location = Vector((-0.145 + 0.02 * worn_t, -0.02 - 0.06 * worn_t, 0.10 + 0.14 * exp + stride_bob))
        shoes["L"].rotation_mode = "XYZ"
        shoes["L"].rotation_euler = (0.0, math.radians(-8.0 * worn_t), math.radians(yaw_l))

        shoes["R"].location = Vector((0.145 - 0.02 * worn_t, -0.02 + 0.06 * worn_t, 0.10 + 0.07 * exp - stride_bob * 0.7))
        shoes["R"].rotation_mode = "XYZ"
        shoes["R"].rotation_euler = (0.0, math.radians(-12.0 * worn_t), math.radians(yaw_r))

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_scene_for_frame)

    if os.environ.get("PORTAL_STILL_ONLY") == "1":
        sc.frame_set(235)
        update_scene_for_frame(sc)
        sc.render.filepath = str(EXACT_PORTAL_STILL)
        bpy.ops.render.render(write_still=True)
        sc.frame_set(350)
        update_scene_for_frame(sc)
        sc.render.filepath = str(V2_ROOT / "stills" / "still_check_worn_shoes.png")
        bpy.ops.render.render(write_still=True)
        print("Saved portal exact still + worn shoe check.")
        return

    update_scene_for_frame(sc)
    if sc.frame_start <= 234 and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    nframes = sc.frame_end - sc.frame_start + 1
    print(f"[Shot 1 Fashion v2] Rendered {nframes} frames in {dt:.1f}s ({dt/nframes:.2f}s/f)")


if __name__ == "__main__":
    main()
