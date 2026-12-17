"""Workbench close-ups of a built piece at chosen points along its front.
blender -b --factory-startup --python blender/closeat.py -- <piece.glb> <out_prefix> <window_mm> <frac>...
frac: 0 = front centre of the stones, 1 = the stones furthest round to the right."""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out, win = argv[0], argv[1], float(argv[2])
fracs = [float(x) for x in argv[3:]] or [0.0]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.render.resolution_x = scn.render.resolution_y = 600
sh = scn.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
stones = []
for o in list(scn.objects):
    if o.type != "MESH":
        continue
    if o.name.startswith("Stage"):
        o.hide_render = True
    elif o.name.startswith("Metal"):
        o.color = (0.95, 0.72, 0.32, 1)
    else:
        o.color = (0.55, 0.75, 1.0, 1)
        stones.append((o.matrix_world @ Vector(o.bound_box[0]) + o.matrix_world @ Vector(o.bound_box[6])) / 2)
front = min(stones, key=lambda p: p.y)
right = max((p for p in stones if p.x > 0), key=lambda p: p.x)
cam_data = bpy.data.cameras.new("c")
cam_data.type = "ORTHO"
cam_data.ortho_scale = win
cam = bpy.data.objects.new("c", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam
for f in fracs:
    # nearest stone to the point that far round from the front towards the right
    goal = front.lerp(right, f)
    p = min(stones, key=lambda q: (q - goal).length)
    for tag, d in (("front", Vector((0, -1, 0.15))), ("side", Vector((0.8, -0.6, 0.25)))):
        d = d.normalized()
        cam.location = p + d * 150
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = f"{out}-{f:.2f}-{tag}.png"
        bpy.ops.render.render(write_still=True)
