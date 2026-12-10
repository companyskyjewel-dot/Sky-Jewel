"""Jewellery light-tent HDR used ONLY inside diamonds (refraction env).
A bright, near-white tent broken by black flags and a few hot softboxes:
this is what makes real diamonds read as crisp white/black facets + fire.
blender -b --factory-startup --python blender/gen_diamond_hdr.py -- out.hdr
"""
import math
import sys

import bpy
from mathutils import Vector

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.42, 0.45, 0.5, 1)   # soft white tent
bg.inputs[1].default_value = 1.0


def plane(name, loc, size, color, strength):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    o_ = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o_.inputs[0])
    o.data.materials.append(m)


# black flags (give the facets their dark contrast)
for i, a in enumerate(range(0, 360, 30)):
    r = 7
    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    plane(f"flag{i}", (x, y, 1.5 if i % 2 else -1), (2.4, 7), (0, 0, 0), 0)
plane("flag_top", (0, 0, 8), (4, 4), (0, 0, 0), 0)
plane("flag_bottom", (0, 0, -8), (9, 9), (0, 0, 0), 0)
# navy reflection card (keeps brand colour in the stone)
plane("navy", (-4, -6, 0), (4, 3), (0.02, 0.05, 0.16), 1)
# hot softboxes -> sparkle
plane("key", (5, -5, 6), (2.5, 3), (1, 1, 1), 18)
plane("rim", (-6, 4, 5), (1.5, 2.5), (1, 0.97, 0.92), 14)
plane("spot", (2, 6, 7), (0.8, 0.8), (1, 1, 1), 40)

cam_d = bpy.data.cameras.new("pano")
cam_d.type = 'PANO'
try:
    cam_d.panorama_type = 'EQUIRECTANGULAR'
except Exception:
    scene.cycles.panorama_type = 'EQUIRECTANGULAR'
cam = bpy.data.objects.new("pano", cam_d)
cam.rotation_euler = (math.radians(90), 0, 0)
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.render.resolution_x = 1024
scene.render.resolution_y = 512
scene.render.image_settings.file_format = 'HDR'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("HDR", out)
