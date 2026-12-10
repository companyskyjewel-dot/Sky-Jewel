"""Floating-part check for a built piece GLB: splits the metal into its separate (loose) parts and
reports any part that is not touching another part, by more than `tol` mm, so a chain end that
stops short of its clasp or setting shows up as a number.
blender -b --factory-startup --python blender/check_gaps.py -- <piece.glb> [tol_mm]"""
import sys

import bmesh
import bpy
from mathutils.kdtree import KDTree

argv = sys.argv[sys.argv.index("--") + 1:]
src = argv[0]
tol = float(argv[1]) if len(argv) > 1 else 0.05
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)

# all metal and stone vertices in world space, grouped into connected parts
parts = []  # (label, [co...])
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.name.startswith("Stage"):
        continue
    metal = o.name.startswith("Metal")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.verts.ensure_lookup_table()
    seen = set()
    for v in bm.verts:
        if v.index in seen:
            continue
        stack, comp = [v], []
        seen.add(v.index)
        while stack:
            u = stack.pop()
            comp.append(u.co.copy())
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        parts.append(("metal" if metal else "stone", comp))
    bm.free()

# nearest distance from each metal part to any other part
owner, pts = [], []
for i, (_, comp) in enumerate(parts):
    step = max(1, len(comp) // 400)
    for c in comp[::step]:
        owner.append(i)
        pts.append(c)
kd = KDTree(len(pts))
for j, c in enumerate(pts):
    kd.insert(c, j)
kd.balance()

floating = []
for i, (kind, comp) in enumerate(parts):
    if kind != "metal":
        continue
    best = 1e9
    step = max(1, len(comp) // 200)
    for c in comp[::step]:
        for co, j, d in kd.find_n(c, 40):
            if owner[j] != i:
                best = min(best, d)
                break
    if best > tol:
        cen = sum(comp, comp[0] * 0) / len(comp)
        floating.append((best, cen))
floating.sort(key=lambda x: -x[0])
print(f"GAPS parts={len(parts)} metal_floating={len(floating)}")
for d, c in floating[:8]:
    print(f"GAPS   gap {d:.2f} mm at ({c.x:.1f}, {c.y:.1f}, {c.z:.1f})")
