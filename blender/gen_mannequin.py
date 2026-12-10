"""
SJC display mannequin: a sculpted, abstract jewellery bust (head turned and lifted, long neck,
sloping shoulders, chest cut in a soft V) used to show necklaces and earrings.

Built from metaballs (smooth organic unions), meshed, smoothed and cut.

blender -b --factory-startup --python blender/gen_mannequin.py [-- --preview out.png]
Writes:
  blender/out/mannequin.glb              (used by gen_pieces.py to lay necklaces / hang earrings)
  public/models/stage/mannequin.glb      (shown by the website viewer)
  blender/out/mannequin.json             (ear lobe frames)
Units mm, Z up, front -Y.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

K = 0.574          # isolated metaball surface radius / element radius

# head pose
HEAD_C = Vector((0.0, 2.0, 178.0))
HEAD_TURN = math.radians(-38)      # turn: face towards the viewer's left (near profile)
HEAD_LIFT = math.radians(-22)      # chin lifted
HEAD_M = Matrix.Translation(HEAD_C) @ Matrix.Rotation(HEAD_TURN, 4, 'Z') @ Matrix.Rotation(HEAD_LIFT, 4, 'X')


def _ellipsoid(bm, c, axes, M=Matrix(), seg=64):
    S = Matrix.Diagonal((*axes, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0, matrix=M @ Matrix.Translation(c) @ S)


def _tube(bm, pts, seg=24):
    """tube with varying radius along [(point, radius)], rounded ends"""
    rings = []
    for i, (p, r) in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
        a = t.orthogonal().normalized()
        b = t.cross(a)
        rings.append([p + (a * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)])
    _grid_surface(bm, rings)
    for p, r in (pts[0], pts[-1]):
        bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r, matrix=Matrix.Translation(p))


def _smooth_table(table, n):
    """Catmull-Rom resample of rows (key, v1, v2, ...) -> n rows"""
    P = [table[0]] + table + [table[-1]]
    segs = len(table) - 1
    out = []
    for k in range(n):
        f = k / (n - 1) * segs
        i = min(int(f), segs - 1)
        t = f - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(tuple(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3)
                         for a, b, c, d in zip(p0, p1, p2, p3)))
    return out


def _grid_surface(bm, rings, close_ends=True):
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if close_ends:
        bm.faces.new(list(reversed(vs[0])))
        bm.faces.new(vs[-1])


def torso_neck(bm, seg=192):
    """one smooth loft: wide thin shoulders sweeping up into a long, slender neck"""
    T = [  # z, rx, ry, cy, n (superellipse exponent)
        (-260, 162, 60, 14, 2.8),
        (-150, 162, 60, 14, 2.8),
        (-112, 160, 58, 14, 2.7),
        (-92, 152, 55, 14, 2.6),
        (-74, 134, 51, 14, 2.4),
        (-56, 108, 47, 13, 2.2),
        (-38, 82, 44, 12, 2.1),
        (-22, 60, 42, 11, 2.0),
        (-8, 50, 43, 10, 2.0),
        (30, 44.5, 41, 8, 2.0),
        (80, 41.5, 39.5, 6, 2.0),
        (130, 40, 38, 7, 2.0),
        (165, 36, 34, 11, 2.0),
    ]
    rows = _smooth_table(T, 120)
    rings = []
    for z, rx, ry, cy, n in rows:
        ring = []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            c, s_ = math.cos(t), math.sin(t)
            ring.append(Vector((rx * math.copysign(abs(c) ** (2 / n), c), cy + ry * math.copysign(abs(s_) ** (2 / n), s_), z)))
        rings.append(ring)
    _grid_surface(bm, rings)


def ear_matrix(sgn, M=HEAD_M):
    return M @ Matrix.Translation((sgn * 62, 14, 2)) @ Matrix.Rotation(sgn * math.radians(-16), 4, 'Z') @ Matrix.Rotation(math.radians(14), 4, 'X')


def head(bm, M, seg=224, nrings=170):
    """A stylised display head: horizontal sections r(phi, u) with soft facial features.
    Head space: face towards -Y, u = -1 (under the chin) .. +1 (crown); half height 104 mm."""
    H = 104.0
    # u, half width, back depth, front depth
    prof = [(-1.0, 4, 4, 10), (-0.95, 18, 10, 30), (-0.9, 24, 16, 40), (-0.82, 34, 26, 50), (-0.64, 40, 42, 62), (-0.45, 50, 58, 66),
            (-0.22, 59, 74, 70), (0.0, 64, 86, 71), (0.22, 67, 94, 72), (0.45, 67, 95, 69), (0.7, 61, 86, 60),
            (0.86, 47, 66, 45), (0.96, 25, 36, 24), (1.0, 4, 5, 4)]
    rows = _smooth_table(prof, nrings)

    def g(x, s):
        return math.exp(-0.5 * (x / s) ** 2)

    rings = []
    for u, rx, ryb, ryf in rows:
        ring = []
        for i in range(seg):
            th = 2 * math.pi * i / seg          # th = 0 -> straight ahead (-Y)
            c, s_ = math.cos(th), math.sin(th)
            ry = ryf if c > 0 else ryb
            # superellipse section: rounder at the back, a little flatter at the face
            n = 2.0 if c <= 0 else 2.3
            x = rx * math.copysign(abs(s_) ** (2 / n), s_)
            y = -ry * math.copysign(abs(c) ** (2 / n), c)
            # facial features, as soft bumps along the outward direction
            phi = math.atan2(s_, c)             # angle from the front
            d = 0.0
            if c > 0:
                # nose: a narrow ridge widening to the tip, a soft sloping underside
                if u >= -0.25:
                    nose_h = max(0.0, (0.08 - u) / 0.33) ** 1.15
                else:
                    nose_h = g(u + 0.25, 0.055)
                d += 12 * nose_h * g(phi, 0.075 + 0.1 * min(nose_h, 1.0))
                d += 2.6 * g(phi, 0.2) * g(u + 0.42, 0.04)        # upper lip
                d += 2.8 * g(phi, 0.19) * g(u + 0.52, 0.045)        # lower lip
                d -= 0.6 * g(phi, 0.16) * g(u + 0.472, 0.016)       # mouth line
                d += 4.5 * g(phi, 0.3) * g(u + 0.74, 0.08)          # chin
                for sgn in (-1, 1):
                    d -= 4.0 * g(phi - sgn * 0.5, 0.18) * g(u - 0.02, 0.075)    # eye sockets
                    d += 3.0 * g(phi - sgn * 0.45, 0.2) * g(u - 0.14, 0.05)    # brow
                    d += 2.5 * g(phi - sgn * 0.8, 0.22) * g(u + 0.12, 0.11)      # cheekbones
            p = Vector((x, y, u * H))
            out = Vector((x, y, 0)).normalized() if (x or y) else Vector((0, -1, 0))
            ring.append(M @ (p + out * d))
        rings.append(ring)
    _grid_surface(bm, rings)
    # ears + lobes
    for sgn in (-1, 1):
        E = ear_matrix(sgn, M)
        _ellipsoid(bm, Vector((sgn * 7, 0, 0)), (6.0, 15, 25), E)
        # helix: a soft rolled rim round the top and back of the ear, fading into the lobe
        rim = []
        for i in range(97):
            a = math.radians(-35 + 212 * i / 96)            # from the front, over the top, down the back
            rim.append((E @ Vector((sgn * 10.5, 13.2 * math.sin(a) + 1.0, 22.5 * math.cos(a) + 1.5)),
                        2.4 * min(1.0, (i / 34) ** 0.7, (96 - i) / 26) + 0.6))
        _tube(bm, rim, seg=24)
        # concha: a shallow inner fold
        _ellipsoid(bm, Vector((sgn * 9.5, -2.0, 3.0)), (2.5, 6.5, 11), E, seg=32)
        _ellipsoid(bm, Vector((sgn * 7.5, 1.5, -22)), (4.6, 7.5, 8), E)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()
    torso_neck(bm)          # only the torso is cut (the boolean must not see the head's overlapping parts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Stage_mannequin")
    bm.to_mesh(me)
    bm.free()
    me_ob = bpy.data.objects.new("Stage_mannequin", me)
    bpy.context.scene.collection.objects.link(me_ob)
    bpy.context.view_layer.objects.active = me_ob
    me_ob.select_set(True)

    # ---- cut: soft V across the chest, flat sides at the shoulders
    prof = []
    for i in range(61):
        x = -260 + 520 * i / 60
        z = -235 + 0.0036 * x * x
        prof.append((x, z))
    cutter = bmesh.new()
    top = [cutter.verts.new((x, y, z)) for y in (-400, 400) for x, z in prof]
    n = len(prof)
    front, back = top[:n], top[n:]
    lowf = [cutter.verts.new((x, -400, -900)) for x, _ in prof]
    lowb = [cutter.verts.new((x, 400, -900)) for x, _ in prof]
    for i in range(n - 1):
        cutter.faces.new((front[i], front[i + 1], back[i + 1], back[i]))       # the cut surface
        cutter.faces.new((lowf[i], lowb[i], lowb[i + 1], lowf[i + 1]))
        cutter.faces.new((front[i], lowf[i], lowf[i + 1], front[i + 1]))
        cutter.faces.new((back[i], back[i + 1], lowb[i + 1], lowb[i]))
    cutter.faces.new((front[0], back[0], lowb[0], lowf[0]))
    cutter.faces.new((front[-1], lowf[-1], lowb[-1], back[-1]))
    bmesh.ops.recalc_face_normals(cutter, faces=cutter.faces[:])
    cme = bpy.data.meshes.new("cutter")
    cutter.to_mesh(cme)
    cutter.free()
    cob = bpy.data.objects.new("cutter", cme)
    bpy.context.scene.collection.objects.link(cob)
    mod = me_ob.modifiers.new("cut", 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.object = cob
    mod.solver = 'EXACT'
    bpy.ops.object.modifier_apply(modifier="cut")
    bpy.data.objects.remove(cob)

    # now add the head and ears
    bm = bmesh.new()
    bm.from_mesh(me_ob.data)
    hb = bmesh.new()
    head(hb, HEAD_M)
    bmesh.ops.recalc_face_normals(hb, faces=hb.faces[:])
    tmp = bpy.data.meshes.new("tmp")
    hb.to_mesh(tmp)
    hb.free()
    bm.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    bm.to_mesh(me_ob.data)
    bm.free()

    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    m = bpy.data.materials.new("Stage_mannequin")
    me_ob.data.materials.append(m)
    print("MANNEQUIN faces", len(me_ob.data.polygons), flush=True)
    return me_ob


def ear_frames():
    """per ear: where an earring's stud sits (on the outer face of the lobe) + outward direction (world)"""
    out = {}
    for s, name in ((-1, "left"), (1, "right")):
        E = ear_matrix(s)
        lobe = E @ Vector((s * 7.5, 1.5, -22))
        outward = (E.to_3x3() @ Vector((s, 0, 0))).normalized()
        stud = lobe + outward * 4.6
        out[name] = dict(stud=list(stud), outward=list(outward))
    return out


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ob = build()
    os.makedirs("blender/out", exist_ok=True)
    os.makedirs("public/models/stage", exist_ok=True)
    with open("blender/out/mannequin.json", "w") as f:
        json.dump(dict(ears=ear_frames()), f, indent=1)
    for path in ("blender/out/mannequin.glb", "public/models/stage/mannequin.glb"):
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format='GLB', export_yup=True,
                                  export_apply=True, export_materials='PLACEHOLDER')
    print("EXPORTED", flush=True)
    if "--preview" in argv:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
        import jewel as J
        J.preview(argv[argv.index("--preview") + 1], argv[argv.index("--view") + 1] if "--view" in argv else "front")
