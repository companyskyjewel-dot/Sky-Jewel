"""
SJC photographed pieces, rebuilt as real-time 3D (see blender/lib/jewel.py for the node contract).
Sizes are estimates from the product photos (product-photos/) + standard jewellery sizes.

blender -b --factory-startup --python blender/gen_pieces.py -- <piece-id> [--preview out.png] [--view front|top]
Writes public/models/pieces/<piece-id>.glb
"""
import math
import os
import sys

from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import gems  # noqa: E402
import jewel as J  # noqa: E402


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------------------
# necklaces
# ---------------------------------------------------------------------------

def graduated_riviera():
    """Yellow gold. Round brilliants graduating strongly to ~6 mm at the front, 4 claws, box clasp."""
    P = J.Piece("yellow")
    L, clasp = 420.0, 8.0
    at = J.neck_curve(L, drop=62)
    fr = J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="round", W=lerp(2.1, 6.0, w ** 1.9)), gap=0.05)
    J.close_with_clasp(P, at, L, clasp, fr, 2.1)
    J.stage_bust(at, L)
    return P


def pear_riviera():
    """White gold. Pears side by side, points down, larger pear at the centre."""
    P = J.Piece("white")
    L, clasp = 410.0, 8.0
    at = J.neck_curve(L, drop=60)

    def spec(w, k):
        if k == 0:
            return dict(shape="pear", W=6.4, ratio=1.55, claws=3)
        return dict(shape="pear", W=lerp(3.0, 4.3, w ** 1.4), ratio=1.3, claws=3)
    fr = J.necklace_row(P, at, L, clasp, spec, gap=0.10, tilt=(10, 45))
    J.close_with_clasp(P, at, L, clasp, fr, 3.0)
    J.stage_bust(at, L)
    return P


def marquise_riviera():
    """Yellow gold. Front: marquise and oval stones alternating end to end; back: fine round tennis line."""
    P = J.Piece("yellow")
    L, clasp = 420.0, 8.0
    at = J.neck_curve(L, drop=60)

    def spec(w, k):
        if w < 0.26:
            return dict(shape="round", W=2.1)
        if k % 2 == 0:
            return dict(shape="oval", W=lerp(3.9, 4.7, w), ratio=1.3, rot=90)
        return dict(shape="marquise", W=lerp(3.1, 3.7, w), ratio=2.1, rot=90)
    fr = J.necklace_row(P, at, L, clasp, spec, gap=0.07)
    J.close_with_clasp(P, at, L, clasp, fr, 2.1)
    J.stage_bust(at, L)
    return P


def solitaire_drop():
    """White gold. Graduated round tennis line with a pear drop swinging from the centre stone."""
    P = J.Piece("white")
    L, clasp = 410.0, 8.0
    at = J.neck_curve(L, drop=58)
    fr = J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="round", W=lerp(2.2, 5.6, w ** 1.6)), gap=0.04)
    J.close_with_clasp(P, at, L, clasp, fr, 2.2)
    # the drop: bail under the centre stone, pear (point up) hanging below
    centre = min(fr, key=lambda f: abs(f[3] - L / 2))
    F, e, W, _ = centre
    down = J.down_dir(F)          # lies on the chest, below the centre stone
    fwd = F.col[2].xyz            # table normal of the centre stone
    top = F.col[3].xyz + down * (W * 0.55)
    J.jump_ring(P.bm, top, fwd.cross(down), 0.9, 0.28)
    pw, pr = 6.2, 1.5
    c = top + down * (0.9 + pw * pr * 0.5 + 0.4)
    if J.USE_MANNEQUIN:      # rests on the chest
        c, n_s = J.surface().push_out(c, 0.5 * pw + 0.3)
        down = (c - top).normalized()
        fwd = (n_s - down * n_s.dot(down)).normalized()
    M = J.frame_from(c, down, fwd) @ Matrix.Rotation(math.radians(90), 4, 'Z')   # point up
    ol = P.stone(M, "pear", pw, pr)
    J.setting(P.bm, M, ol, pw, claws=3)
    P.flush(force=True)
    J.stage_bust(at, L, drape=24)
    return P


# ---------------------------------------------------------------------------
# earrings (a pair, facing the viewer: front = -Y, hanging down -Z)
# ---------------------------------------------------------------------------

FRONT = Vector((0, -1, 0))
DOWN = Vector((0, 0, -1))
PAIR = 17.0          # half distance between the two earrings (mm)


def stud_post(P, p, depth=9.0):
    """ear post behind a stud + a small butterfly back"""
    gems.add_tube(P.bm, p, p + Vector((0, depth, 0)), 0.42, segments=10)
    gems.add_tube(P.bm, p + Vector((0, depth * 0.55, 0)), p + Vector((0, depth * 0.55 + 1.2, 0)), 2.4, 2.0, segments=20)


def vline(x, z0, z1):
    return J.Path(lambda t: (Vector((x, 0, lerp(z0, z1, t))), FRONT))


def line_drop():
    """White gold. 5 mm stud, a line of four 2.6 mm rounds, 5.5 x 8.3 mm pear drop."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        M = J.frame_from(Vector((x, 0, 0)), Vector((1, 0, 0)), FRONT)
        ol = P.stone(M, "round", 5.0)
        J.setting(P.bm, M, ol, 5.0)
        stud_post(P, Vector((x, 1.5, 0)))
        z = -2.5 - 0.5
        J.jump_ring(P.bm, Vector((x, 0.6, z)), Vector((1, 0, 0)), 0.55, 0.22)
        path = vline(x, z - 0.6, z - 0.6 - 4 * 2.6 * 1.18)
        fr = J.path_row(P, path, lambda u, k: dict(shape="round", W=2.6), 0, path.length, gap=0.18)
        z = path.at(path.length)[0].z - 0.5
        J.jump_ring(P.bm, Vector((x, 0.6, z)), Vector((1, 0, 0)), 0.55, 0.22)
        pw, pr = 5.5, 1.5
        c = Vector((x, 0, z - 0.6 - pw * pr / 2))
        M = J.frame_from(c, Vector((1, 0, 0)), FRONT)   # local +y = world +Z: point up
        ol = P.stone(M, "pear", pw, pr)
        J.setting(P.bm, M, ol, pw, claws=3)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def circle(cx, cz, R, a0, a1, normal_fn, y=0.0):
    """arc in the XZ plane, angle from the top, clockwise seen from the front"""
    def fn(t):
        a = math.radians(lerp(a0, a1, t))
        radial = Vector((math.sin(a), 0, math.cos(a)))
        return Vector((cx, y, cz)) + radial * R, normal_fn(radial)
    return J.Path(fn, closed=abs(a1 - a0) >= 360)


def inside_out_hoop():
    """White gold. 30 mm hoops, round stones on the front face AND the inner face."""
    P = J.Piece("white")
    R, W = 13.5, 2.0
    for side in (-1, 1):
        cx, cz = side * PAIR, -R
        # metal core of the hoop
        core = [Vector((cx, 0.9, cz)) + (R - 0.6) * Vector((math.sin(a), 0, math.cos(a)))
                for a in [math.radians(10 + 340 * i / 120) for i in range(121)]]
        gems.add_loop_tube(P.bm, core, 1.05, segments=12, closed=False)
        P.flush(force=True)
        outer = circle(cx, cz, R + 0.25, 9, 351, lambda r: (r * 0.35 + FRONT).normalized(), y=-0.2)
        J.path_row(P, outer, lambda u, k: dict(shape="round", W=W), 0, outer.length, gap=0.08, links=False)
        inner = circle(cx, cz, R - 1.9, 11, 349, lambda r: (-r + FRONT * 0.35).normalized(), y=1.0)
        J.path_row(P, inner, lambda u, k: dict(shape="round", W=W * 0.95), 0, inner.length, gap=0.08, links=False)
        # hinged post at the top
        top = Vector((cx, 0.9, cz + R - 0.6))
        gems.add_tube(P.bm, top + Vector((0, 0, -0.6)), top + Vector((0, 0, 1.2)), 0.9, segments=12)
        gems.add_tube(P.bm, top + Vector((0, 0, 1.0)), top + Vector((0, 9, 1.0)), 0.42, segments=10)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def orbit_halo():
    """Rose gold diamond-set bail; white gold outer halo, inner halo swinging inside it."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        # bail: a rose-gold bar set with small rounds, hooked at the top
        P.use_metal("rose")
        bail = vline(x, 0, -9.0)
        gems.add_tube(P.bm, Vector((x, 0.9, 0.4)), Vector((x, 0.9, -9.4)), 1.15, segments=12)
        J.path_row(P, bail, lambda u, k: dict(shape="round", W=1.8), 0, bail.length, gap=0.08, links=False, bead=0.08)
        hook = [Vector((x, 0.9 + 4.2 * (1 - math.cos(a)), 0.4 + 4.2 * math.sin(a))) for a in [math.pi * i / 24 for i in range(25)]]
        gems.add_loop_tube(P.bm, hook, 0.5, segments=8, closed=False)
        P.flush(force=True)
        P.use_metal("white")
        # outer halo, hung from the bottom of the bail
        Ro, Wo = 9.5, 2.5
        co = -9.0 - 0.3 - Ro + 2.4
        outer = circle(x, co, Ro, 0, 360, lambda r: FRONT)
        J.path_row(P, outer, lambda u, k: dict(shape="round", W=Wo), 0, outer.length, gap=0.06)
        # inner halo, hanging from the top of the outer one (sways inside it)
        Ri, Wi = 4.8, 2.1
        ci = co + Ro - 2.2 - Ri - 1.0
        inner = circle(x, ci, Ri, 0, 360, lambda r: FRONT, y=0.3)
        J.path_row(P, inner, lambda u, k: dict(shape="round", W=Wi), 0, inner.length, gap=0.06)
        J.jump_ring(P.bm, Vector((x, 0.6, ci + Ri + 1.3)), Vector((1, 0, 0)), 1.1, 0.25)
        P.flush(force=True)
    J.stage_ears(P, PAIR, hang="hook")
    return P


# ---------------------------------------------------------------------------
# bangles (a pair, side by side, shown at an angle like on the stand)
# ---------------------------------------------------------------------------

def bangle_frame(axis_x, half_w=2.5, r_out=33.0):
    """bangle i (axis_x < 0 / > 0) on the pedestal top (z = 0): the first lies flat, the
    second stands upright in its opening, turned to the camera (axis = local x)"""
    if axis_x < 0:
        return Matrix.Translation((0, 0, half_w)) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    return Matrix.Translation((0, 0, r_out)) @ Matrix.Rotation(math.radians(-38), 4, 'Z')


def tennis_bangle_pair():
    """Yellow gold. Two 60 mm bangles, 3 mm rounds shoulder to shoulder between gold rails."""
    P = J.Piece("yellow")
    R, W = 31.5, 3.0
    for ox in (-7.5, 7.5):
        T = bangle_frame(ox, half_w=W / 2 + 0.25 + 0.42, r_out=R + 1.4)

        def fn(t):
            a = TAU * t
            radial = Vector((0, math.sin(a), math.cos(a)))
            return T @ (radial * R), (T.to_3x3() @ radial).normalized()
        path = J.Path(fn, closed=True)
        J.path_row(P, path, lambda u, k: dict(shape="round", W=W), 0, path.length, gap=0.05)
        for dx in (-(W / 2 + 0.25), (W / 2 + 0.25)):
            rail = [T @ Vector((dx, math.sin(a) * (R - 0.9), math.cos(a) * (R - 0.9))) for a in [TAU * i / 160 for i in range(160)]]
            gems.add_loop_tube(P.bm, rail, 0.42, segments=8, closed=True)
            P.flush(force=True)
        band = [T @ Vector((0, math.sin(a) * (R - 1.9), math.cos(a) * (R - 1.9))) for a in [TAU * i / 160 for i in range(160)]]
        gems.add_loop_tube(P.bm, band, 0.75, segments=10, closed=True)
        P.flush(force=True)
    J.stage_pedestal()
    return P


# ---------------------------------------------------------------------------
# the statement pieces
# ---------------------------------------------------------------------------

def ranked(frames, L):
    """frames sorted by distance from the front centre -> [(k, frame)], k = 0 at the centre,
    the same k for the left/right mirror pair"""
    out = []
    ds = sorted({round(abs(f[3] - L / 2), 3) for f in frames})
    for f in frames:
        out.append((ds.index(round(abs(f[3] - L / 2), 3)), f))
    return out


def hang_point(F, across):
    return F.col[3].xyz + J.down_dir(F) * across


def back_chain(P, at, L, clasp, end):
    """fine cable chain from the clasp to `end` mm either side of the front centre"""
    J.chain(P.bm, at, clasp / 2, L / 2 - end, wire=0.28, link_len=1.7)
    P.flush(force=True)
    J.chain(P.bm, at, L / 2 + end, L - clasp / 2, wire=0.28, link_len=1.7)
    P.flush(force=True)
    p, tan, w = at(0.0)
    J.box_clasp(P.bm, J.neck_frame(p, tan, w), clasp * 0.8, 2.0)
    P.flush(force=True)


def cascade_pear_necklace():
    """White gold. A collar of pears, from each a dangle of marquise, oval and pear stones,
    longest at the centre where they meet in one statement pear."""
    J.set_detail("low")
    P = J.Piece("white")
    L, clasp, end = 400.0, 8.0, 112.0
    at = J.neck_curve(L, drop=52)
    collar = dict(shape="pear", W=4.2, ratio=1.25, claws=3)
    fr = J.necklace_row(P, at, L, clasp, lambda w, k: dict(collar), gap=0.12, end=end)
    back_chain(P, at, L, clasp, end)
    n = max(k for k, _ in ranked(fr, L))
    for k, (F, e, W, sc) in ranked(fr, L):
        t = k / max(1, n)                                   # 0 centre .. 1 ends
        top = hang_point(F, collar["W"] * collar["ratio"] / 2 + 0.2)
        nrm = F.col[2].xyz
        if k == 0:
            items = [dict(shape="oval", W=3.6, ratio=1.3), dict(shape="marquise", W=1.8, ratio=2.3),
                     dict(shape="pear", W=7.2, ratio=1.5)]
        elif k % 2 == 0:
            items = ([dict(shape="oval", W=3.2, ratio=1.3)] if t < 0.75 else []) + \
                    [dict(shape="marquise", W=1.6, ratio=2.3), dict(shape="pear", W=lerp(5.0, 3.6, t), ratio=1.45)]
        else:
            items = [dict(shape="marquise", W=1.5, ratio=2.4), dict(shape="pear", W=lerp(3.8, 3.0, t), ratio=1.4)]
        J.strand(P, top, J.down_dir(F), nrm, items, gap=0.4)
    J.stage_bust(at, L, drape=44)
    return P


def soleil_fringe():
    """Yellow gold. A V of small pears and rounds with tiny pear drops; fine round line at the back."""
    J.set_detail("low")
    P = J.Piece("yellow")
    L, clasp, end = 410.0, 8.0, 118.0
    at = J.neck_curve(L, drop=55)

    def spec(w, k):
        return dict(shape="pear", W=2.7, ratio=1.3, claws=3) if k % 2 == 0 else dict(shape="round", W=2.3)
    # settings nearly touching, hinges hidden underneath (no visible bars between the stones)
    fr = J.necklace_row(P, at, L, clasp, spec, gap=0.02, end=end)
    back = J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="round", W=1.8), gap=0.01, start=end + 0.4)
    J.close_with_clasp(P, at, L, clasp, back, 1.8)
    # hinge the plain back row onto both ends of the fringe, so the two rows read as one necklace
    front_s = sorted(fr, key=lambda f: f[3])
    left = max((f for f in back if f[3] < L / 2), key=lambda f: f[3])
    right = min((f for f in back if f[3] > L / 2), key=lambda f: f[3])
    for a, b in ((left, front_s[0]), (front_s[-1], right)):
        J.link(P.bm, a[0], a[1], b[0], b[1], 0.11 * min(a[2], b[2]))
    P.flush(force=True)
    n = max(k for k, _ in ranked(fr, L))
    for k, (F, e, W, sc) in ranked(fr, L):
        t = k / max(1, n)
        if k % 2:   # under the rounds: a single small pear
            top = hang_point(F, 2.3 / 2 + 0.15)
            items = [dict(shape="pear", W=lerp(2.1, 1.8, t), ratio=1.35, mount="beads", claws=3)]
        else:       # under the pears: a longer drop
            top = hang_point(F, 2.7 * 1.3 / 2 + 0.15)
            items = [dict(shape="pear", W=lerp(2.6, 2.1, t), ratio=1.35, mount="beads", claws=3)]
            if t < 0.6:
                items = [dict(shape="round", W=1.6, mount="beads")] + items
        J.strand(P, top, J.down_dir(F), F.col[2].xyz, items, gap=0.3, wire=0.16)
    J.stage_bust(at, L, drape=18)
    return P


def emerald_teardrop():
    """Yellow gold. Bezel-set rounds, marquises and pears in a sculpted V bib; a pear-shaped
    green gemstone in a diamond halo hangs from the point of the V."""
    J.set_detail("low")
    P = J.Piece("yellow")
    L, clasp = 400.0, 8.0
    at = J.neck_curve(L, drop=55)
    fr0 = J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="round", W=2.6, mount="bezel", bond="bib"), gap=0.10)
    J.close_with_clasp(P, at, L, clasp, fr0, 2.6)
    P.flush(force=True)
    rows = 4
    lowest = None
    for j in range(1, rows + 1):
        off = j * 3.05
        atj = J.offset_curve(at, lambda w, off=off: off * min(1.0, max(0.0, (w - 0.45) / 0.35)) ** 0.7)
        endj = 78.0 - j * 15.0

        def spec(w, k, j=j):
            h = (k * 7 + j * 3) % 5
            if h in (0, 3):
                return dict(shape="marquise", W=2.3, ratio=2.0, rot=35 if k % 2 else -35, mount="bezel", bond="bib")
            if h == 4:
                return dict(shape="pear", W=2.8, ratio=1.35, mount="bezel", bond="bib")
            return dict(shape="round", W=3.0 - 0.15 * j, mount="bezel", bond="bib")
        fr = J.necklace_row(P, atj, L, clasp, spec, gap=0.05, end=endj, links=False)
        lowest = fr
    # the green drop in its halo
    F = min(lowest, key=lambda f: abs(f[3] - L / 2))[0]
    down, nrm = J.down_dir(F), F.col[2].xyz
    top = F.col[3].xyz + down * 2.1
    J.jump_ring(P.bm, top, nrm.cross(down), 0.8, 0.25)
    gw, gr = 7.0, 1.4
    c = top + down * (0.9 + gw * gr / 2 + 0.6)
    if J.USE_MANNEQUIN:      # rests on the chest
        c, n_s = J.surface().push_out(c, 0.5 * gw + 0.4)
        down = (c - top).normalized()
        nrm = (n_s - down * n_s.dot(down)).normalized()
    M = J.frame_from(c, down, nrm) @ Matrix.Rotation(math.radians(90), 4, 'Z')   # point up
    ol = P.stone(M, "pear", gw, gr, colour="emerald", bond="drop")
    J.bezel(P.bm, M, ol, gw, height=0.14, wall=0.05)
    halo = J.Path(lambda t: ((M @ (Vector((*ol(TAU * t + math.pi / 2), 0)) * gw * 1.0 + Vector((*ol(TAU * t + math.pi / 2), 0)).normalized() * 0.95)).to_3d(), M.col[2].xyz), closed=True)
    J.path_row(P, halo, lambda u, k: dict(shape="round", W=1.15, mount="beads", bond="drop"), 0, halo.length, gap=0.08, links=False)
    P.flush(force=True)
    J.stage_bust(at, L, drape=34)
    return P


def grand_waterfall():
    """White gold. A collar of rounds and marquises from which long strands of rounds,
    marquises and pears fall in a deep V; a flexible mesh strap at the back."""
    J.set_detail("low")
    P = J.Piece("white")
    L, clasp, end = 380.0, 8.0, 118.0
    at = J.neck_curve(L, drop=50)
    J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="round", W=2.4, mount="beads", bond="collar"), gap=0.08, end=end)
    at1 = J.offset_curve(at, lambda w: 3.0)
    fr = J.necklace_row(P, at1, L, clasp, lambda w, k: dict(shape="marquise", W=1.9, ratio=2.2, mount="beads", bond="collar"), gap=0.25, end=end - 2)
    # the plain bands run from inside the clasp box to the first stones (no gap at either end)
    for a, b in ((clasp * 0.25, L / 2 - end - 1), (L / 2 + end + 1, L - clasp * 0.25)):
        J.flat_band(P.bm, at, a, b, 5.5, 0.9)
        P.flush(force=True)
    p, tan, w = at(0.0)
    J.box_clasp(P.bm, J.neck_frame(p, tan, w), clasp * 0.8, 5.6)   # as wide as the 5.5 mm straps it joins
    P.flush(force=True)
    n = max(k for k, _ in ranked(fr, L))
    for k, (F, e, W, sc) in ranked(fr, L):
        t = k / max(1, n)
        length = lerp(30.0, 7.0, t ** 1.2) * (1.0 if k % 2 == 0 else 0.72)
        top = hang_point(F, 1.9 * 2.2 / 2 + 0.15)
        items, acc = [], 0.0
        pear_w = lerp(4.6, 3.0, t)
        while acc + pear_w * 1.5 < length:
            items.append(dict(shape="round", W=1.8, mount="beads"))
            items.append(dict(shape="marquise", W=1.8, ratio=2.2, mount="beads"))
            acc += 1.8 + 1.8 * 2.2 + 1.2
        items.append(dict(shape="pear", W=pear_w, ratio=1.5, claws=3))
        J.strand(P, top, J.down_dir(F), F.col[2].xyz, items, gap=0.3, wire=0.16)
    J.stage_bust(at, L, drape=48)
    return P


def cascade_pear_earrings():
    """White gold. Three pears, articulated one under another, on a post."""
    P = J.Piece("white")
    for side in (-1, 1):
        x = side * PAIR
        top = Vector((x, 0, 2.6))
        items = [dict(shape="pear", W=4.4, ratio=1.25, point="down"),
                 dict(shape="pear", W=4.0, ratio=1.45, point="up"),
                 dict(shape="pear", W=5.8, ratio=1.5, point="up")]
        J.strand(P, top, DOWN, FRONT, items, gap=0.5, wire=0.24, follow=False)
        stud_post(P, Vector((x, 1.5, 0)))
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def lattice_bangle_pair():
    """Yellow gold. Two bangles: an open diagonal lattice of fine gold wires between two rails,
    a round diamond at every crossing."""
    J.set_detail("low")
    P = J.Piece("yellow")
    R, W, pitch = 31.5, 1.95, 2.25
    nsteps = int(TAU * R / pitch)
    for ox in (-8.0, 8.0):
        T = bangle_frame(ox, half_w=4.15 + 0.55, r_out=R + 1.0)

        def node(j, dx, r=R):
            a = TAU * j / nsteps
            return T @ Vector((dx, math.sin(a) * r, math.cos(a) * r)), (T.to_3x3() @ Vector((0, math.sin(a), math.cos(a)))).normalized(), \
                (T.to_3x3() @ Vector((0, math.cos(a), -math.sin(a)))).normalized()
        cols = {0: (-2.7, 0.0, 2.7), 1: (-1.35, 1.35)}
        for j in range(nsteps):
            for dx in cols[j % 2]:
                p, rad, tan = node(j, dx)
                M = J.frame_from(p, tan, rad)
                ol = P.stone(M, "round", W)
                J.beads(P.bm, M, ol, W)
                # lattice wires to the next step (diagonals)
                for dx2 in cols[(j + 1) % 2]:
                    if abs(dx2 - dx) < 1.4:
                        q = node(j + 1, dx2, R - 0.55)[0]
                        gems.add_tube(P.bm, node(j, dx, R - 0.55)[0], q, 0.16, segments=5)
            if j % 8 == 7:
                P.flush(force=True)
        for dx in (-4.15, 4.15):
            rail = [T @ Vector((dx, math.sin(a) * (R - 0.4), math.cos(a) * (R - 0.4))) for a in [TAU * i / 180 for i in range(180)]]
            gems.add_loop_tube(P.bm, rail, 0.55, segments=8, closed=True)
            P.flush(force=True)
    J.stage_pedestal()
    return P


TAU = 2 * math.pi


PIECES = {
    "graduated-riviera-necklace": graduated_riviera,
    "pear-riviera-necklace": pear_riviera,
    "marquise-riviera-necklace": marquise_riviera,
    "solitaire-drop-tennis-necklace": solitaire_drop,
    "line-drop-earrings": line_drop,
    "inside-out-hoop-earrings": inside_out_hoop,
    "orbit-halo-earrings": orbit_halo,
    "tennis-bangle-pair": tennis_bangle_pair,
    "cascade-pear-necklace": cascade_pear_necklace,
    "soleil-fringe-necklace": soleil_fringe,
    "emerald-teardrop-necklace": emerald_teardrop,
    "grand-waterfall-necklace": grand_waterfall,
    "cascade-pear-earrings": cascade_pear_earrings,
    "lattice-bangle-pair": lattice_bangle_pair,
}

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pieces2 import NEW  # noqa: E402  second shoot (27-11-2026)
PIECES.update(NEW)
from pieces3 import NEW3, snaps  # noqa: E402  third shoot (2-12-2026)
PIECES.update(NEW3)
from pieces4 import NEW4  # noqa: E402  fourth shoot (Sky Diamond Monday shoot)
PIECES.update(NEW4)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:]
    pid = argv[0]
    J.USE_MANNEQUIN = "--bust" not in argv
    P = PIECES[pid]()
    P.export(f"public/models/pieces/{pid}.glb")
    if "--snaps" in argv:
        snaps(argv[argv.index("--snaps") + 1])
    if "--preview" in argv:
        view = argv[argv.index("--view") + 1] if "--view" in argv else "front"
        J.preview(argv[argv.index("--preview") + 1], view)
