import * as THREE from "three";

export interface StoneSet {
  /** one stone, in the merged mesh's own local space */
  geometry: THREE.BufferGeometry;
  /** where each stone sits (identity for the first) */
  matrices: THREE.Matrix4[];
}

/** centre, size and table direction (the stone's "up") of one group of triangles */
function frameOf(tris: THREE.Vector3[]) {
  const centre = tris.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(tris.length);
  const size = tris.reduce((m, p) => Math.max(m, p.distanceTo(centre)), 0);
  // the table is the largest flat facet: add up triangle areas per direction
  const faces: { n: THREE.Vector3; area: number }[] = [];
  for (let i = 0; i < tris.length; i += 3) {
    const n = new THREE.Vector3().subVectors(tris[i + 1], tris[i]).cross(new THREE.Vector3().subVectors(tris[i + 2], tris[i]));
    const area = n.length() / 2;
    if (area < 1e-12) continue;
    n.normalize();
    const same = faces.find((f) => f.n.dot(n) > 0.999);
    if (same) same.area += area;
    else faces.push({ n, area });
  }
  faces.sort((a, b) => b.area - a.area);
  return { centre, size, up: faces[0]?.n ?? new THREE.Vector3(0, 1, 0) };
}

/**
 * Splits a merged mesh of identical stones (a pavé band, a halo) into single stones. The diamond
 * material ray-traces ONE convex stone, so it cannot work on the merged mesh; the first stone
 * becomes the shared geometry and the others are instances of it.
 */
export function splitStones(merged: THREE.BufferGeometry): StoneSet {
  const pos = merged.getAttribute("position");
  const index = merged.index;
  const count = index ? index.count : pos.count;
  const vert = (i: number) => (index ? index.getX(i) : i);

  // vertices at the same spot belong together (facets do not share vertices), then union by triangle
  const ids = new Map<string, number>();
  const idOf = new Int32Array(pos.count);
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const key = `${v.x.toFixed(5)},${v.y.toFixed(5)},${v.z.toFixed(5)}`;
    let id = ids.get(key);
    if (id === undefined) ids.set(key, (id = ids.size));
    idOf[i] = id;
  }
  const parent = Int32Array.from({ length: ids.size }, (_, i) => i);
  const find = (a: number): number => {
    while (parent[a] !== a) a = parent[a] = parent[parent[a]];
    return a;
  };
  for (let i = 0; i < count; i += 3) {
    const a = find(idOf[vert(i)]);
    parent[find(idOf[vert(i + 1)])] = a;
    parent[find(idOf[vert(i + 2)])] = a;
  }
  const groups = new Map<number, THREE.Vector3[]>();
  for (let i = 0; i < count; i++) {
    const g = find(idOf[vert(i - (i % 3))]);
    let list = groups.get(g);
    if (!list) groups.set(g, (list = []));
    list.push(new THREE.Vector3().fromBufferAttribute(pos, vert(i)));
  }

  const stones = [...groups.values()];
  const first = stones[0];
  const geometry = new THREE.BufferGeometry().setFromPoints(first);
  geometry.computeVertexNormals();
  const a = frameOf(first);
  const matrices = stones.map((tris, i) => {
    if (i === 0) return new THREE.Matrix4();
    const b = frameOf(tris);
    const s = b.size / a.size;
    return new THREE.Matrix4()
      .makeTranslation(b.centre.x, b.centre.y, b.centre.z)
      .multiply(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(a.up, b.up)))
      .multiply(new THREE.Matrix4().makeScale(s, s, s))
      .multiply(new THREE.Matrix4().makeTranslation(-a.centre.x, -a.centre.y, -a.centre.z));
  });
  return { geometry, matrices };
}
