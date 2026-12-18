"""
SJC second shoot (Drive 'Sky Diamond Jewellery (27-11-2026)', DSC08381-DSC08795): 25 pieces.
Registered into gen_pieces.PIECES. Sizes are estimates from the photos + standard sizes.
Earrings: a pair at x = +-PAIR, facing the viewer (front = -Y), hanging down -Z, the ear
post at the origin of each side. Brooches and the ring stand on the pedestal (z = 0).
"""
import math

import bmesh
from mathutils import Matrix, Vector

import gems
import jewel as J

TAU = 2 * math.pi
FRONT = Vector((0, -1, 0))
X = Vector((1, 0, 0))
Z = Vector((0, 0, 1))
PAIR = 17.0
RAINBOW = ["ruby", "orange", "yellow", "green", "teal", "sapphire", "violet", "pink"]


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def front(c, rot=0.0):
    """stone frame at c facing the viewer; local +y = up (rot: degrees, counter-clockwise)"""
    return J.frame_from(c, X, FRONT) @ Matrix.Rotation(math.radians(rot), 4, 'Z')


def solitaire(P, M, shape, W, ratio=1.0, claws=4, colour=None, mount=None, bond=None):
    ol = P.stone(M, shape, W, ratio, colour, bond)
    J.mount(P, M, ol, dict(W=W, mount=mount, claws=claws))
    P.flush()
    return ol


def post(P, c, depth=9.0):
    """ear post behind a stud + butterfly / screw back"""
    gems.add_tube(P.bm, c, c + Vector((0, depth, 0)), 0.42, segments=10)
    gems.add_tube(P.bm, c + Vector((0, depth * 0.55, 0)), c + Vector((0, depth * 0.55 + 1.2, 0)), 2.4, 2.0, segments=20)
    P.flush()


def outline_path(M, ol, W, off, dz=0.0):
    """closed path around a stone's outline (stone frame M), `off` mm outside the girdle"""
    def fn(t):
        a = TAU * t
        x, y = ol(a)
        x1, y1 = ol(a + 1e-3)
        x0, y0 = ol(a - 1e-3)
        n = Vector((y1 - y0, -(x1 - x0)))
        if n.length < 1e-12:
            n = Vector((x, y))
        n.normalize()
        if n.dot(Vector((x, y))) < 0:
            n = -n
        p = Vector((x * W + n.x * off, y * W + n.y * off, dz))
        return M @ p, M.col[2].xyz.normalized()
    return J.Path(fn, closed=True, n=600)


def poly_path(M, pts, closed=True):
    """path through 2D points (stone-frame plane of M)"""
    pts = [Vector((p[0], p[1], 0)) for p in pts]
    segs = list(zip(pts, pts[1:] + ([pts[0]] if closed else [])))
    lens = [(b - a).length for a, b in segs]
    L = sum(lens)

    def fn(t):
        s = t * L
        for i, ((a, b), ln) in enumerate(zip(segs, lens)):
            if s <= ln or i == len(segs) - 1:
                q = a.lerp(b, max(0.0, min(1.0, s / max(ln, 1e-9))))
                return M @ q, M.col[2].xyz.normalized()
            s -= ln
    return J.Path(fn, closed=closed, n=800)


def pave_row(P, path, sw, gap=0.12, s0=0.0, s1=None, colour=None, mount="beads", taper=None):
    s1 = path.length if s1 is None else s1
    spec = (lambda u, k: dict(shape="round", W=sw if taper is None else taper(u), colour=colour, mount=mount))
    return J.path_row(P, path, spec, s0, s1, gap=gap, links=False)


def rim(P, path, r, back=0.0, n=160):
    """metal wire along a path (back: mm behind the stones)"""
    pts = []
    for i in range(n + (0 if path.closed else 1)):
        p, _, nrm, _ = path.at(path.length * i / n)
        pts.append(p - nrm * back)
    gems.add_loop_tube(P.bm, pts, r, segments=8, closed=path.closed)
    P.flush(force=True)


def halo(P, M, ol, W, off, sw, rows=1, gap=0.12, wall=True):
    """pavé halo rows around a stone (stone frame M); returns the outer offset"""
    o = off
    for r in range(rows):
        path = outline_path(M, ol, W, o + sw / 2, dz=-0.05 * sw)
        pave_row(P, path, sw, gap=gap)
        if wall:
            rim(P, outline_path(M, ol, W, o + sw / 2, dz=-0.55 * sw), 0.42 * sw)
        o += sw + 0.15
    return o


def plate(bm, M, ol, W, off, dz0, dz1, n=96):
    """flat metal slab following a stone outline (fills the space under a halo)"""
    def ring(dz):
        out = []
        for i in range(n):
            a = TAU * i / n
            x, y = ol(a)
            r = Vector((x, y))
            k = 1.0 + off / max(1e-6, W * r.length) if r.length > 1e-6 else 1.0
            out.append(bm.verts.new(M @ Vector((x * W * k, y * W * k, dz))))
        return out
    a, b = ring(dz0), ring(dz1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(a)))
    bm.faces.new(b)


def box(bm, M, hx, hy, hz):
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((2 * hx, 2 * hy, 2 * hz, 1.0)))


def ellipsoid(bm, c, ax, R=Matrix(), nu=40, nv=20):
    R3 = R.to_3x3()
    rows = []
    for j in range(1, nv):
        v = math.pi * j / nv
        rows.append([bm.verts.new(c + R3 @ Vector((ax[0] * math.sin(v) * math.cos(TAU * i / nu),
                                                    ax[1] * math.sin(v) * math.sin(TAU * i / nu),
                                                    ax[2] * math.cos(v)))) for i in range(nu)])
    top, bot = bm.verts.new(c + R3 @ Vector((0, 0, ax[2]))), bm.verts.new(c + R3 @ Vector((0, 0, -ax[2])))
    for i in range(nu):
        k = (i + 1) % nu
        bm.faces.new((top, rows[0][i], rows[0][k]))
        bm.faces.new((bot, rows[-1][k], rows[-1][i]))
        for a, b in zip(rows, rows[1:]):
            bm.faces.new((a[i], b[i], b[k], a[k]))


class Blob:
    """an ellipsoid of the sculpture (metal body that gets paved)"""

    def __init__(self, c, ax, R=Matrix()):
        self.c, self.ax, self.R = Vector(c), Vector(ax), R.to_3x3()
        self.Ri = self.R.inverted()

    def inside(self, p, pad=0.0):
        q = self.Ri @ (p - self.c)
        return sum((q[i] / (self.ax[i] + pad)) ** 2 for i in range(3)) < 1.0


def pave_blobs(P, blobs, sw, facing=FRONT, min_dot=0.12, colour=None, pitch=1.12):
    """metal ellipsoids paved with round stones on the side that faces the viewer"""
    for b in blobs:
        ellipsoid(P.bm, b.c, b.ax, Matrix(b.R).to_4x4())
        P.flush()
    for bi, b in enumerate(blobs):
        a, bb, cc = b.ax
        area = 4 * math.pi * ((a * bb) ** 1.6 + (a * cc) ** 1.6 + (bb * cc) ** 1.6) ** (1 / 1.6) / 3 ** (1 / 1.6)
        N = int(area / (sw * pitch) ** 2)
        golden = math.pi * (3 - math.sqrt(5))
        for i in range(N):
            zz = 1 - 2 * (i + 0.5) / N
            r = math.sqrt(1 - zz * zz)
            u = Vector((r * math.cos(golden * i), r * math.sin(golden * i), zz))
            p = b.c + b.R @ Vector((u.x * a, u.y * bb, u.z * cc))
            n = (b.R @ Vector((u.x / a, u.y / bb, u.z / cc))).normalized()
            if n.dot(facing) < min_dot:
                continue
            if any(o.inside(p, 0.15) for j, o in enumerate(blobs) if j != bi):
                continue
            M = J.frame_from(p + n * 0.12 * sw, n.orthogonal(), n)
            P.stone(M, "round", sw, 1.0, colour)
        P.flush(force=True)


def _blob_area(b):
    a, bb, cc = b.ax
    return 4 * math.pi * ((a * bb) ** 1.6 + (a * cc) ** 1.6 + (bb * cc) ** 1.6) ** (1 / 1.6) / 3 ** (1 / 1.6)


def _on_blob(b, q):
    """local vector -> (surface point, outward normal) on ellipsoid b"""
    s = math.sqrt(sum((q[i] / b.ax[i]) ** 2 for i in range(3))) or 1.0
    q = q / s
    n = (b.R @ Vector((q[0] / b.ax[0] ** 2, q[1] / b.ax[1] ** 2, q[2] / b.ax[2] ** 2))).normalized()
    return b.c + b.R @ q, n


def pave_pack(P, blobs, sw, facing=FRONT, min_dot=-0.05, colour=None, keep_out=(), fill=(0.78, 0.6, 0.45, 0.34),
              iters=45, seed=7, metal=True, beads=False):
    """Close-set pavé: metal ellipsoids covered edge to edge with round stones.
    Main stones are relaxed into an even, touching layout on each blob; then smaller stones fill
    every gap left, including the seams where blobs meet. keep_out: (point, radius) to leave clear."""
    import random
    from mathutils.kdtree import KDTree
    rnd = random.Random(seed)
    if metal:
        for b in blobs:
            ellipsoid(P.bm, b.c, b.ax, Matrix(b.R).to_4x4())
            P.flush()
    cell = sw
    grid = {}
    placed = []

    def key(p):
        return (int(math.floor(p.x / cell)), int(math.floor(p.y / cell)), int(math.floor(p.z / cell)))

    def free(p, w, tight=0.96):
        kx, ky, kz = key(p)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    for (q, wq) in grid.get((kx + i, ky + j, kz + k), ()):
                        if (p - q).length < (w + wq) / 2 * tight:
                            return False
        return True

    def ok(p, n, bi, shrink=0.0):
        if n.dot(facing) < min_dot:
            return False
        if any(o.inside(p, -0.02) for j, o in enumerate(blobs) if j != bi):
            return False
        return not any((p - k[0]).length < k[1] - (shrink if len(k) < 3 or k[2] else 0.0) for k in keep_out)

    def put(p, n, w):
        grid.setdefault(key(p), []).append((p, w))
        placed.append((p, n, w))

    def rand_local(b):
        while True:
            u = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
            if u.length > 1e-6:
                u.normalize()
                return Vector((u.x * b.ax[0], u.y * b.ax[1], u.z * b.ax[2]))

    import time
    _t0 = time.time()
    _log = lambda m: print("PACK %.1fs %s" % (time.time() - _t0, m), flush=True)
    order = sorted(range(len(blobs)), key=lambda i: -_blob_area(blobs[i]))
    d = sw
    for bi in order:
        b = blobs[bi]
        N = max(4, int(0.88 * _blob_area(b) / (math.pi * (sw / 2) ** 2)))
        pts = [_on_blob(b, rand_local(b))[0] for _ in range(N)]
        for it in range(iters):
            kd = KDTree(len(pts))
            for i, p in enumerate(pts):
                kd.insert(p, i)
            kd.balance()
            new = []
            for i, p in enumerate(pts):
                push = Vector()
                for (co, j, dist) in kd.find_range(p, d):
                    if j != i and dist > 1e-6:
                        push += (p - co) / dist * (d - dist) * 0.5
                new.append(_on_blob(b, b.Ri @ (p + push - b.c))[0])
            pts = new
        for p in pts:
            p, n = _on_blob(b, b.Ri @ (p - b.c))
            if ok(p, n, bi) and free(p, sw):
                put(p, n, sw)
    _log("main %d" % len(placed))
    # fillers: smaller stones into every gap (also the joints between blobs)
    cands = []
    for bi, b in enumerate(blobs):
        M = int(_blob_area(b) / (0.16 * sw) ** 2)
        for _ in range(M):
            p, n = _on_blob(b, rand_local(b))
            if ok(p, n, bi):
                cands.append((p, n))
    for f in fill:
        w = sw * f
        rnd.shuffle(cands)
        for p, n in cands:
            if free(p, w):
                put(p, n, w)
    for p, n, w in placed:
        M = J.frame_from(p + n * 0.12 * w, n.orthogonal(), n)
        P.stone(M, "round", w, 1.0, colour)
    P.flush(force=True)
    _log("stones %d" % len(placed))
    if beads:
        # tiny metal beads in the gaps: one in every triangle of touching stones
        kd = KDTree(len(placed))
        for i, (p, n, w) in enumerate(placed):
            kd.insert(p, i)
        kd.balance()
        nb = []
        for i, (p, n, w) in enumerate(placed):
            nb.append({j for (co, j, dist) in kd.find_range(p, sw * 1.5)
                       if j != i and dist < (w + placed[j][2]) / 2 * 1.6})
        bead_pts = []
        bgrid = {}
        for i in range(len(placed)):
            for j in nb[i]:
                if j <= i:
                    continue
                for k in nb[i] & nb[j]:
                    if k <= j:
                        continue
                    ps = [placed[x] for x in (i, j, k)]
                    c = sum((q[0] for q in ps), Vector()) / 3
                    gap = min((c - q[0]).length - q[2] / 2 for q in ps)
                    if gap < 0.02:
                        continue
                    if any((c - k[0]).length < k[1] - (0.4 if len(k) < 3 or k[2] else -0.1) for k in keep_out):
                        continue
                    r = max(0.06, min(0.2, gap * 1.05))
                    kk = (int(c.x / 0.2), int(c.y / 0.2), int(c.z / 0.2))
                    if any((c - q).length < 0.1 for a in (-1, 0, 1) for b2 in (-1, 0, 1) for d2 in (-1, 0, 1)
                           for q in bgrid.get((kk[0] + a, kk[1] + b2, kk[2] + d2), ())):
                        continue
                    bgrid.setdefault(kk, []).append(c)
                    nrm = sum((q[1] for q in ps), Vector()).normalized()
                    bead_pts.append((c + nrm * (0.12 * sum(q[2] for q in ps) / 3 + r * 0.5), r))
        _log("beads1 %d" % len(bead_pts))
        for c, r in bead_pts:
            grid.setdefault(key(c), []).append((c, 2 * r))
        # second pass: smaller beads into every spot still open (two-stone gaps, edges)
        n0 = len(bead_pts)
        cb = []
        for bi, b in enumerate(blobs):
            for _ in range(int(_blob_area(b) / (0.14 * sw) ** 2)):
                p, n = _on_blob(b, rand_local(b))
                if ok(p, n, bi, shrink=0.4):
                    cb.append((p, n))
        _log("cb %d" % len(cb))
        for r in (0.17, 0.13, 0.1, 0.075, 0.055):
            _log("pass r=%.3f" % r)
            rnd.shuffle(cb)
            for p, n in cb:
                if free(p, 2 * r, tight=1.0):
                    grid.setdefault(key(p), []).append((p, 2 * r))
                    bead_pts.append((p + n * (r * 0.6 + 0.03), r))
        _log("beads2 %d" % (len(bead_pts) - n0))
        for bi_, (c, r) in enumerate(bead_pts):
            bmesh.ops.create_icosphere(P.bm, subdivisions=1, radius=r, matrix=Matrix.Translation(c))
            if bi_ % 200 == 199:
                P.flush(force=True)
        P.flush(force=True)
        _log("spheres")
        # wire strips: join neighbouring beads along the channels between the stones
        skd = KDTree(len(placed))
        for i, (p, n, w) in enumerate(placed):
            skd.insert(p, i)
        skd.balance()
        bkd = KDTree(len(bead_pts))
        for i, (c, r) in enumerate(bead_pts):
            bkd.insert(c, i)
        bkd.balance()

        def clear(q, rad):
            if any((q - k[0]).length < k[1] + rad for k in keep_out if len(k) > 2 and not k[2]):
                return False
            for (co, j, dist) in skd.find_range(q, sw):
                if dist < placed[j][2] / 2 * 0.92 + rad:
                    return False
            return True
        wires = 0
        deg = [0] * len(bead_pts)
        for i, (c, r) in enumerate(bead_pts):
            for (co, j, dist) in sorted(bkd.find_range(c, sw * 0.95), key=lambda e: e[2]):
                if j <= i or dist < 1e-4 or deg[i] >= 3 or deg[j] >= 3:
                    continue
                rw = min(r, bead_pts[j][1]) * 0.55
                rw = max(0.035, min(0.07, rw))
                if all(clear(c.lerp(co, t), rw * 0.5) for t in (0.25, 0.5, 0.75)):
                    dv = co - c
                    Mw = Matrix.Translation((c + co) / 2) @ dv.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
                    bmesh.ops.create_cone(P.bm, cap_ends=False, cap_tris=False, segments=3, radius1=rw, radius2=rw,
                                          depth=dv.length, matrix=Mw)
                    deg[i] += 1
                    deg[j] += 1
                    wires += 1
                    if wires % 200 == 0:
                        P.flush(force=True)
        P.flush(force=True)
        _log("wires %d" % wires)
        P.flush(force=True)
        print("BEADS", len(bead_pts))
    return len(placed)


def seg_blobs(pts, r0, r1):
    """ellipsoids along a polyline (a paved trunk / feather), radius r0 -> r1"""
    out = []
    n = max(1, len(pts) - 1)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        dvec = b - a
        L = dvec.length
        if L < 1e-6:
            continue
        r = lerp(r0, r1, (i + 0.5) / n)
        R = dvec.normalized().to_track_quat('X', 'Z').to_matrix()
        out.append(Blob((a + b) / 2, Vector((L * 0.8, r, r)), R.to_4x4()))
    return out


class Feather:
    """A flat feather blade in the XZ plane (front = -Y): rounded root, broad body, pointed tip,
    optionally sweeping sideways. Polished raised rim all round, close-set pavé inside."""

    def __init__(self, root, ang, L, W, y, curve=0.0):
        a = math.radians(ang)
        self.d = Vector((math.cos(a), 0, math.sin(a)))
        self.s = Vector((-math.sin(a), 0, math.cos(a)))
        self.root, self.L, self.W, self.y, self.curve = Vector((root.x, 0, root.z)), L, W, y, curve

    def half(self, t):
        rise = math.sqrt(min(1.0, max(t, 0.0) / 0.1)) if t < 0.1 else 1.0
        fall = ((1 - t) / 0.42) ** 0.75 if t > 0.58 else 1.0
        return self.W / 2 * max(0.18 if t <= 0 else 0.0, rise * fall)

    def mid(self, t):
        return self.curve * self.L * t * t

    def at(self, t, v, y=None):
        return self.root + self.d * (t * self.L) + self.s * (self.mid(t) + v) + Vector((0, self.y if y is None else y, 0))

    def covers(self, p, pad=0.0):
        r = Vector((p.x, 0, p.z)) - self.root
        t = r.dot(self.d) / self.L
        if t < 0 or t > 1:
            return False
        return abs(r.dot(self.s) - self.mid(t)) <= self.half(t) + pad


def build_feathers(P, feathers, sw, rim=0.2, thick=0.7, fill=(0.78, 0.62, 0.5, 0.4, 0.32, 0.26), hide=(), seed=11):
    """feathers listed back to front; a stone is skipped when a feather in front (or a hide blob) covers it"""
    import random
    rnd = random.Random(seed)
    TS = 48
    for f in feathers:
        ts = [0.985 * i / TS for i in range(TS + 1)]
        bm = P.bm
        F = [(bm.verts.new(f.at(t, -f.half(t))), bm.verts.new(f.at(t, f.half(t)))) for t in ts]
        B = [(bm.verts.new(f.at(t, -f.half(t), f.y + thick)), bm.verts.new(f.at(t, f.half(t), f.y + thick))) for t in ts]
        for i in range(TS):
            bm.faces.new((F[i][0], F[i][1], F[i + 1][1], F[i + 1][0]))
            bm.faces.new((B[i][0], B[i + 1][0], B[i + 1][1], B[i][1]))
            bm.faces.new((F[i][0], F[i + 1][0], B[i + 1][0], B[i][0]))
            bm.faces.new((F[i][1], B[i][1], B[i + 1][1], F[i + 1][1]))
        bm.faces.new((F[0][0], B[0][0], B[0][1], F[0][1]))
        bm.faces.new((F[-1][0], F[-1][1], B[-1][1], B[-1][0]))
        P.flush()
        te, he = ts[-1], f.half(ts[-1])
        c0 = f.at(te, 0.0, f.y - 0.04)
        cap = [c0 + f.d * (he * math.sin(math.pi * k / 6)) - f.s * (he * math.cos(math.pi * k / 6)) for k in range(1, 6)]
        loop = [f.at(t, -f.half(t), f.y - 0.04) for t in ts] + cap + [f.at(t, f.half(t), f.y - 0.04) for t in reversed(ts)]
        gems.add_loop_tube(P.bm, loop, rim, segments=8, closed=True)
        P.flush(force=True)
    placed = []
    for fi, f in enumerate(feathers):
        front_of = feathers[fi + 1:]
        grid, cell = {}, sw

        def key(t, v):
            return (int(math.floor(t * f.L / cell)), int(math.floor(v / cell)))

        def free(t, v, w):
            kx, ky = key(t, v)
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    for (t2, v2, w2) in grid.get((kx + i, ky + j), ()):
                        if math.hypot((t - t2) * f.L, v - v2) < (w + w2) / 2 * 0.97:
                            return False
            return True

        def inside(t, v, w):
            return 0.0 <= t <= 1.0 and abs(v) <= f.half(t) - rim * 1.05 - w / 2

        def put(t, v, w):
            grid.setdefault(key(t, v), []).append((t, v, w))

        # main stones: rows along the feather, offset every other row (hex), centred across the width
        pitch_u, pitch_v = sw * 1.0, sw * 0.87
        nrow = int(f.W / pitch_v) + 2
        for r in range(-nrow, nrow + 1):
            v = r * pitch_v
            u = (sw / 2 if r % 2 else 0.0)
            while u <= f.L:
                t = u / f.L
                if inside(t, v, sw) and free(t, v, sw):
                    put(t, v, sw)
                u += pitch_u
        # fillers: smaller stones into what is left, out to the rim
        cands = [(rnd.random(), rnd.uniform(-1, 1)) for _ in range(int(f.L * f.W / (0.09 * sw) ** 2))]
        for k in fill:
            w = sw * k
            for t, vv in cands:
                v = vv * f.half(t)
                if inside(t, v, w) and free(t, v, w):
                    put(t, v, w)
        for cellv in grid.values():
            for t, v, w in cellv:
                p = f.at(t, v)
                if any(g.covers(p, 0.1) for g in front_of) or any(h.inside(p + Vector((0, -0.3, 0)), 0.0) for h in hide):
                    continue
                placed.append((p, w))
    for p, w in placed:
        M = J.frame_from(p + FRONT * 0.1 * w, X, FRONT)
        P.stone(M, "round", w, 1.0, None)
    P.flush(force=True)
    return len(placed)


def bead_ring(P, M, ol, W):
    J.beads(P.bm, M, ol, W)


# ---------------------------------------------------------------------------
# earrings
# ---------------------------------------------------------------------------

def emerald_pear_cluster():
    """Yellow gold. Round, two marquises side by side, round, then an emerald pear;
    every stone framed by a fine pavé halo, all on one hidden spine."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        M = front(Vector((x, 0, 0)))
        ol = solitaire(P, M, "round", 5.4, claws=6)
        halo(P, M, ol, 5.4, 0.15, 0.8)
        for s in (-1, 1):
            M = front(Vector((x + s * 1.75, 0, -7.0)), s * 8)
            ol = solitaire(P, M, "marquise", 2.6, 2.2)
            halo(P, M, ol, 2.6, 0.1, 0.62)
        M = front(Vector((x, 0, -14.0)))
        ol = solitaire(P, M, "round", 5.0, claws=6)
        halo(P, M, ol, 5.0, 0.15, 0.8)
        pw, pr = 7.0, 1.4
        c = Vector((x, 0, -14.0 - 3.4 - 0.4 - pw * pr / 2 - 0.9))
        M = front(c)
        ol = solitaire(P, M, "pear", pw, pr, claws=3, colour="emerald")
        halo(P, M, ol, pw, 0.15, 0.85)
        gems.add_tube(P.bm, Vector((x, 1.5, 1.0)), Vector((x, 1.5, c.z)), 0.7, segments=10)
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def twin_solitaire_drop():
    """White gold. Round stud; a polished bar; a three-stone cluster; a swinging round drop."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        solitaire(P, front(Vector((x, 0, 0))), "round", 4.6)
        post(P, Vector((x, 1.5, 0)))
        # the bar: flat, polished, hangs from under the stud
        box(P.bm, Matrix.Translation((x, 0.9, -7.2)), 0.65, 0.35, 4.6)
        z = -12.2
        for dx, dz in ((-1.75, 0.0), (1.75, -0.6), (0.0, -3.3)):
            solitaire(P, front(Vector((x + dx, 0, z + dz - 1.8))), "round", 3.5, bond=f"tw{side}")
        J.jump_ring(P.bm, Vector((x, 0.5, z - 7.2)), X, 0.55, 0.22)
        solitaire(P, front(Vector((x, 0, z - 7.8 - 2.0))), "round", 3.8)
    J.stage_ears(P, PAIR)
    return P


def huggie_path(x, R, a0, a1, dx=0.0, back=0.0):
    """hoop in the YZ plane hanging from the ear post at the origin; a = 0 at the top,
    increasing round the front (-Y) and down"""
    def fn(t):
        a = math.radians(lerp(a0, a1, t))
        rad = Vector((0, -math.sin(a), math.cos(a)))
        return Vector((x + dx, 0, -R)) + rad * (R - back), rad
    return J.Path(fn, closed=False, n=1200)


def rainbow_baguette_huggies():
    """Yellow gold. Baguette sapphires in a rainbow, channel-set round a 17 mm huggie."""
    P = J.Piece("yellow")
    R = 8.6
    for side in (-1, 1):
        x = side * PAIR
        path = huggie_path(x, R, 14, 300)
        n = [0]

        def spec(u, k):
            return dict(shape="baguette", W=1.55, ratio=2.0, colour=RAINBOW[min(7, int(u * 8))], mount="channel")
        J.path_row(P, path, spec, 0, path.length, gap=0.08, links=False)
        for dx in (-1.85, 1.85):
            rim(P, huggie_path(x, R, 8, 306, dx=dx, back=0.25), 0.42, n=120)
        rim(P, huggie_path(x, R - 1.2, 4, 330), 1.1, n=120)
        gems.add_tube(P.bm, Vector((x, 0, 0)), Vector((x, 0, -1.4)), 0.5, segments=10)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def circle(cx, cz, R, a0, a1, normal_fn, y=0.0):
    def fn(t):
        a = math.radians(lerp(a0, a1, t))
        radial = Vector((math.sin(a), 0, math.cos(a)))
        return Vector((cx, y, cz)) + radial * R, normal_fn(radial)
    return J.Path(fn, closed=abs(a1 - a0) >= 360)


def inside_out(metal, R, W):
    P = J.Piece(metal)
    for side in (-1, 1):
        cx, cz = side * PAIR, -R
        core = [Vector((cx, 0.9, cz)) + (R - 0.6) * Vector((math.sin(a), 0, math.cos(a)))
                for a in [math.radians(10 + 340 * i / 160) for i in range(161)]]
        gems.add_loop_tube(P.bm, core, 1.05, segments=12, closed=False)
        P.flush(force=True)
        outer = circle(cx, cz, R + 0.25, 9, 351, lambda r: (r * 0.35 + FRONT).normalized(), y=-0.2)
        J.path_row(P, outer, lambda u, k: dict(shape="round", W=W), 0, outer.length, gap=0.08, links=False)
        inner = circle(cx, cz, R - 1.9, 11, 349, lambda r: (-r + FRONT * 0.35).normalized(), y=1.0)
        J.path_row(P, inner, lambda u, k: dict(shape="round", W=W * 0.95), 0, inner.length, gap=0.08, links=False)
        top = Vector((cx, 0.9, cz + R - 0.6))
        gems.add_tube(P.bm, top + Vector((0, 0, -0.6)), top + Vector((0, 0, 1.2)), 0.9, segments=12)
        gems.add_tube(P.bm, top + Vector((0, 0, 1.0)), top + Vector((0, 9, 1.0)), 0.42, segments=10)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def rose_inside_out_hoops():
    """Rose gold. 28 mm hoops, diamonds on the front face and the inside."""
    return inside_out("rose", 13.0, 1.9)


def yellow_inside_out_hoops():
    """Yellow gold. 34 mm hoops, larger diamonds front and inside."""
    return inside_out("yellow", 16.5, 2.3)


def clover_pave_studs():
    """White gold. Four pear petals (points to the centre) each in a pavé frame, round centre."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        solitaire(P, front(c), "round", 2.2, mount="beads")
        for k in range(4):
            a = math.radians(45 + 90 * k)
            d = Vector((math.cos(a), 0, math.sin(a)))
            M = front(c + d * 3.9, math.degrees(a) + 90)       # pear point (+y) towards the centre
            ol = solitaire(P, M, "pear", 2.9, 1.35, claws=3)
            halo(P, M, ol, 2.9, 0.25, 0.75)
        plate(P.bm, front(c), J.Outline("round"), 4.6, 0.0, -0.8, -1.3)
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def crescent_swirl_studs():
    """Yellow gold. A 6-claw round solitaire cradled by three sweeping crescents of pavé
    (mirrored on the pair)."""
    # Traced from DSC08496/DSC08510 (stone = 5 mm): a comet. A short gold link runs from the
    # stone's lower outer edge to a dense pavé tail; three pavé rows fan out of the tail, the
    # inner one sweeping under the stone and up its inner side to a point, the two lower ones
    # shorter. All rows taper to fine tips and are soldered together with the stone.
    # (u, v) in mm from the stone centre, u towards the tail side (outer side of each ear).
    ROWS = (
        [(-2.9, -3.5), (-1.6, -5.3), (1.1, -5.95), (3.8, -4.8), (5.7, -2.5), (6.4, 0.3), (5.8, 2.2)],
        [(-3.4, -5.0), (-1.9, -6.5), (0.4, -7.05), (3.1, -6.6), (5.9, -5.3)],
        [(-3.2, -6.8), (-1.6, -8.0), (0.6, -8.4), (2.7, -7.85), (4.4, -7.1)],
    )
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        solitaire(P, front(c), "round", 5.0, claws=6)
        post(P, Vector((x, 1.5, 0)))

        def world(u, v, y=0.0):
            return Vector((x - side * u, y, v))    # tail on the outer side of each ear (mirrored)

        for pts in ROWS:
            pts3 = [world(u, v) for u, v in pts]
            path = J.Path(lambda t, pts3=pts3: (catmull(pts3, t), FRONT), n=900)
            sw0, sw1 = 1.15, 0.6
            taper = lambda u: lerp(sw0, sw1, u ** 1.3)
            J.path_row(P, path, lambda u, k: dict(shape="round", W=taper(u), mount="beads"),
                       0, path.length, gap=0.10, links=False)
            # gold gallery right under the row (not beside it), tapering with the stones
            n = 90
            back = [path.at(path.length * i / n)[0] + Vector((0, 0.5, 0)) for i in range(n + 1)]
            sweep(P.bm, back, [0.40 * taper(i / n) for i in range(n + 1)])
            P.flush(force=True)
        # gold link: stone's lower outer girdle -> head of the tail
        a, b = world(-1.7, -1.75, 0.6), world(-2.9, -3.4, 0.5)
        gems.add_tube(P.bm, a, b, 0.55, 0.5, segments=12)
        gems.add_sphere(P.bm, a, 0.6, seg=12)
        gems.add_sphere(P.bm, b, 0.55, seg=12)
        # backing web behind the tail so the three rows read as one wide pavé head
        for (u0, v0), (u1, v1) in (((-2.9, -3.5), (-3.4, -5.0)), ((-3.4, -5.0), (-3.2, -6.8)),
                                   ((-1.6, -5.3), (-1.9, -6.5)), ((-1.9, -6.5), (-1.6, -8.0))):
            gems.add_tube(P.bm, world(u0, v0, 0.55), world(u1, v1, 0.55), 0.38, segments=10)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def catmull(pts, t):
    """Catmull-Rom spline through pts (Vectors) at t in [0, 1]"""
    n = len(pts) - 1
    f = min(t * n, n - 1e-9)
    i = int(f)
    s = f - i
    p0 = pts[max(i - 1, 0)]
    p1, p2 = pts[i], pts[i + 1]
    p3 = pts[min(i + 2, n)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * s * s * s)


def sweep(bm, pts, radii, segments=10):
    """open tube along pts with a radius per point, capped at both ends"""
    rings = []
    n = len(pts)
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        up = Vector((0, 1, 0)) if abs(tan.y) < 0.9 else Vector((1, 0, 0))
        s1 = tan.cross(up).normalized()
        s2 = s1.cross(tan).normalized()
        rings.append([bm.verts.new(p + radii[i] * (math.cos(TAU * k / segments) * s1 + math.sin(TAU * k / segments) * s2))
                      for k in range(segments)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segments):
            m = (k + 1) % segments
            bm.faces.new((a[k], a[m], b[m], b[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def hexagon_halo_studs():
    """Round centre stone in a hexagonal pavé frame (white setting, yellow post)."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        M = front(c)
        solitaire(P, M, "round", 5.4, claws=6)
        for R, sw in ((3.95, 0.8), (4.95, 0.85)):
            hexp = [(R * math.cos(math.radians(60 * k)), R * math.sin(math.radians(60 * k))) for k in range(6)]
            path = poly_path(M, hexp)
            pave_row(P, path, sw, gap=0.15)
        hexo = [(5.6 * math.cos(math.radians(60 * k)), 5.6 * math.sin(math.radians(60 * k))) for k in range(6)]
        rim(P, poly_path(M @ Matrix.Translation((0, 0, -0.35)), hexo), 0.35, n=180)
        plate(P.bm, M, J.Outline("round"), 9.6, 0.0, -0.5, -1.0, n=6)
        P.use_metal("yellow")
        post(P, Vector((x, 1.5, 0)))
        P.use_metal("white")
    J.stage_ears(P, PAIR)
    return P


def baguette_princess_studs():
    """Yellow gold. An emerald-cut baguette above a princess cut, set at a slight angle."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        solitaire(P, front(Vector((x - side * 0.6, 0, 2.4)), side * 12), "emerald", 2.9, 1.5, bond=f"bp{side}")
        solitaire(P, front(Vector((x + side * 0.7, 0, -2.6)), -side * 14), "princess", 3.4, bond=f"bp{side}")
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def flower_cluster_studs():
    """A round centre with eight marquise petals: a little diamond flower."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        solitaire(P, front(c), "round", 2.6, mount="beads", bond=f"fl{side}")
        for k in range(8):
            a = 360 * k / 8
            d = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
            solitaire(P, front(c + d * 2.75, a - 90), "marquise", 1.35, 2.1, mount="beads", bond=f"fl{side}")
        plate(P.bm, front(c), J.Outline("round"), 6.6, 0.0, -0.45, -0.9, n=48)
        P.use_metal("yellow")
        post(P, Vector((x, 1.5, 0)))
        P.use_metal("white")
    J.stage_ears(P, PAIR)
    return P


def stud(shape, W, metal, ratio=1.0, rot=0.0, claws=4):
    def build():
        P = J.Piece(metal)
        for side in (-1, 1):
            x = side * PAIR
            solitaire(P, front(Vector((x, 0, 0)), rot * side), shape, W, ratio, claws=claws)
            post(P, Vector((x, 1.5, 0)))
        J.stage_ears(P, PAIR)
        return P
    return build


def half_bezel_studs():
    """Yellow gold. A round solitaire held between two polished curved walls."""
    P = J.Piece("yellow")
    W = 5.4
    for side in (-1, 1):
        x = side * PAIR
        M = front(Vector((x, 0, 0)))
        ol = P.stone(M, "round", W)
        J.basket(P.bm, M, ol, W)
        for s in (-1, 1):
            # a wall: thin curved plate hugging the girdle, a little taller than the stone
            pts = []
            for i in range(9):
                a = math.radians(lerp(-38, 38, i / 8))
                pts.append(Vector((x + s * (W / 2 + 0.35) * math.cos(a), 0.2, (W / 2 + 0.9) * math.sin(a) * 1.25)))
            for dy in (-0.25, 0.3, 0.85, 1.4):
                gems.add_loop_tube(P.bm, [p + Vector((0, dy, 0)) for p in pts], 0.42, segments=8, closed=False)
            P.flush()
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def bezel_pear_drop():
    """Yellow gold. A claw-set round stud with a bezel-set pear swinging beneath."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        solitaire(P, front(Vector((x, 0, 0))), "round", 4.3)
        post(P, Vector((x, 1.5, 0)))
        J.jump_ring(P.bm, Vector((x, 0.5, -3.0)), X, 0.6, 0.24)
        pw, pr = 5.6, 1.55
        solitaire(P, front(Vector((x, 0, -3.7 - 0.35 - pw * pr / 2))), "pear", pw, pr, mount="bezel")
    J.stage_ears(P, PAIR)
    return P


def trillion_halo_studs():
    """A round centre stone in a rounded-triangle pavé frame, point down."""
    P = J.Piece("white")
    tri = J.Outline("trillion")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        M = front(c)
        solitaire(P, M, "round", 5.0)
        Mt = front(c + Vector((0, 0, -0.35)))
        halo(P, Mt, tri, 9.2, 0.0, 0.85)
        plate(P.bm, Mt, tri, 9.2, 0.0, -0.5, -1.0)
        P.use_metal("yellow")
        post(P, Vector((x, 1.5, 0)))
        P.use_metal("white")
    J.stage_ears(P, PAIR)
    return P


def emerald_halo_studs():
    """White gold. Emerald cut with an open double halo (a dark gap between the frames)."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        M = front(Vector((x, 0, 0)))
        W, r = 4.4, 1.45
        ol = solitaire(P, M, "emerald", W, r)
        o = halo(P, M, ol, W, 0.2, 0.7)
        halo(P, M, ol, W, o + 0.75, 0.75)
        # four short bridges behind the gap, at the middle of each side
        for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0))):
            ext = Vector((W / 2 * d.x, W * r / 2 * d.y, 0))
            gems.add_tube(P.bm, M @ (ext + d * (o - 0.3) + Vector((0, 0, -0.55))), M @ (ext + d * (o + 1.1) + Vector((0, 0, -0.55))), 0.3, segments=8)
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def emerald_illusion_studs():
    """Yellow gold. Three baguettes side by side, framed by two pavé rows so the cluster
    reads as one emerald cut."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        for dx in (-1.25, 0.0, 1.25):
            solitaire(P, front(c + Vector((dx, 0, 0))), "baguette", 1.15, 3.1, mount="channel")
        M = front(c)
        box_ol = J.Outline("emerald", 1.05)
        halo(P, M, box_ol, 3.9, 0.15, 0.7, rows=2)
        plate(P.bm, M, box_ol, 3.9, 1.6, -0.5, -1.0)
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def rainbow_channel_hoops():
    """Yellow gold. Wide half hoops: a channel of rainbow princess sapphires between two
    rows of round diamonds."""
    P = J.Piece("yellow")
    R = 8.0
    for side in (-1, 1):
        x = side * PAIR
        mid = huggie_path(x, R, 18, 205)
        cols = ["ruby", "pink", "violet", "sapphire", "green", "yellow", "orange"]
        J.path_row(P, mid, lambda u, k: dict(shape="princess", W=2.2, colour=cols[min(6, int(u * 7))], mount="channel"),
                   0, mid.length, gap=0.06, links=False)
        for dx in (-2.15, 2.15):
            row = huggie_path(x, R, 16, 207, dx=dx, back=0.15)
            pave_row(P, row, 1.15, gap=0.1)
            rim(P, huggie_path(x, R, 12, 210, dx=dx * 1.38, back=0.3), 0.4, n=100)
        rim(P, huggie_path(x, R - 1.3, 10, 215), 1.4, n=100)
        gems.add_tube(P.bm, Vector((x, 0, 0)), Vector((x, 0, -1.4)), 0.5, segments=10)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def graduated_drop():
    """Yellow gold. Round diamonds falling from large to small, finished with tiny drops."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        top = Vector((x, 0, 2.6))
        items = [dict(shape="round", W=w) for w in (5.6, 5.0, 4.4, 3.8, 3.2, 2.7, 2.1)]
        J.strand(P, top, Vector((side * 0.05, 0, -1)), FRONT, items, gap=0.45, wire=0.22, follow=False)
        post(P, Vector((x, 1.5, 0)))
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


# ---------------------------------------------------------------------------
# brooches (standing on the pedestal, facing the viewer)
# ---------------------------------------------------------------------------

def bamboo(P, x0, x1, y, z, r, node=9.0):
    gems.add_tube(P.bm, Vector((x0, y, z)), Vector((x1, y, z)), r, segments=20)
    x = x0 + node * 0.6
    while x < x1 - 1:
        gems.add_loop_tube(P.bm, [Vector((x, y, z)) + r * 1.08 * Vector((0, math.cos(TAU * i / 24), math.sin(TAU * i / 24))) for i in range(24)],
                           0.45, segments=8, closed=True)
        x += node
    for e in (x0, x1):
        gems.add_sphere(P.bm, Vector((e, y, z)), r, seg=16)
    P.flush(force=True)


def elephant(P, ox, oz, s, trunk_up=False):
    """one pavé elephant facing +x, feet at (ox, oz)"""
    o = Vector((ox, 0, oz))
    Ry = lambda d: Matrix.Rotation(math.radians(d), 4, 'Y')
    body = Blob(o + Vector((0, 0, 9.6)) * s, Vector((9.2, 5.6, 6.4)) * s)
    head = Blob(o + Vector((9.6, -0.6, 12.2)) * s, Vector((4.6, 4.4, 4.9)) * s)
    ear = Blob(o + Vector((7.0, -3.6, 11.6)) * s, Vector((3.6, 1.1, 4.8)) * s, Ry(-10))
    legs = [Blob(o + Vector((lx, ly, 3.8)) * s, Vector((2.0, 2.0, 4.2)) * s) for lx, ly in ((-5.8, -2.2), (5.4, -2.2), (-3.6, 2.4), (6.8, 2.4))]
    P.use_metal("white")
    # trunk: a tapering tube, paved along its front
    if trunk_up:
        pts = [Vector((13.0, -1.2, 13.5)), Vector((15.5, -1.2, 14.0)), Vector((17.0, -1.2, 16.5)), Vector((16.5, -1.2, 18.8))]
    else:
        pts = [Vector((13.2, -1.2, 11.0)), Vector((14.6, -1.2, 7.5)), Vector((14.4, -1.2, 4.6)), Vector((12.9, -1.2, 3.4))]
    pts = [o + p * s for p in pts]
    sm = J._catmull(pts, per=12) if hasattr(J, "_catmull") else pts
    for a, b in zip(sm, sm[1:]):
        k = sm.index(a) / max(1, len(sm) - 1)
        gems.add_tube(P.bm, a, b, lerp(1.6, 0.8, k) * s, lerp(1.6, 0.8, k + 1 / len(sm)) * s, segments=12)
    P.flush(force=True)
    # ruby eye: sits ON the head surface, facing out, with a clear ring round it
    pe, ne = _on_blob(head, head.Ri @ (o + Vector((11.4, -4.0, 13.8)) * s - head.c))
    ew = 1.75 * s
    eye = pe + ne * 0.25 * s
    trunk = seg_blobs(sm[::2] + [sm[-1]], 1.6 * s, 0.85 * s)
    pave_pack(P, [body, head, ear] + legs + trunk, 0.72 * s ** 0.5, beads=True, keep_out=[(pe, ew / 2 + 0.25 * s, False)])
    # tusk + tail + ruby eye
    gems.add_tube(P.bm, o + Vector((12.2, -2.8, 9.8)) * s, o + Vector((15.0, -3.0, 9.0)) * s, 0.55 * s, 0.25 * s, segments=10)
    gems.add_tube(P.bm, o + Vector((-9.0, 0, 11.0)) * s, o + Vector((-10.8, -0.4, 6.5)) * s, 0.4 * s, 0.25 * s, segments=8)
    P.flush(force=True)
    M = J.frame_from(eye, ne.orthogonal(), ne)
    solitaire(P, M, "round", ew, colour="ruby", mount="bezel")


def elephant_trio_brooch():
    """Three pavé elephants (white gold, ruby eyes) walking along a yellow gold bamboo branch."""
    J.set_detail("low")
    P = J.Piece("yellow")
    # two staggered bamboo stalks: the elephants walk on the upper one
    P.use_metal("yellow")
    bamboo(P, -32.0, 30.0, 1.5, 7.0, 2.2)
    bamboo(P, -24.0, 36.0, -2.8, 2.3, 2.2)
    top = 7.0 + 2.0
    elephant(P, -24.0, top, 0.78)
    elephant(P, -1.5, top, 1.0)
    elephant(P, 22.5, top, 0.84, trunk_up=True)
    J.stage_pedestal()
    return P


def hummingbird_brooch():
    """White gold. A pavé hummingbird in flight: emerald-cut body stone, sapphire eye, feathered
    wings and tail, a pear drop held below."""
    J.set_detail("low")
    P = J.Piece("white")
    c = Vector((0, 0, 23.8))
    Ry = lambda d: Matrix.Rotation(math.radians(d), 4, 'Y')
    body = Blob(c, Vector((4.6, 3.0, 8.2)), Ry(-28))
    head = Blob(c + Vector((-4.3, -0.3, 7.6)), Vector((3.3, 3.0, 3.3)))
    gems.add_tube(P.bm, c + Vector((-7.2, -0.6, 8.8)), c + Vector((-17.0, -0.6, 11.2)), 0.75, 0.18, segments=12)
    P.flush(force=True)
    solitaire(P, J.frame_from(c + Vector((-5.2, -3.2, 8.6)), X, Vector((-0.3, -1, 0.1)).normalized()), "round", 1.1, colour="sapphire", mount="bezel")
    solitaire(P, front(c + Vector((-0.6, -3.3, 0.6)), -28), "emerald", 2.6, 1.7)

    # wings and tail: flat feather blades with polished rims, overlapping like the reference
    sh = c + Vector((2.0, 0, 4.0))
    sh2 = c + Vector((3.0, 0, 1.0))
    tl = c + Vector((3.2, 0, -7.0))
    fs = []
    for k in range(5):                       # lower wing, behind everything
        fs.append(Feather(sh2, lerp(2, 32, k / 4), lerp(12.5, 15.5, k / 4), 2.9, 1.9 - 0.2 * k, curve=0.05))
    for k in range(3):                       # lower wing coverts
        fs.append(Feather(sh2 + Vector((-0.4, 0, 0.2)), lerp(8, 28, k / 2), lerp(7.5, 8.5, k / 2), 2.8, 0.7 - 0.2 * k, curve=0.04))
    for k in range(6):                       # upper wing primaries, the higher one in front
        fs.append(Feather(sh + Vector((k * 0.35, 0, k * 0.2)), lerp(38, 86, k / 5), lerp(19.5, 14.0, k / 5), lerp(3.3, 2.9, k / 5),
                          0.5 - 0.22 * k, curve=0.07))
    for k in range(4):                       # upper wing coverts, on top of the primaries
        fs.append(Feather(sh + Vector((-0.6, 0, 0.0)), lerp(46, 84, k / 3), lerp(9.5, 7.5, k / 3), 3.0, -1.0 - 0.2 * k, curve=0.05))
    order = [0, 4, 1, 3, 2]                  # tail: the centre feather in front
    for n, k in enumerate(order):
        a = lerp(-112, -62, k / 4)
        fs.append(Feather(tl, a, lerp(9.5, 10.0, 1 - abs(k - 2) / 2), 2.6, 0.6 - 0.25 * n, curve=0.04 * (k - 2) / 2))
    build_feathers(P, fs, 0.6, hide=[body, head])
    pave_pack(P, [body, head], 0.62, beads=True,
              keep_out=[(c + Vector((-0.6, -3.3, 0.6)) + Vector((0.47, 0, 0.88)) * t, 1.45) for t in (-1.3, -0.45, 0.45, 1.3)]
              + [(c + Vector((-5.2, -3.2, 8.6)), 0.75)])
    # the drop
    end = tl + Vector((math.cos(math.radians(-87)) * 10.5, 0, math.sin(math.radians(-87)) * 10.5))
    J.jump_ring(P.bm, end, X, 0.6, 0.22)
    pw, pr = 3.6, 1.5
    solitaire(P, front(end + Vector((0, 0, -0.7 - pw * pr / 2))), "pear", pw, pr, claws=3)
    # stand it on the pedestal: lowest point -> z = 0
    J.stage_pedestal()
    return P


# ---------------------------------------------------------------------------
# ring (standing on the pedestal, finger axis along X, stone on top)
# ---------------------------------------------------------------------------

def sapphire_halo_ring():
    """White gold. A cushion blue sapphire in a halo of round diamonds on a slim band."""
    P = J.Piece("white")
    R = 9.0                    # inner radius ~ size 13
    cz = R + 0.9 + 0.95
    ring = [Vector((0, math.sin(TAU * i / 128), math.cos(TAU * i / 128))) * (R + 0.9) + Vector((0, 0, cz)) for i in range(128)]
    for dx in (-0.7, 0.7):
        gems.add_loop_tube(P.bm, [p + Vector((dx, 0, 0)) for p in ring], 0.95, segments=14, closed=True)
    P.flush(force=True)
    W, r = 9.0, 1.22
    top = Vector((0, 0, cz + R + 5.4))
    M = J.frame_from(top, Vector((0, 1, 0)), Z)       # long axis along the finger (X)
    ol = solitaire(P, M, "cushion", W, r, colour="sapphire")
    for x, y in J.claws_for(ol, 4):                     # double claws
        J.prong(P.bm, M, x * 0.98 + 0.04, y * 0.98, W)
    o = halo(P, M @ Matrix.Translation((0, 0, -0.9)), ol, W, 0.35, 2.1, gap=0.1)
    # under-gallery (slim) + shoulders
    J.basket(P.bm, M @ Matrix.Translation((0, 0, -0.9)), ol, W + 0.6, depth=0.32, wall=0.03)
    for s in (-1, 1):
        gems.add_tube(P.bm, Vector((0, s * 3.5, cz + R + 0.6)), M @ Vector((s * 3.2, 0, -3.2)), 0.9, 0.7, segments=10)
        gems.add_tube(P.bm, Vector((0, s * 3.5, cz + R + 0.6)), M @ Vector((0, s * 4.0, -3.2)), 0.8, 0.6, segments=10)
    P.flush(force=True)
    J.marker("StageRef_king_895", Vector((0, 0, cz)))     # chess-king stand (inner radius 8.95)
    return P


NEW = {
    "emerald-pear-cluster-earrings": emerald_pear_cluster,
    "twin-solitaire-drop-earrings": twin_solitaire_drop,
    "rainbow-baguette-huggies": rainbow_baguette_huggies,
    "rose-inside-out-hoops": rose_inside_out_hoops,
    "clover-pave-studs": clover_pave_studs,
    "crescent-swirl-studs": crescent_swirl_studs,
    "hexagon-halo-studs": hexagon_halo_studs,
    "baguette-princess-studs": baguette_princess_studs,
    "flower-cluster-studs": flower_cluster_studs,
    "elephant-trio-brooch": elephant_trio_brooch,
    "hummingbird-brooch": hummingbird_brooch,
    "pear-solitaire-studs": stud("pear", 5.0, "yellow", 1.45, claws=3),
    "emerald-cut-solitaire-studs": stud("emerald", 4.0, "yellow", 1.4),
    "marquise-solitaire-studs": stud("marquise", 3.2, "yellow", 2.1, rot=90),
    "round-solitaire-studs-white": stud("round", 5.2, "white"),
    "oval-solitaire-studs": stud("oval", 4.3, "yellow", 1.35, rot=90),
    "half-bezel-solitaire-studs": half_bezel_studs,
    "bezel-pear-drop-earrings": bezel_pear_drop,
    "trillion-halo-studs": trillion_halo_studs,
    "emerald-halo-studs": emerald_halo_studs,
    "emerald-illusion-studs": emerald_illusion_studs,
    "yellow-inside-out-hoops": yellow_inside_out_hoops,
    "rainbow-channel-hoops": rainbow_channel_hoops,
    "graduated-drop-earrings": graduated_drop,
    "sapphire-halo-ring": sapphire_halo_ring,
}
