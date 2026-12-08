"""Render Studio 2 (Amber Oud Extrait Perfume): Optical Rest + 6-Part Explode + Helical Spring + 360 Rim Orbit + Mist Plume."""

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

from lib.lookdev import add_area_light, clear_scene, configure_eevee, setup_camera, setup_studio_hdri
from lib.shot2_perfume_rig import (
    build_caustic_gobo_spot,
    build_perfume_rig,
    build_studio2_environment,
    update_ambience,
    update_helical_spring_mesh,
    update_mist_plume,
)

OUT_FRAMES = V2_ROOT / "renders" / "shot2_perfume"
HERO_STILL = V2_ROOT / "stills" / "page2_frames" / "page04_hero_perfume.png"
CHECK_DIR = V2_ROOT / "stills" / "perfume_check"


def smooth_step(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / max(1e-6, e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def ease_out_expo(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -9.5 * t)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - math.pow(-2.0 * t + 2.0, 3) / 2.0


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=28)
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.refresh_devices()
    prefs.compute_device_type = "CUDA"
    for d in prefs.devices:
        d.use = (d.type == "CUDA")
    sc.cycles.device = "GPU"
    sc.cycles.samples = 24
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.045
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 5
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.sample_clamp_indirect = 6.0

    sc.render.fps = 30
    sc.frame_start = int(os.environ.get("PERFUME_START", "650"))
    sc.frame_end = int(os.environ.get("PERFUME_END", "780"))
    sc.render.film_transparent = False
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.35, rot_z_deg=24.0)

    _, _, plinth_h = build_studio2_environment()
    rig = build_perfume_rig(plinth_top_z=plinth_h)
    rz = rig["rest_z"]

    # Studio 2 Luxury Contrast Lighting (full-height flanking rim strips illuminate crystal shoulders ALL the way down to base!)
    soft_key = add_area_light("PerfumeSoftKey", (-0.52, -0.78, 0.56), (0.0, 0.0, 0.14), 10.5, 0.65, 1.15, (1.0, 0.94, 0.86))
    back_amber = add_area_light("PerfumeAmberBack", (0.0, 1.05, 0.22), (0.0, 0.0, 0.14), 12.0, 0.65, 0.70, (1.0, 0.62, 0.18))
    rim_l = add_area_light("PerfumeStripLeft", (-1.05, -0.18, 0.14), (0.0, 0.0, 0.10), 10.5, 0.012, 1.80, (1.0, 0.90, 0.72))
    rim_r = add_area_light("PerfumeStripRight", (1.05, -0.18, 0.14), (0.0, 0.0, 0.10), 10.0, 0.012, 1.80, (1.0, 0.92, 0.78))
    for rl in (rim_l, rim_r, back_amber):
        rl.visible_diffuse = False
        if hasattr(rl, "visible_camera"):
            rl.visible_camera = False
    plinth_kiss = add_area_light("PerfumePlinthKiss", (0.0, -0.35, 0.42), (0.0, 0.0, 0.03), 1.4, 0.36, None, (0.95, 0.82, 0.64))
    caustic_spot, caustic_tgt, caustic_map = build_caustic_gobo_spot()

    cam = setup_camera((0.0, -0.62, 0.195), (0.0, 0.0, 0.145), lens=54.0, fstop=4.2, use_dof=True)
    tgt = cam.constraints["Track To"].target

    def update_scene(scene: bpy.types.Scene, depsgraph=None) -> None:
        ff = float(scene.frame_current)

        # Locked at Hero Rest across Portal Dive f=650..666, then smooth 4-frame acceleration into snappy expo bloom!
        exp_up = (ease_out_expo((ff - 666.0) / 22.0) * smooth_step(666.0, 670.0, ff)) if ff >= 666.0 else 0.0
        exp_dn = smooth_step(754.0, 776.0, ff)
        exp = max(0.0, exp_up * (1.0 - exp_dn))

        # Zero negative stone-sinking dip before launch or bounce after landing (keeps flacon 100% flush!)
        pre_dip = 0.0
        settle_bounce = 0.0
        # Real damped helical spring recoil oscillation right at launch!
        spring_recoil = 0.015 * math.exp(-(ff - 674.0) * 0.15) * math.sin((ff - 674.0) * 0.76) * (1.0 - exp_dn) if ff >= 674.0 else 0.0

        orbit_t = ease_in_out_cubic(smooth_step(676.0, 764.0, ff))
        theta = -math.pi * 0.5 + orbit_t * 2.0 * math.pi
        orbit_bell = math.sin(orbit_t * math.pi)

        # Camera expands gracefully to accommodate tall exploded crystal + helical spring stack with zero plinth breathing
        radius = 0.62 + 0.16 * exp
        cam_x = radius * math.cos(theta)
        cam_y = radius * math.sin(theta)
        cam_z = 0.190 + 0.100 * exp
        cam.location = Vector((cam_x, cam_y, cam_z))
        tgt.location = Vector((0.0, 0.0, 0.140 + 0.072 * exp))
        cam.data.lens = 54.0
        cam.data.dof.aperture_fstop = 4.2  # Crisp spray droplets & bevel glints while still melting distant bokeh!

        # Co-orbit ALL lights smoothly with camera so marble plinth reflections & contact fill stay 100% grounded
        d_th = orbit_t * 2.0 * math.pi
        c_d, s_d = math.cos(d_th), math.sin(d_th)
        soft_key.location = Vector((-0.52 * c_d - (-0.78) * s_d, -0.52 * s_d + (-0.78) * c_d, 0.56 + 0.04 * exp))
        plinth_kiss.location = Vector((0.35 * s_d, -0.35 * c_d, 0.42))
        back_ang = theta + math.pi * 0.94
        back_amber.location = Vector((1.05 * math.cos(back_ang), 1.05 * math.sin(back_ang), 0.22 + 0.06 * exp))
        back_amber.data.energy = 11.0 + 7.0 * orbit_bell
        ang_l = theta - math.radians(78.0)
        ang_r = theta + math.radians(78.0)
        rim_l.location = Vector((1.05 * math.cos(ang_l), 1.05 * math.sin(ang_l), 0.14 + 0.04 * exp))
        rim_r.location = Vector((1.05 * math.cos(ang_r), 1.05 * math.sin(ang_r), 0.14 + 0.04 * exp))
        caustic_ang = theta + math.radians(138.0)
        caustic_spot.location = Vector((0.52 * math.cos(caustic_ang), 0.52 * math.sin(caustic_ang), 0.76))
        caustic_tgt.location = Vector((0.02 * math.sin(orbit_t * 2.0 * math.pi), 0.0, 0.06 + 0.03 * exp))

        # Micro-floating breath while suspended
        breath = 0.0040 * math.sin((ff - 690.0) * 0.16) * exp

        # Momentary atomizer cap actuation dip right as the spray burst fires (f=693..699)!
        spray_press = -0.0022 * math.sin(smooth_step(693.0, 699.0, ff) * math.pi) if 693.0 <= ff <= 699.0 else 0.0

        # 6-Part Precision Vertical Explode + Real Damped Spring Recoil (framed cleanly with cap headroom!)
        rig["flacon"].location.z = rz["flacon"] + pre_dip + 0.008 * exp + breath * 0.4 + settle_bounce
        rig["diptube"].location.z = rz["diptube"] + pre_dip + 0.054 * exp + breath * 0.6 + settle_bounce
        rig["collar"].location.z = rz["collar"] + pre_dip + 0.068 * exp + breath * 0.8 + settle_bounce

        spring_z = rz["spring"] + pre_dip + 0.078 * exp + breath * 0.9 + settle_bounce
        rig["spring"].location.z = spring_z
        spring_h = max(0.016, 0.018 + 0.044 * exp + spring_recoil * 0.55 + spray_press * 0.85)
        update_helical_spring_mesh(rig["spring"], height=spring_h)

        # Atomizer hovers cleanly above stretched helical spring + physical actuation dip on spray!
        atom_z = rz["atomizer"] + pre_dip + 0.124 * exp + spring_recoil * 0.75 + spray_press + breath * 1.1 + settle_bounce
        rig["atomizer"].location.z = atom_z
        # Magnetic cap crowns upper frame with clean headroom
        rig["cap"].location.z = rz["cap"] + pre_dip + 0.180 * exp + spring_recoil * 0.9 + breath * 1.3 + settle_bounce
        rig["cap"].rotation_euler.z = math.radians(42.0 * orbit_bell * exp)

        # Ambience Layer: Floating Charred Oud Shards, Molten Amber Resin Drops, Golden Bokeh Dust & Caustics
        exp_amb = smooth_step(670.0, 694.0, ff) * (1.0 - smooth_step(748.0, 770.0, ff))
        update_ambience(rig, caustic_map, ff, exp_amb)

        # Golden Atomizer Mist Puff erupting dead-straight out of black nozzle pinhole (f=696..726)!
        mist_p = smooth_step(696.0, 726.0, ff)
        orifice_loc = Vector((0.0, -0.0150, atom_z - 0.0002))
        update_mist_plume(rig["mist"], rig["mist_dirs"], rig["drop_rest_offsets"], orifice_loc, mist_p)

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_scene)

    check_only = os.environ.get("PERFUME_CHECK_FRAMES", "")
    if check_only:
        CHECK_DIR.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            update_scene(sc)
            sc.render.filepath = str(CHECK_DIR / f"perf_f{cf:04d}.png")
            bpy.ops.render.render(write_still=True)
        print("Saved Studio 2 lookdev check stills.")
        return

    # Save crisp Hero Rest Frame (f=650) for seamless Page 04 portal match + skip redundant static dive copies!
    if sc.frame_start <= 650 and os.environ.get("PERFUME_KEEP_EXISTING", "0") != "1" and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)
    if sc.frame_start <= 650:
        sc.frame_set(650)
        update_scene(sc)
        HERO_STILL.parent.mkdir(parents=True, exist_ok=True)
        sc.render.filepath = str(HERO_STILL)
        bpy.ops.render.render(write_still=True)
        for dup_f in range(650, min(662, sc.frame_end + 1)):
            shutil.copy2(HERO_STILL, OUT_FRAMES / f"frame_{dup_f:04d}.png")
        if sc.frame_end >= 662:
            sc.frame_start = 662
        else:
            print("Saved Perfume f=650 hero + 650..661 copies (preserved existing 662+).")
            return

    sc.frame_set(sc.frame_start)
    update_scene(sc)

    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    n_f = sc.frame_end - sc.frame_start + 1
    print(f"[Shot 2 Perfume] Rendered {n_f} frames in {dt:.1f}s ({dt/n_f:.2f}s/f)")


if __name__ == "__main__":
    main()
