import bpy, mathutils, os
adir = r"e:\Projects\the-vista_booking_engine\explosion_studio\assets"
for fn in ["hoodie.glb", "sneaker.glb", "sunglasses.glb"]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(adir, fn))
    bpy.context.view_layer.update()
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    pts = [o.matrix_world @ mathutils.Vector(c) for o in meshes for c in o.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    mats = [m.name for m in bpy.data.materials]
    print(f"ASSET={fn} meshes={len(meshes)} X=({min(xs):.3f},{max(xs):.3f}) Y=({min(ys):.3f},{max(ys):.3f}) Z=({min(zs):.3f},{max(zs):.3f}) mats={mats[:6]}")
