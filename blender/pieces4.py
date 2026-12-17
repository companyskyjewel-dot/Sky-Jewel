"""
SJC fourth shoot (Drive 'Sky Diamond Monday shoot', DSC08818-DSC09733): 51 pieces --
21 bracelets / bangles, 20 pendants, 10 pairs of earrings. Registered into gen_pieces.PIECES.
Sizes are estimates from the product photos + standard sizes.

Bracelets stand upright on the pedestal (z = 0) like a bangle on its edge, turned to the
camera: the loop lies in the local YZ plane of STAND, its axis is local x.
Pendants hang from the front centre of a fine chain (mannequin).
Earrings: a pair at x = +-PAIR facing the viewer (front = -Y), hanging down -Z.
"""
import math

from mathutils import Matrix, Vector

import gems
import jewel as J
from pieces2 import (FRONT, PAIR, X, box, catmull, front, halo, lerp, outline_path, pave_row, plate, post,
                     rim, solitaire)

TAU = 2 * math.pi
Y = Vector((0, 1, 0))


def catmull_pts(pts, per=10):
    n = (len(pts) - 1) * per
    return [catmull(pts, i / n) for i in range(n + 1)]


# ---------------------------------------------------------------------------
# bracelets & bangles
# ---------------------------------------------------------------------------

def stand(r_out, turn=-32.0):
    return Matrix.Translation((0, 0, r_out)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')


def loop_path(T, R, dx=0.0, a0=180.0, a1=540.0, n=1600):
    """circle of radius R round the bracelet axis (local x of T); a = 0 at the top, a0 = 180:
    starts at the bottom (where the clasp sits). normal = outward."""
    R3 = T.to_3x3()

    def fn(t):
        a = math.radians(lerp(a0, a1, t))
        rad = Vector((0, math.sin(a), math.cos(a)))
        return T @ (rad * R + Vector((dx, 0, 0))), (R3 @ rad).normalized()
    return J.Path(fn, closed=abs(a1 - a0) >= 360 - 1e-6, n=n)


def wire_loop(P, T, R, dx, r, a0=0.0, a1=360.0, n=200):
    closed = abs(a1 - a0) >= 360 - 1e-6
    pts = []
    for i in range(n + (0 if closed else 1)):
        a = math.radians(lerp(a0, a1, i / n))
        pts.append(T @ Vector((dx, math.sin(a) * R, math.cos(a) * R)))
    gems.add_loop_tube(P.bm, pts, r, segments=10, closed=closed)
    P.flush(force=True)


def band(P, T, R_in, width, thick, a0=0.0, a1=360.0, e=3.0, n=240, m=20, dx=0.0):
    """polished band of rounded-rectangle section round the axis (inner radius R_in)"""
    closed = abs(a1 - a0) >= 360 - 1e-6
    bm = P.bm
    rings = []
    for i in range(n + (0 if closed else 1)):
        a = math.radians(lerp(a0, a1, i / n))
        rad = Vector((0, math.sin(a), math.cos(a)))
        ring = []
        for k in range(m):
            b = TAU * k / m
            u = math.copysign(abs(math.cos(b)) ** (2 / e), math.cos(b))
            v = math.copysign(abs(math.sin(b)) ** (2 / e), math.sin(b))
            ring.append(bm.verts.new(T @ (Vector((dx + u * width / 2, 0, 0)) + rad * (R_in + thick / 2 + v * thick / 2))))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for ra, rb in pairs:
        for k in range(m):
            k1 = (k + 1) % m
            bm.faces.new((ra[k], ra[k1], rb[k1], rb[k]))
    if not closed:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    P.flush(force=True)


def clasp(P, path, length, d):
    F, _ = path.frame(0.0)
    J.box_clasp(P.bm, F, length, d)
    P.flush(force=True)


def tennis_line(P, T, R, spec, cl=6.5, dx=0.0, gap=0.08, claws=4, links=True):
    """one line of stones all the way round, leaving `cl` mm at the bottom for the clasp"""
    path = loop_path(T, R, dx)
    fr = J.path_row(P, path, spec, cl / 2, path.length - cl / 2, gap=gap, claws=claws, links=links)
    return path, fr


def tennis(metal, W, R=28.0, cl=7.0, gap=0.08, colour=None):
    def build():
        P = J.Piece(metal)
        T = stand(R + W * 0.5 + 0.4)
        path, _ = tennis_line(P, T, R, lambda u, k: dict(shape="round", W=W, colour=colour), cl, gap=gap)
        clasp(P, path, cl * 0.85, W * 0.95)
        J.stage_pedestal()
        return P
    return build


def double_row(metal, W, R=28.0, cl=7.0):
    def build():
        P = J.Piece(metal)
        T = stand(R + W * 0.5 + 0.4)
        for dx in (-(W / 2 + 0.12), W / 2 + 0.12):
            path, _ = tennis_line(P, T, R, lambda u, k: dict(shape="round", W=W), cl, dx=dx, gap=0.08)
        clasp(P, loop_path(T, R), cl * 0.85, 2 * W + 0.3)
        J.stage_pedestal()
        return P
    return build


def rainbow_emerald_cut_bracelet():
    """Yellow gold. Emerald-cut sapphires through the rainbow, each framed in small diamonds."""
    J.set_detail("low")
    P = J.Piece("yellow")
    R, W, r = 28.0, 3.0, 1.35
    T = stand(R + 3.6)
    path = loop_path(T, R)
    cols = ["sapphire", "violet", "pink", "ruby", "orange", "yellow", "green", "teal"]
    n = int((path.length - 8.0) // (W + 2.45))
    pitch = (path.length - 8.0) / n
    for i in range(n):
        F, u = path.frame(4.0 + pitch * (i + 0.5))
        ol = P.stone(F, "emerald", W, r, cols[min(len(cols) - 1, i * len(cols) // n)])
        J.basket(P.bm, F, ol, W)
        halo(P, F @ Matrix.Translation((0, 0, -0.15)), ol, W, 0.12, 0.85, gap=0.15, wall=False)
        plate(P.bm, F, ol, W, 1.15, -0.55, -1.15, n=48)
        P.flush()
    clasp(P, path, 6.5, W + 1.8)
    J.stage_pedestal()
    return P


def scatter_cut_bracelet():
    """Yellow gold. Pears, marquises and rounds at playful alternating angles."""
    P = J.Piece("yellow")
    R = 28.0
    T = stand(R + 2.4)

    def spec(u, k):
        s = -1 if (k // 3) % 2 else 1
        if k % 3 == 0:
            return dict(shape="pear", W=3.2, ratio=1.4, rot=s * 65, claws=3)
        if k % 3 == 1:
            return dict(shape="marquise", W=2.3, ratio=2.1, rot=-s * 55)
        return dict(shape="round", W=2.9)
    path, _ = tennis_line(P, T, R, spec, 7.0, gap=0.12)
    clasp(P, path, 6.0, 2.6)
    J.stage_pedestal()
    return P


def rainbow_tennis_bracelet():
    """Yellow gold. Round sapphires fading through the rainbow between two rails of tiny diamonds."""
    J.set_detail("low")
    P = J.Piece("yellow")
    R, W, w = 28.0, 3.0, 1.1
    T = stand(R + 2.4)
    cols = ["yellow", "green", "teal", "sapphire", "violet", "pink", "ruby", "orange"]
    path, _ = tennis_line(P, T, R, lambda u, k: dict(shape="round", W=W, colour=cols[min(7, int(u * 8))]), 7.0)
    for dx in (-(W / 2 + w / 2 + 0.2), W / 2 + w / 2 + 0.2):
        p2 = loop_path(T, R - 0.2, dx)
        pave_row(P, p2, w, gap=0.1, s0=4.0, s1=p2.length - 4.0)
        wire_loop(P, T, R - 0.85, dx, 0.35, 188, 532)
    clasp(P, path, 6.0, W + 2 * w + 0.6)
    J.stage_pedestal()
    return P


def illusion_tennis_bracelet():
    """Yellow gold links; each round diamond in a white gold illusion plate (looks larger)."""
    P = J.Piece("yellow")
    R, W = 28.0, 2.1
    T = stand(R + 2.2)
    path = loop_path(T, R)
    fr = J.path_row(P, path, lambda u, k: dict(shape="round", W=W * 1.75), 3.5, path.length - 3.5, gap=0.05)
    P.use_metal("white")
    for F, e, _, c in fr:
        ol = P.stone(F, "round", W)
        J.setting(P.bm, F, ol, W, claws=4)
        disc = J.Outline("round")
        plate(P.bm, F, disc, W, W * 0.35, -0.08, -0.45, n=40)
        P.flush()
    P.use_metal("yellow")
    clasp(P, path, 5.5, 3.0)
    J.stage_pedestal()
    return P


def pink_baguette_cluster_bracelet_v():
    """White gold. Long pink step-cut sapphires alternating with round diamond clusters."""
    J.set_detail("low")
    P = J.Piece("white")
    R = 28.5
    T = stand(R + 3.6)
    path = loop_path(T, R)
    n = int((path.length - 8.0) // 8.6) // 2 * 2
    step = (path.length - 8.0) / n
    disc = J.Outline("round")
    prev = None
    for i in range(n):
        c = 4.0 + step * (i + 0.5)
        F, _ = path.frame(c)
        if i % 2 == 0:
            M = F @ Matrix.Rotation(math.radians(90), 4, 'Z')
            solitaire(P, M, "emerald", 4.4, 2.0, colour="pink")
        else:
            plate(P.bm, F, disc, 6.2, 0.0, -0.7, -1.3, n=48)
            solitaire(P, F @ Matrix.Translation((0, 0, 0.05)), "round", 2.3, mount="beads")
            for j in range(7):
                a = TAU * j / 7
                solitaire(P, F @ Matrix.Translation((math.cos(a) * 2.2, math.sin(a) * 2.2, -0.1)), "round", 1.7, mount="beads")
        if prev is not None:      # hinge link to the previous station
            a_ = prev @ Vector((step * 0.42, 0, -0.9))
            b_ = F @ Vector((-step * 0.42, 0, -0.9))
            gems.add_tube(P.bm, a_, b_, 0.55, segments=10)
            P.flush()
        prev = F
    clasp(P, path, 6.5, 3.8)
    J.stage_pedestal()
    return P


def baguette_round_tennis():
    """White gold. Round brilliants alternating with baguettes set crosswise."""
    P = J.Piece("white")
    R = 28.0
    T = stand(R + 2.6)

    def spec(u, k):
        if k % 2:
            return dict(shape="baguette", W=2.0, ratio=1.9)
        return dict(shape="round", W=3.7)
    path, _ = tennis_line(P, T, R, spec, 7.0, gap=0.1)
    clasp(P, path, 6.0, 3.4)
    J.stage_pedestal()
    return P


def bezel_station_link_bracelet():
    """White gold. Flat square polished links; every other one with a bezel-set round diamond."""
    P = J.Piece("white")
    R, s = 28.5, 5.6
    T = stand(R + 1.6)
    path = loop_path(T, R)
    n = int((path.length - 2.0) // (s + 0.35))
    pitch = path.length / n
    for i in range(n):
        F, _ = path.frame(pitch * (i + 0.5))
        box(P.bm, F @ Matrix.Translation((0, 0, -0.75)), s / 2, s / 2, 0.75)
        if i % 2 == 1:
            solitaire(P, F @ Matrix.Translation((0, 0, 0.35)), "round", 3.0, mount="bezel")
        P.flush()
    J.stage_pedestal()
    return P


def marquise_garland_bracelet():
    """White gold. Two rows of marquise, pear and round diamonds woven like a garland."""
    J.set_detail("low")
    P = J.Piece("white")
    R = 28.5
    T = stand(R + 3.2)
    for row, dx in enumerate((-3.0, 3.0)):
        def spec(u, k, row=row):
            s = 1 if (k + row) % 2 else -1
            m = (k + row) % 3
            if m == 0:
                return dict(shape="marquise", W=2.2, ratio=2.2, rot=s * 40)
            if m == 1:
                return dict(shape="pear", W=2.8, ratio=1.35, rot=s * 30 + (180 if row else 0), claws=3)
            return dict(shape="round", W=2.9)
        path, _ = tennis_line(P, T, R, spec, 8.0, dx=dx, gap=0.12)
    clasp(P, loop_path(T, R), 7.0, 6.0)
    J.stage_pedestal()
    return P


# -- rigid bangles ----------------------------------------------------------

def hinge(P, T, R, w, a=180.0):
    """a small hinge barrel across the band (at angle a)"""
    ar = math.radians(a)
    c = T @ (Vector((0, math.sin(ar), math.cos(ar))) * (R + 0.6))
    ax = T.to_3x3() @ Vector((1, 0, 0))
    gems.add_tube(P.bm, c - ax * (w / 2 + 0.2), c + ax * (w / 2 + 0.2), 1.25, segments=14)
    P.flush(force=True)


def row_on_band(P, T, R, W, a0, a1, dx=0.0, gap=0.08, mount=None, claws=4, colour=None):
    path = loop_path(T, R, dx, a0, a1)
    return J.path_row(P, path, lambda u, k: dict(shape="round", W=W, mount=mount, colour=colour), 0, path.length,
                      gap=gap, claws=claws, links=False)


def flexible_tennis_bangle():
    """Yellow gold. A single row of round diamonds in square settings all the way round."""
    P = J.Piece("yellow")
    R, W = 29.0, 2.7
    T = stand(R + 2.4)
    path = loop_path(T, R, a0=0, a1=360)
    J.path_row(P, path, lambda u, k: dict(shape="round", W=W), 0, path.length, gap=0.07)
    band(P, T, R - 2.2, 2.6, 1.0)
    J.stage_pedestal()
    return P


def pave_bar_bangle():
    """Yellow gold. Wide polished oval bangle; a pavé bar across the front, gold end caps, hinge."""
    J.set_detail("low")
    P = J.Piece("yellow")
    R, w, t = 29.5, 7.0, 2.4
    T = stand(R + t + 0.4)
    band(P, T, R, w, t)
    hinge(P, T, R + t, w)
    # pavé bar: 4 rows of small rounds over the front (a = -30..30 deg round the top)
    for dx in (-2.4, -0.8, 0.8, 2.4):
        row_on_band(P, T, R + t + 0.35, 1.45, -28, 28, dx=dx, gap=0.1, mount="beads")
    for a in (-31.5, 31.5):      # end caps: two small baguettes each, set upright
        ar = math.radians(a)
        rad = Vector((0, math.sin(ar), math.cos(ar)))
        tan = Vector((0, math.cos(ar), -math.sin(ar)))
        for dx in (-1.6, 1.6):
            p = T @ (rad * (R + t + 0.4) + Vector((dx, 0, 0)))
            M = J.frame_from(p, T.to_3x3() @ tan, T.to_3x3() @ rad)
            solitaire(P, M, "baguette", 1.1, 2.4, mount="channel")
    J.stage_pedestal()
    return P


def slim_tennis_bangle(metal, a_span=110.0, W=2.1):
    def build():
        P = J.Piece(metal)
        R = 29.0
        T = stand(R + 2.0 + W / 2)
        band(P, T, R, 2.4, 1.8)
        row_on_band(P, T, R + 1.8 + W * 0.25, W, -a_span, a_span, gap=0.08)
        hinge(P, T, R + 1.8, 2.4)
        J.stage_pedestal()
        return P
    return build


def wave_cluster_bangle():
    """Yellow gold twin-wire bangle; a wave of graduated round diamonds in white settings."""
    P = J.Piece("yellow")
    R = 29.0
    T = stand(R + 3.0)
    for dx in (-0.9, 0.9):
        wire_loop(P, T, R + 0.8, dx, 0.8)
    hinge(P, T, R + 1.6, 3.2)
    P.use_metal("white")
    n = 9
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(lerp(-34, 34, u))
        Wd = lerp(2.6, 4.4, 1 - abs(u - 0.5) * 2) if i != n // 2 else 4.8
        dx = 2.6 * math.sin(u * TAU * 1.0)
        rad = Vector((0, math.sin(a), math.cos(a)))
        tan = Vector((0, math.cos(a), -math.sin(a)))
        p = T @ (rad * (R + 1.6 + Wd * 0.45) + Vector((dx, 0, 0)))
        M = J.frame_from(p, T.to_3x3() @ tan, T.to_3x3() @ rad)
        solitaire(P, M, "round", Wd)
    J.stage_pedestal()
    return P


def t_bar_diamond_bangle():
    """Yellow gold. Two rows of round diamonds along one half, closing with a polished T-bar."""
    P = J.Piece("yellow")
    R, w, t = 29.0, 5.6, 2.0
    T = stand(R + t + 1.6)
    band(P, T, R, w, t)
    for dx in (-1.3, 1.3):
        row_on_band(P, T, R + t + 0.5, 2.3, -95, 70, dx=dx, gap=0.08)
    ar = math.radians(80)
    rad = Vector((0, math.sin(ar), math.cos(ar)))
    tan = Vector((0, math.cos(ar), -math.sin(ar)))
    M = J.frame_from(T @ (rad * (R + t + 1.4)), T.to_3x3() @ tan, T.to_3x3() @ rad)
    box(P.bm, M, 2.4, 6.5, 2.4)
    P.flush(force=True)
    J.stage_pedestal()
    return P


def crown_set_bangle():
    """Yellow gold. Round diamonds in raised pointed crown settings all round the outer edge."""
    P = J.Piece("yellow")
    R, W = 29.5, 2.7
    T = stand(R + 2.6 + W)
    band(P, T, R, 2.2, 1.6)
    path = loop_path(T, R + 1.6 + W * 0.55, a0=0, a1=360)
    J.path_row(P, path, lambda u, k: dict(shape="round", W=W, claws=6), 0, path.length, gap=0.1, links=False, bead=0.13)
    J.stage_pedestal()
    return P


def channel_eternity_bangle():
    """Yellow gold. Round diamonds channel-set all the way round between two polished rails."""
    P = J.Piece("yellow")
    R, W = 29.5, 2.8
    T = stand(R + 2.0)
    path = loop_path(T, R + 0.5, a0=0, a1=360)
    J.path_row(P, path, lambda u, k: dict(shape="round", W=W, mount="channel"), 0, path.length, gap=0.05, links=False)
    for dx in (-(W / 2 + 0.35), W / 2 + 0.35):
        band(P, T, R - 1.0, 0.7, 2.6, e=2.4, dx=dx)
    band(P, T, R - 1.0, W + 1.4, 0.7)
    J.stage_pedestal()
    return P


# ---------------------------------------------------------------------------
# pendants
# ---------------------------------------------------------------------------

def pendant(chain_metal, h, depth=2.5, L=450.0, cl=7.0, bail_len=2.4):
    """chain + a frame Mc for a pendant body `h` mm tall hanging from the front centre.
    Mc: origin at the pendant's centre, x right, y up, z out of the chest. Returns P, Mc, at, L, top."""
    P = J.Piece(chain_metal)
    at = J.neck_curve(L)
    s = L / 2
    p, tan, w = at(s)
    F = J.neck_frame(p, tan, w)
    down = J.down_dir(F)
    nrm = F.col[2].xyz
    J.chain(P.bm, at, cl / 2, s - 1.0, wire=0.22, link_len=1.45)
    P.flush(force=True)
    J.chain(P.bm, at, s + 1.0, L - cl / 2, wire=0.22, link_len=1.45)
    P.flush(force=True)
    p0, t0, w0 = at(0.0)
    J.box_clasp(P.bm, J.neck_frame(p0, t0, w0), cl * 0.8, 1.6)
    P.flush(force=True)
    c = p + down * (bail_len + h / 2)
    if J.USE_MANNEQUIN:
        c, n_s = J.surface().push_out(c, depth)
        down = (c - p).normalized()
        nrm = (n_s - down * n_s.dot(down)).normalized()
        c = p + down * (bail_len + h / 2)
        c = J.surface().push_out(c, depth)[0]
    else:
        nrm = (nrm - down * nrm.dot(down)).normalized()
    x = (-down).cross(nrm).normalized()
    Mc = J.frame_from(c, x, nrm)
    return P, Mc, at, L, p


def at_(Mc, x, y, z=0.0, rot=0.0):
    return Mc @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z')


def bail(P, Mc, top_y, chain_pt, w=1.6, length=None, pave=0, metal=None):
    """a bail from the top of the pendant (local y = top_y) up to the chain"""
    if metal:
        P.use_metal(metal)
    a = Mc @ Vector((0, top_y, -0.6))
    b = chain_pt
    ln = (b - a).length if length is None else length
    gems.add_tube(P.bm, a, b, w / 2, segments=14)
    # the loop the chain runs through
    J.jump_ring(P.bm, b, Mc.col[0].xyz, 1.3, 0.38)
    if pave:
        d = (b - a).normalized()
        for i in range(pave):
            q = a + d * (ln * (i + 0.7) / (pave + 0.4))
            M = J.frame_from(q + Mc.col[2].xyz * (w * 0.45), Mc.col[0].xyz, Mc.col[2].xyz)
            solitaire(P, M, "round", w * 0.62, mount="beads")
    P.flush(force=True)


def finish(P, at, L, drape=16.0):
    J.stage_bust(at, L, drape=drape)
    return P


def graduated_bar_pendant():
    """Rose gold chain; a slim vertical drop of round diamonds, small at the top, larger at the tip."""
    h = 18.0
    P, Mc, at, L, top = pendant("rose", h)
    P.use_metal("white")
    path = J.Path(lambda t: (Mc @ Vector((0, h / 2 - h * t, 0)), Mc.col[2].xyz), n=200)
    J.path_row(P, path, lambda u, k: dict(shape="round", W=lerp(1.9, 3.8, u ** 1.2)), 0, path.length, gap=0.04)
    bail(P, Mc, h / 2 + 0.6, top, w=1.2, metal="rose")
    return finish(P, at, L)


def open_circle_cluster_pendant():
    """White gold. An open circle of baguette, marquise and round diamonds set at angles."""
    R = 6.2
    P, Mc, at, L, top = pendant("white", 2 * R + 3)
    path = J.Path(lambda t: (Mc @ Vector((R * math.sin(TAU * t), R * math.cos(TAU * t), 0)), Mc.col[2].xyz), closed=True)

    def spec(u, k):
        m = k % 4
        r = (k * 47) % 120 - 60
        if m == 0:
            return dict(shape="baguette", W=1.3, ratio=2.6, rot=r)
        if m == 1:
            return dict(shape="round", W=2.0)
        if m == 2:
            return dict(shape="marquise", W=1.5, ratio=2.3, rot=r)
        return dict(shape="round", W=1.5)
    J.path_row(P, path, spec, 0, path.length, gap=0.1, links=False, claws=4)
    rim(P, J.Path(lambda t: (Mc @ Vector((R * math.sin(TAU * t), R * math.cos(TAU * t), -0.9)), Mc.col[2].xyz), closed=True), 0.4)
    bail(P, Mc, R + 1.0, top, w=1.0)
    return finish(P, at, L)


def rainbow_sapphire_bar_necklace():
    """Yellow gold. A gentle curved bar of rainbow ovals set at angles, small diamonds between."""
    P = J.Piece("yellow")
    L, cl = 450.0, 7.0
    at = J.neck_curve(L)
    cols = ["teal", "green", "yellow", "orange", "ruby", "pink", "violet", "sapphire"]
    pitch = 3.7
    frames = []
    for i in range(15):                     # 8 ovals, 7 small rounds between them
        sc = L / 2 + (i - 7) * pitch
        p, tan, w = at(sc)
        F = J.neck_frame(p, tan, w)
        W = 3.0 if i % 2 == 0 else 1.5
        if J.USE_MANNEQUIN:
            extra = max(0.0, 0.55 * W + 0.3 - J.surface().clear)
            if extra:
                F = Matrix.Translation(F.col[2].xyz * extra) @ F
        if i % 2 == 0:
            M = F @ Matrix.Rotation(math.radians(J.down_rot(F) + (35 if (i // 2) % 2 else -35)), 4, 'Z')
            solitaire(P, M, "oval", W, 1.35, colour=cols[i // 2])
        else:
            solitaire(P, F, "round", W, mount="beads")
        frames.append((F, W * 0.55, W, sc))
    for (Ma, ea, Wa, _), (Mb, eb, Wb, _) in zip(frames, frames[1:]):
        J.link(P.bm, Ma, ea, Mb, eb, 0.25)
    P.flush(force=True)
    s_lo, s_hi = frames[0][3], frames[-1][3]
    J.chain(P.bm, at, cl / 2, s_lo - 2.0, wire=0.22, link_len=1.45)
    P.flush(force=True)
    J.chain(P.bm, at, s_hi + 2.0, L - cl / 2, wire=0.22, link_len=1.45)
    P.flush(force=True)
    p0, t0, w0 = at(0.0)
    J.box_clasp(P.bm, J.neck_frame(p0, t0, w0), cl * 0.8, 1.6)
    P.flush(force=True)
    return finish(P, at, L, drape=8)


def two_stone_drop_pendant():
    """White gold. Two round brilliants one above the other, the lower one larger."""
    P, Mc, at, L, top = pendant("white", 12.0)
    solitaire(P, at_(Mc, 0, 3.4), "round", 4.4)
    solitaire(P, at_(Mc, 0, -2.3), "round", 5.6)
    gems.add_tube(P.bm, Mc @ Vector((0, 1.0, -1.2)), Mc @ Vector((0, 0.2, -1.2)), 0.45, segments=8)
    bail(P, Mc, 5.8, top, w=1.0)
    return finish(P, at, L)


def wishbone_solitaire_pendant():
    """White gold. A crossed wishbone (V) of polished wire holding a round diamond at its point."""
    P, Mc, at, L, top = pendant("white", 16.0)
    left = [(3.0, 7.6, 0.35), (0.0, 6.0, 0.0), (-4.6, 2.2, -0.2), (-5.2, -1.8, -0.2), (-3.0, -4.6, 0.0)]
    for s in (1, -1):
        pts = [Mc @ Vector((s * x, y, z * s)) for x, y, z in left]
        gems.add_loop_tube(P.bm, catmull_pts(pts, 10), 0.55, segments=10, closed=False)
    P.flush(force=True)
    solitaire(P, at_(Mc, 0, -5.4), "round", 5.6)
    J.jump_ring(P.bm, top, Mc.col[0].xyz, 1.2, 0.32)
    P.flush(force=True)
    return finish(P, at, L)


def double_circle_halo_pendant():
    """Rose gold pavé bail; two concentric circles of round diamonds in white gold."""
    J.set_detail("low")
    Ro, Ri = 10.0, 5.6
    P, Mc, at, L, top = pendant("rose", 2 * Ro + 3, bail_len=8.0)
    P.use_metal("white")
    for R, W in ((Ro, 2.4), (Ri, 2.0)):
        cy = 0.0 if R == Ro else Ro - 2.2 - Ri - 0.6
        path = J.Path(lambda t, R=R, cy=cy: (Mc @ Vector((R * math.sin(TAU * t), cy + R * math.cos(TAU * t), 0)), Mc.col[2].xyz), closed=True)
        J.path_row(P, path, lambda u, k, W=W: dict(shape="round", W=W), 0, path.length, gap=0.06)
    bail(P, Mc, Ro + 0.4, top, w=2.0, pave=4, metal="rose")
    return finish(P, at, L, drape=26)


def pear_halo_pendant():
    """Rose gold chain; a pear diamond (point up) in a halo of small diamonds below a pavé bail."""
    W, r = 6.4, 1.45
    P, Mc, at, L, top = pendant("rose", W * r + 3.2, bail_len=5.0)
    P.use_metal("white")
    M = at_(Mc, 0, 0)
    ol = solitaire(P, M, "pear", W, r, claws=3)
    halo(P, M @ Matrix.Translation((0, 0, -0.4)), ol, W, 0.25, 1.15)
    bail(P, Mc, W * r / 2 + 1.3, top, w=1.7, pave=3, metal="white")
    return finish(P, at, L)


def swan_pendant():
    """Rose gold. A little swan: a pear diamond body, an S-curved polished neck and head."""
    P, Mc, at, L, top = pendant("rose", 15.0)
    W, r = 5.6, 1.55
    M = at_(Mc, 1.2, -4.0, rot=-100)          # body: the point is the tail (to the right)
    solitaire(P, M, "pear", W, r, claws=3)
    neck = [(-3.4, -3.2, 0.3), (-4.1, 0.0, 0.4), (-2.6, 3.0, 0.4), (-0.4, 4.6, 0.4), (0.9, 3.4, 0.4), (0.2, 2.0, 0.4)]
    gems.add_loop_tube(P.bm, catmull_pts([Mc @ Vector(q) for q in neck], 10), 0.55, segments=10, closed=False)
    gems.add_sphere(P.bm, Mc @ Vector((0.6, 4.4, 0.5)), 0.75, seg=12)       # head
    gems.add_tube(P.bm, Mc @ Vector((1.2, 4.6, 0.5)), Mc @ Vector((2.2, 4.4, 0.5)), 0.38, 0.12, segments=8)   # beak
    P.flush(force=True)
    bail(P, Mc, 5.6, top, w=1.1)
    return finish(P, at, L)


def solitaire_pendant(chain_metal, shape, W, ratio=1.0, rot=0.0, claws=4, setting_metal=None, bail_w=1.6):
    def build():
        h = W * max(ratio, 1.0)
        P, Mc, at, L, top = pendant(chain_metal, h + 1.5, bail_len=4.5)
        if setting_metal:
            P.use_metal(setting_metal)
        solitaire(P, at_(Mc, 0, 0, rot=rot), shape, W, ratio, claws=claws)
        P.use_metal(chain_metal)
        bail(P, Mc, h / 2 + 0.6, top, w=bail_w)
        return finish(P, at, L)
    return build


def petal_cluster_pendant():
    """Rose gold. Pear and marquise diamonds gathered like petals round flowing polished stems."""
    P, Mc, at, L, top = pendant("rose", 20.0, bail_len=3.0)
    stems = [[(0.0, 9.5), (-0.6, 5.0), (-0.2, 0.0), (0.8, -5.0), (0.2, -9.0)],
             [(0.4, 9.0), (1.0, 4.0), (0.4, -1.0), (-0.8, -6.0), (-1.4, -9.5)],
             [(-0.4, 8.0), (-1.4, 3.0), (-1.0, -2.5), (0.4, -7.5)]]
    for st in stems:
        gems.add_loop_tube(P.bm, catmull_pts([Mc @ Vector((x, y, 0.6)) for x, y in st], 8), 0.42, segments=8, closed=False)
    P.flush(force=True)
    petals = [(3.6, 5.2, -35, "pear"), (4.6, 0.6, -70, "pear"), (3.4, -4.0, -115, "marquise"),
              (-3.4, 3.2, 40, "pear"), (-3.6, -2.0, 95, "pear"), (-2.0, -6.4, 150, "pear")]
    for x, y, rot, shp in petals:
        if shp == "pear":
            solitaire(P, at_(Mc, x, y, -0.2, rot), "pear", 3.2, 1.5, claws=3)
        else:
            solitaire(P, at_(Mc, x, y, -0.2, rot), "marquise", 2.3, 2.1)
    bail(P, Mc, 9.8, top, w=1.3)
    return finish(P, at, L, drape=20)


def rainbow_wave_pendant():
    """Rose gold. A tall bar: three columns of square sapphires from pink through purple, blue,
    green and yellow to orange, framed by small white diamonds."""
    J.set_detail("low")
    rows, s = 11, 2.45
    h = rows * s + 2.6
    P, Mc, at, L, top = pendant("rose", h, depth=3.0, bail_len=3.5)
    cols = ["pink", "pink", "pink", "violet", "sapphire", "violet", "green", "yellow", "yellow", "yellow", "orange"]
    box(P.bm, at_(Mc, 0, 0, -1.2), 3 * s / 2 + 1.9, h / 2, 0.8)
    P.flush(force=True)
    for i in range(rows):
        y = h / 2 - 1.3 - s * (i + 0.5)
        for j in (-1, 0, 1):
            solitaire(P, at_(Mc, j * s, y), "princess", s - 0.12, colour=cols[i], mount="channel")
    P.use_metal("white")
    for sx in (-1, 1):
        x = sx * (1.5 * s + 0.95)
        path = J.Path(lambda t, x=x: (Mc @ Vector((x, h / 2 - 0.6 - (h - 1.2) * t, 0)), Mc.col[2].xyz), n=300)
        pave_row(P, path, 1.25, gap=0.12)
    path = J.Path(lambda t: (Mc @ Vector((-1.5 * s + 3 * s * t, -h / 2 + 0.6, 0)), Mc.col[2].xyz), n=100)
    pave_row(P, path, 1.25, gap=0.12)
    bail(P, Mc, h / 2 + 0.3, top, w=1.8, metal="rose")
    return finish(P, at, L, drape=36)


def halo_pendant(chain_metal, setting_metal, shape, W, ratio, colour, sw, claws=4, rows=1, bail_w=2.2):
    def build():
        J.set_detail("low")
        ol0 = J.Outline(shape, ratio)
        h = W * ol0.length + 2 * (sw + 0.4) * rows
        P, Mc, at, L, top = pendant(chain_metal, h, depth=3.0, bail_len=5.0)
        P.use_metal(setting_metal)
        M = at_(Mc, 0, 0)
        ol = solitaire(P, M, shape, W, ratio, claws=claws, colour=colour)
        o = halo(P, M @ Matrix.Translation((0, 0, -0.6)), ol, W, 0.3, sw, rows=rows)
        plate(P.bm, M, ol, W, o - 0.2, -0.9, -1.6, n=96)
        P.flush(force=True)
        bail(P, Mc, h / 2 - 0.2, top, w=bail_w)
        return finish(P, at, L, drape=h + 6)
    return build


def swirl_pave_pendant():
    """Rose gold. A sculptural teardrop: ribbons of pavé diamonds swirling round polished bands."""
    J.set_detail("low")
    P, Mc, at, L, top = pendant("rose", 13.0, depth=3.0, bail_len=2.5)

    def ribbon(k, i):
        # nested teardrop outlines (point at the top), each open on the left and skewed so
        # the bands seem to swirl round the drop
        pts = []
        for j in range(25):
            a = lerp(0.04, 1.8, j / 24) * math.pi        # 0 = the point at the top
            x = 7.2 * k * math.sin(a) * abs(math.sin(a / 2)) ** 0.85
            y = 10.5 * k * math.cos(a) * 0.5 + 10.5 * 0.5 * (1 - k) + 1.0
            x += (1 - k) * 2.4 * (1 - math.cos(a)) * 0.5
            pts.append(Mc @ Vector((x, y - 2.0, 0.3 * i)))
        return pts
    for i, k in enumerate((1.0, 0.86, 0.72, 0.58, 0.44)):
        pts = ribbon(k, i)
        if i % 2 == 0:
            P.use_metal("rose")
            gems.add_loop_tube(P.bm, pts, 0.65, segments=10, closed=False)
            P.flush(force=True)
        else:
            P.use_metal("white")
            n = len(pts) - 1
            path = J.Path(lambda t, pts=pts, n=n: (pts[min(n, int(t * n))].lerp(pts[min(n, int(t * n) + 1)], t * n - int(t * n)), Mc.col[2].xyz), n=400)
            pave_row(P, path, 1.35, gap=0.12)
            gems.add_loop_tube(P.bm, [q - Mc.col[2].xyz * 0.7 for q in pts], 0.5, segments=8, closed=False)
            P.flush(force=True)
    P.use_metal("rose")
    loop = [Mc @ Vector((2.2 * math.sin(TAU * t), 5.6 + 1.6 * math.cos(TAU * t), 0.3)) for t in [i / 40 for i in range(40)]]
    gems.add_loop_tube(P.bm, loop, 0.55, segments=10, closed=True)
    P.flush(force=True)
    J.jump_ring(P.bm, top, Mc.col[0].xyz, 1.2, 0.32)
    P.flush(force=True)
    return finish(P, at, L, drape=30)


# ---------------------------------------------------------------------------
# earrings
# ---------------------------------------------------------------------------

def halo_studs(shape, W, ratio, colour, sw, claw_metal="white", halo_metal="white", rows=1, claws=4):
    def build():
        P = J.Piece(halo_metal)
        for side in (-1, 1):
            x = side * PAIR
            M = front(Vector((x, 0, 0)))
            P.use_metal(claw_metal)
            ol = solitaire(P, M, shape, W, ratio, claws=claws, colour=colour)
            P.use_metal(halo_metal)
            o = halo(P, M @ Matrix.Translation((0, 0, -0.45)), ol, W, 0.25, sw, rows=rows)
            plate(P.bm, M, ol, W, o - 0.2, -0.8, -1.4, n=96)
            P.flush(force=True)
            P.use_metal(claw_metal)
            post(P, Vector((x, 1.5, 0)))
        J.stage_ears(P, PAIR)
        return P
    return build


def love_knot_studs():
    """Yellow gold. A round diamond at the centre of a knot of interlacing polished and pavé loops."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        P.use_metal("white")
        solitaire(P, front(c + Vector((0, -0.3, 0))), "round", 5.0)
        for i in range(3):
            a = math.radians(90 + 120 * i)
            cc = c + Vector((math.cos(a), 0, math.sin(a))) * 1.6
            pts = []
            for j in range(64):
                b = TAU * j / 64
                y = 0.6 * math.sin(b * 1 + i * 2.1)
                pts.append(cc + Vector((3.6 * math.cos(b), 0.6 + y, 3.6 * math.sin(b))))
            if i == 0:
                P.use_metal("white")
                path = J.Path(lambda t, pts=pts: (pts[int(t * 63.999)].lerp(pts[(int(t * 63.999) + 1) % 64], t * 64 - int(t * 63.999)), FRONT), closed=True, n=400)
                pave_row(P, path, 0.95, gap=0.15)
                gems.add_loop_tube(P.bm, [q + Vector((0, 0.5, 0)) for q in pts], 0.42, segments=8, closed=True)
            else:
                P.use_metal("yellow")
                gems.add_loop_tube(P.bm, pts, 0.55, segments=10, closed=True)
            P.flush(force=True)
        P.use_metal("yellow")
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def mixed_cluster_studs():
    """Yellow gold claws. A pear, a princess and a marquise set close together."""
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        c = Vector((x, 0, 0))
        solitaire(P, front(c + Vector((-1.6 * side, 0, 1.4)), 25 * side), "pear", 4.2, 1.4, claws=3)
        solitaire(P, front(c + Vector((2.0 * side, 0, 1.0)), 10), "princess", 3.1)
        solitaire(P, front(c + Vector((0.6 * side, 0, -2.6)), -60 * side), "marquise", 2.3, 2.2)
        post(P, Vector((x, 1.5, 0)))
    J.stage_ears(P, PAIR)
    return P


def pave_hook(P, x, top=6.5, bottom=-1.0):
    """front pavé bar of a lever-back hook + the hook wire going over and behind the ear"""
    bar = J.Path(lambda t: (Vector((x, 0, lerp(top, bottom, t))), FRONT), n=200)
    gems.add_tube(P.bm, Vector((x, 0.75, top + 0.4)), Vector((x, 0.75, bottom - 0.3)), 0.85, segments=12)
    pave_row(P, bar, 1.15, gap=0.12)
    hook = [Vector((x, 0.75 + 4.0 * (1 - math.cos(a)), top + 0.4 + 4.0 * math.sin(a))) for a in [math.pi * i / 24 for i in range(25)]]
    hook += [Vector((x, 8.75, top + 0.4 - 7.0 * i / 6)) for i in range(1, 7)]
    gems.add_loop_tube(P.bm, hook, 0.5, segments=8, closed=False)
    P.flush(force=True)


def emerald_pear_drop_earrings():
    """Yellow gold. A square emerald in a diamond halo; a long pear emerald edged in diamonds."""
    J.set_detail("low")
    P = J.Piece("yellow")
    for side in (-1, 1):
        x = side * PAIR
        M = front(Vector((x, 0, 0)))
        ol = solitaire(P, M, "emerald", 4.0, 1.0, colour="emerald")
        o = halo(P, M @ Matrix.Translation((0, 0, -0.3)), ol, 4.0, 0.2, 0.95)
        post(P, Vector((x, 1.5, 0)))
        J.jump_ring(P.bm, Vector((x, 0.5, -o - 2.6)), X, 0.7, 0.25)
        W, r = 7.4, 3.4
        c = Vector((x, 0, -o - 3.4 - W * r / 2 - 0.9))
        Mp = front(c)                                 # point up
        olp = P.stone(Mp, "pear", W, r, "emerald")
        J.bezel(P.bm, Mp, olp, W, height=0.14, wall=0.05)
        halo(P, Mp @ Matrix.Translation((0, 0, -0.2)), olp, W, 0.15, 0.95, wall=True)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def framed_drop(shape, W, ratio, colour, sw=1.05, link=False, rot=0.0):
    """White gold. A pavé hook; (an oval diamond link); a large coloured stone framed in diamonds."""
    def build():
        J.set_detail("low")
        P = J.Piece("white")
        for side in (-1, 1):
            x = side * PAIR
            pave_hook(P, x)
            z = -1.6
            if link:
                solitaire(P, front(Vector((x, 0, z - 2.1))), "oval", 2.8, 1.35)
                z -= 4.4
            ol0 = J.Outline(shape, ratio)
            c = Vector((x, 0, z - 0.5 - W * ol0.length / 2 - sw - 0.4))
            M = front(c, rot)
            ol = solitaire(P, M, shape, W, ratio, claws=3 if shape == "pear" else 4, colour=colour)
            o = halo(P, M @ Matrix.Translation((0, 0, -0.5)), ol, W, 0.25, sw)
            plate(P.bm, M, ol, W, o - 0.2, -0.9, -1.5, n=96)
            gems.add_tube(P.bm, Vector((x, 0.6, z + 0.3)), Vector((x, 0.6, c.z + W * ol0.length / 2)), 0.45, segments=8)
            P.flush(force=True)
        J.stage_ears(P, PAIR, hang="hook")
        return P
    return build


def mint_emerald_cut_drop():
    """White gold. Pavé hook, an oval diamond link, a mint step-cut stone in a frame of baguettes."""
    J.set_detail("low")
    P = J.Piece("white")
    W, r = 8.6, 1.2
    for side in (-1, 1):
        x = side * PAIR
        pave_hook(P, x)
        solitaire(P, front(Vector((x, 0, -3.7))), "oval", 2.8, 1.35)
        c = Vector((x, 0, -6.2 - W * r / 2 - 2.0))
        M = front(c)
        ol = solitaire(P, M, "cushion", W, r, colour="mint")
        path = outline_path(M @ Matrix.Translation((0, 0, -0.5)), ol, W, 1.1)
        J.path_row(P, path, lambda u, k: dict(shape="baguette", W=0.95, ratio=2.2, mount="channel"), 0, path.length, gap=0.35, links=False)
        rim(P, outline_path(M, ol, W, 2.3, dz=-0.6), 0.45)
        plate(P.bm, M, ol, W, 2.1, -1.0, -1.5, n=96)
        gems.add_tube(P.bm, Vector((x, 0.6, -5.0)), Vector((x, 0.6, c.z + W * r / 2)), 0.45, segments=8)
        P.flush(force=True)
    J.stage_ears(P, PAIR, hang="hook")
    return P


NEW4 = {
    # bracelets
    "classic-tennis-bracelet-white": tennis("white", 4.0),
    "rainbow-emerald-cut-bracelet": rainbow_emerald_cut_bracelet,
    "slim-tennis-bracelet-white": tennis("white", 2.6),
    "scatter-cut-bracelet-yellow": scatter_cut_bracelet,
    "double-row-tennis-bracelet-white": double_row("white", 3.3),
    "rainbow-tennis-bracelet": rainbow_tennis_bracelet,
    "classic-tennis-bracelet-yellow": tennis("yellow", 3.3),
    "double-row-tennis-bracelet-rose": double_row("rose", 1.6),
    "illusion-tennis-bracelet-yellow": illusion_tennis_bracelet,
    "pink-baguette-cluster-bracelet": pink_baguette_cluster_bracelet_v,
    "baguette-round-tennis-bracelet": baguette_round_tennis,
    "bezel-station-link-bracelet": bezel_station_link_bracelet,
    "marquise-garland-bracelet": marquise_garland_bracelet,
    # bangles
    "flexible-tennis-bangle-yellow": flexible_tennis_bangle,
    "pave-bar-bangle-yellow": pave_bar_bangle,
    "slim-tennis-bangle-yellow": slim_tennis_bangle("yellow", 120.0, 2.1),
    "wave-cluster-bangle": wave_cluster_bangle,
    "slim-tennis-bangle-white": slim_tennis_bangle("white", 180.0, 2.2),
    "t-bar-diamond-bangle": t_bar_diamond_bangle,
    "crown-set-bangle": crown_set_bangle,
    "channel-eternity-bangle": channel_eternity_bangle,
    # pendants
    "graduated-bar-pendant": graduated_bar_pendant,
    "open-circle-cluster-pendant": open_circle_cluster_pendant,
    "rainbow-sapphire-bar-necklace": rainbow_sapphire_bar_necklace,
    "two-stone-drop-pendant": two_stone_drop_pendant,
    "wishbone-solitaire-pendant": wishbone_solitaire_pendant,
    "double-circle-halo-pendant": double_circle_halo_pendant,
    "pear-halo-pendant": pear_halo_pendant,
    "swan-pendant": swan_pendant,
    "oval-solitaire-pendant": solitaire_pendant("rose", "oval", 5.6, 1.4, setting_metal="white"),
    "petal-cluster-pendant": petal_cluster_pendant,
    "pear-solitaire-pendant-rose": solitaire_pendant("rose", "pear", 5.8, 1.45, rot=180, claws=3, setting_metal="white"),
    "rainbow-wave-pendant": rainbow_wave_pendant,
    "pink-cushion-halo-pendant": halo_pendant("white", "white", "cushion", 10.5, 1.22, "pink", 1.6),
    "cushion-solitaire-pendant": solitaire_pendant("rose", "cushion", 6.4, 1.0, setting_metal="white"),
    "ruby-halo-pendant": halo_pendant("yellow", "white", "octagon", 8.6, 1.0, "ruby", 1.45),
    "swirl-pave-pendant": swirl_pave_pendant,
    "emerald-halo-pendant": halo_pendant("yellow", "yellow", "cushion", 9.4, 1.32, "emerald", 1.3),
    "citrine-halo-pendant": halo_pendant("white", "white", "emerald", 10.0, 1.3, "yellow", 1.5),
    "pink-round-halo-pendant": halo_pendant("white", "white", "round", 12.5, 1.0, "pink", 1.7),
    "pink-emerald-cut-halo-pendant": halo_pendant("white", "white", "emerald", 10.5, 1.55, "pink", 2.0),
    # same family, classic proportions: about as wide, clearly shorter (DSC09554-09566)
    "pink-classic-emerald-cut-pendant": halo_pendant("white", "white", "emerald", 10.8, 1.3, "rosepink", 2.0, bail_w=2.5),
    # earrings
    "pink-round-halo-studs": halo_studs("round", 7.4, 1.0, "pink", 1.3),
    "pink-cushion-halo-studs": halo_studs("cushion", 6.0, 1.2, "pink", 1.2),
    "love-knot-studs": love_knot_studs,
    "mixed-cluster-studs": mixed_cluster_studs,
    "pink-emerald-cut-halo-studs": halo_studs("emerald", 5.0, 1.8, "pink", 1.2),
    "ruby-heart-halo-studs": halo_studs("heart", 8.0, 0.95, "ruby", 1.25, claw_metal="yellow", claws=3),
    "emerald-pear-drop-earrings": emerald_pear_drop_earrings,
    "sapphire-pear-drop-earrings": framed_drop("pear", 10.5, 2.0, "sapphire", 1.1),
    "mint-emerald-cut-drop-earrings": mint_emerald_cut_drop,
    "sapphire-emerald-cut-drop-earrings": framed_drop("emerald", 8.0, 1.65, "sapphire", 1.1, link=True),
}
