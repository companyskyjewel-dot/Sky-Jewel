"""Close-up check render of a built piece GLB, framed on its stones (front view, workbench).
blender -b --factory-startup --python blender/closeup.py -- <in.glb> <out.png> [margin_mm]"""
import sys

import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, out = argv[0], argv[1]
margin = float(argv[2]) if len(argv) > 2 else 6.0
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x = scene.render.resolution_y = int(argv[3]) if len(argv) > 3 else 700
sh = scene.display.shading
sh.light, sh.color_type = 'STUDIO', 'OBJECT'
cols = dict(white=(0.82, 0.84, 0.88), yellow=(0.95, 0.7, 0.3), rose=(0.93, 0.6, 0.52))
gem = dict(emerald=(0.1, 0.6, 0.3), mint=(0.3, 0.85, 0.65), sapphire=(0.15, 0.25, 0.85), ruby=(0.8, 0.05, 0.15),
           yellow=(1.0, 0.8, 0.1), pink=(0.95, 0.4, 0.6), orange=(1, 0.45, 0.1), green=(0.2, 0.7, 0.25),
           teal=(0.1, 0.7, 0.7), violet=(0.5, 0.2, 0.8))
stones = []
for o in scene.objects:
    n = o.name
    if n.startswith("Metal_"):
        o.color = (*cols.get(n[6:].split(".")[0], (0.8, 0.8, 0.8)), 1)
    elif n.startswith("Gem_"):
        o.color = (*gem.get(n.split("_")[1], (0.5, 0.5, 0.5)), 1)
        stones.append(o)
    elif n.startswith("Stone"):
        o.color = (0.75, 0.9, 1.0, 1)
        stones.append(o)
    else:
        o.hide_render = True
pts = [o.matrix_world.translation for o in stones]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
c = (lo + hi) / 2
ext = max(hi.x - lo.x, hi.z - lo.z, hi.y - lo.y) / 2 + margin
# glTF import: Blender Z up again; front = -Y
cam_d = bpy.data.cameras.new("c")
cam_d.type = 'ORTHO'
cam_d.ortho_scale = ext * 2
cam_d.clip_start, cam_d.clip_end = 0.1, 1e6
cam = bpy.data.objects.new("c", cam_d)
scene.collection.objects.link(cam)
scene.camera = cam
d = Vector((0, -1, 0.1)).normalized()
right = Vector((1, 0, 0))
up = right.cross(-d).normalized()
Mc = Matrix((right, up, d)).transposed().to_4x4()
Mc.translation = c + d * 500
cam.matrix_world = Mc
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
