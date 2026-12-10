// Compress every GLB in public/models with meshopt (in place).
// Usage: node scripts/optimize-models.mjs
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { dedup, meshopt, prune, weld } from "@gltf-transform/functions";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
import { readdirSync, statSync } from "node:fs";
import { join } from "node:path";

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });

const root = "public/models";
const files = [];
const walk = (d) =>
  readdirSync(d).forEach((f) => {
    const p = join(d, f);
    statSync(p).isDirectory() ? walk(p) : p.endsWith(".glb") && files.push(p);
  });
walk(root);

let before = 0, after = 0;
for (const f of files) {
  const doc = await io.read(f);
  if (doc.getRoot().listExtensionsUsed().some((e) => e.extensionName === "EXT_meshopt_compression")) continue;
  before += statSync(f).size;
  // weld with tolerance 0 keeps flat-shaded diamond facets intact
  await doc.transform(dedup(), prune({ keepLeaves: true }), weld({ tolerance: 0 }), meshopt({ encoder: MeshoptEncoder, level: "medium", quantizeNormal: 12 }));
  await io.write(f, doc);
  after += statSync(f).size;
}
console.log(`optimized ${files.length} files: ${(before / 1e6).toFixed(1)}MB -> ${(after / 1e6).toFixed(1)}MB`);
