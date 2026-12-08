"""Render Studio 4 Cycles CUDA: Bright Morning Sunlit E61 Espresso Maker + 9-Bar Live Extraction (Zero Explosion, f=0..149 @ 30fps)."""

from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bpy
from mathutils import Vector

from lib.lookdev import add_area_light, clear_scene, mat_pbr_from_folder, set_bsdf_input, setup_camera, setup_studio_hdri
from lib.shot4_espresso_rig import build_espresso_rig

OUT_DIR = V2_ROOT / "renders" / "shot4_espresso"


def smooth_step(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def configure_morning_cycles(scene: bpy.types.Scene, width: int = 720, height: int = 1280, samples: int = 36) -> None:
    scene.render.engine = "CYCLES"
    scene.cycles.device = "GPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = (dev.type == "CUDA")
    if not any(d.use for d in prefs.devices):
        prefs.compute_device_type = "OPTIX"
        for dev in prefs.devices:
            dev.use = (dev.type != "CPU")

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    if hasattr(scene.cycles, "denoiser"):
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 10
    scene.cycles.transparent_max_bounces = 6

    scene.render.use_motion_blur = True
    scene.render.motion_blur_shutter = 0.24
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"
    scene.render.film_transparent = False
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        scene.view_settings.look = "None"
    scene.view_settings.exposure = -0.38


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    n_frames = 150  # 5.00s @ 30fps
    configure_morning_cycles(sc, width=720, height=1280, samples=36)
    sc.render.fps = 30
    sc.render.use_persistent_data = True

    # Crisp golden sunlit morning world (high-contrast tonal break from dark noir Studio 2/3)
    setup_studio_hdri(sc, strength=0.40, rot_z_deg=64.0)

    # Warm cream sunlit travertine marble counter + warm sunlit linen wall behind
    mat_trav = mat_pbr_from_folder(
        "MorningTravertineCounter",
        "marble_01",
        uv_scale=(0.55, 0.55),
        uv_offset=(0.18, 0.28),
        rough_scale=0.58,
        normal_strength=0.65,
        sat_scale=1.12,
        val_scale=0.80,
    )
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 0.0, 0.0))
    counter = bpy.context.active_object
    counter.data.materials.append(mat_trav)

    mat_cyc = bpy.data.materials.new("MorningSunCyc")
    mat_cyc.use_nodes = True
    bsdf_c = mat_cyc.node_tree.nodes.get("Principled BSDF")
    bsdf_c.inputs["Base Color"].default_value = (0.76, 0.70, 0.61, 1.0)
    bsdf_c.inputs["Roughness"].default_value = 0.90
    set_bsdf_input(bsdf_c, ("Specular IOR Level", "Specular"), 0.06)

    bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 1.45, 0.70), rotation=(math.radians(88.0), 0.0, 0.0))
    back_wall = bpy.context.active_object
    back_wall.data.materials.append(mat_cyc)

    # Golden morning window sun key + soft cool sky fill + crisp crema/steam rim highlight
    add_area_light("MorningSunKey", location=(1.15, -0.95, 1.35), target=(0.0, 0.0, 0.14), energy=130.0, size=0.55, size_y=0.85, color=(1.0, 0.90, 0.75))
    add_area_light("SkyFillLeft", location=(-1.35, -0.70, 0.90), target=(0.0, 0.0, 0.15), energy=34.0, size=1.40, size_y=1.20, color=(0.86, 0.93, 1.0))
    add_area_light("CremaSteamRim", location=(-0.55, 0.75, 0.85), target=(0.0, -0.02, 0.11), energy=62.0, size=0.55, size_y=0.65, color=(1.0, 0.94, 0.82))

    rig = build_espresso_rig()
    cam = setup_camera(location=(-0.18, -0.74, 0.24), target=(0.0, 0.02, 0.142), lens=48.0, fstop=7.5, use_dof=True)
    cam_tgt = bpy.data.objects["CamTarget"]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    check_env = os.environ.get("ESPRESSO_CHECK_FRAMES", "").strip()
    if check_env:
        frames_to_render = [int(x.strip()) for x in check_env.split(",") if x.strip()]
    else:
        f_start = int(os.environ.get("ESPRESSO_START", "0"))
        f_end = int(os.environ.get("ESPRESSO_END", str(n_frames - 1)))
        frames_to_render = list(range(f_start, f_end + 1))

    lever_pivot = rig["lever_pivot"]
    needle_pivot = rig["needle_pivot"]
    pf_pivot = rig["pf_pivot"]
    esp_liquid = rig["esp_liquid"]
    crema_cap = rig["crema_cap"]
    stream_obj = rig["stream_obj"]
    steam_wisps = rig["steam_wisps"]
    z_in_bot = rig["z_in_bot"]

    # Record rest positions of steam ribbons
    steam_rest = [(s.location.x, s.location.y, s.location.z, s.rotation_euler.z) for s in steam_wisps]

    t0 = time.time()
    for idx_i, ff in enumerate(frames_to_render):
        u = ff / float(n_frames - 1)

        # 1. Camera choreography: gentle sunlit 3/4 walnut lock -> center crema macro -> calm pull-out hero hold
        if u < 0.26:
            c1 = smooth_step(u / 0.26)
            cam.location = Vector((-0.20 + 0.34 * c1, -0.75 + 0.07 * c1, 0.235 - 0.055 * c1))
            cam_tgt.location = Vector((-0.015 + 0.025 * c1, 0.01 - 0.02 * c1, 0.145 - 0.015 * c1))
        elif u < 0.78:
            c2 = smooth_step((u - 0.26) / 0.52)
            cam.location = Vector((0.14 - 0.14 * c2, -0.68 - 0.08 * c2, 0.180 + 0.005 * c2))
            cam_tgt.location = Vector((0.010 - 0.010 * c2, -0.01 + 0.01 * c2, 0.130 + 0.012 * c2))
        else:
            c3 = smooth_step((u - 0.78) / 0.22)
            cam.location = Vector((0.0, -0.76 - 0.02 * c3, 0.185 + 0.004 * c3))
            cam_tgt.location = Vector((0.0, 0.0, 0.142))

        # 2. Portafilter lock-in (`u = 0.04..0.22`): glides smoothly from +34 deg open -> 0 deg flush center
        t_pf = smooth_step((u - 0.03) / 0.18)
        pf_pivot.rotation_euler = (0.0, 0.0, math.radians(-32.0 * (1.0 - t_pf)))

        # 3. Brew lever engage (`u = 0.22..0.34`, stays raised through extraction `u = 0.88`, returns gently at `0.88..0.95`)
        if u < 0.22:
            lev_t = 0.0
        elif u < 0.34:
            lev_t = smooth_step((u - 0.22) / 0.12)
        elif u < 0.87:
            lev_t = 1.0
        else:
            lev_t = 1.0 - smooth_step((u - 0.87) / 0.08)
        lever_pivot.rotation_euler = (math.radians(-48.0 * lev_t), 0.0, 0.0)

        # 4. E61 9 BAR Gauge Needle Sweep (0 -> 2.5 pre-infusion -> 9.0 BAR plateau -> settles gracefully to 0.5 BAR)
        if u < 0.24:
            bar = 0.0
        elif u < 0.35:
            bar = 2.6 * smooth_step((u - 0.24) / 0.11)
        elif u < 0.50:
            bar = 2.6 + 6.4 * smooth_step((u - 0.35) / 0.15)
        elif u < 0.86:
            bar = 9.0 + 0.12 * math.sin(u * 42.0)
        else:
            bar = 9.0 * (1.0 - smooth_step((u - 0.86) / 0.12))
        theta_y = math.radians(-135.0 + (bar / 16.0) * 270.0)
        needle_pivot.rotation_euler = (0.0, theta_y, 0.0)

        # 5. Live Espresso Pour Stream & Rising Crema inside Crystal Glass (`u = 0.31..0.88`)
        if u < 0.31:
            stream_flow = 0.0
        elif u < 0.39:
            stream_flow = smooth_step((u - 0.31) / 0.08)
        elif u < 0.82:
            stream_flow = 1.0 + 0.06 * math.sin(u * 38.0)
        elif u < 0.89:
            stream_flow = max(0.0, 1.0 - smooth_step((u - 0.82) / 0.07))
        else:
            stream_flow = 0.0

        fill = smooth_step((u - 0.34) / 0.52) if u >= 0.34 else 0.0
        fill = min(1.0, max(0.005, fill))

        # Dark espresso body rises from 0.002m to 0.038m inside inner cavity
        esp_h = 0.038 * fill
        esp_liquid.scale = (0.76 + 0.24 * math.sqrt(fill), 0.76 + 0.24 * math.sqrt(fill), fill)
        esp_liquid.location.z = z_in_bot + esp_h * 0.5
        esp_liquid.hide_render = (u < 0.33)

        # Silky golden hazelnut crema cap sits flush above dark espresso
        crema_h = 0.003 + 0.011 * smooth_step((u - 0.38) / 0.44)
        crema_rad_sc = 0.76 + 0.24 * math.sqrt(fill)
        crema_cap.scale = (crema_rad_sc, crema_rad_sc, crema_h / 0.014)
        crema_cap.location.z = z_in_bot + esp_h + crema_h * 0.42
        crema_cap.rotation_euler.z = u * 1.4
        crema_cap.hide_render = (u < 0.36)

        if stream_flow <= 0.02:
            stream_obj.hide_render = True
        else:
            stream_obj.hide_render = False
            s_top = 0.140
            s_bot = z_in_bot + esp_h
            orig_len = 0.140 - (z_in_bot + 0.005)
            cur_len = max(0.008, s_top - s_bot)
            stream_obj.location.z = s_top - s_top * (cur_len / orig_len)
            rad_sc = (0.45 + 0.55 * stream_flow)
            stream_obj.scale = (rad_sc, rad_sc, cur_len / orig_len)
            stream_obj.rotation_euler.z = u * 18.0

        # 6. Soft drifting backlit sunlit morning steam wisps (`u > 0.38`)
        steam_vis = smooth_step((u - 0.38) / 0.16)
        for k, sw in enumerate(steam_wisps):
            rx, ry, rz, rrot = steam_rest[k]
            sw.hide_render = (steam_vis < 0.03)
            phase = u * 3.8 + k * 1.25
            sw.location = (
                rx + 0.006 * math.sin(phase),
                ry + 0.004 * math.cos(phase * 0.8),
                rz + 0.028 * ((u * 1.6 + k * 0.21) % 1.0),
            )
            sw.scale = (0.85 + 0.25 * math.sin(phase), 0.75 + 0.45 * steam_vis, 1.0)

        sc.frame_set(ff)
        sc.render.filepath = str(OUT_DIR / f"frame_{ff:04d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"Shot 4 Espresso: frame {ff:04d} ({idx_i + 1}/{len(frames_to_render)}, {time.time() - t0:.1f}s)")


if __name__ == "__main__":
    main()
