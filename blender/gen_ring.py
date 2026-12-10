"""
SJC parametric ring generator.

Run:
  blender -b --factory-startup --python blender/gen_ring.py -- \
      --out public/models/rings/aurora-round.glb --shape round --stone 6.5 \
      --pave 1 --halo 0 --band 2.0

Exported GLB node names (the website relies on these):
  Band         metal (shank + pave beads)
  Pave         small diamonds on the shank (optional)
  Setting      empty at the head base - scale it to change carat
    Head       metal prongs / baskets / halo rail
    CenterStone  main diamond
    Halo       halo diamonds (optional)
"""
import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import gems  # noqa: E402


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--shape", default="round")
    ap.add_argument("--stone", type=float, default=6.5, help="stone width mm")
    ap.add_argument("--ratio", type=float, default=0.0)
    ap.add_argument("--band", type=float, default=2.0, help="band width mm")
    ap.add_argument("--thick", type=float, default=1.6)
    ap.add_argument("--inner", type=float, default=16.5, help="inner diameter mm")
    ap.add_argument("--pave", type=int, default=1)
    ap.add_argument("--pave_end", type=float, default=80.0, help="degrees")
    ap.add_argument("--halo", type=int, default=0)
    ap.add_argument("--prongs", type=int, default=4)
    return ap.parse_args(argv)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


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


def to_object(bm, name, mat, smooth_angle=None, parent=None):
    me = bpy.data.meshes.new(name)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    if parent:
        ob.parent = parent
    if smooth_angle is not None:
        bpy.context.view_layer.objects.active = ob
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle))
        except Exception:
            bpy.ops.object.shade_smooth()
    return ob


# ---------------------------------------------------------------------------

def build_band(a, bm_band, bm_pave, head_clear_deg):
    R_in = a.inner / 2.0
    SEG, PROF = 220, 24

    def dims(theta):
        # 0 at top (under the head) -> 1 at the bottom of the shank
        k = (1 - math.cos(theta)) / 2.0
        hw = a.band / 2.0 * (0.92 + 0.08 * k)
        t = a.thick * (0.95 + 0.12 * k)
        return hw, t

    rings = []
    for i in range(SEG):
        th = 2 * math.pi * i / SEG
        hw, t = dims(th)
        ring = []
        for j in range(PROF):
            u = 2 * math.pi * j / PROF
            c, s = math.cos(u), math.sin(u)
            # comfort-fit: superellipse profile, flatter on the outside top
            rx = (t / 2) * math.copysign(abs(c) ** 0.55, c)
            ry = hw * math.copysign(abs(s) ** 0.45, s)
            r = R_in + t / 2 + rx
            ring.append(bm_band.verts.new((r * math.sin(th), ry, r * math.cos(th))))
        rings.append(ring)
    for i in range(SEG):
        A, B = rings[i], rings[(i + 1) % SEG]
        for j in range(PROF):
            n = (j + 1) % PROF
            bm_band.faces.new((A[j], A[n], B[n], B[j]))

    R_out = R_in + a.thick * 0.95
    if a.pave and a.band >= 1.7:
        ds = min(1.5, a.band - 0.55)                  # pave stone diameter
        step = (ds + 0.18) / R_out                     # radians between stones
        start = math.radians(head_clear_deg)
        end = math.radians(a.pave_end)
        n = int((end - start) / step) + 1
        for side in (-1, 1):
            for i in range(n):
                th = side * (start + i * step)
                hw, t = dims(th)
                rr = R_in + t + 0.02
                M = Matrix.Rotation(th, 4, 'Y') @ Matrix.Translation((0, 0, rr - 0.02))
                gems.add_brilliant(bm_pave, "round", ds, matrix=M)
                # shared prongs (beads) between neighbouring stones
                for b in (-0.5, 0.5):
                    thb = th + side * b * step
                    Mb = Matrix.Rotation(thb, 4, 'Y')
                    for y in (-1, 1):
                        gems.add_sphere(bm_band, (0, y * (ds / 2 + 0.02), rr + 0.12), 0.3,
                                        matrix=Mb, seg=10)
    return R_out


def outline_path(shape, width, ratio, scale, z, n=72):
    pts = []
    if shape in ("emerald", "asscher"):
        r = ratio or (1.4 if shape == "emerald" else 1.0)
        for i in range(n):
            t = 2 * math.pi * i / n
            x, y = gems._superellipse(t, width / 2, width * r / 2, 10.0)
            pts.append(Vector((x * scale, y * scale, z)))
        return pts
    fn, _ = gems.outline(shape, ratio)
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = fn(t)
        pts.append(Vector((x * width * scale, y * width * scale, z)))
    return pts


def build_head(a, setting, mat_metal, mat_gem, R_out):
    ratio = a.ratio or None
    W = a.stone
    depth = gems.gem_depth(a.shape, W)
    zg = depth * 0.82              # girdle height above the band surface
    pr = max(0.38, min(0.65, 0.075 * W))

    bm_head = bmesh.new()
    bm_stone = bmesh.new()
    gems.add_gem(bm_stone, a.shape, W, matrix=Matrix.Translation((0, 0, zg)), ratio=ratio)

    # prongs
    for (x, y) in gems.gem_outline_points(a.shape, W, ratio, count=a.prongs):
        top = Vector((x * 1.04, y * 1.04, zg + 0.45 + 0.02 * W))
        base = Vector((x * 0.32, y * 0.32, -0.35))
        gems.add_tube(bm_head, base, top, pr * 0.9, pr, segments=16)
        gems.add_sphere(bm_head, top, pr * 1.02, seg=16)

    # baskets (under-gallery rails)
    gems.add_loop_tube(bm_head, outline_path(a.shape, W, ratio, 0.93, zg - 0.55 - 0.03 * W), 0.32)
    gems.add_loop_tube(bm_head, outline_path(a.shape, W, ratio, 0.52, zg - depth * 0.62), 0.30)

    ob_stone = to_object(bm_stone, "CenterStone", mat_gem, parent=setting)

    if a.halo:
        bm_halo = bmesh.new()
        hs = max(1.0, min(1.5, 0.19 * W))           # halo stone size
        scale = 1.0 + (hs * 1.05 + 0.25) / W        # ring just outside the girdle
        path = outline_path(a.shape, W, ratio, scale, zg - 0.25, n=240)
        # walk the path placing stones by arc length
        acc, placed, last = 0.0, [], None
        for i, p in enumerate(path):
            if last is not None:
                acc += (p - last).length
            last = p
            if not placed or acc >= hs * 1.08:
                placed.append(p)
                acc = 0.0
        if len(placed) > 2 and (placed[-1] - placed[0]).length < hs * 0.9:
            placed.pop()
        for p in placed:
            n = Vector((p.x, p.y, 0)).normalized()
            # tilt halo stones slightly outward
            tilt = Matrix.Rotation(math.radians(12), 4, n.cross(Vector((0, 0, 1))).normalized() * -1)
            gems.add_brilliant(bm_halo, "round", hs, matrix=Matrix.Translation(p) @ tilt)
            gems.add_sphere(bm_head, p + n * (hs * 0.48) + Vector((0, 0, 0.12)), 0.2, seg=8)
        # halo rail
        gems.add_loop_tube(bm_head, outline_path(a.shape, W, ratio, scale, zg - 0.25 - hs * 0.45), hs * 0.42)
        to_object(bm_halo, "Halo", mat_gem, parent=setting)

    ob_head = to_object(bm_head, "Head", mat_metal, smooth_angle=40, parent=setting)
    return ob_head, ob_stone


def main():
    build(parse())


def build(a):
    reset_scene()
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'

    mat_metal = material("Metal", (1.0, 0.78, 0.55), 1.0, 0.12)
    mat_gem = material("Diamond", (1, 1, 1), 0.0, 0.0, transmission=1.0, ior=2.42)

    R_in = a.inner / 2.0
    R_top = R_in + a.thick * 0.95
    # leave room under the head for the setting
    half_len = gems.gem_length(a.shape, a.stone, a.ratio or None) / 2.0
    clear = (a.stone * 0.5 + (1.6 if a.halo else 0.6))
    clear = max(clear, half_len * 0.6)
    head_clear_deg = math.degrees(clear / R_top) + 2

    bm_band, bm_pave = bmesh.new(), bmesh.new()
    R_out = build_band(a, bm_band, bm_pave, head_clear_deg)
    to_object(bm_band, "Band", mat_metal, smooth_angle=50)
    if len(bm_pave.verts):
        to_object(bm_pave, "Pave", mat_gem)
    else:
        bm_pave.free()

    setting = bpy.data.objects.new("Setting", None)
    setting.location = (0, 0, R_out - 0.05)
    scene.collection.objects.link(setting)
    build_head(a, setting, mat_metal, mat_gem, R_out)

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_apply=True,
                              export_yup=True, export_materials='EXPORT')
    print("EXPORTED", out)


if __name__ == "__main__":
    main()
