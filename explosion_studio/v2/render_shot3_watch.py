"""Render Studio 3 (Grade-5 Titanium Watch, Real IOR 1.77 Sapphire, Closed Bracelet + Clasp Locker, Screws, Copper Qi Coil): Wide Scatter -> Core Bokeh Dive (Audio Pause) -> Whip Pull-Back Assembly."""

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
from mathutils import Euler, Vector

from lib.lookdev import add_area_light, clear_scene, configure_eevee, setup_camera, setup_studio_hdri
from lib.shot3_watch_rig import build_studio3_environment, build_watch_rig

OUT_FRAMES = V2_ROOT / "renders" / "shot3_watch"
HERO_STILL = V2_ROOT / "stills" / "page3_frames" / "page06_hero_watch.png"
CHECK_DIR = V2_ROOT / "stills" / "watch_check"


def smooth_step(e0: float, e1: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - e0) / max(1e-6, e1 - e0)))
    return t * t * (3.0 - 2.0 * t)


def ease_out_expo(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 if t >= 1.0 else 1.0 - math.pow(2.0, -9.5 * t)


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    configure_eevee(sc, width=720, height=1280, samples=24)
    sc.render.engine = "CYCLES"
    dev_mode = os.environ.get("WATCH_DEVICE", "GPU").upper()
    if dev_mode == "CPU":
        sc.cycles.device = "CPU"
    else:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.refresh_devices()
        prefs.compute_device_type = "CUDA"
        for d in prefs.devices:
            d.use = (d.type == "CUDA")
        sc.cycles.device = "GPU"
    sc.cycles.samples = int(os.environ.get("WATCH_SAMPLES", "40"))
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.015
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 4
    sc.cycles.transmission_bounces = 6
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.volume_bounces = 0
    sc.cycles.sample_clamp_indirect = 8.0

    # Crisp cinematic directional shutter motion blur (0.14 keeps returning titanium links & flying seconds hand razor-clean)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.14

    sc.render.fps = 30
    f_start = int(os.environ.get("WATCH_START", "0"))
    f_end = int(os.environ.get("WATCH_END", "245"))
    sc.frame_start = f_start
    sc.frame_end = f_end
    sc.render.film_transparent = False
    sc.render.use_persistent_data = True
    setup_studio_hdri(sc, strength=0.04, rot_z_deg=20.0)

    _, _, plinth_h = build_studio3_environment()
    rig = build_watch_rig(plinth_top_z=plinth_h)
    rz = rig["rest_z"]

    # Clean Studio Lighting + Wide Continuous Glass/Metallic Rim Strips (ZERO dashed crystal dots!)
    key_hi = add_area_light("WatchKey", (-0.65, -0.36, 0.66), (0.0, 0.0, 0.13), 13.0, 0.62, 0.72, (1.0, 0.98, 0.96))
    key_plinth = add_area_light("WatchPlinthSoft", (0.0, -0.32, 0.36), (0.0, 0.0, 0.04), 2.8, 0.46, None, (0.86, 0.91, 0.98))
    coil_fill = add_area_light("WatchCoilAccent", (0.12, -0.22, 0.25), (0.0, 0.0, 0.13), 3.6, 0.16, 0.16, (1.0, 0.72, 0.42))
    for ng in (key_hi, key_plinth, coil_fill):
        if hasattr(ng, "visible_glossy"):
            ng.visible_glossy = False
        if hasattr(ng, "visible_transmission"):
            ng.visible_transmission = False

    # Wide continuous softbox strips angled outside camera bounce cone so black dial stays jet-black while crystal edges gleam!
    rim_cyan = add_area_light("WatchStripCyan", (-0.96, 0.08, 0.17), (0.0, 0.0, 0.13), 13.5, 0.055, 1.55, (0.56, 0.83, 1.0))
    rim_gold = add_area_light("WatchStripGold", (0.96, 0.08, 0.17), (0.0, 0.0, 0.13), 14.0, 0.055, 1.55, (1.0, 0.85, 0.54))
    rim_top = add_area_light("WatchStripSapphireArc", (-0.68, -0.10, 0.82), (0.0, 0.0, 0.13), 8.5, 0.045, 0.85, (0.92, 0.96, 1.0))
    for rl in (rim_cyan, rim_gold, rim_top):
        rl.visible_diffuse = False
        if hasattr(rl, "visible_camera"):
            rl.visible_camera = False

    cam = setup_camera((0.0, -0.44, 0.195), (0.0, 0.0, 0.128), lens=56.0, fstop=7.0, use_dof=True)
    tgt = cam.constraints["Track To"].target
    cam.data.dof.focus_object = tgt

    def update_scene(scene: bpy.types.Scene, depsgraph=None) -> None:
        ff = float(scene.frame_current)
        # Keep normalized envelope locked across canonical 0..245 timeline even when resuming from WATCH_START!
        u = max(0.0, min(1.0, ff / 245.0))

        # Phase Envelopes:
        # 0.00..0.06 (f=0..15): Locked Hero Start matching Page 06 Dive pixel-exact
        # 0.06..0.42 (f=15..103): Violent Wide Radial + Axial Scatter Explosion ("التيتانيوم والسافير والشاشة والبوردة النحاس")
        # 0.42..0.70 (f=103..172): Slow-Mo (0.06x) Camera Core Bokeh Dive into Copper Qi Core + Z-Stand + Floating Screws (Audio Pause)
        # 0.70..1.00 (f=172..245): Whip Pull-Back + Cascading Beat Assembly ("بتتجمع على الإيقاع.")
        exp_up = ease_out_expo(smooth_step(0.06, 0.34, u)) if u >= 0.06 else 0.0
        hover_drift = 0.05 * math.sin(smooth_step(0.34, 0.70, u) * math.pi)

        dn_strap = smooth_step(0.75, 0.885, u)
        dn_back = smooth_step(0.72, 0.86, u)
        dn_pcb = smooth_step(0.74, 0.87, u)
        dn_gears = smooth_step(0.76, 0.89, u)
        dn_bridge = smooth_step(0.79, 0.91, u)
        dn_dial = smooth_step(0.83, 0.93, u)
        dn_sap = smooth_step(0.87, 0.96, u)

        w_strap = max(0.0, (exp_up + hover_drift) * (1.0 - dn_strap))
        w_back = max(0.0, (exp_up + hover_drift) * (1.0 - dn_back))
        w_pcb = max(0.0, (exp_up + hover_drift) * (1.0 - dn_pcb))
        w_gears = max(0.0, (exp_up + hover_drift) * (1.0 - dn_gears))
        w_bridge = max(0.0, (exp_up + hover_drift) * (1.0 - dn_bridge))
        w_dial = max(0.0, (exp_up + hover_drift) * (1.0 - dn_dial))
        w_sap = max(0.0, (exp_up + hover_drift) * (1.0 - dn_sap))
        exp_global = max(0.0, exp_up * (1.0 - smooth_step(0.70, 0.96, u)))

        lock_kick = -0.0014 * math.sin((u - 0.95) / 0.05 * math.pi) * math.exp(-(u - 0.95) * 20.0) if 0.95 <= u <= 1.0 else 0.0

        # Camera Choreography: Orbit outward during Blast -> Plunge INSIDE Exploded Core -> Whip Pull-Back!
        dive_in = smooth_step(0.34, 0.62, u) * (1.0 - smooth_step(0.68, 0.93, u))
        az_blast = math.radians(-38.0 * math.sin(smooth_step(0.08, 0.56, u) * math.pi) + 48.0 * math.sin(smooth_step(0.46, 0.95, u) * math.pi))
        theta = -math.pi * 0.5 + az_blast

        radius = 0.44 + 0.03 * smooth_step(0.08, 0.34, u) * (1.0 - dive_in) - 0.185 * dive_in
        cam_x = radius * math.cos(theta)
        cam_y = radius * math.sin(theta)
        cam_z = 0.195 + 0.036 * smooth_step(0.10, 0.50, u) * (1.0 - dive_in) - 0.026 * dive_in
        cam.location = Vector((cam_x, cam_y, cam_z))
        # Keep auto-focus locked cleanly onto Copper Qi Coil + Z-Stand upper core during Dive!
        tgt.location = Vector((0.0, -0.008 * w_pcb, 0.128 - 0.008 * dive_in + 0.010 * w_pcb))
        cam.data.lens = 56.0 + 10.0 * dive_in
        # Rich f/3.0 optical bokeh during Core Dive -> Razor f/7.0 at rest & assembly!
        cam.data.dof.aperture_fstop = 7.0 - 4.0 * dive_in

        ang_l = theta - math.radians(74.0)
        ang_r = theta + math.radians(74.0)
        rim_cyan.location = Vector((0.88 * math.cos(ang_l), 0.88 * math.sin(ang_l), 0.17 + 0.04 * exp_global))
        rim_gold.location = Vector((0.88 * math.cos(ang_r), 0.88 * math.sin(ang_r), 0.17 + 0.04 * exp_global))

        # 1. Closed 360-Deg Strap Halves matching f=55 hover height + clear of rod through f=198 + Clasp visible inside frame!
        rig["bracelet_top"].location = Vector((0.0, 0.056 * w_strap, 0.026 * w_strap))
        rig["bracelet_top"].rotation_euler = Euler((math.radians(-22.0 * w_strap), 0.0, 0.0), "XYZ")
        rig["bracelet_bot"].location = Vector((0.0, -0.044 * w_strap, 0.012 * w_strap))
        rig["bracelet_bot"].rotation_euler = Euler((0.0, 0.0, 0.0), "XYZ")
        # Staged unlatch clearance arc: unlatch backward (-Z) & slide X=+32mm (visible in frame + clears Cuff/Stem!)
        clasp_x = smooth_step(0.0, 0.24, w_strap)
        clasp_fwd = smooth_step(0.26, 1.0, w_strap)
        rig["clasp"].location = Vector((
            0.032 * clasp_x,
            -0.044 * clasp_fwd,
            rz["clasp_z"] - 0.009 * clasp_x * (1.0 - clasp_fwd) + 0.012 * clasp_fwd,
        ))
        rig["clasp"].rotation_euler = Euler((math.radians(18.0 * clasp_fwd), math.radians(34.0 * clasp_fwd), math.radians(-22.0 * clasp_fwd)), "XYZ")

        # 2. Titanium Case + Crown + Dual Pushers Scatter
        rig["case"].location.z = rz["case"] + lock_kick
        rig["crown"].location.x = rz["crown_x"] + 0.036 * w_dial
        rig["crown"].rotation_euler.y = w_dial * math.radians(360.0)
        for psh, ploc, py_a in rig["pushers"]:
            psh.location = Vector((ploc.x + 0.024 * math.cos(py_a) * w_dial, ploc.y + 0.024 * math.sin(py_a) * w_dial, ploc.z))

        # 3. Rear Sapphire Caseback + 4 Screws opening cleanly ABOVE & LEFT of suede cushion (never dipping behind pad!)
        rig["caseback"].location = Vector((-0.052 * w_back, 0.048 * w_back, rz["caseback"] - 0.018 * w_back))
        rig["caseback"].rotation_euler = Euler((math.radians(-12.0 * w_back), math.radians(-16.0 * w_back), 0.0), "XYZ")
        for scw, rloc, sa in rig["caseback_screws"]:
            scw.location = Vector((
                rloc.x + (0.036 * math.cos(sa) - 0.042) * w_back,
                rloc.y + (0.026 * math.sin(sa) + 0.038) * w_back,
                rloc.z - 0.010 * w_back,
            ))
            scw.rotation_euler = Euler((0.4 * w_back, 0.3 * w_back, 10.0 * w_back), "XYZ")

        # 4. Illuminated Copper Qi Core PCB
        rig["pcb"].location.z = rz["pcb"] + 0.018 * w_pcb

        # 5. Individual Radial + Axial Escapement Gear Galaxy & Oscillating Balance Wheel
        rig["gears_grp"].location.z = rz["gears"] + 0.046 * w_gears
        for idx_g, (go, ratio, rloc) in enumerate(rig["gear_objs"]):
            radial_n = Vector((rloc.x, rloc.y, 0.0))
            if radial_n.length > 1e-5:
                radial_n.normalize()
            else:
                radial_n = Vector((0.3, -0.4, 0.0)).normalized()
            go.location = Vector((
                rloc.x + radial_n.x * 0.028 * w_gears,
                rloc.y + radial_n.y * 0.028 * w_gears,
                rloc.z + (0.008 + 0.005 * (idx_g % 3)) * w_gears,
            ))

        # 6. 3-Arm Titanium Bridge + 6 Bridge Micro-Screws Flying Right Past Lens Bokeh!
        rig["bridge"].location.z = rz["bridge"] + 0.088 * w_bridge
        rig["bridge"].rotation_euler = Euler((math.radians(-10.0 * w_bridge), math.radians(8.0 * w_bridge), 0.0), "XYZ")
        for idx_s, (bsw, rloc, sa) in enumerate(rig["bridge_screws"]):
            z_throw = 0.045 + 0.018 * (idx_s % 3)
            bsw.location = Vector((
                rloc.x + 0.038 * math.cos(sa) * w_bridge,
                rloc.y + 0.038 * math.sin(sa) * w_bridge,
                rloc.z + z_throw * w_bridge,
            ))
            bsw.rotation_euler = Euler((0.6 * w_bridge, -0.5 * w_bridge, 14.0 * w_bridge), "XYZ")

        # 7. 2048px OLED Dial & Domed IOR 1.77 Sapphire Vault Open to Reveal Core Tunnel!
        rig["dial"].location = Vector((-0.022 * w_dial, 0.012 * w_dial, rz["dial"] + 0.118 * w_dial))
        rig["dial"].rotation_euler = Euler((math.radians(-10.0 * w_dial), math.radians(-14.0 * w_dial), 0.0), "XYZ")

        rig["sapphire"].location = Vector((-0.026 * w_sap, 0.014 * w_sap, rz["sapphire"] + 0.144 * w_sap))
        rig["sapphire"].rotation_euler = Euler((math.radians(12.0 * w_sap), math.radians(16.0 * w_sap), 0.0), "XYZ")

        # Variable Bullet-Time Kinematics: 0.06x Slow-Mo across Core Dive Audio Pause (u=0.34..0.70)
        if u < 0.34:
            tau = u * 1.4
        elif u < 0.70:
            tau = 0.34 * 1.4 + (u - 0.34) * 0.06 * 1.4
        else:
            tau = 0.34 * 1.4 + (0.70 - 0.34) * 0.06 * 1.4 + (u - 0.70) * 2.1

        gear_base_angle = tau * 10.0 * math.pi
        for go, ratio, _ in rig["gear_objs"]:
            go.rotation_euler.z = gear_base_angle * ratio
        rig["balance_wheel"].rotation_euler.z = math.radians(56.0) * math.sin(tau * 26.0 * math.pi)

        # True Horology Pinion Engagement Physics: Hands tick cleanly while seated on chassis (u < 0.06),
        # FREEZE dead mid-air while dial is detached (0.06 <= u <= 0.92), then resume clicking on re-attachment (u > 0.92)!
        if u < 0.06:
            tau_hands = u * 1.4
        elif u <= 0.92:
            tau_hands = 0.06 * 1.4
        else:
            attach_u = (u - 0.92) / 0.08
            tau_hands = 0.06 * 1.4 + (attach_u * attach_u * 0.42)

        rig["hands"]["Hand_Hour"][0].rotation_euler.z = rig["hands"]["Hand_Hour"][1] - tau_hands * 0.16
        rig["hands"]["Hand_Minute"][0].rotation_euler.z = rig["hands"]["Hand_Minute"][1] - tau_hands * 1.1
        rig["hands"]["Hand_ChronoSec"][0].rotation_euler.z = rig["hands"]["Hand_ChronoSec"][1] - tau_hands * 4.5 * math.pi

        coil_fill.data.energy = 1.8 + 4.4 * exp_global + 3.2 * dive_in

    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(update_scene)

    check_only = os.environ.get("WATCH_CHECK_FRAMES", "")
    if check_only:
        CHECK_DIR.mkdir(parents=True, exist_ok=True)
        for cf in [int(x) for x in check_only.split(",") if x.strip()]:
            sc.frame_set(cf)
            update_scene(sc)
            out_check = CHECK_DIR / f"watch_v2_f{cf:04d}.png"
            sc.render.filepath = str(out_check)
            bpy.ops.render.render(write_still=True)
            if cf == 0:
                HERO_STILL.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(out_check, HERO_STILL)
        print("Saved upgraded Studio 3 watch lookdev check stills.")
        return

    if f_start == 0 and f_end >= 245 and os.environ.get("WATCH_KEEP_EXISTING", "0") != "1" and OUT_FRAMES.exists():
        shutil.rmtree(OUT_FRAMES)
    OUT_FRAMES.mkdir(parents=True, exist_ok=True)

    if f_start == 0:
        sc.frame_set(0)
        update_scene(sc)
        HERO_STILL.parent.mkdir(parents=True, exist_ok=True)
        sc.render.filepath = str(HERO_STILL)
        bpy.ops.render.render(write_still=True)

    sc.render.filepath = str(OUT_FRAMES / "frame_")
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    dt = time.time() - t0
    n_f = f_end - f_start + 1
    print(f"[Shot 3 Watch V2] Rendered {n_f} frames in {dt:.1f}s ({dt/n_f:.2f}s/f)")


if __name__ == "__main__":
    main()
