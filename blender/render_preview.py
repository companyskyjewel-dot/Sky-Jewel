"""Render a quick studio preview of a GLB.
blender -b --factory-startup --python blender/render_preview.py -- in.glb out.png [metal_hex]
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
src, dst = argv[0], argv[1]
metal = argv[2] if len(argv) > 2 else "e9c58f"

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
scene = bpy.context.scene

rgb = tuple(int(metal[i:i + 2], 16) / 255 for i in (0, 2, 4))
for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    b = m.node_tree.nodes.get("Principled BSDF")
    if not b:
        continue
    if m.name.startswith("Metal"):
        b.inputs["Base Color"].default_value = (*rgb, 1)
        b.inputs["Metallic"].default_value = 1
        b.inputs["Roughness"].default_value = 0.12
    elif m.name.startswith("Diamond"):
        b.inputs["Base Color"].default_value = (1, 1, 1, 1)
        b.inputs["Roughness"].default_value = 0
        b.inputs["Transmission Weight"].default_value = 1
        b.inputs["IOR"].default_value = 2.42

# bounds
mins = Vector((1e9,) * 3)
maxs = Vector((-1e9,) * 3)
for o in scene.objects:
    if o.type == 'MESH':
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mins = Vector(map(min, mins, w))
            maxs = Vector(map(max, maxs, w))
center = (mins + maxs) / 2
size = (maxs - mins).length

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.02, 0.05, 0.13, 1)
bg.inputs[1].default_value = 0.6

def light(name, loc, energy, size_):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy
    d.size = size_
    o = bpy.data.objects.new(name, d)
    o.location = loc
    scene.collection.objects.link(o)
    o.rotation_euler = (center - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

s = size
light("key", center + Vector((s, -s, s * 1.2)), 4000 * s / 20, s)
light("fill", center + Vector((-s * 1.2, -s * 0.6, s * 0.4)), 1500 * s / 20, s * 1.5)
light("rim", center + Vector((0, s * 1.2, s)), 3000 * s / 20, s * 0.6)
light("top", center + Vector((0, 0, s * 1.5)), 2000 * s / 20, s * 0.3)

cam_d = bpy.data.cameras.new("cam")
cam_d.lens = 85
cam = bpy.data.objects.new("cam", cam_d)
scene.collection.objects.link(cam)
cam.location = center + Vector((s * 1.6, -s * 2.6, s * 1.1))
cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.samples = 96
scene.cycles.device = 'CPU'
scene.render.resolution_x = 900
scene.render.resolution_y = 700
scene.render.filepath = dst
bpy.ops.render.render(write_still=True)
print("RENDERED", dst)
