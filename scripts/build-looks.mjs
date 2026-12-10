// Premium "look" gallery (navy velvet AI shots, checked against the real piece) for pieces that have one.
// Reads SJC-campaigns/AI-shots/<set>/NN-<id>-<A..E>-<scene>.jpg plus the branch prop shot, writes
//   public/products/<id>/look-N.webp, card-look.webp, card-look-alt.webp and src/data/looks.json.
// usage: node scripts/build-looks.mjs
import sharp from "sharp";
import { readdirSync, readFileSync, writeFileSync, existsSync, unlinkSync } from "node:fs";
import { createHash } from "node:crypto";

const ROOT = "c:/Users/dines/Downloads/sky diamond/SJC-campaigns/AI-shots";
const SETS = ["earrings-v2", "bangles-v2", "necklaces-v2", "shoot2", "shoot3", "shoot4"];
// gallery order: hero, worn, then the styled scenes. 2nd image is also the card hover.
// earrings: velvet, ear, branch, hands, pebble | bangles: spotlight, wrist, water, branch, stone
// necklaces: velvet roll, worn, bust, driftwood (or the existing branch shot), velvet folds
const ORDER = [
  "A-velvet", "A-spotlight", "A-roll",
  "C-ear", "C-wrist", "C-worn", "C-hand",
  "B-water", "B-bust",
  "branch", "D-branch", "D-driftwood",
  "D-hands", "D-spotlight", "E-pebble", "E-stone", "E-folds",
];

const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const looks = {};
for (const p of pieces) {
  const files = {};
  for (const set of SETS) {
    if (!existsSync(`${ROOT}/${set}`)) continue;
    for (const n of readdirSync(`${ROOT}/${set}`)) {
      const m = n.match(/^\d\d-(.+)-([A-E]-[a-z]+)\.jpg$/);
      if (m && m[1] === p.id) files[m[2]] = `${ROOT}/${set}/${n}`;
    }
  }
  if (!Object.keys(files).length) continue;
  const branch = readdirSync(ROOT).find((n) => n.endsWith(".jpg") && n.slice(3).startsWith(`${p.id}-branch`));
  if (branch) files.branch = `${ROOT}/${branch}`;
  const list = ORDER.filter((k) => files[k]);
  const out = `public/products/${p.id}`;
  // file names carry a content hash so a replaced image gets a new URL
  // (otherwise the Next image cache / browsers / CDN keep serving the old one)
  for (const n of readdirSync(out)) if (/^(look-\d+|card-look(-alt)?)(-[0-9a-f]{8})?\.webp$/.test(n)) unlinkSync(`${out}/${n}`);
  const write = async (pipeline, base) => {
    const buf = await pipeline.toBuffer();
    const name = `${base}-${createHash("sha1").update(buf).digest("hex").slice(0, 8)}.webp`;
    writeFileSync(`${out}/${name}`, buf);
    return `/products/${p.id}/${name}`;
  };
  const images = [];
  for (const [i, k] of list.entries()) images.push(await write(sharp(files[k]).resize({ width: 1600 }).webp({ quality: 86 }), `look-${i + 1}`));
  const card = await write(sharp(files[list[0]]).resize(960, 1200, { fit: "cover" }).webp({ quality: 82 }), "card-look");
  const hover = await write(sharp(files[list[1] ?? list[0]]).resize(960, 1200, { fit: "cover" }).webp({ quality: 82 }), "card-look-alt");
  looks[p.id] = { images, card, hover };
  console.log(p.id, list.join(", "));
}
writeFileSync("src/data/looks.json", JSON.stringify(looks, null, 2) + "\n");
