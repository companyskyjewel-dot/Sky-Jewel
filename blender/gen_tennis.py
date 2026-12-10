"""
SJC tennis / riviera necklace generator (round brilliants in four-claw box settings).

blender -b --factory-startup --python blender/gen_tennis.py -- \
    --out public/models/pieces/classic-tennis-necklace.glb --metal white \
    --length 406 --d_back 3.4 --d_front 4.6

Node contract for the website (src/components/three/PieceModel.tsx):
  Metal            all metal (settings, links, clasp), one mesh
  Stone_###        diamonds; every Stone node shares ONE mesh (unit diameter,
                   scaled per node) so the viewer can draw them as one instanced,
                   ray-traced refraction mesh.
Units: millimetres. Shape: worn on a neck/chest form, front at -Y (glTF +Z).
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import cuts  # noqa: E402
import gems  # noqa: E402
import jewel as J  # noqa: E402


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--metal", default="white", choices=["white", "yellow", "rose"])
    ap.add_argument("--length", type=float, default=406.0, help="necklace length mm (16in)")
    ap.add_argument("--d_back", type=float, default=3.4, help="stone diameter at the clasp")
    ap.add_argument("--d_front", type=float, default=4.6, help="stone diameter at the centre")
    ap.add_argument("--grad_pow", type=float, default=2.2, help="graduation curve (higher = only the front grows)")
    ap.add_argument("--gap", type=float, default=0.10, help="pitch = d * (1.04 + gap)")
    ap.add_argument("--clasp", type=float, default=9.0, help="box clasp length mm")
    ap.add_argument("--render", default="", help="optional preview png")
    ap.add_argument("--bust", action="store_true", help="old fitted velvet bust instead of the SJC mannequin")
    return ap.parse_args(argv)


METAL = {"white": (0.86, 0.87, 0.89), "yellow": (1.0, 0.77, 0.45), "rose": (0.98, 0.68, 0.58)}


# ---------------------------------------------------------------------------
# The worn curve: around the neck at the back, lying on the chest at the front.
# u in [0,1): 0 = clasp (back centre), 0.5 = front centre. Coordinates: x right,
# y forward (towards the viewer), z up  -> converted to Blender (x, -y, z).
# ---------------------------------------------------------------------------

def raw_curve(u):
    f = 2 * math.pi * u
    w = (1 - math.cos(f)) / 2.0                     # 0 back .. 1 front
    x = 60.0 * math.sin(f) * (1 + 0.18 * w)
    y = -52.0 * math.cos(f) * (1 + 0.45 * w)
    z = -78.0 * w ** 1.7
    return Vector((x, y, z)), w


def build_curve(length, n=4000):
    pts = [raw_curve(i / n)[0] for i in range(n + 1)]
    L = sum((pts[i + 1] - pts[i]).length for i in range(n))
    k = length / L
    pts = [p * k for p in pts]
    acc = [0.0]
    for i in range(n):
        acc.append(acc[-1] + (pts[i + 1] - pts[i]).length)

    def at(s):  # arc length -> (point, tangent, w)
        s = s % length
        lo, hi = 0, n
        while hi - lo > 1:
            m = (lo + hi) // 2
            if acc[m] <= s:
                lo = m
            else:
                hi = m
        t = (s - acc[lo]) / max(1e-9, acc[hi] - acc[lo])
        p = pts[lo].lerp(pts[hi], t)
        tan = (pts[hi] - pts[lo]).normalized()
        u = (lo + t) / n
        return p, tan, raw_curve(u)[1]
    return at


def frame(p, tan, w):
    """Local frame: X along the chain, Z = table normal (outward + up on the chest)."""
    radial = Vector((p.x, p.y, 0)).normalized()
    a = math.radians(8 + 50 * w)
    nrm = (radial * math.cos(a) + Vector((0, 0, 1)) * math.sin(a))
    nrm = (nrm - tan * nrm.dot(tan)).normalized()
    side = nrm.cross(tan).normalized()
    M = Matrix((
        (tan.x, side.x, nrm.x, p.x),
        (tan.y, side.y, nrm.y, p.y),
        (tan.z, side.z, nrm.z, p.z),
        (0, 0, 0, 1),
    ))
    return M


def to_blender(M):
    """our (x, y fwd, z up) -> Blender (x, -y, z)"""
    F = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))
    return F @ M


# ---------------------------------------------------------------------------
# Metal parts (local frame of one stone, units = mm, d = stone diameter)
# ---------------------------------------------------------------------------

def rsquare(hx, hy, z, n=5.0, seg=48):
    pts = []
    for i in range(seg):
        t = 2 * math.pi * (i + 0.5) / seg
        c, s = math.cos(t), math.sin(t)
        pts.append(Vector((hx * math.copysign(abs(c) ** (2 / n), c), hy * math.copysign(abs(s) ** (2 / n), s), z)))
    return pts


def add_box(bm, M, d):
    """Round basket under the stone (tucked inside the girdle), tapered, open bottom."""
    wall = 0.055 * d
    top, bot = -0.07 * d, -0.62 * d
    h = 0.47 * d
    loops = [
        rsquare(h, h, top, n=2.4),                       # outer top
        rsquare(h * 0.82, h * 0.82, bot, n=2.4),         # outer bottom
        rsquare(h * 0.82 - wall, h * 0.82 - wall, bot, n=2.4),
        rsquare(h - wall, h - wall, top, n=2.4),         # inner top
    ]
    vs = [[bm.verts.new(M @ p) for p in lp] for lp in loops]
    seg = len(loops[0])
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((a[i], b[i], b[j], a[j]))
    # under-gallery: a thin bridge across the bottom (keeps the cup from looking hollow)
    gems.add_tube(bm, M @ Vector((-h * 0.85, 0, bot + 0.04 * d)), M @ Vector((h * 0.85, 0, bot + 0.04 * d)), 0.06 * d, segments=10)


def add_claws(bm, M, d):
    """Four claws at the box corners, each finished with a round bead."""
    k = 0.5 * d * 0.7071                         # stone girdle at 45 deg
    for sx in (-1, 1):
        for sy in (-1, 1):
            base = Vector((sx * k * 0.80, sy * k * 0.80, -0.58 * d))
            knee = Vector((sx * k * 1.04, sy * k * 1.04, -0.04 * d))
            tip = Vector((sx * k * 0.93, sy * k * 0.93, 0.09 * d))
            gems.add_tube(bm, M @ base, M @ knee, 0.06 * d, 0.065 * d, segments=12)
            gems.add_tube(bm, M @ knee, M @ tip, 0.065 * d, 0.06 * d, segments=12)
            gems.add_sphere(bm, M @ knee, 0.065 * d, seg=12)
            gems.add_sphere(bm, M @ tip, 0.092 * d, seg=16)


def add_link(bm, Ma, da, Mb, db):
    """Hinge between neighbouring boxes (sits under the stones)."""
    pa = Ma @ Vector((0.30 * da, 0, -0.50 * da))
    pb = Mb @ Vector((-0.30 * db, 0, -0.50 * db))
    r = 0.11 * min(da, db)
    gems.add_tube(bm, pa, pb, r, segments=10)
    mid = (pa + pb) / 2
    side = (Ma.col[1].xyz + Mb.col[1].xyz).normalized()
    gems.add_tube(bm, mid - side * 0.32 * da, mid + side * 0.32 * da, r * 1.15, segments=12)


def add_clasp(bm, M, length, d):
    """Box clasp: rounded rectangular body with a lever, in line with the chain."""
    hw, hh = 0.5 * d * 1.02, 0.36 * d
    rings = []
    n = 6
    for i in range(n + 1):
        x = -length / 2 + length * i / n
        rings.append([bm.verts.new(M @ (p + Vector((x, 0, -0.30 * d)))) for p in
                      [Vector((0, q.x, q.y)) for q in rsquare(hw, hh, 0, n=4.0, seg=32)]])
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    # lever (thumb piece) on top
    gems.add_tube(bm, M @ Vector((-length * 0.3, 0, 0.08 * d)), M @ Vector((length * 0.25, 0, 0.08 * d)), 0.12 * d, segments=10)
    # side lines (safety figure-eights)
    for sy in (-1, 1):
        gems.add_tube(bm, M @ Vector((-length * 0.35, sy * hw * 1.05, -0.3 * d)), M @ Vector((length * 0.35, sy * hw * 1.05, -0.3 * d)), 0.07 * d, segments=8)


# ---------------------------------------------------------------------------

def material(name, color, metallic, rough, transmission=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    if transmission:
        for key in ("Transmission Weight", "Transmission"):
            if key in b.inputs:
                b.inputs[key].default_value = transmission
        b.inputs["IOR"].default_value = ior
    return m


def build(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mat_metal = material("Metal", METAL[a.metal], 1.0, 0.08)
    mat_gem = material("Diamond", (1, 1, 1), 0.0, 0.0, transmission=1.0, ior=2.42)

    J.USE_MANNEQUIN = not a.bust
    at = J.neck_curve(a.length) if J.USE_MANNEQUIN else build_curve(a.length)

    def place(p, tan, w, d=0.0):
        """stone frame in Blender space; on the mannequin, lifted so the setting clears it"""
        if J.USE_MANNEQUIN:
            F = J.neck_frame(p, tan, w)
            extra = max(0.0, 0.55 * d + 0.3 - J.surface().clear)
            return Matrix.Translation(F.col[2].xyz * extra) @ F
        return to_blender(frame(p, tan, w))

    def dia(w):
        return a.d_back + (a.d_front - a.d_back) * w ** a.grad_pow

    # walk from one side of the clasp around to the other
    s_end = a.length - a.clasp / 2.0
    s = a.clasp / 2.0
    placed = []
    while True:
        _, _, w = at(s)
        d = dia(w)
        if not placed:
            s += d / 2
        p, tan, w = at(s)
        d = dia(w)
        if s + d / 2 > s_end:
            break
        placed.append((s, d))
        s += d * (1.04 + a.gap)
    # spread the left-over slack evenly so the row closes neatly at the clasp
    slack = s_end - (placed[-1][0] + placed[-1][1] / 2)
    n = len(placed)
    print("PLACED", n, flush=True)
    placed = [(si + slack * i / max(1, n - 1) * 0.98 + slack * 0.01, di) for i, (si, di) in enumerate(placed)]

    # one shared, unit-diameter brilliant
    bm = bmesh.new()
    cuts.round_brilliant(bm)
    stone_me = bpy.data.meshes.new("Brilliant")
    bm.to_mesh(stone_me)
    bm.free()
    stone_me.materials.append(mat_gem)

    metal_parts = []

    def flush(bm):
        me = bpy.data.meshes.new("part")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("part", me)
        scene.collection.objects.link(ob)
        metal_parts.append(ob)

    frames = []
    for i, (si, di) in enumerate(placed):
        p, tan, w = at(si)
        M = place(p, tan, w, di)
        frames.append((M, di))
        ob = bpy.data.objects.new(f"Stone_{i:03d}", stone_me)
        ob.matrix_world = M @ Matrix.Scale(di, 4)
        scene.collection.objects.link(ob)
        bm_metal = bmesh.new()
        add_box(bm_metal, M, di)
        add_claws(bm_metal, M, di)
        flush(bm_metal)
    bm_metal = bmesh.new()
    for (Ma, da), (Mb, db) in zip(frames, frames[1:]):
        add_link(bm_metal, Ma, da, Mb, db)
    flush(bm_metal)
    bm_metal = bmesh.new()
    # clasp at the back joins the two ends
    p, tan, w = at(0.0)
    Mc = place(p, tan, w)
    # the row runs from s = clasp/2 to length - clasp/2: the box fills that space, meeting both end settings
    cl = a.clasp + 0.3
    add_clasp(bm_metal, Mc, cl, a.d_back)
    add_link(bm_metal, frames[-1][0], frames[-1][1], Mc @ Matrix.Translation((-cl / 2 + a.d_back * 0.2, 0, 0)), a.d_back)
    add_link(bm_metal, Mc @ Matrix.Translation((cl / 2 - a.d_back * 0.2, 0, 0)), a.d_back, frames[0][0], frames[0][1])

    flush(bm_metal)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in metal_parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = metal_parts[0]
    bpy.ops.object.join()
    ob = metal_parts[0]
    ob.name = "Metal"
    me = ob.data
    me.name = "Metal"
    me.materials.append(mat_metal)
    for poly in me.polygons:
        poly.use_smooth = True

    print("STONES", n, "first/front/last d", placed[0][1], max(d for _, d in placed), placed[-1][1], flush=True)

    # the navy velvet bust it is displayed on (same worn curve as raw_curve above)
    J.stage_bust(at, a.length)

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True,
                              export_yup=True, export_materials='EXPORT')
    print("EXPORTED", out)
    if a.render:
        preview(a.render)


def preview(path):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x, scene.render.resolution_y = 1200, 1200
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 70
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    cam.location = (0, -420, 40)
    cam.rotation_euler = (math.radians(84), 0, 0)
    scene.camera = cam
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build(parse())
