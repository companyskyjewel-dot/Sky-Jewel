"""
SJC third shoot (Drive 'Sky diamond (2-12-2026) Shoot'): 47 pieces, 45 of them rings.
Registered into gen_pieces.PIECES. Sizes are estimates from the photos + standard sizes.

Rings stand on the pedestal (z = 0): finger axis along X, the band circle in the YZ plane,
the centre stone on top. phi = angle round the band from the top (towards +Y).
"""
import math

import bmesh
from mathutils import Matrix, Vector

import gems
import jewel as J
from pieces2 import halo, lerp, outline_path, pave_row, rim, PAIR, RAINBOW

TAU = 2 * math.pi
X = Vector((1, 0, 0))
Y = Vector((0, 1, 0))
Z = Vector((0, 0, 1))
R_IN = 8.7          # inner radius, ~US 7 / India 14


def _f(v):
    return v if callable(v) else (lambda phi, v=v: v)


def _se(c, e):
    """superellipse coordinate"""
    return math.copysign(abs(c) ** (2.0 / e), c)


def bump(phi, c, w):
    """smooth 0..1 bump centred at phi=c, half width w"""
    d = abs(phi - c) / w
    return 0.0 if d >= 1 else 0.5 * (1 + math.cos(math.pi * d))


def taper(top, bottom, k=1.0):
    """value that goes from `top` (phi=0) to `bottom` (phi=pi)"""
    return lambda phi: lerp(bottom, top, ((1 + math.cos(phi)) / 2) ** k)


class Ring:
    def __init__(self, metal, r_in=R_IN, base=1.7):
        self.P = J.Piece(metal)
        self.metal = metal
        self.r = r_in
        self.C = Vector((0, 0, r_in + base))
        self.shanks = []

    # -- geometry of the band -------------------------------------------------
    @staticmethod
    def d(phi):
        return Vector((0, math.sin(phi), math.cos(phi)))

    def shank(self, width, thick, x=0.0, phi0=-math.pi, phi1=math.pi, e=2.6, ei=None, n=288, m=28,
              metal=None, r=None, lift=0.0, cap=True):
        """Sweep a rounded-rectangle profile round the finger. width/thick/x/lift: constants or
        f(phi). e: profile squareness (2 = ellipse, 4+ = flat); ei: inner-side squareness."""
        W, T, Xo, L = _f(width), _f(thick), _f(x), _f(lift)
        r0 = self.r if r is None else r
        ei = e if ei is None else ei
        closed = abs((phi1 - phi0) - TAU) < 1e-6
        if metal:
            self.P.use_metal(metal)
        bm = self.P.bm
        secs = []
        cnt = n if closed else max(8, int(n * (phi1 - phi0) / TAU) + 1)
        for i in range(cnt + (0 if closed else 1)):
            phi = phi0 + (phi1 - phi0) * i / cnt
            dd = self.d(phi)
            w, t, xc, lf = W(phi), T(phi), Xo(phi), L(phi)
            ring = []
            for k in range(m):
                a = TAU * k / m
                s = math.sin(a)
                u = _se(math.cos(a), e if s >= 0 else ei)
                v = _se(s, e if s >= 0 else ei)
                rad = r0 + lf + t / 2 + v * t / 2
                ring.append(bm.verts.new(self.C + Vector((xc + u * w / 2, 0, 0)) + dd * rad))
            secs.append(ring)
        pairs = list(zip(secs, secs[1:])) + ([(secs[-1], secs[0])] if closed else [])
        for a, b in pairs:
            for k in range(m):
                j = (k + 1) % m
                bm.faces.new((a[k], a[j], b[j], b[k]))
        if not closed and cap:
            bm.faces.new(list(reversed(secs[0])))
            bm.faces.new(secs[-1])
        self.P.flush(force=True)
        self.shanks.append((W, T, Xo, L, r0, e))
        if metal:
            self.P.use_metal(self.metal)
        return (W, T, Xo, L, r0, e)

    def surf(self, sh, phi, dx=0.0, above=0.0):
        """point on the outer surface of shank `sh` at angle phi, dx across the band"""
        W, T, Xo, L, r0, e = sh
        w, t = W(phi), T(phi)
        q = min(0.999, abs(2 * dx / max(w, 1e-6)))
        v = (1 - q ** e) ** (1 / e)
        dd = self.d(phi)
        return self.C + Vector((Xo(phi) + dx, 0, 0)) + dd * (r0 + L(phi) + t / 2 + v * t / 2 + above), dd

    def top_z(self, sh=None):
        sh = sh or self.shanks[0]
        return self.surf(sh, 0.0)[0].z

    # -- stones on the band ---------------------------------------------------
    def band_path(self, sh, phi0, phi1, dx=0.0, above=0.0):
        dx_ = _f(dx)

        def fn(t):
            phi = lerp(phi0, phi1, t)
            return self.surf(sh, phi, dx_(phi), above)
        return J.Path(fn, closed=abs((phi1 - phi0) - TAU) < 1e-6, n=900)

    def pave(self, sh, phi0, phi1, sw, rows=(0.0,), gap=0.12, colour=None, mount="beads", sink=0.0, metal=None):
        """pavé rows on the band from phi0 to phi1 (each row: dx across the band)"""
        if metal:
            self.P.use_metal(metal)
        for dx in rows:
            path = self.band_path(sh, phi0, phi1, dx, above=0.06 * sw - sink)
            J.path_row(self.P, path, lambda u, k: dict(shape="round", W=sw, colour=colour, mount=mount),
                       0, path.length, gap=gap, links=False)
        self.P.flush(force=True)
        if metal:
            self.P.use_metal(self.metal)

    def pave2(self, sh, phi0, phi1, sw, **kw):
        """the same pavé on both shoulders (phi0..phi1 and -phi1..-phi0)"""
        self.pave(sh, phi0, phi1, sw, **kw)
        self.pave(sh, -phi1, -phi0, sw, **kw)

    def pave_field(self, sh, dxs, lim, sw, skip=None, gap=0.14, metal=None):
        """pavé covering a patch of the band: rows across (dxs), each from -lim(dx) to lim(dx);
        each stone tilted to the surface; skip(p) -> True leaves a stone out"""
        P = self.P
        if metal:
            P.use_metal(metal)
        W, T, Xo, L, r0, e = sh
        for dx in dxs:
            lm = lim(dx)
            R = r0 + T(0) + 1.0
            dphi = (sw + gap) / R
            k = int(lm / dphi)
            for i in range(-k, k + 1):
                phi = i * dphi
                p, dd = self.surf(sh, phi, dx)
                a = self.surf(sh, phi, dx + 0.05)[0] - self.surf(sh, phi, dx - 0.05)[0]
                b = self.surf(sh, phi + 0.004, dx)[0] - self.surf(sh, phi - 0.004, dx)[0]
                n = a.cross(b).normalized()
                if n.dot(dd) < 0:
                    n = -n
                c = p + n * 0.05 * sw
                if skip and skip(c):
                    continue
                M = J.frame_from(c, b.normalized(), n)
                ol = P.stone(M, "round", sw)
                J.mount(P, M, ol, dict(W=sw, mount="beads"))
                P.flush()
        P.flush(force=True)
        if metal:
            P.use_metal(self.metal)

    def row(self, sh, phi0, phi1, spec, gap=0.1, above=0.0, dx=0.0, links=False):
        """any stones along the band: spec(u, k) -> stone dict (rot 0: stone +y across the band)"""
        path = self.band_path(sh, phi0, phi1, dx, above)
        fr = J.path_row(self.P, path, spec, 0, path.length, gap=gap, links=links)
        self.P.flush(force=True)
        return fr

    def channel(self, sh, phi0, phi1, sw, wall=0.55, spec=None, gap=0.04, depth=0.25, metal=None):
        """stones between two raised rails along the band"""
        spec = spec or (lambda u, k: dict(shape="round", W=sw, mount="channel"))
        W, T, Xo, L, r0, e = sh
        self.row(sh, phi0, phi1, spec, gap=gap, above=0.12 * sw - depth * sw * 0.2)
        hw = lambda phi: W(phi) / 2 - wall / 2
        for s in (-1, 1):
            self.shank(wall, lambda phi: T(phi) + 0.22 * sw, x=lambda phi, s=s: Xo(phi) + s * hw(phi),
                       phi0=phi0 - 0.03, phi1=phi1 + 0.03, e=3.0, r=r0, lift=L, metal=metal, n=200, m=14)

    # -- the head -------------------------------------------------------------
    def frame(self, c, ew=False, rot=0.0):
        M = J.frame_from(c, X if ew else Y, Z)       # north-south: long axis along the finger
        return M @ Matrix.Rotation(math.radians(rot), 4, 'Z')

    def centre(self, shape, W, ratio=1.0, colour=None, ew=False, rot=0.0, claws=4, mount=None,
               metal=None, gz=None, at=None, posts=True, basket=True):
        """centre stone in its setting; gz = girdle height (default: raised claw setting)"""
        P = self.P
        if metal:
            P.use_metal(metal)
        top = self.top_z()
        if gz is None:
            gz = top + 0.36 * W + 0.9
        c = Vector((0, 0, gz)) if at is None else at
        M = self.frame(c, ew, rot)
        ol = P.stone(M, shape, W, ratio, colour)
        if mount in ("bezel", "pave", "channel", "beads"):
            J.mount(P, M, ol, dict(W=W, mount=mount, claws=claws))
        else:
            if basket:
                J.basket(P.bm, M, ol, W)
            pts = J.claws_for(ol, claws)
            for x, y in pts:
                J.prong(P.bm, M, x, y, W, r=0.075, bead=0.1, depth=0.5)
            for x, y in J.v_tips_for(ol):
                J.v_prong(P.bm, M, x, y, W)
            if posts:      # claws run on down into the band
                for x, y in pts:
                    b = M @ (Vector((x * 0.78, y * 0.78, -0.5)) * W)
                    tgt = Vector((b.x * 0.6, b.y * 0.85, 0))
                    tgt.z = self.C.z + math.sqrt(max(1.0, (self.r + 1.0) ** 2 - tgt.y ** 2))
                    if tgt.z < b.z:
                        gems.add_tube(P.bm, b, tgt, 0.075 * W, 0.09 * W, segments=10)
                        gems.add_sphere(P.bm, b, 0.075 * W, seg=10)
        P.flush(force=True)
        if metal:
            P.use_metal(self.metal)
        return M, ol

    def halo(self, M, ol, W, sw, off=0.3, rows=1, drop=None, metal=None, gallery=True):
        P = self.P
        if metal:
            P.use_metal(metal)
        drop = 0.12 * W if drop is None else drop
        Mh = M @ Matrix.Translation((0, 0, -drop))
        o = halo(P, Mh, ol, W, off, sw, rows=rows, gap=0.1)
        if gallery:
            J.basket(P.bm, Mh @ Matrix.Translation((0, 0, -0.5 * sw)), ol, W + 2 * o - 0.4, depth=0.32 * W / (W + 2 * o), wall=0.05)
        P.flush(force=True)
        if metal:
            P.use_metal(self.metal)
        return o

    def done(self):
        # rings: the viewer hangs them, tilted, round the waist of a lacquered chess-king stand.
        # The marker sits at the band's centre; its name carries the inner radius (x100).
        J.marker(f"StageRef_king_{round(self.r * 100)}", self.C.copy())
        return self.P


# ---------------------------------------------------------------------------
# preview: 4 views (front, side, top, three-quarter), each fitted to the piece
# ---------------------------------------------------------------------------

def snaps(prefix, views=("front", "side", "top", "three")):
    import bpy
    import os
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.render.resolution_x = scene.render.resolution_y = 700
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_specular_highlight = 'STUDIO', 'OBJECT', True
    cols = dict(white=(0.82, 0.84, 0.88), white_frosted=(0.6, 0.62, 0.66), yellow=(0.95, 0.7, 0.3), rose=(0.93, 0.6, 0.52),
                emerald=(0.1, 0.6, 0.3), mint=(0.3, 0.85, 0.65), sapphire=(0.15, 0.25, 0.85), ruby=(0.8, 0.05, 0.15),
                yellowgem=(1.0, 0.8, 0.1), pink=(0.95, 0.4, 0.6), blush=(0.95, 0.6, 0.55), orange=(1, 0.45, 0.1),
                green=(0.2, 0.7, 0.25), teal=(0.1, 0.7, 0.7), violet=(0.5, 0.2, 0.8))
    for o in scene.objects:
        n = o.name
        if n.startswith("Metal_"):
            c = cols.get(n[6:], (0.8, 0.8, 0.8))
        elif n.startswith("Gem_"):
            k = n.split("_")[1]
            c = cols.get("yellowgem" if k == "yellow" else k, (0.5, 0.5, 0.5))
        elif n.startswith("Stone"):
            c = (0.75, 0.9, 1.0)
        else:
            c = (0.3, 0.3, 0.35)
        o.color = (*c, 1.0)
    pts = []
    for o in scene.objects:
        if o.type == 'MESH' and not o.name.startswith("Stage"):
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    c = sum(pts, Vector()) / len(pts)
    dirs = dict(front=Vector((0, -1, 0.12)), side=Vector((1, 0, 0.12)), top=Vector((0, -0.02, 1)),
                three=Vector((0.75, -0.9, 0.7)))
    cam_d = bpy.data.cameras.new("snap")
    cam_d.type = 'ORTHO'
    cam_d.clip_start, cam_d.clip_end = 0.1, 1e6
    cam = bpy.data.objects.new("snap", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    out = []
    for v in views:
        d = dirs[v].normalized()
        right = (-d).cross(Z)
        if right.length < 1e-6:
            right = X.copy()
        right.normalize()
        up = right.cross(-d).normalized()
        ext = max(max(abs((p - c).dot(right)), abs((p - c).dot(up))) for p in pts)
        cam_d.ortho_scale = ext * 2.2
        Mc = Matrix((right, up, d)).transposed().to_4x4()
        Mc.translation = c + d * 400
        cam.matrix_world = Mc
        f = os.path.abspath(f"{prefix}-{v}.png")
        scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        out.append(f)
    print("SNAPS", " ".join(out), flush=True)


# ---------------------------------------------------------------------------
# more helpers
# ---------------------------------------------------------------------------

def polar_path(M, rfn, dz=0.0, n=900):
    """closed path round the centre of frame M: radius rfn(theta) in M's plane"""
    def fn(t):
        a = TAU * t
        r = rfn(a)
        return M @ Vector((r * math.cos(a), r * math.sin(a), dz)), M.col[2].xyz.normalized()
    return J.Path(fn, closed=True, n=n)


def polar_disc(bm, M, rfn, dz0, dz1, n=180):
    """a plate (outline rfn(theta)) between heights dz0 < dz1 in frame M"""
    def p(i, z):
        a = TAU * i / n
        return M @ Vector((rfn(a) * math.cos(a), rfn(a) * math.sin(a), z))
    lo = [bm.verts.new(p(i, dz0)) for i in range(n)]
    hi = [bm.verts.new(p(i, dz1)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(hi)


def wire(P, pts, r, closed=False, seg=10):
    gems.add_loop_tube(P.bm, pts, r, segments=seg, closed=closed)
    P.flush(force=True)


def arc_pts(a, b, lift, n=12):
    """points from a to b arching `lift` (a vector) at the middle"""
    return [a.lerp(b, i / n) + lift * math.sin(math.pi * i / n) for i in range(n + 1)]


def side_stone(g, M, shape, W, ratio=1.0, lx=0.0, ly=0.0, dz=0.0, rot=0.0, colour=None, claws=4, mount=None,
               metal=None, tilt=0.0):
    """a stone beside the centre (offset in the centre's frame; tilt: degrees about local y)"""
    P = g.P
    if metal:
        P.use_metal(metal)
    Ms = M @ Matrix.Translation((lx, ly, dz)) @ Matrix.Rotation(math.radians(tilt), 4, 'Y') @ Matrix.Rotation(math.radians(rot), 4, 'Z')
    ol = P.stone(Ms, shape, W, ratio, colour)
    J.mount(P, Ms, ol, dict(W=W, mount=mount, claws=claws))
    P.flush(force=True)
    if metal:
        P.use_metal(g.metal)
    return Ms, ol


def radial_row(P, path, W, ratio, colour=None, gap=0.08, mount="channel"):
    """baguettes standing radially round a path (sunburst halos)"""
    J.path_row(P, path, lambda u, k: dict(shape="baguette", W=W, ratio=ratio, colour=colour, mount=mount),
               0, path.length, gap=gap, links=False)
    P.flush(force=True)


def env(phi, lim):
    """1 at the top, easing to 0 at |phi| = lim"""
    return 0.0 if abs(phi) >= lim else math.cos(0.5 * math.pi * phi / lim) ** 2


def two_strands(g, A, lim, width, thick, cross_lift=0.3, n_twist=None, e=2.6, metal=None, base_w=None, base_t=None):
    """two strands that part over the top (|phi| < lim) and merge into one shank below.
    n_twist: strands twist round each other (else they cross once, at the top)."""
    if n_twist:
        xf = lambda phi: A * math.sin(n_twist * phi) * env(phi, lim)
        lf = lambda phi: cross_lift * math.cos(n_twist * phi) * env(phi, lim)
    else:
        xf = lambda phi: A * math.sin(math.pi * phi / lim) if abs(phi) < lim else 0.0
        lf = lambda phi: cross_lift * bump(phi, 0, lim * 0.35)
    a = g.shank(width, thick, x=xf, lift=lf, phi0=-lim, phi1=lim, e=e, metal=metal)
    b = g.shank(width, thick, x=lambda phi: -xf(phi), lift=lambda phi: -lf(phi), phi0=-lim, phi1=lim, e=e, metal=metal)
    g.shank(base_w or width * 1.15, base_t or thick, phi0=lim - 0.02, phi1=TAU - lim + 0.02, e=e, metal=metal)
    return a, b


# ---------------------------------------------------------------------------
# earrings + necklace
# ---------------------------------------------------------------------------

def oval_drop_huggies():
    """Yellow gold. Small huggie hoops; from each a bright oval held east-west in eight claws."""
    from pieces2 import huggie_path
    P = J.Piece("yellow")
    R = 5.2
    for side in (-1, 1):
        x = side * PAIR
        for dx in (-0.55, 0.55):
            rim(P, huggie_path(x, R, 0, 360, dx=dx), 0.62, n=120)
        gems.add_tube(P.bm, Vector((x, 0, 0)), Vector((x, 0, -1.2)), 0.5, segments=10)
        bot = Vector((x, 0, -2 * R - 0.4))
        J.jump_ring(P.bm, bot + Vector((0, 0, -0.9)), Y, 0.9, 0.32)
        W, ratio = 5.0, 1.38
        c = bot + Vector((0, 0, -1.9 - W / 2))
        M = J.frame_from(c, X, -Y) @ Matrix.Rotation(math.radians(90), 4, 'Z')
        ol = P.stone(M, "oval", W, ratio)
        J.basket(P.bm, M, ol, W)
        for i in range(8):
            px, py = ol(TAU * (i + 0.5) / 8)
            J.prong(P.bm, M, px, py, W, r=0.055, bead=0.075)
        gems.add_tube(P.bm, bot + Vector((0, 0, -1.6)), c + Vector((0, 0, W / 2 + 0.05)), 0.35, segments=8)
        P.flush(force=True)
    J.stage_ears(P, PAIR)
    return P


def pear_solitaire_necklace():
    """Yellow gold fine cable chain; a pear diamond set sideways (east-west) in white claws,
    the chain joined straight to both ends of its setting."""
    P = J.Piece("yellow")
    L, clasp = 420.0, 7.0
    at = J.neck_curve(L)
    W, ratio = 6.2, 1.45
    P.use_metal("white")
    fr = J.necklace_row(P, at, L, clasp, lambda w, k: dict(shape="pear", W=W, ratio=ratio, rot=90, claws=3),
                        end=W * ratio / 2 + 0.05, links=False)
    P.use_metal("yellow")
    F, e, _, sc = fr[0]
    for s in (-1, 1):
        p, tan, w = at(sc + s * (e + 0.55))
        ax = tan.cross(Z)
        J.jump_ring(P.bm, p, ax.normalized() if ax.length > 1e-6 else Y, 0.55, 0.24)
    J.chain(P.bm, at, clasp / 2, sc - e - 1.0, wire=0.22, link_len=1.45)
    P.flush(force=True)
    J.chain(P.bm, at, sc + e + 1.0, L - clasp / 2, wire=0.22, link_len=1.45)
    P.flush(force=True)
    p, tan, w = at(0.0)
    J.box_clasp(P.bm, J.neck_frame(p, tan, w), clasp * 0.8, 1.6)
    P.flush(force=True)
    J.stage_bust(at, L, drape=10)
    return P


# ---------------------------------------------------------------------------
# rings
# ---------------------------------------------------------------------------

def slim(g, w=2.0, t=1.6, metal=None):
    return g.shank(taper(w, w + 0.2), taper(t, t + 0.2), e=2.4, metal=metal)


def classic_solitaire_yellow():
    g = Ring("yellow")
    slim(g)
    g.centre("round", 6.5, metal="white")
    return g.done()


def rose_solitaire_ring():
    g = Ring("rose")
    slim(g, 1.9, 1.5)
    g.centre("round", 6.2, metal="white")
    return g.done()


def pave_solitaire_yellow():
    g = Ring("yellow")
    sh = g.shank(taper(2.3, 2.1), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.42, 2.05, 1.25, metal="white")
    g.centre("round", 6.5, claws=6, metal="white")
    return g.done()


def asscher_pave_ring_white():
    g = Ring("white")
    sh = g.shank(taper(2.3, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.45, 1.95, 1.25)
    g.centre("emerald", 6.0, 1.0)
    return g.done()


def cushion_pave_solitaire_yellow():
    g = Ring("yellow")
    sh = g.shank(taper(2.2, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.42, 2.0, 1.2, metal="white")
    g.centre("cushion", 5.6, 1.08, metal="white")
    return g.done()


def oval_pave_solitaire_yellow():
    g = Ring("yellow")
    sh = g.shank(taper(2.2, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.48, 1.9, 1.2, metal="white")
    g.centre("oval", 5.6, 1.42, metal="white")
    return g.done()


def pave_shoulder_solitaire_rose():
    g = Ring("rose")
    sh = g.shank(taper(2.4, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.42, 1.55, 1.3, metal="white")
    g.centre("round", 6.5, metal="white")
    return g.done()


def cushion_halo_ring_yellow():
    g = Ring("yellow")
    slim(g)
    W = 5.6
    M, ol = g.centre("cushion", W, 1.05, metal="white", gz=g.top_z() + 0.36 * W + 1.7, posts=False)
    g.halo(M, ol, W, 1.35, metal="white")
    return g.done()


def cushion_halo_ring_rose():
    g = Ring("rose")
    sh = g.shank(taper(2.3, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.5, 1.75, 1.2, metal="white")
    W = 5.4
    M, ol = g.centre("cushion", W, 1.0, metal="white", gz=g.top_z() + 0.36 * W + 1.7, posts=False)
    g.halo(M, ol, W, 1.3, metal="white")
    return g.done()


def oval_halo_ring_rose():
    g = Ring("rose")
    sh = g.shank(taper(2.0, 1.9), taper(1.6, 1.6), e=3.0)
    g.pave2(sh, 0.5, 2.2, 1.1, metal="white")
    W = 5.2
    M, ol = g.centre("oval", W, 1.4, metal="white", gz=g.top_z() + 0.36 * W + 1.6, posts=False)
    g.halo(M, ol, W, 1.15, metal="white")
    return g.done()


def pear_halo_ring_rose():
    g = Ring("rose")
    slim(g, 2.0, 1.6)
    W = 5.4
    M, ol = g.centre("pear", W, 1.45, claws=3, metal="white", gz=g.top_z() + 0.36 * W + 1.6, posts=False)
    g.halo(M, ol, W, 1.15, metal="white")
    return g.done()


def emerald_cut_halo_ring():
    g = Ring("yellow")
    slim(g, 2.0, 1.6)
    W = 5.4
    M, ol = g.centre("emerald", W, 1.4, metal="white", gz=g.top_z() + 0.36 * W + 1.7, posts=False)
    g.halo(M, ol, W, 1.15, metal="white")
    return g.done()


def ruby_halo_ring():
    """Yellow gold. A large cushion ruby in claws inside a halo of big round diamonds."""
    g = Ring("yellow")
    g.shank(taper(2.6, 2.3), taper(1.8, 1.8), e=2.6)
    W = 8.6
    M, ol = g.centre("cushion", W, 1.22, colour="ruby", gz=g.top_z() + 0.36 * W + 1.4, posts=False)
    g.halo(M, ol, W, 2.4, off=0.45, drop=0.6)
    return g.done()


def flower_halo_ring():
    """Rose & white gold. A round centre in a halo, inside an eight-petal pavé flower framed in rose gold."""
    g = Ring("rose")
    g.shank(taper(2.4, 2.0), taper(1.7, 1.7), e=2.8)
    W = 5.2
    gz = g.top_z() + 2.6
    M, ol = g.centre("round", W, metal="white", gz=gz, posts=False)
    P = g.P
    P.use_metal("white")
    halo(P, M @ Matrix.Translation((0, 0, -0.5)), ol, W, 0.3, 1.2, rows=1, gap=0.1)
    lobe = lambda a: abs(math.cos(4 * a)) ** 0.7
    for r0, amp, sw in ((4.75, 0.45, 1.1), (5.85, 1.05, 1.1)):
        path = polar_path(M, lambda a, r0=r0, amp=amp: r0 + amp * lobe(a), dz=-0.75)
        J.path_row(P, path, lambda u, k, sw=sw: dict(shape="round", W=sw, mount="beads"), 0, path.length, gap=0.12, links=False)
        P.flush(force=True)
    P.use_metal("rose")
    rfn = lambda a: 6.95 + 1.3 * lobe(a)
    edge = polar_path(M, rfn, dz=-0.85)
    wire(P, [edge.at(i * edge.length / 240)[0] for i in range(240)], 0.42, closed=True)
    polar_disc(P.bm, M, lambda a: rfn(a) - 0.1, -1.9, -1.1)
    P.flush(force=True)
    return g.done()


def sunburst_halo_ring():
    """Yellow & white gold. A round centre ringed by marquise petals, small rounds between their tips;
    pavé shoulders on a yellow band."""
    g = Ring("yellow")
    sh = g.shank(taper(2.2, 2.0), taper(1.7, 1.7), e=3.0)
    g.pave2(sh, 0.6, 1.8, 1.15, metal="white")
    W = 4.8
    M, ol = g.centre("round", W, metal="white", gz=g.top_z() + 0.36 * W + 1.9, posts=False)
    P = g.P
    P.use_metal("white")
    n, mw, mr = 12, 1.4, 2.6
    R = W / 2 + 0.25 + mw * mr / 2
    for i in range(n):
        a = TAU * i / n
        Ms = M @ Matrix.Translation((R * math.cos(a), R * math.sin(a), -0.45)) @ Matrix.Rotation(a - math.pi / 2, 4, 'Z')
        o = P.stone(Ms, "marquise", mw, mr)
        J.mount(P, Ms, o, dict(W=mw, mount="beads", claws=4))
        a2 = a + math.pi / n
        R2 = R + 0.75
        Mr = M @ Matrix.Translation((R2 * math.cos(a2), R2 * math.sin(a2), -0.6))
        o = P.stone(Mr, "round", 1.15)
        J.mount(P, Mr, o, dict(W=1.15, mount="beads"))
        P.flush()
    J.basket(P.bm, M @ Matrix.Translation((0, 0, -1.2)), ol, 2 * R + 1.0, depth=0.18, wall=0.04)
    P.flush(force=True)
    P.use_metal("yellow")
    return g.done()


def half_eternity_band_yellow():
    g = Ring("yellow")
    sh = g.shank(taper(2.6, 2.3), taper(1.8, 1.8), e=3.0)
    g.row(sh, -1.25, 1.25, lambda u, k: dict(shape="round", W=3.1, claws=4), gap=0.06, above=0.35)
    return g.done()


def channel_band_rose():
    g = Ring("rose")
    sh = g.shank(taper(4.8, 3.8), taper(2.1, 1.8), e=4.0)
    g.channel(sh, -0.95, 0.95, 3.3, wall=0.7)
    return g.done()


def frosted_band_white():
    """White gold band, polished edges with a frosted (satin) centre stripe."""
    g = Ring("white")
    g.shank(5.0, 1.8, e=3.6)
    g.shank(3.2, 1.86, e=5.0, metal="white_frosted")
    return g.done()


def wide_band_solitaire_yellow():
    """Yellow gold. A broad flat band, a round brilliant in white claws sitting low on top."""
    g = Ring("yellow")
    g.shank(taper(6.2, 4.0), taper(1.9, 1.7), e=4.0)
    W = 5.4
    g.centre("round", W, metal="white", gz=g.top_z() + 0.36 * W + 0.15, posts=False)
    return g.done()


def flush_solitaire_band_white():
    g = Ring("white")
    g.shank(taper(3.6, 3.2), taper(2.0, 1.8), e=3.6)
    W = 4.6
    g.centre("round", W, gz=g.top_z() + 0.36 * W + 0.2, posts=False)
    return g.done()


def east_west_emerald_band():
    """Yellow gold. A broad band, widest at the top, an emerald cut set across it in a flush collar."""
    g = Ring("yellow")
    g.shank(taper(7.0, 3.2, 1.5), taper(2.3, 1.8), e=4.0)
    W = 4.2
    g.centre("emerald", W, 1.5, ew=True, gz=g.top_z() + 0.05, mount="bezel")
    return g.done()


def princess_tension_band_white():
    """White gold. A flat band open at the top; a princess cut held between its two raised ends."""
    g = Ring("white")
    W = 5.0
    rr = g.r + 2.2
    pe = math.asin((W / 2 + 0.15) / rr)
    g.shank(4.6, 2.2, phi0=pe, phi1=TAU - pe, e=4.5)
    for a, b in ((pe, pe + 0.16), (TAU - pe - 0.16, TAU - pe)):
        g.shank(4.6, 2.9, phi0=a, phi1=b, e=4.5, n=40)
    g.centre("princess", W, mount="pave", gz=g.top_z() - 0.35)
    return g.done()


def emerald_three_stone_white():
    g = Ring("white")
    slim(g, 2.2, 1.7)
    W = 5.8
    M, ol = g.centre("emerald", W, 1.4)
    for s in (-1, 1):
        side_stone(g, M, "baguette", 2.8, 1.45, lx=s * (W / 2 + 1.75), dz=-0.5, tilt=s * 10)
    return g.done()


def yellow_sapphire_three_stone_ring():
    g = Ring("yellow")
    slim(g, 2.4, 1.8)
    W = 7.0
    M, ol = g.centre("emerald", W, 1.38, colour="yellow")
    for s in (-1, 1):
        side_stone(g, M, "trillion", 4.6, lx=s * (W / 2 + 2.15), dz=-0.6, rot=s * 90, claws=3, tilt=s * 12)
    return g.done()


def toi_et_moi_pear_radiant():
    """Yellow gold. A pear and a radiant cut side by side on a slim band."""
    g = Ring("yellow")
    slim(g, 1.9, 1.6)
    gz = g.top_z() + 0.36 * 5.2 + 0.9
    g.centre("cushion", 4.9, 1.32, at=Vector((0, -2.75, gz)))
    g.centre("pear", 4.9, 1.5, claws=3, at=Vector((0, 2.75, gz)), rot=180)
    return g.done()


def princess_channel_ring():
    """White gold. Three princess cuts in claws; channel-set princesses down the shoulders."""
    g = Ring("white")
    sh = g.shank(taper(3.0, 2.2), taper(1.9, 1.7), e=3.4)
    for a, b in ((0.62, 1.55), (-1.55, -0.62)):
        g.channel(sh, a, b, 2.0, wall=0.5, spec=lambda u, k: dict(shape="princess", W=2.0, mount="channel"))
    W = 5.4
    M, ol = g.centre("princess", W)
    for s in (-1, 1):
        side_stone(g, M, "princess", 4.0, lx=s * (W / 2 + 2.25), dz=-0.55, tilt=s * 12)
    return g.done()


def split_shank_solitaire():
    """Yellow & white gold. A round centre on a shank that splits into two pavé bands at the top."""
    g = Ring("yellow")
    xf = lambda phi: 1.85 * env(phi, 1.7)
    a = g.shank(1.6, taper(1.6, 1.8), x=xf, phi0=-1.7, phi1=1.7, e=3.0)
    b = g.shank(1.6, taper(1.6, 1.8), x=lambda phi: -xf(phi), phi0=-1.7, phi1=1.7, e=3.0)
    g.shank(2.2, 1.8, phi0=1.68, phi1=TAU - 1.68, e=3.0)
    for sh in (a, b):
        g.pave2(sh, 0.38, 1.3, 1.1, metal="white")
    g.centre("round", 6.5, metal="white")
    return g.done()


def triple_row_solitaire_ring():
    """White gold. Three pavé bands side by side; the outer two bow out round a round centre."""
    g = Ring("white")
    shs = [g.shank(1.75, 1.6, x=0.0, e=3.0)]
    for s in (-1, 1):
        shs.append(g.shank(1.75, 1.6, x=lambda phi, s=s: s * (2.25 + 1.6 * bump(phi, 0, 0.75)), e=3.0))
    g.pave2(shs[0], 0.42, 1.5, 1.15)
    for sh in shs[1:]:
        g.pave(sh, -1.5, 1.5, 1.15)
    g.centre("round", 5.8)
    return g.done()


def twist_pave_band():
    """White gold. Two strands twisting round each other over the top: one polished, one pavé."""
    g = Ring("white")
    a, b = two_strands(g, 1.0, 1.75, 1.7, 1.5, n_twist=3.6, cross_lift=0.35)
    g.pave(a, -1.5, 1.5, 1.05)
    return g.done()


def twist_solitaire_ring():
    g = Ring("white")
    a, b = two_strands(g, 1.0, 1.75, 1.7, 1.5, n_twist=3.6, cross_lift=0.35)
    for sh in (a, b):
        g.pave2(sh, 0.45, 1.5, 1.05)
    g.centre("round", 6.3)
    return g.done()


def crossover_pave_ring():
    """White gold. Two pavé ribbons crossing in an open X over the top of a broad band."""
    g = Ring("white")
    a, b = two_strands(g, 3.0, 1.45, 2.4, 1.7, cross_lift=0.55, base_w=2.8)
    g.pave(a, -1.3, 1.3, 1.25)
    g.pave2(b, 0.3, 1.3, 1.25)
    return g.done()


def bypass_halo_ring():
    """Yellow & white gold. A round centre in a halo on a bypass band, one arm paved."""
    g = Ring("yellow")
    sh = g.shank(2.0, taper(1.6, 1.8), x=lambda phi: 4.4 * math.sin(phi) * env(phi, 2.3), e=3.0)
    g.pave(sh, 0.55, 1.75, 1.1, metal="white")
    W = 5.6
    M, ol = g.centre("round", W, metal="white", gz=g.top_z() + 0.36 * W + 1.6, posts=False)
    g.halo(M, ol, W, 1.15, metal="white")
    return g.done()


def marquise_bypass_ring():
    """Yellow gold. A marquise held on the diagonal between the two crossing ends of the band."""
    g = Ring("yellow")
    W, ratio = 5.2, 2.0
    gz = g.r + g.C.z + 1.9 + 1.3
    M = g.frame(Vector((0, 0, gz)), rot=40)
    P = g.P
    ol = P.stone(M, "marquise", W, ratio)
    J.basket(P.bm, M, ol, W, depth=0.45)
    tips = [M @ (Vector((0, s * ratio * 0.5, -0.05)) * W) for s in (1, -1)]
    for x, y in J.v_tips_for(ol):
        J.v_prong(P.bm, M, x, y, W)
    P.flush(force=True)
    rr = g.r + 1.9
    pa = math.asin(max(-0.95, min(0.95, tips[0].y / rr)))
    pb = math.asin(max(-0.95, min(0.95, tips[1].y / rr)))
    lo, hi = min(pa, pb), max(pa, pb)
    t_hi = tips[0] if pa > pb else tips[1]
    t_lo = tips[1] if pa > pb else tips[0]

    def wrap(phi):
        return phi - TAU if phi > math.pi else phi

    def xf(phi):
        phi = wrap(phi)
        if phi >= 0:
            return t_hi.x * env(phi - hi, 2.0) if phi > hi else t_hi.x
        return t_lo.x * env(lo - phi, 2.0) if phi < lo else t_lo.x

    def lf(phi):
        phi = wrap(phi)
        top = max(0.0, (gz - 0.4 * W) - (g.C.z + rr * math.cos(phi)))
        return top * (bump(phi, hi, 0.9) if phi >= 0 else bump(phi, lo, 0.9))
    g.shank(taper(2.6, 2.0), 1.9, x=xf, lift=lf, phi0=hi, phi1=TAU + lo, e=3.2)
    return g.done()


def emerald_baguette_halo_ring():
    """Yellow gold. A mint emerald in a yellow bezel, framed by a halo of radial baguettes between
    two gold rims; a split shank."""
    g = Ring("yellow")
    xf = lambda phi: 1.6 * env(phi, 1.4)
    g.shank(1.5, taper(1.7, 1.9), x=xf, phi0=-1.4, phi1=1.4, e=2.6)
    g.shank(1.5, taper(1.7, 1.9), x=lambda phi: -xf(phi), phi0=-1.4, phi1=1.4, e=2.6)
    g.shank(2.6, 1.9, phi0=1.38, phi1=TAU - 1.38, e=2.6)
    W, ratio = 8.6, 1.28
    gz = g.top_z() + 3.2
    M, ol = g.centre("emerald", W, ratio, colour="mint", mount="bezel", gz=gz)
    P = g.P
    bw, br = 1.25, 2.4
    Mh = M @ Matrix.Translation((0, 0, -0.35))
    radial_row(P, outline_path(Mh, ol, W, 0.45 + bw * br / 2), bw, br)
    rim(P, outline_path(Mh, ol, W, 0.35, dz=-0.1), 0.35)
    rim(P, outline_path(Mh, ol, W, 0.55 + bw * br, dz=-0.1), 0.42)
    J.basket(P.bm, Mh @ Matrix.Translation((0, 0, -0.3)), ol, W + 2 * (0.6 + bw * br), depth=0.25, wall=0.04)
    P.flush(force=True)
    return g.done()


def yellow_sapphire_baguette_halo_ring():
    """Yellow & white gold. A yellow sapphire in a bezel inside a wide sunburst of baguettes
    in a white frame; slim yellow split shoulders."""
    g = Ring("yellow")
    xf = lambda phi: 1.4 * env(phi, 1.3)
    g.shank(1.5, taper(1.7, 1.9), x=xf, phi0=-1.3, phi1=1.3, e=2.6)
    g.shank(1.5, taper(1.7, 1.9), x=lambda phi: -xf(phi), phi0=-1.3, phi1=1.3, e=2.6)
    g.shank(2.4, 1.9, phi0=1.28, phi1=TAU - 1.28, e=2.6)
    W, ratio = 7.4, 1.32
    gz = g.top_z() + 3.0
    P = g.P
    M, ol = g.centre("cushion", W, ratio, colour="yellow", mount="bezel", gz=gz, metal="white")
    P.use_metal("white")
    Mh = M @ Matrix.Translation((0, 0, -0.3))
    o = 0.45
    for bw, br in ((1.15, 2.2), (1.15, 2.0)):
        radial_row(P, outline_path(Mh, ol, W, o + bw * br / 2), bw, br, gap=0.06)
        o += bw * br + 0.12
    rim(P, outline_path(Mh, ol, W, 0.32, dz=-0.1), 0.3)
    rim(P, outline_path(Mh, ol, W, o + 0.15, dz=-0.15), 0.5)
    J.basket(P.bm, Mh @ Matrix.Translation((0, 0, -0.3)), ol, W + 2 * o, depth=0.22, wall=0.04)
    P.flush(force=True)
    P.use_metal("yellow")
    return g.done()


def emerald_bezel_baguette_ring():
    """Yellow gold. A mint cushion emerald in a gold bezel, two baguettes set across the band
    on each side; a broad shank."""
    g = Ring("yellow")
    g.shank(taper(4.2, 2.8), taper(2.0, 1.8), e=3.4)
    W = 7.2
    M, ol = g.centre("cushion", W, 1.0, colour="mint", mount="bezel", gz=g.top_z() + 0.45 * W)
    for s in (-1, 1):
        for i, lx in enumerate((W / 2 + 1.2, W / 2 + 2.85)):
            side_stone(g, M, "baguette", 1.45, 2.6, lx=s * lx, dz=-0.7 - 0.6 * i, mount="bezel", tilt=s * (10 + 8 * i))
    return g.done()


def sapphire_deco_ring():
    """White gold. A long emerald-cut sapphire flanked by stepped baguettes, art deco."""
    g = Ring("white")
    g.shank(taper(3.0, 2.2), taper(1.9, 1.7), e=3.2)
    W, ratio = 7.6, 1.42
    M, ol = g.centre("emerald", W, ratio, colour="sapphire")
    for s in (-1, 1):
        for i, r in enumerate((4.6, 3.6, 2.6)):
            side_stone(g, M, "baguette", 1.75, r, lx=s * (W / 2 + 1.25 + i * 1.95), dz=-0.6 - 0.55 * i,
                       mount="channel", tilt=s * (8 + 7 * i))
    return g.done()


def radiant_vintage_ring():
    """White gold. An elongated radiant in claws on a band of bezel-set rounds."""
    g = Ring("white")
    sh = g.shank(taper(2.0, 1.8), taper(1.6, 1.6), e=2.8)
    for a, b in ((0.55, 2.2), (-2.2, -0.55)):
        g.row(sh, a, b, lambda u, k: dict(shape="round", W=1.9, mount="bezel"), gap=0.45, above=0.2)
    g.centre("cushion", 5.6, 1.32)
    return g.done()


def oval_hidden_halo_yellow():
    """Yellow & white gold. An oval in white claws with a hidden halo under it; spaced diamonds
    along a slim yellow band."""
    g = Ring("yellow")
    sh = g.shank(taper(2.0, 1.9), taper(1.6, 1.6), e=2.8)
    g.P.use_metal("white")
    for a, b in ((0.55, 2.4), (-2.4, -0.55)):
        g.row(sh, a, b, lambda u, k: dict(shape="round", W=1.5, mount="beads"), gap=1.0, above=0.12)
    g.P.use_metal("yellow")
    W = 6.0
    M, ol = g.centre("oval", W, 1.45, metal="white")
    g.halo(M, ol, W, 0.95, off=-0.35, drop=0.36 * W, metal="white", gallery=False)
    return g.done()


def rainbow_sapphire_eternity_ring():
    """Yellow gold. Rainbow ovals all the way round in gold claws, a small diamond between each."""
    g = Ring("yellow")
    sh = g.shank(2.6, 1.3, e=3.0)
    cols = ["sapphire", "teal", "green", "yellow", "orange", "ruby", "pink", "violet"]

    def spec(u, k):
        if k % 2:
            return dict(shape="round", W=1.7, mount="beads")
        return dict(shape="oval", W=2.9, ratio=1.32, rot=90, colour=cols[(k // 2) % len(cols)], claws=4)
    g.row(sh, -math.pi, math.pi, spec, gap=0.08, above=0.55)
    return g.done()


def rainbow_baguette_band():
    """Yellow gold. A broad band: a channel of rainbow baguettes set across it between two pavé rows."""
    g = Ring("yellow")
    sh = g.shank(taper(7.4, 3.6, 1.6), taper(2.2, 1.8), e=4.0)
    cols = ["pink", "ruby", "violet", "sapphire", "teal", "green", "yellow", "orange"]

    def spec(u, k):
        return dict(shape="baguette", W=1.55, ratio=2.4, colour=cols[min(len(cols) - 1, int(u * len(cols)))], mount="channel")
    g.row(sh, -0.68, 0.68, spec, gap=0.06, above=-0.1)
    g.P.use_metal("white")
    for dx in (-2.75, 2.75):
        g.row(sh, -0.68, 0.68, lambda u, k: dict(shape="round", W=1.1, mount="beads"), gap=0.1, dx=dx, above=0.0)
    g.P.use_metal("yellow")
    return g.done()


def sculpted_pave_ring():
    """White gold. A broad domed band paved across its crown; a round brilliant set into the centre."""
    g = Ring("white")
    sh = g.shank(taper(9.0, 4.0, 1.4), taper(2.6, 1.8), e=2.3, ei=4.0)
    W = 5.2
    top = g.surf(sh, 0.0)[0]
    g.pave_field(sh, [i * 1.12 for i in range(-3, 4)], lambda dx: 0.78 - 0.04 * abs(dx), 1.02,
                 skip=lambda p: (p - top).length < W / 2 + 0.75)
    g.centre("round", W, mount="bezel", gz=g.top_z() + 0.25)
    return g.done()


def x_link_eternity_ring():
    """Yellow & white gold. Rounds in white claws all the way round, each pair joined by a yellow X."""
    g = Ring("white")
    sh = g.shank(2.0, 1.4, e=2.8)
    fr = g.row(sh, -math.pi, math.pi, lambda u, k: dict(shape="round", W=3.0, claws=4), gap=0.75, above=0.55)
    P = g.P
    P.use_metal("yellow")
    for (Fa, ea, Wa, _), (Fb, eb, Wb, _) in zip(fr, fr[1:] + fr[:1]):
        a, b = Fa.col[3].xyz, Fb.col[3].xyz
        ya, yb = Fa.col[1].xyz, Fb.col[1].xyz
        xa, xb = Fa.col[0].xyz, Fb.col[0].xyz
        up = (Fa.col[2].xyz + Fb.col[2].xyz).normalized()
        pa1, pa2 = a + xa * (ea + 0.05) + ya * 1.05, a + xa * (ea + 0.05) - ya * 1.05
        pb1, pb2 = b - xb * (eb + 0.05) + yb * 1.05, b - xb * (eb + 0.05) - yb * 1.05
        wire(P, arc_pts(pa1, pb2, up * 0.45), 0.36)
        wire(P, arc_pts(pa2, pb1, up * 0.25), 0.36)
    P.use_metal("white")
    return g.done()


def twin_halo_split_ring():
    """White gold. Two round diamonds side by side, each in its own halo, between split pavé shoulders."""
    g = Ring("white")
    xf = lambda phi: 1.5 * env(phi, 1.6)
    a = g.shank(1.45, 1.6, x=xf, phi0=-1.6, phi1=1.6, e=3.0)
    b = g.shank(1.45, 1.6, x=lambda phi: -xf(phi), phi0=-1.6, phi1=1.6, e=3.0)
    g.shank(2.2, 1.7, phi0=1.58, phi1=TAU - 1.58, e=3.0)
    for sh in (a, b):
        g.pave2(sh, 0.75, 1.45, 1.0)
    W = 4.4
    gz = g.top_z() + 0.36 * W + 1.1
    for s in (-1, 1):
        M, ol = g.centre("round", W, at=Vector((0, s * (W / 2 + 1.25), gz)), posts=False)
        g.halo(M, ol, W, 1.0, gallery=True)
    return g.done()


def pink_crossover_cocktail_ring():
    """Yellow & white gold. A pink cushion at the centre of two wings of baguettes edged in pavé,
    over a yellow shank."""
    g = Ring("yellow")
    g.shank(taper(3.0, 2.4), taper(1.9, 1.8), e=3.0)
    P = g.P
    W = 4.4
    gz = g.top_z() + 2.95
    M, ol = g.centre("cushion", W, 1.3, colour="blush", metal="white", gz=gz, posts=True)
    P.use_metal("white")
    ea, eb = 7.4, 3.3
    rfn = lambda a: ea * eb / math.sqrt((eb * math.cos(a)) ** 2 + (ea * math.sin(a)) ** 2)
    for s, lift in ((-1, 0.0), (1, 0.75)):      # two loops of baguettes crossing in an X
        Mw = M @ Matrix.Rotation(math.radians(s * 38), 4, 'Z') @ Matrix.Translation((0, 0, -1.3 + lift))
        radial_row(P, polar_path(Mw, rfn), 1.0, 2.2, gap=0.05)
        for off in (-1.5, 1.5):
            path = polar_path(Mw, lambda a, off=off: rfn(a) + off, dz=-0.1)
            J.path_row(P, path, lambda u, k: dict(shape="round", W=0.95, mount="beads"), 0, path.length, gap=0.12, links=False)
            P.flush(force=True)
        rim(P, polar_path(Mw, lambda a: rfn(a) + 2.1, dz=-0.3), 0.32)
        rim(P, polar_path(Mw, lambda a: rfn(a) - 2.1, dz=-0.3), 0.32)
        P.use_metal("yellow")
        polar_disc(P.bm, Mw, lambda a: rfn(a) - 1.9, -1.6, -1.0)
        P.flush(force=True)
        P.use_metal("white")
    P.use_metal("yellow")
    return g.done()


NEW3 = {
    "oval-drop-huggies": oval_drop_huggies,
    "pear-solitaire-necklace": pear_solitaire_necklace,
    "emerald-baguette-halo-ring": emerald_baguette_halo_ring,
    "rainbow-sapphire-eternity-ring": rainbow_sapphire_eternity_ring,
    "cushion-halo-ring-rose": cushion_halo_ring_rose,
    "frosted-band-white": frosted_band_white,
    "wide-band-solitaire-yellow": wide_band_solitaire_yellow,
    "yellow-sapphire-baguette-halo-ring": yellow_sapphire_baguette_halo_ring,
    "oval-halo-ring-rose": oval_halo_ring_rose,
    "emerald-bezel-baguette-ring": emerald_bezel_baguette_ring,
    "sapphire-deco-ring": sapphire_deco_ring,
    "ruby-halo-ring": ruby_halo_ring,
    "flush-solitaire-band-white": flush_solitaire_band_white,
    "crossover-pave-ring": crossover_pave_ring,
    "twist-pave-band": twist_pave_band,
    "twist-solitaire-ring": twist_solitaire_ring,
    "princess-channel-ring": princess_channel_ring,
    "cushion-halo-ring-yellow": cushion_halo_ring_yellow,
    "rose-solitaire-ring": rose_solitaire_ring,
    "flower-halo-ring": flower_halo_ring,
    "half-eternity-band-yellow": half_eternity_band_yellow,
    "pave-shoulder-solitaire-rose": pave_shoulder_solitaire_rose,
    "cushion-pave-solitaire-yellow": cushion_pave_solitaire_yellow,
    "bypass-halo-ring": bypass_halo_ring,
    "yellow-sapphire-three-stone-ring": yellow_sapphire_three_stone_ring,
    "sunburst-halo-ring": sunburst_halo_ring,
    "triple-row-solitaire-ring": triple_row_solitaire_ring,
    "pink-crossover-cocktail-ring": pink_crossover_cocktail_ring,
    "pear-halo-ring-rose": pear_halo_ring_rose,
    "radiant-vintage-ring": radiant_vintage_ring,
    "oval-pave-solitaire-yellow": oval_pave_solitaire_yellow,
    "split-shank-solitaire": split_shank_solitaire,
    "emerald-cut-halo-ring": emerald_cut_halo_ring,
    "sculpted-pave-ring": sculpted_pave_ring,
    "classic-solitaire-yellow": classic_solitaire_yellow,
    "pave-solitaire-yellow": pave_solitaire_yellow,
    "marquise-bypass-ring": marquise_bypass_ring,
    "emerald-three-stone-white": emerald_three_stone_white,
    "rainbow-baguette-band": rainbow_baguette_band,
    "channel-band-rose": channel_band_rose,
    "x-link-eternity-ring": x_link_eternity_ring,
    "twin-halo-split-ring": twin_halo_split_ring,
    "oval-hidden-halo-yellow": oval_hidden_halo_yellow,
    "east-west-emerald-band": east_west_emerald_band,
    "princess-tension-band-white": princess_tension_band_white,
    "toi-et-moi-pear-radiant": toi_et_moi_pear_radiant,
    "asscher-pave-ring-white": asscher_pave_ring_white,
}
