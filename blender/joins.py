"""Close-ups of where a necklace's chain joins things: the clasp (back centre) and the chain's
meeting with the first stone on each side. Workbench, orthographic, two views per spot.
blender -b --factory-startup --python blender/joins.py -- <piece.glb> <out_prefix> [window_mm]"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
win = float(argv[2]) if len(argv) > 2 else 14.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
scn.render.resolution_x = scn.render.resolution_y = 520
sh = scn.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
metal_pts, stone_pts = [], []
for o in list(scn.objects):
    if o.type != "MESH":
        continue
    if o.name.startswith("Stage"):
        o.hide_render = True
        continue
    if o.name.startswith("Metal"):
        o.color = (0.95, 0.72, 0.32, 1)
        pts = metal_pts
    else:
        o.color = (0.55, 0.75, 1.0, 1)
        pts = stone_pts
    step = max(1, len(o.data.vertices) // 3000)
    vs = o.data.vertices
    pts += [o.matrix_world @ vs[i].co for i in range(0, len(vs), step)]

# the clasp: the metal at the back centre (glTF in Blender: front = -Y, so back = max y)
back = max(metal_pts, key=lambda p: p.y - 3 * abs(p.x))
spots = {"clasp": back}
if stone_pts:
    # the stones furthest round towards the back on each side = where the chain takes over
    spots["left"] = max((p for p in stone_pts if p.x < 0), key=lambda p: p.y, default=None)
    spots["right"] = max((p for p in stone_pts if p.x > 0), key=lambda p: p.y, default=None)

cam_data = bpy.data.cameras.new("c")
cam_data.type = "ORTHO"
cam_data.ortho_scale = win
cam = bpy.data.objects.new("c", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam
for name, p in spots.items():
    if p is None:
        continue
    out_dir = (p - Vector((0, 0, p.z))).normalized() if name != "clasp" else Vector((0, 1, 0))
    for tag, d in (("out", out_dir + Vector((0, 0, 0.35))), ("top", Vector((0, 0, 1)) + out_dir * 0.2)):
        d = d.normalized()
        cam.location = p + d * 120
        cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = f"{out}-{name}-{tag}.png"
        bpy.ops.render.render(write_still=True)
print("JOINS", {k: (round(v.x, 1), round(v.y, 1), round(v.z, 1)) for k, v in spots.items() if v})
