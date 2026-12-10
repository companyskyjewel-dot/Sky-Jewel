"""
Accurate diamond cuts with truly planar facets (each facet lies on one plane,
like a real polished stone), sized to a unit girdle diameter of 1.0.

Round brilliant: 57 facets - table, 8 star, 8 bezel (kite), 16 upper girdle,
16 lower girdle, 8 pavilion mains - plus a faceted girdle. Proportions follow
an "ideal" cut: table 56%, crown 34.5 deg, pavilion 40.75 deg, star 50%,
lower girdle 77%, girdle ~2.4%.

Girdle on z=0 plane, table facing +Z.
"""
import math
import bmesh
from mathutils import Matrix, Vector

IDEAL = dict(table=0.56, crown_deg=34.5, pav_deg=40.75, star=0.50, lower=0.77, girdle=0.024)


def round_brilliant(bm, matrix=Matrix(), p=IDEAL):
    R = 0.5
    g = p["girdle"] / 2.0
    tc, tp = math.tan(math.radians(p["crown_deg"])), math.tan(math.radians(p["pav_deg"]))
    c225 = math.cos(math.pi / 8)
    # table: octagon, "table %" is measured across the flats
    rT_flat = p["table"] / 2.0
    rT = rT_flat / c225                       # table corner radius (corners on the bezel axes)
    z_table = g + (R - rT) * tc
    # star point: halfway (by `star`) from table edge to girdle along the bezel axis
    rs_proj = rT_flat + p["star"] * (R - rT_flat)
    rs = rs_proj / c225
    z_star = g + (R - rs_proj) * tc
    # lower girdle points: `lower` of the way from girdle to culet
    rk_proj = R * (1.0 - p["lower"])
    rk = rk_proj / c225
    z_culet = -g - R * tp

    def V(r, a, z):
        return bm.verts.new(matrix @ Vector((r * math.cos(a), r * math.sin(a), z)))

    A = [i * math.pi / 4 for i in range(8)]           # bezel / main axes
    H = [a + math.pi / 8 for a in A]                  # between axes
    NG = 32                                           # girdle segments (round outline)
    T = [V(rT, A[i], z_table) for i in range(8)]
    S = [V(rs, H[i], z_star) for i in range(8)]
    Gt = [V(R, j * 2 * math.pi / NG, g) for j in range(NG)]
    Gb = [V(R, j * 2 * math.pi / NG, -g) for j in range(NG)]
    K = [V(rk, H[i], -g - (R - rk_proj) * tp) for i in range(8)]
    C = bm.verts.new(matrix @ Vector((0, 0, z_culet)))

    q = NG // 8                                       # girdle points per 45 deg (4)
    faces = [T]                                       # table
    for i in range(8):
        n = (i + 1) % 8
        a0 = q * i                                    # girdle index on bezel axis i
        faces.append((T[i], T[n], S[i]))              # star
        faces.append((T[i], S[i - 1], Gt[a0], S[i]))  # bezel kite (planar)
        # upper girdle: S[i] fans down to the girdle between axis i and i+1
        for k in range(q):
            faces.append((S[i], Gt[(a0 + k) % NG], Gt[(a0 + k + 1) % NG]))
        # girdle band
        for k in range(q):
            j = a0 + k
            faces.append((Gt[j % NG], Gb[j % NG], Gb[(j + 1) % NG], Gt[(j + 1) % NG]))
        # lower girdle: K[i] fans up to the girdle between axis i and i+1
        for k in range(q):
            faces.append((K[i], Gb[(a0 + k + 1) % NG], Gb[(a0 + k) % NG]))
        # pavilion main kite (planar)
        faces.append((C, K[i], Gb[a0], K[i - 1]))

    made = []
    for vs in faces:
        try:
            made.append(bm.faces.new(vs))
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=made)
    return dict(table_z=z_table, culet_z=z_culet, girdle=g)
