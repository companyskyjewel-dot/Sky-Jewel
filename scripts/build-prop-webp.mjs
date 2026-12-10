// Approved Gemini prop shots (SJC-campaigns/AI-shots/NN-<id>-<scene>.jpg, watermark removed)
// -> public/products/<id>/prop.webp for the product gallery.
// usage: node scripts/build-prop-webp.mjs
import sharp from "sharp";
import { readdirSync, readFileSync } from "node:fs";

const DIR = "c:/Users/dines/Downloads/sky diamond/SJC-campaigns/AI-shots";
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const files = readdirSync(DIR).filter((n) => /^\d\d-.*\.jpg$/.test(n));
for (const p of pieces) {
  const f = files.find((n) => n.slice(3).startsWith(`${p.id}-`));
  if (!f) { console.log("missing", p.id); continue; }
  await sharp(`${DIR}/${f}`).resize({ width: 1600 }).webp({ quality: 88 }).toFile(`public/products/${p.id}/prop.webp`);
  console.log(p.id, "<-", f);
}
