"""
SJC jewellery geometry library (Blender bmesh).

All units are millimetres. Gems are built with the table facing +Z and the
girdle centred on the origin; pass a 4x4 matrix to place them.
"""
import math
import bmesh
from mathutils import Matrix, Vector

# ---------------------------------------------------------------------------
# Girdle outlines: functions t -> (x, y) for t in [0, 2*pi), unit size.
# ---------------------------------------------------------------------------

def _superellipse(t, a, b, n):
    c, s = math.cos(t), math.sin(t)
    x = a * math.copysign(abs(c) ** (2.0 / n), c)
    y = b * math.copysign(abs(s) ** (2.0 / n), s)
    return x, y


def outline(shape, ratio=None):
    """Return (fn, default_ratio). Size is normalised so the width (x) is 1."""
    if shape == "round":
        return (lambda t: (0.5 * math.cos(t), 0.5 * math.sin(t))), 1.0
    if shape == "oval":
        r = ratio or 1.4
        return (lambda t: (0.5 * math.cos(t), 0.5 * r * math.sin(t))), r
    if shape == "cushion":
        r = ratio or 1.0
        return (lambda t: _superellipse(t, 0.5, 0.5 * r, 3.2)), r
    if shape == "princess":
        r = ratio or 1.0
        return (lambda t: _superellipse(t, 0.5, 0.5 * r, 14.0)), r
    if shape == "pear":
        r = ratio or 1.55
        def pear(t):
            # teardrop with the point towards +y
            u = (t - math.pi / 2.0) % (2 * math.pi)
            x = 0.65 * math.sin(u) * math.sin(u / 2.0)
            y = 0.5 * r * math.cos(u) + 0.08 * r
            return x, y
        return pear, r
    raise ValueError("unknown brilliant shape " + shape)


# ---------------------------------------------------------------------------
# Brilliant cut (round brilliant facet layout mapped onto any convex outline)
# ---------------------------------------------------------------------------

BRILLIANT = dict(table=0.56, crown=0.155, girdle=0.03, pavilion=0.43, star=0.80, lower=0.30)


def add_brilliant(bm, shape="round", width=6.5, ratio=None, matrix=Matrix(), p=BRILLIANT):
    fn, _ = outline(shape, ratio)
    W = width
    g2 = p["girdle"] * W / 2.0
    crown_h = p["crown"] * W
    pav_h = p["pavilion"] * W

    def pt(t, scale, z):
        x, y = fn(t)
        return bm.verts.new(matrix @ Vector((x * W * scale, y * W * scale, z)))

    def crown_z(scale):  # linear crown slope from girdle (scale 1) to table
        f = (1.0 - scale) / (1.0 - p["table"])
        return g2 + (crown_h - g2) * f

    def pav_z(scale):
        return -g2 - (pav_h - g2) * (1.0 - scale)

    N = 8
    a = [i * 2 * math.pi / N for i in range(N)]
    G = [pt(j * 2 * math.pi / 32, 1.0, g2) for j in range(32)]
    B = [pt(j * 2 * math.pi / 32, 1.0, -g2) for j in range(32)]
    T = [pt(a[i], p["table"], crown_h) for i in range(N)]
    S = [pt(a[i] + math.pi / N, p["star"], crown_z(p["star"])) for i in range(N)]
    K = [pt(a[i], p["lower"], pav_z(p["lower"])) for i in range(N)]
    C = bm.verts.new(matrix @ Vector((0.0, 0.0, -pav_h)))

    faces = []
    f = faces.append
    f(T)  # table
    for i in range(N):
        n = (i + 1) % N
        f((T[i], T[n], S[i]))                       # star
        f((T[i], S[i], G[4 * i]))                   # bezel (kite, split)
        f((T[i], G[4 * i], S[i - 1]))
        for k in range(4):                          # upper girdle
            f((S[i], G[(4 * i + k) % 32], G[(4 * i + k + 1) % 32]))
        for k in range(32 // N):                    # girdle band
            j = 4 * i + k
            f((G[j % 32], B[j % 32], B[(j + 1) % 32], G[(j + 1) % 32]))
        # pavilion: lower girdle facets + mains
        f((K[i], B[(4 * i) % 32], B[(4 * i + 1) % 32]))
        f((K[i], B[(4 * i + 1) % 32], B[(4 * i + 2) % 32]))
        f((K[n], B[(4 * i + 2) % 32], B[(4 * i + 3) % 32]))
        f((K[n], B[(4 * i + 3) % 32], B[(4 * i + 4) % 32]))
        f((K[i], B[(4 * i + 2) % 32], K[n]))
        f((C, K[i], K[n]))

    made = []
    for vs in faces:
        try:
            made.append(bm.faces.new(vs))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=made)
    return made


# ---------------------------------------------------------------------------
# Step cut (emerald / asscher)
# ---------------------------------------------------------------------------

def _octagon(w, l, corner):
    hw, hl, c = w / 2.0, l / 2.0, corner
    return [(hw - c, -hl), (hw, -hl + c), (hw, hl - c), (hw - c, hl),
            (-hw + c, hl), (-hw, hl - c), (-hw, -hl + c), (-hw + c, -hl)]


def add_step_cut(bm, width=5.5, ratio=1.4, matrix=Matrix(), corner=0.18):
    W, L = width, width * ratio
    c = corner * W
    g2 = 0.015 * W
    rings = [  # (scale_w, scale_l, z) from table down to the keel
        (0.62, 0.70, 0.14 * W),
        (0.78, 0.83, 0.10 * W),
        (0.90, 0.93, 0.055 * W),
        (1.00, 1.00, g2),
        (1.00, 1.00, -g2),
        (0.80, 0.86, -0.13 * W),
        (0.55, 0.68, -0.27 * W),
        (0.28, 0.50, -0.38 * W),
        (0.04, 0.32, -0.43 * W),
    ]
    loops = []
    for sw, sl, z in rings:
        pts = _octagon(W * sw, L * sl, c * min(sw, sl))
        loops.append([bm.verts.new(matrix @ Vector((x, y, z))) for x, y in pts])
    made = [bm.faces.new(loops[0])]
    for a, b in zip(loops, loops[1:]):
        for i in range(8):
            n = (i + 1) % 8
            made.append(bm.faces.new((a[i], b[i], b[n], a[n])))
    made.append(bm.faces.new(list(reversed(loops[-1]))))
    bmesh.ops.recalc_face_normals(bm, faces=made)
    return made


def add_gem(bm, shape, width, matrix=Matrix(), ratio=None):
    if shape == "emerald":
        return add_step_cut(bm, width, ratio or 1.4, matrix)
    if shape == "asscher":
        return add_step_cut(bm, width, 1.0, matrix, corner=0.22)
    return add_brilliant(bm, shape, width, ratio, matrix)


def gem_outline_points(shape, width, ratio=None, count=4, offset=math.pi / 4):
    """Points on the girdle used to place prongs (x, y) in mm."""
    if shape in ("emerald", "asscher"):
        r = ratio or (1.4 if shape == "emerald" else 1.0)
        W, L = width, width * r
        k = 0.42
        return [(W * k, L * k), (-W * k, L * k), (-W * k, -L * k), (W * k, -L * k)]
    fn, _ = outline(shape, ratio)
    if shape == "pear":
        ts = [math.pi / 2, math.pi * 1.05, math.pi * 1.5, math.pi * 1.95]
    else:
        ts = [offset + i * 2 * math.pi / count for i in range(count)]
    return [(fn(t)[0] * width, fn(t)[1] * width) for t in ts]


def gem_depth(shape, width):
    return (0.43 if shape not in ("emerald", "asscher") else 0.43) * width


def gem_length(shape, width, ratio=None):
    if shape in ("emerald", "asscher"):
        return width * (ratio or (1.4 if shape == "emerald" else 1.0))
    _, r = outline(shape, ratio)
    return width * r


# ---------------------------------------------------------------------------
# Metal primitives
# ---------------------------------------------------------------------------

def add_tube(bm, p0, p1, r0, r1=None, segments=14, matrix=Matrix()):
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    q = d.normalized().to_track_quat('Z', 'Y')
    M = matrix @ Matrix.Translation((p0 + p1) / 2) @ q.to_matrix().to_4x4()
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segments,
                                radius1=r0, radius2=r1 if r1 is not None else r0,
                                depth=L, matrix=M)
    return res["verts"]


def add_sphere(bm, c, r, matrix=Matrix(), seg=16):
    M = matrix @ Matrix.Translation(Vector(c))
    return bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2),
                                     radius=r, matrix=M)["verts"]


def add_loop_tube(bm, path, radius, segments=10, closed=True, matrix=Matrix()):
    """Sweep a circle along a polyline path (list of Vector)."""
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        prev_p = path[i - 1] if (closed or i > 0) else path[i]
        next_p = path[(i + 1) % n] if (closed or i < n - 1) else path[i]
        tangent = (Vector(next_p) - Vector(prev_p)).normalized()
        up = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
        side = tangent.cross(up).normalized()
        up2 = side.cross(tangent).normalized()
        ring = []
        for k in range(segments):
            a = 2 * math.pi * k / segments
            v = Vector(p) + radius * (math.cos(a) * side + math.sin(a) * up2)
            ring.append(bm.verts.new(matrix @ v))
        rings.append(ring)
    count = n if closed else n - 1
    for i in range(count):
        a, b = rings[i], rings[(i + 1) % n]
        for k in range(segments):
            m = (k + 1) % segments
            bm.faces.new((a[k], a[m], b[m], b[k]))
    if not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
