"""Front view of a necklace GLB worn on the SJC mannequin (both GLBs share coordinates).
blender -b --factory-startup --python blender/onbust.py -- <piece.glb> <out.png>"""
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="public/models/stage/mannequin.glb")
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        o.color = (0.12, 0.17, 0.35, 1)
bpy.ops.import_scene.gltf(filepath=argv[0])
scn = bpy.context.scene
for o in scn.objects:
    if o.type == "MESH" and o.name.startswith("Metal"):
        o.color = (0.95, 0.72, 0.32, 1)
    elif o.type == "MESH" and (o.name.startswith("Stone") or o.name.startswith("Gem")):
        o.color = (0.85, 0.92, 1.0, 1)
scn.render.engine = "BLENDER_WORKBENCH"
scn.render.resolution_x, scn.render.resolution_y = 600, 700
sh = scn.display.shading
sh.light, sh.color_type = "STUDIO", "OBJECT"
pts = [o.matrix_world @ Vector(c) for o in scn.objects if o.type == "MESH" for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
c = (lo + hi) / 2
cam_data = bpy.data.cameras.new("c")
cam_data.type = "ORTHO"
cam_data.ortho_scale = max(hi.x - lo.x, hi.z - lo.z) * 1.05
cam = bpy.data.objects.new("c", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam
cam.location = c + Vector((0, -600, 0))
cam.rotation_euler = Vector((0, 1, 0)).to_track_quat("-Z", "Z").to_euler()
scn.render.filepath = argv[1]
bpy.ops.render.render(write_still=True)
