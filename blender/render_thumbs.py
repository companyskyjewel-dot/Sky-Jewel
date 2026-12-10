"""Render catalogue thumbnails (2 angles per design) lit by the SJC studio HDR.
blender -b --factory-startup --python blender/render_thumbs.py -- [design_id ...]
Outputs public/models/thumbs/<id>.webp and <id>-alt.webp
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
data = json.load(open(os.path.join(ROOT, "src", "data", "designs.json"), encoding="utf-8"))
only = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
HDR = os.path.join(ROOT, "public", "env", "sjc-studio.hdr")
OUT = os.path.join(ROOT, "public", "models", "thumbs")
os.makedirs(OUT, exist_ok=True)
METAL = (0.949, 0.788, 0.49)


def setup_world(scene):
    w = bpy.data.worlds.new("W")
    scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(HDR)
    bg_light = nt.nodes.new("ShaderNodeBackground")
    bg_light.inputs[1].default_value = 1.9
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_cam.inputs[0].default_value = (0.012, 0.03, 0.085, 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(env.outputs[0], bg_light.inputs[0])
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(bg_light.outputs[0], mix.inputs[1])
    nt.links.new(bg_cam.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])


def style_materials():
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        b = m.node_tree.nodes.get("Principled BSDF")
        if not b:
            continue
        if m.name.startswith("Metal"):
            b.inputs["Base Color"].default_value = (*METAL, 1)
            b.inputs["Metallic"].default_value = 1
            b.inputs["Roughness"].default_value = 0.1
        else:
            b.inputs["Base Color"].default_value = (1, 1, 1, 1)
            b.inputs["Roughness"].default_value = 0
            b.inputs["Transmission Weight"].default_value = 1
            b.inputs["IOR"].default_value = 2.42


def render(design_id, shape):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "public", "models", "rings", f"{design_id}-{shape}.glb"))
    style_materials()
    setup_world(scene)
    bpy.context.view_layer.update()

    mins, maxs = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in scene.objects:
        if o.type == 'MESH':
            for c in o.bound_box:
                w = o.matrix_world @ Vector(c)
                mins = Vector(map(min, mins, w))
                maxs = Vector(map(max, maxs, w))
    center = (mins + maxs) / 2
    s = (maxs - mins).length

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 85
    scene.collection.objects.link(cam)
    scene.camera = cam

    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 64
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 16
    scene.cycles.transmission_bounces = 16
    scene.cycles.glossy_bounces = 8
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 1000
    scene.render.image_settings.file_format = 'WEBP'
    scene.render.image_settings.quality = 88
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'

    for suffix, d in (("", Vector((0.5, -0.8, 0.42))), ("-alt", Vector((-0.15, -0.55, 0.95)))):
        cam.location = center + d.normalized() * s * 1.9
        cam.rotation_euler = (center - cam.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(OUT, f"{design_id}{suffix}.webp")
        bpy.ops.render.render(write_still=True)
    print("THUMB", design_id)


for d in data["designs"]:
    if not only or d["id"] in only:
        render(d["id"], d["defaultShape"])
print("THUMBS DONE")
