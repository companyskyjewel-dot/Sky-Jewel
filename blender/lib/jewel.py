"""
Shared building blocks for SJC's photographed pieces (necklaces, earrings, bangles).

Node contract for the website (src/components/three/PieceViewer.tsx):
  Metal                one metal mesh (everything metal, joined)
  Stone_<cut>_###      diamonds; all stones of one cut share ONE unit-width mesh
                       (uniformly scaled per node) -> one instanced ray-traced mesh
  Gem_<colour>_###     coloured stones, same rules (tinted in the viewer)
Units: millimetres. Blender front = -Y (glTF +Z), up = +Z.

Stone local frame (from `frame()`): X along the row, Y across the row, Z = table normal.
A cut's outline is unit WIDTH along x and `ratio` long along y (pear point / marquise
tip at +y), centred on its bounding box, girdle on z = 0.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuts  # noqa: E402
import gems  # noqa: E402

METAL_RGB = {"white": (0.86, 0.87, 0.89), "yellow": (1.0, 0.77, 0.45), "rose": (0.98, 0.68, 0.58),
             "white_frosted": (0.8, 0.81, 0.83)}
TAU = 2 * math.pi
# mesh detail of settings; heavy pieces (hundreds of stones) lower it via set_detail()
DETAIL = dict(tube=10, sphere=14, ring=48)


def set_detail(level):
    DETAIL.update(dict(tube=10, sphere=14, ring=48) if level == "high" else dict(tube=6, sphere=8, ring=24))


# ---------------------------------------------------------------------------
# outlines (unit width, centred)
# ---------------------------------------------------------------------------

def _raw_outline(shape, ratio):
    if shape == "round":
        return lambda t: (0.5 * math.cos(t), 0.5 * math.sin(t))
    if shape == "oval":
        return lambda t: (0.5 * math.cos(t), 0.5 * ratio * math.sin(t))
    if shape == "marquise":
        # two circular arcs meeting in points at +-y
        def mq(t):
            c, s = math.cos(t), math.sin(t)
            # superellipse-ish lens: x = 0.5 cos^1.0, y = r/2 * sin  (pointed ends)
            x = 0.5 * math.copysign(abs(c) ** 1.6, c)
            y = 0.5 * ratio * s
            return x, y
        return mq
    if shape == "pear":
        def pr(t):
            u = (t - math.pi / 2.0) % TAU            # u=0 -> the point (+y)
            x = 0.65 * math.sin(u) * math.sin(u / 2.0) ** 0.85
            y = 0.5 * math.cos(u)
            return x, y
        return pr
    if shape == "cushion":
        e = 2 / 3.4
        return lambda t: (0.5 * math.copysign(abs(math.cos(t)) ** e, math.cos(t)),
                          0.5 * ratio * math.copysign(abs(math.sin(t)) ** e, math.sin(t)))
    if shape == "princess":
        e = 2 / 14.0
        return lambda t: (0.5 * math.copysign(abs(math.cos(t)) ** e, math.cos(t)),
                          0.5 * ratio * math.copysign(abs(math.sin(t)) ** e, math.sin(t)))
    if shape in ("emerald", "baguette", "octagon"):
        poly = step_polygon(ratio, STEP_CORNER[shape])

        def oct_(t):
            d = Vector((math.cos(t), math.sin(t)))
            best = 1e9
            for i in range(len(poly)):
                a, b = poly[i], poly[(i + 1) % len(poly)]
                e_ = b - a
                den = d.x * e_.y - d.y * e_.x
                if abs(den) < 1e-12:
                    continue
                s = (a.x * e_.y - a.y * e_.x) / den
                u = (a.x * d.y - a.y * d.x) / den
                if s > 0 and -1e-9 <= u <= 1 + 1e-9:
                    best = min(best, s)
            return d.x * best, d.y * best
        return oct_
    if shape == "heart":
        # heart, point down (-y), shallow cleft at the top (+y); the cut mesh is its convex hull
        def hrt(t):
            u = t + math.pi / 2                          # u = 0 -> top centre (the cleft)
            x = 16 * math.sin(u) ** 3
            y = 13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)
            return x / 34.0, ratio * y / 34.0
        return hrt
    if shape == "trillion":
        # convex rounded triangle, one point down (-y)
        def tr(t):
            u = t + math.pi / 2
            x = math.cos(u) + 0.16 * math.cos(2 * u)
            y = math.sin(u) - 0.16 * math.sin(2 * u)
            return 0.5 * y, -0.5 * x
        return tr
    raise ValueError(shape)


STEP_CORNER = {"emerald": 0.16, "baguette": 0.0, "octagon": 0.29}


def step_polygon(ratio, corner):
    """girdle of a step cut: rectangle 1 x ratio with cut corners (unit width)"""
    hx, hy, c = 0.5, 0.5 * ratio, corner * 0.5
    if c <= 0:
        return [Vector((hx, hy)), Vector((-hx, hy)), Vector((-hx, -hy)), Vector((hx, -hy))]
    return [Vector((hx, hy - c)), Vector((hx - c, hy)), Vector((-hx + c, hy)), Vector((-hx, hy - c)),
            Vector((-hx, -hy + c)), Vector((-hx + c, -hy)), Vector((hx - c, -hy)), Vector((hx, -hy + c))]


def step_cut(bm, shape, ratio):
    """emerald / baguette step cut, unit width, convex (hull of its step rings)"""
    poly = step_polygon(ratio, STEP_CORNER[shape])
    g = 0.02
    rings = [(1.0, g), (1.0, -g), (0.88, 0.07), (0.76, 0.11), (0.66, 0.13),
             (0.80, -0.16), (0.58, -0.30), (0.34, -0.40)]
    pts = [Vector((q.x * s, q.y * s, z)) for s, z in rings for q in poly]
    k = max(0.0, (ratio - 1.0) * 0.5)
    pts += [Vector((0, k, -0.46)), Vector((0, -k, -0.46))] if k > 0.01 else [Vector((0, 0, -0.46))]
    vs = [bm.verts.new(v) for v in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


class Outline:
    """Sampled, normalised outline: width 1 along x, length `ratio` along y."""

    def __init__(self, shape, ratio=1.0, n=96):
        self.shape, self.ratio = shape, ratio
        fn = _raw_outline(shape, ratio)
        pts = [fn(TAU * i / n) for i in range(n)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        w = max(xs) - min(xs)
        h = max(ys) - min(ys)
        cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
        L = 1.0 if shape == "round" else ratio
        self._fn = lambda t: ((fn(t)[0] - cx) / w, (fn(t)[1] - cy) / h * L)
        self.length = L

    def __call__(self, t):
        return self._fn(t)

    def ring(self, scale, z, n=48, phase=0.0):
        return [Vector((self(phase + TAU * i / n)[0] * scale, self(phase + TAU * i / n)[1] * scale, z)) for i in range(n)]


# ---------------------------------------------------------------------------
# cut meshes (shared per cut) -- convex by construction (convex hull), so the
# viewer's facet ray tracer is exact
# ---------------------------------------------------------------------------

def fancy_brilliant(bm, ol, p=None):
    p = p or dict(table=0.55, crown=0.15, girdle=0.025, pavilion=0.44, star=0.78, lower=0.32)
    g = p["girdle"] / 2
    ch, ph = p["crown"], p["pavilion"]
    pts = []
    N = 8

    def crown_z(sc):
        return g + (ch - g) * (1 - sc) / (1 - p["table"])

    for i in range(N):
        a = TAU * i / N + math.pi / 2
        x, y = ol(a)
        pts.append(Vector((x * p["table"], y * p["table"], ch)))
        x, y = ol(a + math.pi / N)
        pts.append(Vector((x * p["star"], y * p["star"], crown_z(p["star"]))))
        x, y = ol(a)
        pts.append(Vector((x * p["lower"], y * p["lower"], -g - (ph - g) * (1 - p["lower"]))))
    for j in range(40):
        x, y = ol(TAU * j / 40 + math.pi / 2)
        pts.append(Vector((x, y, g)))
        pts.append(Vector((x, y, -g)))
    # culet (a short keel for long stones)
    if ol.length > 1.25:
        k = 0.05 * ol.length
        pts += [Vector((0, k, -ph)), Vector((0, -k, -ph))]
    else:
        pts.append(Vector((0, 0, -ph)))
    vs = [bm.verts.new(v) for v in pts]
    bmesh.ops.convex_hull(bm, input=vs)
    # merge coplanar hull triangles into facets
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])


def make_cut_mesh(name, shape, ratio, material):
    me = bpy.data.meshes.get(name)
    if me:
        return me
    bm = bmesh.new()
    if shape == "round":
        cuts.round_brilliant(bm)
    elif shape in STEP_CORNER:
        step_cut(bm, shape, ratio)
    else:
        fancy_brilliant(bm, Outline(shape, ratio))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    print("CUT", name, "faces", len(me.polygons), flush=True)
    return me


# ---------------------------------------------------------------------------
# frames & curves
# ---------------------------------------------------------------------------

def frame_from(p, xaxis, zaxis):
    z = (zaxis - xaxis * zaxis.dot(xaxis)).normalized()
    x = xaxis.normalized()
    y = z.cross(x).normalized()
    return Matrix(((x.x, y.x, z.x, p.x), (x.y, y.y, z.y, p.y), (x.z, y.z, z.z, p.z), (0, 0, 0, 1)))


def neck_curve(length, rx=60.0, ry=52.0, drop=78.0, spread=0.18, push=0.45, n=4000):
    """Necklace worn on a bust. Returns at(s) -> (point, tangent, w) in Blender space
    (front = -Y). s = arc length from the clasp (back centre); w = 0 back .. 1 front.
    In mannequin mode the curve lies on the SJC display mannequin instead."""
    if USE_MANNEQUIN:
        return mannequin_curve(length)
    def raw(u):
        f = TAU * u
        w = (1 - math.cos(f)) / 2.0
        return Vector((rx * math.sin(f) * (1 + spread * w), ry * math.cos(f) * (1 + push * w), -drop * w ** 1.7)), w

    pts = [raw(i / n)[0] for i in range(n + 1)]
    L = sum((pts[i + 1] - pts[i]).length for i in range(n))
    k = length / L
    pts = [q * k for q in pts]
    acc = [0.0]
    for i in range(n):
        acc.append(acc[-1] + (pts[i + 1] - pts[i]).length)

    def at(s):
        s = s % length
        lo, hi = 0, n
        while hi - lo > 1:
            m = (lo + hi) // 2
            if acc[m] <= s:
                lo = m
            else:
                hi = m
        t = (s - acc[lo]) / max(1e-9, acc[hi] - acc[lo])
        return pts[lo].lerp(pts[hi], t), (pts[hi] - pts[lo]).normalized(), raw((lo + t) / n)[1]
    return at


def neck_frame(p, tan, w, tilt0=8, tilt1=50):
    """X along the chain, Z = table normal (outward, tilting up on the chest)."""
    if USE_MANNEQUIN:
        return frame_from(p, tan, surface().normal(p)[1])
    radial = Vector((p.x, p.y, 0)).normalized()
    a = math.radians(tilt0 + tilt1 * w)
    nrm = radial * math.cos(a) + Vector((0, 0, 1)) * math.sin(a)
    return frame_from(p, tan, nrm)


def down_rot(M):
    """Extra rotation (deg about local Z) that makes a stone's +y point DOWN the chest."""
    return 0.0 if M.col[1].z < 0 else 180.0


# ---------------------------------------------------------------------------
# metal parts (all in a stone's local frame M, W = stone width)
# ---------------------------------------------------------------------------

def _loop_faces(bm, loops, close_ends=False):
    vs = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))
    if close_ends:
        bm.faces.new(vs[0])
        bm.faces.new(list(reversed(vs[-1])))
    return vs


def basket(bm, M, ol, W, depth=0.55, wall=0.055, top=-0.07):
    """Gallery cup under the girdle following the stone's outline (hidden from the front)."""
    n = DETAIL["ring"]
    L = [
        [M @ (v * W) for v in ol.ring(0.93, top, n)],
        [M @ (v * W) for v in ol.ring(0.70, -depth, n)],
        [M @ (v * W) for v in ol.ring(0.70 - 2 * wall, -depth, n)],
        [M @ (v * W) for v in ol.ring(0.93 - 2 * wall, top, n)],
    ]
    L.append(L[0])
    vs = [[bm.verts.new(p) for p in lp] for lp in L[:4]]
    vs.append(vs[0])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))


def prong(bm, M, x, y, W, r=0.06, bead=0.09, depth=0.52, lean=1.04):
    """One claw from under the stone up over the girdle at outline point (x, y) (unit width)."""
    base = Vector((x * 0.78, y * 0.78, -depth)) * W
    knee = Vector((x * lean, y * lean, -0.04)) * W
    tip = Vector((x * 0.92, y * 0.92, 0.09)) * W
    t, sp = DETAIL["tube"], DETAIL["sphere"]
    gems.add_tube(bm, M @ base, M @ knee, r * W, r * 1.08 * W, segments=t)
    gems.add_tube(bm, M @ knee, M @ tip, r * 1.08 * W, r * W, segments=t)
    gems.add_sphere(bm, M @ knee, r * 1.08 * W, seg=t)
    gems.add_sphere(bm, M @ tip, bead * W, seg=sp)


def v_prong(bm, M, x, y, W, r=0.07):
    """V-shaped claw cupping a point (pear tip, marquise ends)."""
    d = Vector((x, y, 0)).normalized()
    side = Vector((-d.y, d.x, 0))
    tipp = Vector((x, y, 0)) * W
    for s in (-1, 1):
        a = tipp - d * 0.10 * W + side * s * 0.10 * W + Vector((0, 0, 0.06 * W))
        b = tipp + d * 0.06 * W + Vector((0, 0, 0.02 * W))
        gems.add_tube(bm, M @ a, M @ b, r * W, r * 0.9 * W, segments=10)
        gems.add_sphere(bm, M @ a, r * 1.05 * W, seg=10)
    gems.add_tube(bm, M @ (tipp + d * 0.06 * W + Vector((0, 0, 0.02 * W))), M @ (tipp * 0.8 + Vector((0, 0, -0.45 * W))), r * 0.9 * W, segments=10)


def claws_for(ol, count=4):
    """Prong positions (unit-width outline points) suited to a cut."""
    s = ol.shape
    if s == "round":
        return [ol(math.pi / 4 + i * math.pi / 2) for i in range(count)] if count == 4 else [ol(math.pi / 2 + i * TAU / count) for i in range(count)]
    if s == "oval":
        return [ol(a) for a in (0.75, math.pi - 0.75, math.pi + 0.75, -0.75)]
    if s == "pear":
        return [ol(math.pi * 1.5 - 0.95), ol(math.pi * 1.5 + 0.95), ol(math.pi * 1.5)]
    if s == "marquise":
        return [ol(0.35), ol(math.pi - 0.35), ol(math.pi + 0.35), ol(-0.35)]
    if s in ("cushion", "princess", "emerald", "baguette", "octagon"):
        a = math.atan2(ol.length, 1.0)          # towards the corners
        return [ol(a), ol(math.pi - a), ol(math.pi + a), ol(-a)]
    if s == "heart":                            # the point + one on each lobe
        return [ol(-math.pi / 2), ol(0.55), ol(math.pi - 0.55)]
    if s == "trillion":
        return [ol(-math.pi / 2), ol(math.pi / 6), ol(5 * math.pi / 6)]
    return []


def v_tips_for(ol):
    if ol.shape == "pear":
        return [ol(math.pi / 2)]
    if ol.shape == "marquise":
        return [ol(math.pi / 2), ol(-math.pi / 2)]
    return []


def setting(bm, M, ol, W, claws=4, bead=0.09):
    basket(bm, M, ol, W)
    for x, y in claws_for(ol, claws):
        prong(bm, M, x, y, W, bead=bead)
    for x, y in v_tips_for(ol):
        v_prong(bm, M, x, y, W)


def bezel(bm, M, ol, W, height=0.16, wall=0.07):
    """Rub-over collar around the girdle (thin rim visible from the front)."""
    rings = [
        [M @ (v * W) for v in ol.ring(1.0 + wall, height * 0.35)],
        [M @ (v * W) for v in ol.ring(1.0 + wall, -0.45)],
        [M @ (v * W) for v in ol.ring(0.75, -0.45)],
        [M @ (v * W) for v in ol.ring(0.97, -0.02)],
        [M @ (v * W) for v in ol.ring(0.985, height * 0.35)],
    ]
    vs = [[bm.verts.new(p) for p in lp] for lp in rings]
    vs.append(vs[0])
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], b[i], b[j], a[j]))


def link(bm, Ma, ea, Mb, eb, r):
    """Hinge under two neighbouring settings. ea/eb = half extents along the row."""
    pa = Ma @ Vector((ea * 0.6, 0, -0.45 * ea * 2 * 0.5))
    pb = Mb @ Vector((-eb * 0.6, 0, -0.45 * eb * 2 * 0.5))
    gems.add_tube(bm, pa, pb, r, segments=10)
    mid = (pa + pb) / 2
    side = (Ma.col[1].xyz + Mb.col[1].xyz).normalized()
    half = r * 1.5          # short cross pin: stays hidden under the stones (no visible bow-tie)
    gems.add_tube(bm, mid - side * half, mid + side * half, r * 1.15, segments=10)


def box_clasp(bm, M, length, d):
    hw, hh = 0.5 * d * 1.02, 0.36 * d
    rings = []
    for i in range(7):
        x = -length / 2 + length * i / 6
        rings.append([M @ (Vector((x, q.x, q.y - 0.30 * d))) for q in _rsq(hw, hh, 32)])
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    for a, b in zip(vs, vs[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])
    gems.add_tube(bm, M @ Vector((-length * 0.3, 0, 0.08 * d)), M @ Vector((length * 0.25, 0, 0.08 * d)), 0.12 * d, segments=10)


def _rsq(hx, hy, seg, n=4.0):
    out = []
    for i in range(seg):
        t = TAU * (i + 0.5) / seg
        c, s = math.cos(t), math.sin(t)
        out.append(Vector((hx * math.copysign(abs(c) ** (2 / n), c), hy * math.copysign(abs(s) ** (2 / n), s))))
    return out


def jump_ring(bm, center, normal, radius, wire, seg=24):
    """A round wire ring (bails, jump rings, hoops). normal = ring axis."""
    n = Vector(normal).normalized()
    a = n.orthogonal().normalized()
    b = n.cross(a)
    path = [Vector(center) + radius * (math.cos(TAU * i / seg) * a + math.sin(TAU * i / seg) * b) for i in range(seg)]
    gems.add_loop_tube(bm, path, wire, segments=8, closed=True)


def chain(bm, at, s0, s1, wire=0.28, link_len=1.6, reach=0.5):
    """Fine cable chain along the neck curve between arc lengths s0..s1 (alternating links).
    The links are spaced so the run is filled exactly (no short gap left at the end), and the end
    links reach `reach` x link_len past s0 / s1 so they hook into the clasp, bail or setting."""
    a, b = s0 - link_len * reach, s1 + link_len * reach
    span = b - a
    if span < link_len:
        return
    n = max(2, math.ceil((span - link_len) / (link_len * 0.78)) + 1)
    step = (span - link_len) / (n - 1)
    for k in range(n):
        s = a + step * k
        p0, tan, _ = at(s)
        p1, _, _ = at(s + link_len)
        c = (p0 + p1) / 2
        axis = (p1 - p0).normalized()
        up = Vector((0, 0, 1))
        side = axis.cross(up).normalized()
        nrm = side if k % 2 else up.cross(axis).cross(axis).normalized()
        ln = (p1 - p0).length
        path = []
        for i in range(16):
            t = TAU * i / 16
            path.append(c + axis * math.cos(t) * ln * 0.62 + nrm.cross(axis).normalized() * math.sin(t) * ln * 0.32)
        gems.add_loop_tube(bm, path, wire, segments=6, closed=True)


# ---------------------------------------------------------------------------
# the builder: collects stones + metal, joins, exports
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


class Piece:
    def __init__(self, metal="white"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.metal = metal
        self.mats = {}
        self.groups = {}          # metal key -> [parts]
        self.cur = metal
        self.mat_gem = material("Diamond", (1, 1, 1), 0.0, 0.0, transmission=1.0, ior=2.42)
        self.mat_col = {}
        self.count = {}
        self.bm = bmesh.new()
        self.ops = 0
        self.bonds = {}          # group -> [(M, W, Outline)] stones soldered to their neighbours

    # -- stones
    def cut(self, shape, ratio=1.0, colour=None):
        key = f"{shape}{'' if shape == 'round' else '%03d' % round(ratio * 100)}"
        if colour:
            mat = self.mat_col.setdefault(colour, material("Gem_" + colour, (0.1, 0.6, 0.3), 0, 0, 1.0, 1.58))
            return make_cut_mesh(f"Gem_{colour}_{key}", shape, ratio, mat), f"Gem_{colour}_{key}"
        return make_cut_mesh(f"Stone_{key}", shape, ratio, self.mat_gem), f"Stone_{key}"

    def stone(self, M, shape, W, ratio=1.0, colour=None, bond=None):
        me, prefix = self.cut(shape, ratio, colour)
        if bond:
            self.bonds.setdefault(bond, []).append((M.copy(), W, Outline(shape, ratio)))
        i = self.count.get(prefix, 0)
        self.count[prefix] = i + 1
        ob = bpy.data.objects.new(f"{prefix}_{i:03d}", me)
        ob.matrix_world = M @ Matrix.Scale(W, 4)
        self.scene.collection.objects.link(ob)
        return Outline(shape, ratio)

    # -- metal: callers draw into self.bm; flush often (small bmeshes stay fast)
    def use_metal(self, key):
        """switch the metal that following parts are drawn in (e.g. a rose-gold bail)"""
        self.flush(force=True)
        self.cur = key

    def flush(self, force=False):
        self.ops += 1
        if not force and self.ops % 6:
            return
        if not self.bm.verts:
            return
        me = bpy.data.meshes.new("part")
        self.bm.to_mesh(me)
        self.bm.free()
        self.bm = bmesh.new()
        ob = bpy.data.objects.new("part", me)
        self.scene.collection.objects.link(ob)
        self.groups.setdefault(self.cur, []).append(ob)

    def solder(self, max_gap=1.6, per_stone=4):
        """Bond every stone of a cluster to its nearest neighbours with short metal bridges
        between their girdles (like a jeweller solders the settings of a bib together)."""
        for group, stones in self.bonds.items():
            cents = [M.col[3].xyz for M, W, ol in stones]
            done = set()

            def girdle_pt(i, target):
                M, W, ol = stones[i]
                d = M.inverted().to_3x3() @ (target - cents[i])
                d.z = 0
                best = max((ol(TAU * k / 64) for k in range(64)), key=lambda q: q[0] * d.x + q[1] * d.y)
                return M @ (Vector((best[0] * 0.97, best[1] * 0.97, -0.10)) * W), W
            for i in range(len(stones)):
                cand = []
                for j in range(len(stones)):
                    if j == i:
                        continue
                    if (cents[j] - cents[i]).length > 3.0 * max(stones[i][1], stones[j][1]) * 1.3:
                        continue
                    pa, Wa = girdle_pt(i, cents[j])
                    pb, Wb = girdle_pt(j, cents[i])
                    gap = (pb - pa).length
                    if gap < max_gap + 0.25 * min(Wa, Wb):
                        cand.append((gap, j, pa, pb, min(Wa, Wb)))
                cand.sort(key=lambda c: c[0])
                for gap, j, pa, pb, w in cand[:per_stone]:
                    key = (min(i, j), max(i, j))
                    if key in done:
                        continue
                    done.add(key)
                    r = 0.17 * w
                    if gap > 0.05:
                        gems.add_tube(self.bm, pa, pb, r, segments=DETAIL["tube"])
                    gems.add_sphere(self.bm, pa, r * 1.25, seg=8)
                    gems.add_sphere(self.bm, pb, r * 1.25, seg=8)
                    if len(done) % 40 == 0:
                        self.flush(force=True)
            print("SOLDER", group, len(stones), "stones", len(done), "bridges", flush=True)
            self.flush(force=True)

    def export(self, out):
        self.flush(force=True)
        self.solder()
        mounts = getattr(self, "mounts", None)
        if mounts:      # earrings: move each side onto its ear
            for parts in self.groups.values():
                for o in parts:
                    for v in o.data.vertices:
                        v.co = mounts[1 if v.co.x > 0 else -1] @ v.co
            for o in self.scene.objects:
                if o.type == 'MESH' and (o.name.startswith("Stone") or o.name.startswith("Gem")):
                    o.matrix_world = mounts[1 if o.matrix_world.translation.x > 0 else -1] @ o.matrix_world
        for key, parts in self.groups.items():
            for o in bpy.context.selected_objects:
                o.select_set(False)
            for o in parts:
                o.select_set(True)
            bpy.context.view_layer.objects.active = parts[0]
            bpy.ops.object.join()
            ob = parts[0]
            # "Metal_<key>": the viewer colours each metal from its name
            ob.name = f"Metal_{key}"
            ob.data.name = ob.name
            ob.data.materials.append(material(ob.name, METAL_RGB[key], 1.0, 0.08))
            for poly in ob.data.polygons:
                poly.use_smooth = True
        out = os.path.abspath(out)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True,
                                  export_yup=True, export_materials='EXPORT')
        print("STONES", self.count, flush=True)
        print("EXPORTED", out, flush=True)


# ---------------------------------------------------------------------------
# stones along any path (hoops, bangles, drops)
# ---------------------------------------------------------------------------

class Path:
    """Arc-length parametrised path. fn(t) -> (point, normal) for t in [0, 1]."""

    def __init__(self, fn, closed=False, n=2000):
        self.fn, self.closed = fn, closed
        self.pts = [fn(i / n)[0] for i in range(n + 1)]
        self.acc = [0.0]
        for i in range(n):
            self.acc.append(self.acc[-1] + (self.pts[i + 1] - self.pts[i]).length)
        self.length = self.acc[-1]
        self.n = n

    def at(self, s):
        if self.closed:
            s %= self.length
        s = max(0.0, min(self.length, s))
        lo, hi = 0, self.n
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.acc[m] <= s:
                lo = m
            else:
                hi = m
        t = (s - self.acc[lo]) / max(1e-9, self.acc[hi] - self.acc[lo])
        u = (lo + t) / self.n
        p = self.pts[lo].lerp(self.pts[hi], t)
        tan = (self.pts[hi] - self.pts[lo]).normalized()
        return p, tan, self.fn(u)[1], u

    def frame(self, s):
        p, tan, nrm, u = self.at(s)
        return frame_from(p, tan, nrm), u


def path_row(P, path, spec, s0, s1, gap=0.06, claws=4, links=True, bead=0.09, fill=True, up_rot=None):
    """Stones in settings along path from arc length s0 to s1. spec(u, k) -> stone dict.
    up_rot(M) -> extra deg so a stone's +y points where you want (default: no change)."""
    placed = []
    s = s0
    k = 0
    while True:
        sp = spec(path.at(s)[3], k)
        e = outline_extent(sp)
        c = s + e
        sp = spec(path.at(c)[3], k)
        e = outline_extent(sp)
        if c + e > s1 + 1e-6:
            break
        placed.append([c, sp, e])
        s = c + e + gap * sp["W"]
        k += 1
    if fill and placed and len(placed) > 1:
        extra = s1 - (placed[-1][0] + placed[-1][2])
        for j, r in enumerate(placed):
            r[0] += extra * j / (len(placed) - 1)
    frames = []
    for c, sp, e in placed:
        F, u = path.frame(c)
        rot = sp.get("rot", 0) + (up_rot(F) if up_rot else 0)
        M = F @ Matrix.Rotation(math.radians(rot), 4, 'Z')
        ol = P.stone(M, sp["shape"], sp["W"], sp.get("ratio", 1.0), sp.get("colour"), sp.get("bond"))
        mount(P, M, ol, sp, claws=claws, bead=bead)
        P.flush()
        frames.append((F, e, sp["W"], c))
    if links:
        pairs = list(zip(frames, frames[1:]))
        if path.closed and frames and abs((s1 - s0) - path.length) < 1e-3:
            pairs.append((frames[-1], frames[0]))
        for (Ma, ea, Wa, _), (Mb, eb, Wb, _) in pairs:
            link(P.bm, Ma, ea, Mb, eb, 0.11 * min(Wa, Wb))
            P.flush()
    return frames


# ---------------------------------------------------------------------------
# a row of settings along a necklace curve
# ---------------------------------------------------------------------------

def outline_extent(sp):
    """half extent along the row (local X) of a stone spec, mm"""
    ol = Outline(sp["shape"], sp.get("ratio", 1.0))
    rot = math.radians(sp.get("rot", 0))
    return 0.5 * sp["W"] * max(abs(ol(TAU * i / 64)[0] * math.cos(rot) - ol(TAU * i / 64)[1] * math.sin(rot)) * 2 for i in range(64))


def row_positions(at, length, spec, gap, start, end):
    """Symmetric placement from the front centre (s = length/2) out to arc length `end`
    from the front on each side, starting `start` mm from the centre (0 = a centre stone).
    spec(w, k) -> stone dict; k = 0 at the centre. Returns [(s, spec, extent)] both sides."""
    half = length / 2.0
    out = []
    o = start
    k = 0
    while True:
        sp = spec(at(half + o)[2], k)
        e = outline_extent(sp)
        c = o + (0 if (k == 0 and start == 0) else e)
        sp = spec(at(half + c)[2], k)
        e = outline_extent(sp)
        if c + e > end:
            break
        out.append([c, sp, e])
        o = c + e + gap * sp["W"]
        k += 1
    if not out:
        return []
    fill = end - (out[-1][0] + out[-1][2])
    n = len(out)
    for j, r in enumerate(out):
        r[0] += fill * (j / max(1, n - 1)) * 0.95
    res = []
    for c, sp, e in out:
        res.append((half + c, sp, e))
        if c > 1e-6:
            res.append((half - c, sp, e))
    res.sort(key=lambda r: r[0])
    return res


def necklace_row(P, at, length, clasp, spec, tilt=(8, 50), claws=4, gap=0.06, start=0.0, end=None,
                 links=True, bead=0.09, lift=0.0):
    """spec(w, k) -> dict(shape, W, ratio=1, rot=0 (deg about Z; 0 = outline +y points DOWN
    the chest), colour=None). Symmetric about the front centre; `end` = mm from the centre."""
    end = (length - clasp) / 2.0 if end is None else end
    placed = row_positions(at, length, spec, gap, start, end)
    frames = []
    for sc, sp, e in placed:
        p, tan, w = at(sc)
        F = neck_frame(p, tan, w, *tilt)
        if USE_MANNEQUIN:
            extra = max(0.0, 0.55 * sp["W"] + 0.3 - surface().clear)
            if extra:
                F = Matrix.Translation(F.col[2].xyz * extra) @ F
        if lift:
            F = Matrix.Translation(F.col[2].xyz * lift * sp["W"]) @ F
        M = F @ Matrix.Rotation(math.radians(sp.get("rot", 0) + down_rot(F)), 4, 'Z')
        ol = P.stone(M, sp["shape"], sp["W"], sp.get("ratio", 1.0), sp.get("colour"), sp.get("bond"))
        mount(P, M, ol, sp, claws=claws, bead=bead)
        P.flush()
        frames.append((F, e, sp["W"], sc))
    if links:
        for (Ma, ea, Wa, sa), (Mb, eb, Wb, sb) in zip(frames, frames[1:]):
            if sb - sa > (ea + eb) * 1.6 + 2.0:     # not neighbours (a gap in the row)
                continue
            link(P.bm, Ma, ea, Mb, eb, 0.11 * min(Wa, Wb))
            P.flush()
    return frames


def clasp_fit(at, length, frames, overlap=0.15):
    """The box clasp that exactly fills the space at the back between the two ends of a stone row
    (frames sorted by s), so it meets the end settings with no gap. -> (frame at its centre, length)"""
    Fa, ea, _, sa = frames[0]
    Fb, eb, _, sb = frames[-1]
    front = (sa - ea) + overlap            # from s = 0 to the first stone's edge
    back = (length - (sb + eb)) + overlap  # from the last stone's edge round to s = length
    c = (front - back) / 2.0
    p, tan, w = at(c % length)
    return neck_frame(p, tan, w), front + back


def close_with_clasp(P, at, length, clasp, frames, d):
    """Box clasp at the back, sized to meet both ends of a row (frames sorted by s) and linked to them."""
    Mc, ln = clasp_fit(at, length, frames)
    box_clasp(P.bm, Mc, ln, d)
    Fa, ea, Wa, _ = frames[0]
    Fb, eb, Wb, _ = frames[-1]
    half = ln / 2 - d * 0.2
    link(P.bm, Mc @ Matrix.Translation((half, 0, 0)), d * 0.4, Fa, ea, 0.11 * min(d, Wa))
    link(P.bm, Fb, eb, Mc @ Matrix.Translation((-half, 0, 0)), d * 0.4, 0.11 * min(d, Wb))
    P.flush(force=True)


# ---------------------------------------------------------------------------
# quick preview (workbench) for checking shapes against the photos
# ---------------------------------------------------------------------------

def preview(path, view="front"):
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x, scene.render.resolution_y = 1100, 900
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.display.shading.show_specular_highlight = True
    pts = []
    if view == "piece":  # the jewellery alone, straight from the front (stage hidden)
        for o in scene.objects:
            if o.name.startswith("Stage"):
                o.hide_render = True
    for o in scene.objects:
        if o.type == 'MESH' and not o.hide_render:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    if "StageRef_mannequin" in scene.objects and view != "piece":      # show the shared mannequin too (framing: the piece)
        bpy.ops.import_scene.gltf(filepath=os.path.join(_OUT, "mannequin.glb"))
        c0 = sum(pts, Vector()) / len(pts)
        span = max(max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3))
        pts += [c0 + Vector((sx, sy, sz)) * span * 0.75 for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    c = (lo + hi) / 2
    size = max(hi - lo)
    cam_d = bpy.data.cameras.new("cam")
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = size * 1.15
    cam_d.clip_start, cam_d.clip_end = 0.1, 1e6
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    if view == "front":
        cam.location = c + Vector((0, -size * 3, size * 0.6))
        cam.rotation_euler = (math.radians(79), 0, 0)
    elif view == "three":  # three-quarter view from the front right
        cam.location = c + Vector((size * 1.6, -size * 2.6, size * 0.5))
        cam.rotation_euler = (math.radians(80), 0, math.radians(31))
    elif view == "piece":
        cam_d.ortho_scale = max(hi.x - lo.x, hi.z - lo.z) * 1.1
        cam.location = c + Vector((0, -size * 4, 0))
        cam.rotation_euler = (math.radians(90), 0, 0)
    elif view == "close":  # the front centre, close up
        front = min((p for p in pts), key=lambda p: p.y)
        cam_d.ortho_scale = 34
        tgt = Vector((0, front.y, front.z + 12))
        cam.location = tgt + Vector((0, -200, 60))
        cam.rotation_euler = (math.radians(73), 0, 0)
    else:  # top
        cam.location = c + Vector((0, 0, size * 3))
        cam.rotation_euler = (0, 0, 0)
    scene.camera = cam
    scene.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", path, flush=True)


# ---------------------------------------------------------------------------
# chest geometry helpers: offsets down the chest, hanging strands
# ---------------------------------------------------------------------------

def down_dir(F):
    """unit vector in the chest surface pointing away from the neck (down)"""
    y = F.col[1].xyz
    return y if y.z < 0 else -y


def offset_curve(at, off_fn, tilt=(8, 50)):
    """a curve `off_fn(w)` mm further down the chest than `at` (for bib rows)"""
    def at2(s):
        p, tan, w = at(s)
        F = neck_frame(p, tan, w, *tilt)
        q = p + down_dir(F) * off_fn(w)
        if USE_MANNEQUIN:   # follow the draped chain (which may hang off the chest), never sink into it
            q = surface().push_out(q, surface().clear)[0]
        return q, tan, w
    return at2


def beads(bm, M, ol, W, count=4, bead=0.11):
    """light setting for tiny stones: a thin collar under the girdle + bead claws"""
    ring = [M @ (v * W) for v in ol.ring(0.9, -0.12, 12)]
    gems.add_loop_tube(bm, ring, 0.07 * W, segments=5, closed=True)
    for x, y in claws_for(ol, count):
        gems.add_sphere(bm, M @ (Vector((x * 0.95, y * 0.95, 0.06)) * W), bead * W, seg=8)


def mount(P, M, ol, sp, claws=4, bead=0.09):
    if sp.get("mount") == "beads":
        beads(P.bm, M, ol, sp["W"], sp.get("claws", claws))
        return
    if sp.get("mount") == "channel":       # held by rails drawn by the caller
        basket(P.bm, M, ol, sp["W"])
        return
    if sp.get("mount") == "pave":          # sunk into a metal surface drawn by the caller
        return
    if sp.get("mount") == "bezel":
        bezel(P.bm, M, ol, sp["W"])
    else:
        setting(P.bm, M, ol, sp["W"], claws=sp.get("claws", claws), bead=bead)


def strand(P, top, down, normal, items, gap=0.35, ring=True, wire=0.2, follow=True):
    """A dangle: stones one under another from `top`, hanging along `down`, facing `normal`.
    items: dicts(shape, W, ratio=1, point="down"|"up"|None (pears), colour=None, mount=None).
    Returns the bottom point."""
    down = down.normalized()
    nrm = (normal - down * normal.dot(down)).normalized()
    side = nrm.cross(down).normalized()
    y = top.copy()
    for i, it in enumerate(items):
        ol = Outline(it["shape"], it.get("ratio", 1.0))
        rot = 0.0
        if it["shape"] in ("pear", "marquise", "oval"):
            rot = 90.0 if it.get("point", "down") == "up" else -90.0
        # extent along the strand
        e = 0.5 * it["W"] * (ol.length if it["shape"] != "round" else 1.0)
        if ring:   # i = 0: the ring that hangs the strand from the piece above
            jump_ring(P.bm, y + down * (gap * 0.5) - nrm * 0.0, side, max(0.35, gap * 0.45), wire)
        c = y + down * (gap + e)
        if USE_MANNEQUIN and follow:
            for _ in range(2):      # walk along the chest: re-aim down the surface
                q, n_s = surface().push_out(c, max(surface().clear, 0.5 * it["W"] + 0.3))
                down = (q - y).normalized()
                nrm = (n_s - down * n_s.dot(down)).normalized()
                c = y + down * (gap + e)
            c = surface().push_out(c, max(surface().clear, 0.5 * it["W"] + 0.3))[0]
            side = nrm.cross(down).normalized()
        F = frame_from(c, down, nrm)
        M = F @ Matrix.Rotation(math.radians(rot), 4, 'Z')
        o = P.stone(M, it["shape"], it["W"], it.get("ratio", 1.0), it.get("colour"))
        mount(P, M, o, it, claws=it.get("claws", 3 if it["shape"] == "pear" else 4))
        y = c + down * e
    P.flush()
    return y


def flat_band(bm, at, s0, s1, width, thick, step=1.0, tilt=(8, 50)):
    """mesh/omega style flat strap following the neck curve between arc lengths s0..s1"""
    rings = []
    s = s0
    while s <= s1 + 1e-6:
        p, tan, w = at(s)
        F = neck_frame(p, tan, w, *tilt)
        y, z = F.col[1].xyz, F.col[2].xyz
        hw, ht = width / 2, thick / 2
        rings.append([p + y * a + z * b for a, b in ((-hw, -ht), (hw, -ht), (hw, ht), (-hw, ht))])
        s += step
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    for a, b in zip(vs, vs[1:]):
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((a[i], b[i], b[j], a[j]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])


# ---------------------------------------------------------------------------
# display stages (exported as Stage_* nodes; the viewer dresses them in navy velvet)
# ---------------------------------------------------------------------------

def _stage_object(name, bm):
    if "stone" in name:      # box-projected UVs (the viewer tiles a concrete texture, 90 mm per tile)
        uv = bm.loops.layers.uv.new()
        bm.normal_update()
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            i, j = [(1, 2), (0, 2), (0, 1)][ax]
            for lp in f.loops:
                lp[uv].uv = (lp.vert.co[i] / 90.0, lp.vert.co[j] / 90.0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    rgb, metal = (0.03, 0.06, 0.16), 0.0
    if "brass" in name:
        rgb, metal = (0.85, 0.66, 0.35), 1.0
    elif "stone" in name:
        rgb = (0.45, 0.44, 0.42)
    elif "wood" in name:
        rgb = (0.42, 0.28, 0.17)
    me.materials.append(material(name, rgb, metal, 1.0 if not metal else 0.3))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _catmull(pts, per=10):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(per):
            t = k / per
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out


def stage_bust(at, L, inset=2.4, cols=160, tilt=(8, 50), drape=16.0):
    """(mannequin mode: the shared SJC mannequin is shown instead - just a marker node)
    A jewellery bust (flat-topped neck, sloping shoulders, chest) built AROUND the
    necklace curve, so the necklace rests exactly on it wherever it lies. `drape` (mm): how far
    the chest stays in the necklace's plane below it (as long as the longest drop)."""
    if USE_MANNEQUIN:
        return marker("StageRef_mannequin", Vector())
    curve = [at(L * i / cols) for i in range(cols)]
    pb = curve[0][0]
    z_back = pb.z
    xmax = max(abs(c[0].x) for c in curve if c[2] < 0.5)
    a_n = 0.80 * xmax
    b_n = 0.86 * a_n
    yc = (pb.y - inset) - b_n                       # neck back touches the clasp point
    z_front = min(c[0].z for c in curve)
    front_y = min(c[0].y for c in curve)
    a_s = max(c[0].x for c in curve) + 48.0         # shoulder ellipse
    b_s = max(80.0, yc - front_y + 26.0)
    z_top, z_bot = z_back + 78.0, z_front - 62.0
    profiles = []
    for C, tan, w in curve:
        F = neck_frame(C, tan, w, *tilt)
        N, D = F.col[2].xyz, down_dir(F)
        Cin = C - N * inset
        ang = math.atan2(Cin.x, Cin.y - yc)
        sx, sy = math.sin(ang), math.cos(ang)
        neck = Vector((a_n * sx, yc + b_n * sy, 0))
        sh = Vector((a_s * sx, yc + b_s * sy, 0))
        P3 = Cin + D * (16.0 + (drape - 16.0) * w ** 1.5)
        z_s = min(P3.z - 12.0, z_back - 52.0)
        pts = [Vector((neck.x, neck.y, z_top)),
               Vector((neck.x, neck.y, max(z_back + 14.0, Cin.z + 22.0))),
               Cin, P3,
               Vector((sh.x, sh.y, z_s)),
               Vector((sh.x * 0.97, yc + (sh.y - yc) * 0.97, (z_s + z_bot) / 2)),
               Vector((sh.x * 0.84, yc + (sh.y - yc) * 0.84, z_bot))]       # tapers in, like a display bust
        profiles.append(_catmull(pts, per=12))
    bm = bmesh.new()
    rows = [[bm.verts.new(p) for p in prof] for prof in profiles]
    n = len(rows[0])
    for i in range(cols):
        a, b = rows[i], rows[(i + 1) % cols]
        for k in range(n - 1):
            bm.faces.new((a[k], b[k], b[k + 1], a[k + 1]))
    bm.faces.new([r[0] for r in rows])                    # flat top of the neck
    bm.faces.new([r[-1] for r in reversed(rows)])         # flat base
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _stage_object("Stage_bust", bm)


def stage_earring_stand(pair=17.0, y=7.0):
    """Velvet Y-shaped earring stand: ear pads behind the studs, arms, stem and base."""
    bm = bmesh.new()
    for s in (-1, 1):
        pad = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=8.5,
                                        matrix=Matrix.Translation((s * pair, y, -1.0)) @ Matrix.Diagonal((1.0, 0.55, 1.15, 1)))
        gems.add_tube(bm, Vector((0, y, -40)), Vector((s * pair, y, -2)), 6.5, 7.5, segments=28)
    gems.add_tube(bm, Vector((0, y, -40)), Vector((0, y, -112)), 6.5, 7.2, segments=28)
    gems.add_sphere(bm, Vector((0, y, -40)), 6.6, seg=28)
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, y, -118)) @ Matrix.Diagonal((44, 36, 12, 1)))
    return _stage_object("Stage_stand", bm)


def stage_roll(T, length=58.0, r=20.0, top_z=28.9):
    """Velvet bangle roll: a cylinder (axis = T's x axis) the bangles hang on, on a cradle."""
    bm = bmesh.new()
    c = T @ Vector((0, 0, top_z - r))
    ax = T.to_3x3() @ Vector((1, 0, 0))
    gems.add_tube(bm, c - ax * length / 2, c + ax * length / 2, r, segments=48)
    base_z = c.z - r - 22.0
    for s in (-1, 1):
        e = c + ax * s * (length / 2 + 6)
        M = Matrix.Translation(((e.x + c.x * 0) , e.y, (e.z + base_z) / 2)) @ T.to_3x3().to_4x4().normalized() @ Matrix.Diagonal((10, r * 1.3, (e.z - base_z), 1))
        bmesh.ops.create_cube(bm, size=1, matrix=M)
    M = Matrix.Translation((c.x, c.y, base_z - 5)) @ T.to_3x3().to_4x4().normalized() @ Matrix.Diagonal((length + 30, 2 * r + 20, 10, 1))
    bmesh.ops.create_cube(bm, size=1, matrix=M)
    return _stage_object("Stage_roll", bm)


# ---------------------------------------------------------------------------
# the SJC display mannequin (blender/gen_mannequin.py): necklaces lie on it, earrings hang
# from its ear lobes. The website shows one shared mannequin GLB; pieces carry a marker.
# ---------------------------------------------------------------------------

USE_MANNEQUIN = False
_OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
_SURF = None


def marker(name, p):
    ob = bpy.data.objects.new(name, None)
    ob.location = p
    bpy.context.scene.collection.objects.link(ob)
    return ob


class Surface:
    """closest point / smooth normal queries on the mannequin (mm, Blender space)"""

    def __init__(self, path, clear=2.4):
        from mathutils.bvhtree import BVHTree
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        new = [o for o in bpy.data.objects if o not in before]
        bm = bmesh.new()
        for o in new:
            if o.type == 'MESH':
                me = o.data.copy()
                me.transform(o.matrix_world)
                bm.from_mesh(me)
                bpy.data.meshes.remove(me)
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-3)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        self.bm, self.bvh, self.clear = bm, BVHTree.FromBMesh(bm), clear

    def normal(self, p):
        from mathutils import interpolate
        loc, _, idx, _ = self.bvh.find_nearest(p)
        f = self.bm.faces[idx]
        ws = interpolate.poly_3d_calc([v.co for v in f.verts], loc)
        n = Vector()
        for v, wt in zip(f.verts, ws):
            n += v.normal * wt
        return loc, n.normalized()

    def snap(self, p, clear=None):
        loc, n = self.normal(p)
        return loc + n * (self.clear if clear is None else clear), n

    def push_out(self, p, clear):
        """at least `clear` mm outside the surface (never pulls a point in)"""
        loc, n = self.normal(p)
        d = (p - loc).dot(n)
        return (p + n * (clear - d) if d < clear else p.copy()), n


def surface():
    global _SURF
    if _SURF is None:
        _SURF = Surface(os.path.join(_OUT, "mannequin.glb"))
    return _SURF


def drape(pts, length, M=180, steps=900, clear=None):
    """Let a closed chain of `length` hang under gravity on the mannequin (position-based dynamics):
    it rests on the neck and shoulders and falls in one smooth curve over the chest, bridging hollows
    instead of hugging them. pts[0] = back centre, pts[len/2] = front centre (both kept on x = 0)."""
    S = surface()
    clear = S.clear if clear is None else clear
    n = len(pts)
    seg = [(pts[(i + 1) % n] - pts[i]).length for i in range(n)]
    tot = sum(seg)
    # resample to M particles by arc length
    P, acc, j = [], 0.0, 0
    for k in range(M):
        target = tot * k / M
        while acc + seg[j] < target:
            acc += seg[j]; j += 1
        t = (target - acc) / max(1e-9, seg[j])
        P.append(pts[j].lerp(pts[(j + 1) % n], t))
    rest = length / M
    dmin = 2 * rest * math.cos(0.5 * rest / MANNEQUIN_BEND_R)
    prev = [q.copy() for q in P]
    g = Vector((0, 0, -0.06))
    for step in range(steps):
        damp = 0.92 if step < steps * 0.7 else 0.7
        for i in range(M):
            v = (P[i] - prev[i]) * damp
            prev[i] = P[i].copy()
            P[i] = P[i] + v + g
        for _ in range(6):
            for i in range(M):                      # inextensible links
                a, b = P[i], P[(i + 1) % M]
                d = b - a; L = d.length
                if L > 1e-9:
                    c = d * (0.5 * (L - rest) / L)
                    P[i] = a + c; P[(i + 1) % M] = b - c
            for i in range(M):                      # bend limit: radius >= MANNEQUIN_BEND_R, no kinks
                a, b = P[i - 1], P[(i + 1) % M]
                d = b - a; L = d.length
                if 1e-9 < L < dmin:
                    c = d * (0.5 * (L - dmin) / L)
                    P[i - 1] = a + c; P[(i + 1) % M] = b - c
                mid = (P[i - 1] + P[(i + 1) % M]) * 0.5
                P[i] = P[i].lerp(mid, MANNEQUIN_STIFF)
            P[0].x = 0.0; P[M // 2].x = 0.0          # clasp and centre on the midline
            for i in range(1, M // 2):               # hang symmetrically (left = mirror of right)
                a, b = P[i], P[M - i]
                ax = (a.x - b.x) * 0.5
                P[i] = Vector((ax, (a.y + b.y) * 0.5, (a.z + b.z) * 0.5))
                P[M - i] = Vector((-ax, P[i].y, P[i].z))
            P = [S.push_out(q, clear)[0] for q in P]
    # back to n points, smoothed
    out = []
    for i in range(n):
        x = i * M / n; a = int(x) % M; t = x - int(x)
        out.append(P[a].lerp(P[(a + 1) % M], t))
    for _ in range(12):
        out = [out[i - 1] * 0.25 + out[i] * 0.5 + out[(i + 1) % n] * 0.25 for i in range(n)]
        out = [S.push_out(q, clear)[0] for q in out]
    return out


MANNEQUIN_STIFF = 0.02    # light smoothing in the drape
MANNEQUIN_BEND_R = 30.0   # tightest bend (mm) the draped chain may take
MANNEQUIN_TAUT = 30       # taut-string relaxation passes
MANNEQUIN_ZB = 24.0      # height (mm) where a necklace crosses the back of the neck


def mannequin_curve(length, zb=None, n=720):
    """A necklace of `length` as it drapes on the mannequin: the section of the neck and
    shoulders by a plane through the back of the neck (height zb), tilted down to the
    front until the section (lifted off the surface by the chain's clearance) is `length` long.
    at(s) -> (point, tangent, w); s from the back centre, going round +x first."""
    zb = MANNEQUIN_ZB if zb is None else zb
    S = surface()
    B = S.bvh.ray_cast(Vector((0, 400, zb)), Vector((0, -1, 0)))[0]
    X = Vector((1, 0, 0))

    def loop(alpha):
        D = Vector((0, -math.cos(alpha), -math.sin(alpha)))
        O = B + D * 40.0
        pts = []
        for i in range(n):
            th = TAU * i / n
            hit = S.bvh.ray_cast(O, (-D) * math.cos(th) + X * math.sin(th))[0]
            pts.append(S.snap(hit)[0])
        for _ in range(6):   # iron out the triangle facets of the surface
            pts = [pts[i - 1] * 0.25 + pts[i] * 0.5 + pts[(i + 1) % n] * 0.25 for i in range(n)]
        pts = [S.snap(q)[0] for q in pts]
        for _ in range(MANNEQUIN_TAUT):   # taut string: smooth, then only push back out (bridges hollows)
            pts = [pts[i - 1] * 0.25 + pts[i] * 0.5 + pts[(i + 1) % n] * 0.25 for i in range(n)]
            pts = [S.push_out(q, 0.0)[0] for q in pts]
        for _ in range(3):
            pts = [pts[i - 1] * 0.25 + pts[i] * 0.5 + pts[(i + 1) % n] * 0.25 for i in range(n)]
        return pts

    def total(pts):
        return sum((pts[(i + 1) % n] - pts[i]).length for i in range(n))
    lo, hi = math.radians(0), math.radians(80)
    for _ in range(22):
        mid = (lo + hi) / 2
        if total(loop(mid)) < length:
            lo = mid
        else:
            hi = mid
    pts = drape(loop((lo + hi) / 2), length)
    pts.append(pts[0])
    k = length / total(pts[:-1])     # tiny residual: scale the arc length, not the shape
    acc = [0.0]
    for i in range(n):
        acc.append(acc[-1] + (pts[i + 1] - pts[i]).length * k)
    print("MANNEQUIN CURVE tilt %.1f deg, front z %.1f" % (math.degrees((lo + hi) / 2), min(q.z for q in pts)), flush=True)

    def at(s):
        s = s % length
        a, b = 0, n
        while b - a > 1:
            m = (a + b) // 2
            if acc[m] <= s:
                a = m
            else:
                b = m
        t = (s - acc[a]) / max(1e-9, acc[b] - acc[a])
        th = TAU * (a + t) / n
        return pts[a].lerp(pts[b], t), (pts[b] - pts[a]).normalized(), (1 - math.cos(th)) / 2
    return at


EAR_DISPLAY = "stand"     # "stand": the two-cone velvet earring stand; "mannequin": hung from its ears


def stage_ears(P, pair, hang="eye"):
    """earrings built as a pair at x = +-pair facing -Y -> shown on their display.
    hang: "eye" (the post threads a small ring at the end of the stand's arm) or
    "hook" (an ear hook rests over the arm)."""
    if EAR_DISPLAY == "stand":
        return stage_earring_cones(P, pair, hang)
    if not USE_MANNEQUIN:
        return stage_earring_stand(pair)
    import json
    with open(os.path.join(_OUT, "mannequin.json")) as f:
        ears = json.load(f)["ears"]
    P.mounts = {}
    for side, name in ((-1, "left"), (1, "right")):
        stud, out = Vector(ears[name]["stud"]), Vector(ears[name]["outward"])
        oh = Vector((out.x, out.y, 0)).normalized()           # hang plumb, face outward
        y = -oh
        z = Vector((0, 0, 1))
        x = y.cross(z)
        F = Matrix((x, y, z)).transposed().to_4x4()
        F.translation = stud + oh * 1.2
        P.mounts[side] = F @ Matrix.Translation((-side * pair, 0, 0))
        if name == "right":       # the ear the camera looks at
            marker("Focus", F.translation + Vector((0, 0, -12)))
            marker("FocusCam", F.translation + Vector((0, 0, -12)) + (oh * 0.75 + Vector((0, -1, 0)) * 0.65).normalized() * 360 + Vector((0, 0, 40)))
    marker("StageRef_mannequin", Vector())


# -- the earring stand: two velvet cones of different heights on an oval velvet base, a slim
#    brass rod rising from each and bending outward into an arm the earring hangs from;
#    the whole stand on a puffy velvet cushion on a concrete block with small wooden feet.

def _lathe(bm, base, prof, seg=192):
    """surface of revolution about the vertical axis through `base`; prof = [(r, z)]"""
    rings = [[base + Vector((r * math.cos(TAU * k / seg), r * math.sin(TAU * k / seg), z)) for k in range(seg)] for r, z in prof]
    vs = [[bm.verts.new(q) for q in ring] for ring in rings]
    for a, b in zip(vs, vs[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(list(reversed(vs[0])))
    bm.faces.new(vs[-1])


def _superellipsoid(bm, c, axes, eh, ev, nu=128, nv=48, dome=0.0):
    """rounded box / pillow: eh, ev = squareness (small = boxy), dome = extra rise of the top centre"""
    def f(w, m):
        return math.copysign(abs(w) ** m, w)
    a, b, h = axes
    rings = []
    for i in range(1, nv):
        v = -math.pi / 2 + math.pi * i / nv
        ring = []
        for k in range(nu):
            u = -math.pi + TAU * k / nu
            x = a * f(math.cos(v), ev) * f(math.cos(u), eh)
            y = b * f(math.cos(v), ev) * f(math.sin(u), eh)
            z = h * f(math.sin(v), ev)
            if dome and z > 0:
                z += dome * max(0.0, 1 - (x / a) ** 2) * max(0.0, 1 - (y / b) ** 2) * (z / h)
            ring.append(c + Vector((x, y, z)))
        rings.append(ring)
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    for r0, r1 in zip(vs, vs[1:]):
        for k in range(nu):
            j = (k + 1) % nu
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    bot = bm.verts.new(c + Vector((0, 0, -h)))
    top = bm.verts.new(c + Vector((0, 0, h + dome)))
    for k in range(nu):
        j = (k + 1) % nu
        bm.faces.new((vs[0][j], vs[0][k], bot))
        bm.faces.new((vs[-1][k], vs[-1][j], top))


def _side_low_z(P, side):
    """lowest point of one earring of the pair (raw build coordinates)"""
    P.flush(force=True)
    low = 0.0
    for parts in P.groups.values():
        for o in parts:
            for v in o.data.vertices:
                if (v.co.x > 0) == (side > 0):
                    low = min(low, v.co.z)
    for o in P.scene.objects:
        if o.type == 'MESH' and (o.name.startswith("Stone") or o.name.startswith("Gem")):
            if (o.matrix_world.translation.x > 0) == (side > 0):
                low = min(low, min((o.matrix_world @ Vector(b)).z for b in o.bound_box))
    return low


def stage_earring_cones(P, pair, hang="eye"):
    yh = 4.0                          # plane of the rods (just behind the earrings)
    arm = 17.0                        # rod -> earring, outward
    cone_x = 10.2
    rise = {-1: 14.0, 1: 0.0}         # the left earring hangs higher, like the display photo
    P.mounts, tops = {}, {}
    for side in (-1, 1):
        xe = side * (cone_x + arm)
        P.mounts[side] = Matrix.Translation((xe - side * pair, 0, rise[side]))
        tops[side] = rise[side] + _side_low_z(P, side) - 10.0
    base_top = min(tops.values()) - 40.0
    velvet, brass = bmesh.new(), bmesh.new()
    for side in (-1, 1):
        xc, xe, zs = side * cone_x, side * (cone_x + arm), rise[side]
        top = tops[side]
        h = top - base_top
        # velvet cone (narrowing upward, softly rounded top edge)
        prof = [(0.0, h), (5.2, h), (6.0, h - 0.3), (6.5, h - 1.0), (6.7, h - 2.0)] + \
               [(6.7 + (9.6 - 6.7) * t, (h - 2.0) * (1 - t)) for t in (0.25, 0.5, 0.75, 1.0)]
        _lathe(velvet, Vector((xc, yh + 2.0, base_top)), prof)
        # brass rod: up from the cone, bend outward, along to the earring
        if hang == "hook":
            za = zs + 3.55               # the hook's apex rests on the arm
            yr = 5.1
        else:
            za = zs + 9.0
            yr = yh
        rb = 3.0
        pts = [Vector((xc, yr, top - 2.0)), Vector((xc, yr, za - rb))]
        for i in range(1, 12):
            a = math.pi / 2 * i / 12
            pts.append(Vector((xc + side * rb * (1 - math.cos(a)), yr, za - rb + rb * math.sin(a))))
        if hang == "hook":
            pts.append(Vector((xe + side * 3.0, yr, za)))
            gems.add_sphere(brass, pts[-1], 0.9, seg=16)
        else:
            pts.append(Vector((xe - side * rb, yr, za)))
            for i in range(1, 12):
                a = math.pi / 2 * i / 12
                pts.append(Vector((xe - side * rb + side * rb * math.sin(a), yr, za - rb + rb * math.cos(a))))
            eye_r, wire = 1.25, 0.42
            pts.append(Vector((xe, yr, zs + eye_r + wire + 0.2)))
            jump_ring(brass, Vector((xe, yr, zs)), Vector((0, 1, 0)), eye_r, wire, seg=32)
        gems.add_loop_tube(brass, pts, 0.62, segments=16, closed=False)
    # oval velvet base under the two cones
    _superellipsoid(velvet, Vector((0, yh + 2.0, base_top - 4.0)), (27.0, 17.0, 4.0), 1.0, 0.35)
    # all velvet: one puffy cushion with corded piping
    cz = base_top - 8.0 - 9.0
    cushion = bmesh.new()
    _superellipsoid(cushion, Vector((0, yh + 2.0, cz)), (62.0, 44.0, 9.0), 0.12, 0.55, dome=1.6)
    cord = []
    for k in range(240):
        u = -math.pi + TAU * k / 240
        x = 62.6 * math.copysign(abs(math.cos(u)) ** 0.12, math.cos(u))
        y = 44.6 * math.copysign(abs(math.sin(u)) ** 0.12, math.sin(u))
        cord.append(Vector((x, yh + 2.0 + y, cz)))
    gems.add_loop_tube(cushion, cord, 1.6, segments=16, closed=True)
    _stage_object("Stage_velvet_stand", velvet)
    _stage_object("Stage_velvet_cushion", cushion)
    _stage_object("Stage_brass_rods", brass)


def stage_pedestal():
    """bangles: the viewer stands them on a tall navy pedestal under a lamp"""
    return marker("StageRef_pedestal", Vector())
