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


def pave_blobs(P, blobs, sw, facing=FRONT, min_dot=0.12, colour=None):
    """metal ellipsoids paved with round stones on the side that faces the viewer"""
    for b in blobs:
        ellipsoid(P.bm, b.c, b.ax, Matrix(b.R).to_4x4())
        P.flush()
    for bi, b in enumerate(blobs):
        a, bb, cc = b.ax
        area = 4 * math.pi * ((a * bb) ** 1.6 + (a * cc) ** 1.6 + (bb * cc) ** 1.6) ** (1 / 1.6) / 3 ** (1 / 1.6)
        N = int(area / (sw * 1.12) ** 2)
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
    pave_blobs(P, [body, head, ear] + legs, 1.15 * s ** 0.5)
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
    tr = J.Path(lambda t: (sm[min(len(sm) - 1, int(t * (len(sm) - 1)))].lerp(sm[min(len(sm) - 1, int(t * (len(sm) - 1)) + 1)], t * (len(sm) - 1) % 1) + Vector((0, -1.1, 0)) * s, FRONT), n=400)
    pave_row(P, tr, 0.9 * s, gap=0.1, taper=lambda u: lerp(1.0, 0.7, u) * s)
    # tusk + tail + ruby eye
    gems.add_tube(P.bm, o + Vector((12.2, -2.8, 9.8)) * s, o + Vector((15.0, -3.0, 9.0)) * s, 0.55 * s, 0.25 * s, segments=10)
    gems.add_tube(P.bm, o + Vector((-9.0, 0, 11.0)) * s, o + Vector((-10.8, -0.4, 6.5)) * s, 0.4 * s, 0.25 * s, segments=8)
    P.flush(force=True)
    eye = o + Vector((11.4, -4.0, 13.8)) * s
    M = J.frame_from(eye, X, Vector((0.35, -1, 0.15)).normalized())
    solitaire(P, M, "round", 1.3 * s, colour="ruby", mount="bezel")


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
    pave_blobs(P, [body, head], 0.95)
    gems.add_tube(P.bm, c + Vector((-7.2, -0.6, 8.8)), c + Vector((-17.0, -0.6, 11.2)), 0.75, 0.18, segments=12)
    P.flush(force=True)
    solitaire(P, J.frame_from(c + Vector((-5.2, -3.2, 8.6)), X, Vector((-0.3, -1, 0.1)).normalized()), "round", 1.1, colour="sapphire", mount="bezel")
    solitaire(P, front(c + Vector((-0.6, -3.3, 0.6)), -28), "emerald", 2.6, 1.7)

    def feather(a, b, w0, w1):
        gems.add_tube(P.bm, a + Vector((0, 0.7, 0)), b + Vector((0, 0.7, 0)), w0 * 0.55, w1 * 0.45, segments=8)
        P.flush()
        path = J.Path(lambda t: (a.lerp(b, t), FRONT), n=200)
        pave_row(P, path, w0, gap=0.12, taper=lambda u: lerp(w0, w1, u))
    sh = c + Vector((2.0, 0, 4.0))
    for k in range(7):                       # upper wing
        a = math.radians(lerp(42, 92, k / 6))
        L = lerp(19, 13, k / 6)
        feather(sh + Vector((k * 0.5, 0, k * 0.3)), sh + Vector((math.cos(a) * L, 0, math.sin(a) * L)), 1.15, 0.75)
    sh2 = c + Vector((3.0, 0.8, 1.0))
    for k in range(6):                       # lower wing, behind
        a = math.radians(lerp(5, 38, k / 5))
        L = lerp(13, 16, k / 5)
        feather(sh2, sh2 + Vector((math.cos(a) * L, 0.5, math.sin(a) * L)), 1.0, 0.7)
    tl = c + Vector((3.2, 0, -7.0))
    for k in range(5):                       # tail
        a = math.radians(lerp(-112, -62, k / 4))
        feather(tl, tl + Vector((math.cos(a) * 9.5, 0, math.sin(a) * 9.5)), 0.95, 0.75)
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
