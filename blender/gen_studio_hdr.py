"""Render the SJC jewellery studio environment as an equirectangular HDR.
blender -b --factory-startup --python blender/gen_studio_hdr.py -- out.hdr
Soft boxes + strip lights on a deep navy void: gives diamonds crisp
contrast (white/black facets) and gives metal long clean highlights.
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
bg.inputs[0].default_value = (0.008, 0.016, 0.045, 1)
bg.inputs[1].default_value = 1.0


def emitter(name, loc, size, strength, color=(1, 1, 1)):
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


# key softbox, fill, back strips, top panel, warm kicker (champagne)
emitter("key", (6, -6, 6), (5, 7), 9)
emitter("fill", (-8, -3, 2), (6, 4), 3, (0.85, 0.9, 1.0))
emitter("top", (0, 0, 10), (4, 4), 6)
for i, a in enumerate(range(0, 360, 45)):
    r = 9
    x, y = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
    emitter(f"strip{i}", (x, y, 0.5), (0.35, 6), 5 if i % 2 else 2.5)
emitter("warm", (-5, 7, 3), (3, 3), 4, (1.0, 0.82, 0.6))
emitter("floor_bounce", (0, 0, -9), (10, 10), 0.25, (0.1, 0.16, 0.35))

cam_d = bpy.data.cameras.new("pano")
cam_d.type = 'PANO'
try:
    cam_d.panorama_type = 'EQUIRECTANGULAR'
except Exception:
    scene.cycles.panorama_type = 'EQUIRECTANGULAR'  # older Blender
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
