// Navy-studio restyle of every photo used by src/data/pieces.json, cached as JPGs.
// usage: node scripts/restyle-all.mjs "<photo dir>"   ->  <photo dir>/navy/<name>.jpg
import sharp from "sharp";
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { restyle } from "./navy-studio.mjs";

const SRC = process.argv[2] ?? "../product-photos";
const OUT = `${SRC}/navy`;
mkdirSync(OUT, { recursive: true });
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const names = [...new Set(pieces.flatMap((p) => p.photos))];
let done = 0;
for (const n of names) {
  const out = `${OUT}/${n}.jpg`;
  if (!existsSync(out)) await sharp(await restyle(`${SRC}/${n}.jpg`, 2000)).jpeg({ quality: 92 }).toFile(out);
  done++;
  if (done % 10 === 0) console.log(done, "/", names.length);
}
console.log("navy photos:", names.length);
