# Premium prop scenes (no jewellery) rendered in Cycles; jewellery cut-outs are composited later
# by scripts/build-prop-shots.mjs.
# usage: blender -b -P blender/render_props.py -- <out dir> [scene ...]
#   scenes: cylinder, branch
import bpy, sys, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if argv else "."
SCENES = argv[1:] or ["cylinder", "branch"]


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples = 128
    s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = 2000, 1500
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.008, 0.025, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    return s


def mat(name, color, rough, bump=None, bump_scale=60.0, bump_strength=0.25, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if bump:
        tex = nt.nodes.new("ShaderNodeTexVoronoi" if bump == "leather" else "ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = bump_scale
        if bump == "leather":
            tex.feature = "DISTANCE_TO_EDGE"
        bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = bump_strength
        out = tex.outputs["Distance"] if bump == "leather" else tex.outputs["Fac"]
        nt.links.new(out, bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def sweep(color=(0.012, 0.03, 0.09)):
    """seamless studio paper: floor curving up into a back wall"""
    prof = [(y, 0.0) for y in range(-30, 7)]
    R = 7.0
    for i in range(1, 24):
        a = math.pi / 2 * i / 24
        prof.append((6 + R * math.sin(a), R - R * math.cos(a)))
    prof += [(6 + R, z) for z in range(int(R), 40)]
    verts, faces = [], []
    for y, z in prof:
        verts += [(-40, y, z), (40, y, z)]
    for i in range(len(prof) - 1):
        faces.append((i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2))
    me = bpy.data.meshes.new("sweep"); me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new("sweep", me); bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    ob.data.materials.append(mat("paper", color, 0.9))


def area(name, loc, target, size, power, color=(1, 1, 1)):
    bpy.ops.object.light_add(type="AREA", location=loc)
    l = bpy.context.object; l.data.size = size; l.data.energy = power; l.data.color = color
    d = Vector(target) - Vector(loc); l.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return l


def camera(loc, target, lens):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object; c.data.lens = lens
    d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = c
    return c


def cylinder_scene():
    s = reset()
    sweep()
    bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=1.5, depth=5.2, location=(0.4, 0, 1.5), rotation=(0, math.radians(90), 0))
    cyl = bpy.context.object
    bpy.ops.object.shade_smooth()
    bev = cyl.modifiers.new("b", "BEVEL"); bev.width = 0.05; bev.segments = 8; bev.limit_method = "ANGLE"
    cyl.modifiers.new("w", "WEIGHTED_NORMAL")
    cyl.data.materials.append(mat("leather", (0.018, 0.04, 0.12), 0.55, bump="leather", bump_scale=55, bump_strength=0.55, sheen=0.25))
    area("key", (-0.5, -5, 9), (0.4, 0, 1.5), 6, 650, (1, 0.97, 0.93))
    area("fill", (7, -7, 3), (0.4, 0, 1.5), 8, 80, (0.8, 0.88, 1))
    area("rim", (1, 5, 6), (0.4, 0, 2.6), 3, 420, (0.75, 0.85, 1))
    area("wall", (-3, 3, 10), (-2, 14, 8), 8, 900, (0.65, 0.78, 1))
    camera((-3.2, -12.5, 4.4), (0.3, 0, 1.25), 58)
    s.render.filepath = os.path.join(OUT, "prop-cylinder.png")
    do_render()


def branch_scene():
    """a gnarled driftwood branch: a thick bent tube with twisted noise displacement"""
    s = reset()
    sweep((0.01, 0.025, 0.075))
    pts = [(-6, 0, 7.6), (-3.5, 0.2, 6.9), (-1.0, 0, 6.2), (1.5, -0.2, 6.6), (3.6, 0, 7.8), (5.5, 0.3, 9.6)]
    cu = bpy.data.curves.new("br", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.42; cu.bevel_resolution = 10
    cu.resolution_u = 32
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for p, co in zip(sp.bezier_points, pts):
        p.co = co; p.handle_left_type = p.handle_right_type = "AUTO"
    radii = [0.55, 0.75, 0.62, 0.7, 0.5, 0.32]
    for p, r in zip(sp.bezier_points, radii):
        p.radius = r
    ob = bpy.data.objects.new("branch", cu); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    sub = ob.modifiers.new("s", "SUBSURF"); sub.levels = 2; sub.render_levels = 2
    tex = bpy.data.textures.new("gn", "CLOUDS"); tex.noise_scale = 0.35
    disp = ob.modifiers.new("d", "DISPLACE"); disp.texture = tex; disp.strength = 0.22
    tex2 = bpy.data.textures.new("grain", "STUCCI"); tex2.noise_scale = 0.08
    d2 = ob.modifiers.new("d2", "DISPLACE"); d2.texture = tex2; d2.strength = 0.04
    bpy.ops.object.shade_smooth()
    # wood: stretched noise grain, warm grey-brown
    m = bpy.data.materials.new("wood"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.6, 7, 7)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.5; nz.inputs["Detail"].default_value = 12
    nz.inputs["Distortion"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.05, 0.03, 0.018, 1); ramp.color_ramp.elements[1].color = (0.32, 0.22, 0.14, 1)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bn = nt.nodes.new("ShaderNodeBump"); bn.inputs["Strength"].default_value = 0.6
    nt.links.new(nz.outputs["Fac"], bn.inputs["Height"]); nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.75
    ob.data.materials.append(m)
    area("key", (-6, -7, 12), (0, 0, 6.5), 4, 2200, (1, 0.93, 0.85))
    area("fill", (7, -6, 5), (0, 0, 6), 6, 200, (0.75, 0.85, 1))
    area("rim", (2, 5, 10), (0, 0, 7), 3, 700, (0.8, 0.88, 1))
    area("wall", (0, 1, 3), (0, 8, 6), 8, 700, (0.6, 0.75, 1))
    camera((0, -16, 6.0), (0, 0, 5.2), 50)
    s.render.resolution_x, s.render.resolution_y = 1600, 2000
    s.render.filepath = os.path.join(OUT, "prop-branch.png")
    do_render()


PREVIEW = os.environ.get("PREVIEW") == "1"


def do_render():
    s = bpy.context.scene
    if PREVIEW:
        s.cycles.samples = 24
        s.render.resolution_percentage = 30
    for o in s.objects:
        print("OBJ", o.name, o.type, tuple(round(v, 2) for v in o.location), tuple(round(v, 2) for v in o.dimensions))
    bpy.ops.render.render(write_still=True)


for name in SCENES:
    {"cylinder": cylinder_scene, "branch": branch_scene}[name]()
