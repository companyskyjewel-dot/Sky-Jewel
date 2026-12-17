// Builds web images for the photographed pieces in src/data/pieces.json.
//   public/products/<id>/<n>.webp  - 1600px wide gallery images
//   public/products/<id>/card.webp - 4:5 crop of photos[0] for the product card
//   public/products/<id>/card-alt.webp - 4:5 crop of photos[1] (hover)
// usage: node scripts/build-piece-images.mjs "<photo dir>"
import sharp from "sharp";
import { mkdirSync, readFileSync } from "node:fs";

const SRC = process.argv[2] ?? "../product-photos";
// optional 2nd arg: a shoot number, to (re)build only that shoot's pieces (e.g. 3)
// ...or piece ids, comma separated (e.g. pink-classic-emerald-cut-pendant)
const ARG = process.argv[3] ?? null;
const ONLY = ARG && /^\d+$/.test(ARG) ? Number(ARG) : null;
const IDS = ARG && ONLY == null ? ARG.split(",") : null;
const pieces = JSON.parse(readFileSync("src/data/pieces.json", "utf8")).pieces.filter(
  (p) => (ONLY == null || p.shoot === ONLY) && (IDS == null || IDS.includes(p.id)),
);

// gentle, consistent grade for the studio shots: a touch more contrast and clarity
const grade = (img) => img.rotate().modulate({ brightness: 1.02, saturation: 1.04 }).linear(1.06, -6).sharpen({ sigma: 0.6 });

for (const p of pieces) {
  const out = `public/products/${p.id}`;
  mkdirSync(out, { recursive: true });
  for (let i = 0; i < p.photos.length; i++) {
    const src = `${SRC}/${p.photos[i]}.jpg`;
    await grade(sharp(src)).resize({ width: 1600, withoutEnlargement: true }).webp({ quality: 80 }).toFile(`${out}/${i + 1}.webp`);
    if (i < 2) {
      await grade(sharp(src)).resize(960, 1200, { fit: "cover", position: "centre" }).webp({ quality: 80 }).toFile(`${out}/card${i ? "-alt" : ""}.webp`);
    }
  }
  console.log(p.id, p.photos.length);
}
