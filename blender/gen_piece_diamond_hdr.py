"""High-contrast environment seen ONLY inside the diamonds of the photographed pieces.

A real diamond looks like a mosaic of crisp black and white facets with small hot
sparkles - because a jeweller's studio is dark with a few strips/softboxes. A bright
grey tent (the ring env) makes stones read as flat, glowing white blobs.

blender -b --factory-startup --python blender/gen_piece_diamond_hdr.py -- public/env/sjc-diamond-pieces.hdr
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
bg.inputs[0].default_value = (0.006, 0.01, 0.024, 1)    # near-black navy studio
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


# ring of tall white strips around the stone -> the classic white/black facet mosaic
for i, a in enumerate(range(0, 360, 20)):
    r = 8
    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    z = 2.5 if i % 2 else -0.5
    plane(f"strip{i}", (x, y, z), (0.9 if i % 3 else 0.5, 6), (1, 1, 1), 1.6 if i % 2 else 0.9)
# overhead softbox ring (what the table/crown reflect most)
for i, a in enumerate(range(0, 360, 60)):
    r = 4
    plane(f"top{i}", (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 7), (1.6, 1.0), (1, 1, 1), 2.2)
# a few small hot points -> sparkle (kept small so they glint, not glow)
for i, (x, y, z) in enumerate([(5, -5, 6), (-6, 3, 5), (2, 7, 4), (-3, -7, 3), (7, 2, 2), (0, 0, 9)]):
    plane(f"spark{i}", (x, y, z), (0.35, 0.35), (1, 0.98, 0.95), 14)
# faint warm/cool cards -> a touch of colour in the fire
plane("warm", (-7, -2, 1), (1.2, 3), (1.0, 0.75, 0.45), 1.2)
plane("cool", (6, 5, 1), (1.2, 3), (0.45, 0.6, 1.0), 1.2)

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
scene.render.resolution_x = 2048
scene.render.resolution_y = 1024
scene.render.image_settings.file_format = 'HDR'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("HDR", out)
