"""
Bring the sculpted SJC bust (Meshy image-to-3D, head top rebuilt) in as the necklace mannequin.

blender -b --factory-startup --python blender/import_bust.py -- <bust_final.glb> [scale_mm] [neck_z] [faces]
Writes blender/out/mannequin.glb (BVH for draping) + public/models/stage/mannequin.glb (viewer).
Units mm, Z up, front -Y; z = 0 at the base of the neck.
"""
import bpy, bmesh, os, sys
argv = sys.argv[sys.argv.index("--") + 1:]
SRC = os.path.abspath(argv[0])
S = float(argv[1]) if len(argv) > 1 else 216.0       # mm per source unit
NECK_Z = float(argv[2]) if len(argv) > 2 else 0.08   # source z of the neck base
FACES = int(argv[3]) if len(argv) > 3 else 160000
CUT_Z = -0.76                                         # below this: the source's own plinth

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
o = [o for o in bpy.data.objects if o.type == 'MESH'][0]
bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
# drop the source plinth, close the torso's underside
r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, CUT_Z),
                           plane_no=(0, 0, 1), clear_inner=True)
edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bnd = [e for e in bm.edges if e.is_boundary]
bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
NECK_X = 0.098                                        # source x of the neck centre (necklaces hang about x = 0)
for v in bm.verts:
    v.co.z -= NECK_Z
    v.co.x -= NECK_X
    v.co *= S
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
me = bpy.data.meshes.new("Mannequin"); bm.to_mesh(me); bm.free()
ob = bpy.data.objects.new("Mannequin", me); bpy.context.scene.collection.objects.link(ob)
bpy.data.objects.remove(o)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
m = ob.modifiers.new("d", 'DECIMATE'); m.ratio = min(1.0, FACES / len(me.polygons))
bpy.ops.object.modifier_apply(modifier="d")
# smooth the chest/shoulders into a clean display form (keep neck + head detail)
SMOOTH_TOP, SMOOTH_FULL = 8.0, -40.0     # mm: no smoothing above, full smoothing below
vg = ob.vertex_groups.new(name="chest")
for v in ob.data.vertices:
    t = min(1.0, max(0.0, (SMOOTH_TOP - v.co.z) / (SMOOTH_TOP - SMOOTH_FULL)))
    if t > 0: vg.add([v.index], t * t * (3 - 2 * t), 'REPLACE')
m = ob.modifiers.new("chest", 'LAPLACIANSMOOTH'); m.vertex_group = "chest"
m.iterations = 80; m.lambda_factor = 1.0; m.use_volume_preserve = True; m.use_normalized = True
bpy.ops.object.modifier_apply(modifier="chest")
bm = bmesh.new(); bm.from_mesh(ob.data)
# neck form: cut the head off level, just under the jaw, and close it with a softly bevelled cap
from mathutils import Vector
NECK_TOP = 36.0                                       # mm above the neck base (necklaces cross the nape at ~24)
CUT_P, CUT_N = Vector((0, 0, NECK_TOP)), Vector((0, 0, 1))
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=CUT_P,
                       plane_no=CUT_N, clear_outer=True)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
rim = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - NECK_TOP) < 1e-3 for v in e.verts)]
cap = bmesh.ops.holes_fill(bm, edges=rim, sides=0)["faces"]
print("CAP", len(cap), "rim edges", len(rim), flush=True)
bmesh.ops.bevel(bm, geom=rim, offset=3.0, offset_type='OFFSET', segments=4, profile=0.5, affect='EDGES', clamp_overlap=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bm.to_mesh(ob.data); bm.free()
for p in ob.data.polygons: p.use_smooth = True
mat = bpy.data.materials.new("Mannequin_velvet"); ob.data.materials.append(mat)
xs = [v.co for v in ob.data.vertices]
print("BUST faces", len(ob.data.polygons), "bbox", [round(min(c[i] for c in xs), 1) for i in range(3)],
      [round(max(c[i] for c in xs), 1) for i in range(3)], flush=True)
os.makedirs("blender/out", exist_ok=True)
for path in ("blender/out/mannequin.glb", "public/models/stage/mannequin.glb"):
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path), export_format='GLB', export_yup=True,
                              export_apply=True, export_materials='PLACEHOLDER')
print("EXPORTED", flush=True)
