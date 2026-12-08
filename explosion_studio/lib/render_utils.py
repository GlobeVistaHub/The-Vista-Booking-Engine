"""Blender 5.2 Cycles rendering, camera framing, and lighting helpers."""

from __future__ import annotations

import math
from typing import Iterable, Sequence

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def set_bsdf_input(bsdf: bpy.types.Node, names: str | Sequence[str], value) -> bool:
    """Safely set a Principled BSDF socket across Blender 4.x/5.2 naming."""
    candidates = [names] if isinstance(names, str) else list(names)
    for name in candidates:
        sock = bsdf.inputs.get(name)
        if sock is not None:
            sock.default_value = value
            return True
    return False


def clear_scene() -> None:
    """Reset the active Blender scene to an empty factory state."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def configure_cycles(
    scene: bpy.types.Scene,
    width: int = 1080,
    height: int = 1920,
    samples: int = 48,
) -> str:
    """Configure Cycles with GPU auto-detect, OIDN denoising, and AgX."""
    scene.render.engine = "CYCLES"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 8
    scene.cycles.transparent_max_bounces = 8
    scene.cycles.sample_clamp_indirect = 8.0

    device_used = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for compute_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
            try:
                prefs.compute_device_type = compute_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type != "CPU"]
                if gpus:
                    for d in prefs.devices:
                        d.use = True
                    scene.cycles.device = "GPU"
                    device_used = f"GPU:{compute_type}"
                    break
            except Exception:
                continue
    except Exception:
        pass

    if device_used == "CPU":
        scene.cycles.device = "CPU"

    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.view_transform = "AgX"
            scene.view_settings.look = "None"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0
    return device_used


def set_world_color(scene: bpy.types.Scene, color=(0.02, 0.02, 0.025, 1.0), strength: float = 0.25) -> None:
    """Create a clean studio world shader."""
    world = bpy.data.worlds.new("StudioWorld")
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes.get("Background")
    if bg:
        bg.inputs[0].default_value = color
        bg.inputs[1].default_value = strength
    scene.world = world


def setup_camera(
    location: Sequence[float],
    target: Sequence[float],
    lens: float = 65.0,
    fstop: float = 2.8,
    use_dof: bool = True,
) -> bpy.types.Object:
    """Create a camera aimed smoothly at target with optional cinematic DOF."""
    cam_data = bpy.data.cameras.new("HeroCamera")
    cam_data.lens = lens
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.01
    cam_data.clip_end = 200.0

    cam_obj = bpy.data.objects.new("HeroCamera", cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)
    cam_obj.location = Vector(location)

    target_empty = bpy.data.objects.new("CameraTarget", None)
    target_empty.empty_display_type = "PLAIN_AXES"
    target_empty.location = Vector(target)
    bpy.context.scene.collection.objects.link(target_empty)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target_empty
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    if use_dof:
        cam_data.dof.use_dof = True
        cam_data.dof.focus_object = target_empty
        cam_data.dof.aperture_fstop = fstop

    bpy.context.scene.camera = cam_obj
    return cam_obj


def add_area_light(
    name: str,
    location: Sequence[float],
    target: Sequence[float],
    energy: float,
    size: float,
    size_y: float | None = None,
    color: Sequence[float] = (1.0, 1.0, 1.0),
    shape: str = "RECTANGLE",
    spread: float = math.pi,
) -> bpy.types.Object:
    """Add a directional studio area softbox or strip light aimed at target."""
    light_data = bpy.data.lights.new(name=name, type="AREA")
    light_data.energy = energy
    light_data.color = color[:3]
    light_data.shape = shape if size_y is not None else "DISK"
    light_data.size = size
    if size_y is not None and light_data.shape in ("RECTANGLE", "ELLIPSE"):
        light_data.size_y = size_y
    if hasattr(light_data, "spread"):
        light_data.spread = spread

    light_obj = bpy.data.objects.new(name=name, object_data=light_data)
    bpy.context.scene.collection.objects.link(light_obj)
    light_obj.location = Vector(location)

    direction = Vector(target) - Vector(location)
    light_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return light_obj


def verify_framing(scene: bpy.types.Scene, cam: bpy.types.Object, objs: Iterable[bpy.types.Object]) -> dict:
    """Verify combined world-space bounding box coverage inside camera frame."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    xs, ys = [], []
    for obj in objs:
        if obj is None or obj.type != "MESH":
            continue
        eval_obj = obj.evaluated_get(depsgraph)
        for corner in eval_obj.bound_box:
            co_world = eval_obj.matrix_world @ Vector(corner)
            ndc = world_to_camera_view(scene, cam, co_world)
            if ndc.z > 0:
                xs.append(ndc.x)
                ys.append(ndc.y)

    if not xs:
        info = {"valid": False}
        print("[FRAMING] No valid mesh corners in front of camera.")
        return info

    info = {
        "valid": True,
        "min_x": round(min(xs), 3),
        "max_x": round(max(xs), 3),
        "min_y": round(min(ys), 3),
        "max_y": round(max(ys), 3),
        "width_cov": round(max(xs) - min(xs), 3),
        "height_cov": round(max(ys) - min(ys), 3),
    }
    print(f"[FRAMING] {info}")
    return info


def assign_material(obj: bpy.types.Object, mat: bpy.types.Material) -> None:
    """Assign material cleanly to a mesh object."""
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)


def set_smooth(obj: bpy.types.Object) -> None:
    """Enable smooth shading across all polygons of a mesh object."""
    if obj.type != "MESH":
        return
    for poly in obj.data.polygons:
        poly.use_smooth = True
