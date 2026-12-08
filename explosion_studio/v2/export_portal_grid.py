"""Export exact 17x13 curved-page screen-space UV projection grid (0 renders, ~1s) for zero-seam Shot 1 compositing."""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

V2_ROOT = Path(r"e:\Projects\the-vista_booking_engine\explosion_studio\v2")
if str(V2_ROOT) not in sys.path:
    sys.path.insert(0, str(V2_ROOT))

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from lib.lookdev import clear_scene, setup_camera

OUT_GRID = V2_ROOT / "renders" / "portal_grid.json"


def main() -> None:
    clear_scene()
    sc = bpy.context.scene
    sc.render.resolution_x = 720
    sc.render.resolution_y = 1280
    sc.render.fps = 30

    pw, ph = 0.240, 0.340
    u0, u1 = 0.18, 0.855
    v0, v1 = 0.0765, 0.9235
    portal_cx = 0.5 * (u0 + u1) * pw
    portal_cz = 0.017

    cam = setup_camera((0.0, -0.78, 1.00), (0.0, 0.02, 0.03), lens=38.0, fstop=2.8, use_dof=False)
    tgt = cam.constraints["Track To"].target

    cam_keys = [
        (1, (-0.08, -0.74, 0.96), (-0.04, 0.02, 0.03), 38.0),
        (165, (0.01, -0.72, 0.94), (0.01, 0.02, 0.03), 38.0),
        (225, (0.08, -0.42, 0.68), (portal_cx, 0.0, portal_cz), 42.0),
        (248, (portal_cx, -0.08, 0.465), (portal_cx, 0.0, portal_cz), 45.0),
        (266, (portal_cx, -0.002, 0.376), (portal_cx, 0.0, portal_cz), 46.0),
    ]
    for kf, loc, tloc, fl in cam_keys:
        cam.location = Vector(loc)
        cam.keyframe_insert("location", frame=kf)
        tgt.location = Vector(tloc)
        tgt.keyframe_insert("location", frame=kf)
        cam.data.lens = fl
        cam.data.keyframe_insert("lens", frame=kf)

    nu, nv = 17, 13
    pts_3d = []
    for iv in range(nv):
        tv = iv / (nv - 1)  # top=0 -> v1, bottom=1 -> v0
        vf = v1 * (1.0 - tv) + v0 * tv
        py = (vf - 0.5) * ph
        row = []
        for iu in range(nu):
            su = iu / (nu - 1)  # left=0 -> u0, right=1 -> u1
            uf = u0 * (1.0 - su) + u1 * su
            px = uf * pw
            pz = 0.010 + 0.011 * math.sin(min(1.0, uf * 2.4) * math.pi * 0.5) * (1.0 - 0.35 * uf)
            row.append(Vector((px, py, pz)))
        pts_3d.append(row)

    grid_map = {}
    for ff in range(234, 267):
        sc.frame_set(ff)
        bpy.context.view_layer.update()
        grid_f = []
        for iv in range(nv):
            row_2d = []
            for iu in range(nu):
                ndc = world_to_camera_view(sc, cam, pts_3d[iv][iu])
                row_2d.append([round(ndc.x * 720.0, 2), round((1.0 - ndc.y) * 1280.0, 2)])
            grid_f.append(row_2d)
        grid_map[str(ff)] = grid_f

    OUT_GRID.write_text(json.dumps({"nu": nu, "nv": nv, "frames": grid_map}), encoding="utf-8")
    print(f"Exported {nu}x{nv} curved portal grid to {OUT_GRID}")


if __name__ == "__main__":
    main()
