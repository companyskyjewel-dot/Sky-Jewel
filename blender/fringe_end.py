"""Close-up where a fringe necklace's pears end and the plain back row begins (right side).
blender -b --factory-startup --python blender/fringe_end.py -- <piece.glb> <out.png> [window_mm]"""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
win = float(argv[2]) if len(argv) > 2 else 20.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=argv[0])
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.render.resolution_x = scn.render.resolution_y = 600
sh = scn.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
pears = []
for o in scn.objects:
    if o.type != "MESH":
        continue
    if o.name.startswith("Stage"):
        o.hide_render = True
    elif o.name.startswith("Metal"):
        o.color = (0.95, 0.72, 0.32, 1)
    else:
        o.color = (0.55, 0.75, 1.0, 1)
        if "pear" in o.name or "pear" in o.data.name:
            pears.append((o.matrix_world @ Vector(o.bound_box[0]) + o.matrix_world @ Vector(o.bound_box[6])) / 2)
p = max((q for q in pears if q.x > 0), key=lambda q: q.y)   # last pear round towards the back
out = Vector((p.x, p.y, 0)).normalized()
d = (out + Vector((0, 0, 0.4))).normalized()
cam_data = bpy.data.cameras.new("c")
cam_data.type = "ORTHO"
cam_data.ortho_scale = win
cam = bpy.data.objects.new("c", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam
cam.location = p + d * 150
cam.rotation_euler = (-d).to_track_quat("-Z", "Z").to_euler()
scn.render.filepath = argv[1]
bpy.ops.render.render(write_still=True)
print("FRINGE_END", tuple(round(v, 1) for v in p))
