// Editorial "lookbook" collages for every photographed piece, built only from
// the real product photos (no AI): navy grade, smart crops, SJC type panel.
//   public/products/<id>/lookbook.webp  (1600 x 2000, 4:5)
// usage: node scripts/build-lookbooks.mjs "<photo dir>" [only-id]
import sharp from "sharp";
import { readFileSync } from "node:fs";

const SRC = process.argv[2] ?? "../product-photos";
const ONLY = process.argv[3];
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));

const W = 1600, H = 2000, G = 14; // canvas + gutter
const NAVY = "#050c22";
const GOLD = "#e3c08a";

const HEADLINES = {
  "Bridal Couture": ["TIMELESS ELEGANCE", "Crafted to perfection"],
  Riviera: ["A LINE OF LIGHT", "Brilliance, unbroken"],
  "Statement Earrings": ["FRAMED IN LIGHT", "Made to be noticed"],
  Stackables: ["STACKED BRILLIANCE", "Worn your way"],
};

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");

/** cooler, deeper studio grade + soft vignette, smart-cropped to w x h */
async function tile(name, w, h) {
  const base = await sharp(`${SRC}/${name}.jpg`)
    .rotate()
    .resize(w, h, { fit: "cover", position: sharp.strategy.attention })
    .modulate({ brightness: 0.86, saturation: 0.78 })
    .linear(1.12, -14)
    .toBuffer();
  const tint = Buffer.from(
    `<svg width="${w}" height="${h}"><rect width="100%" height="100%" fill="#0c1f52" opacity="0.32"/></svg>`,
  );
  const vignette = Buffer.from(
    `<svg width="${w}" height="${h}"><defs><radialGradient id="v" cx="50%" cy="48%" r="75%">
      <stop offset="0.55" stop-color="#030817" stop-opacity="0"/><stop offset="1" stop-color="#030817" stop-opacity="0.72"/>
    </radialGradient></defs><rect width="100%" height="100%" fill="url(#v)"/></svg>`,
  );
  return sharp(base)
    .composite([{ input: tint, blend: "soft-light" }, { input: vignette }])
    .sharpen({ sigma: 0.7 })
    .toBuffer();
}

async function panel(p, w, h) {
  const [head, sub] = HEADLINES[p.collection] ?? ["TIMELESS ELEGANCE", "Crafted to perfection"];
  const logo = await sharp("public/brand/sjc-logo-white.png").resize({ width: Math.round(w * 0.34) }).toBuffer();
  const { height: lh } = await sharp(logo).metadata();
  const cx = w / 2;
  // wrap the product name onto two lines if long
  const words = p.name.split(" ");
  const lines = [];
  for (const wd of words) {
    const last = lines[lines.length - 1];
    if (last && (last + " " + wd).length <= 16) lines[lines.length - 1] = last + " " + wd;
    else lines.push(wd);
  }
  const nameY = h * 0.5;
  const svg = `<svg width="${w}" height="${h}" xmlns="http://www.w3.org/2000/svg">
    <defs><radialGradient id="g" cx="50%" cy="40%" r="80%"><stop offset="0" stop-color="#11285c"/><stop offset="1" stop-color="${NAVY}"/></radialGradient></defs>
    <rect width="100%" height="100%" fill="url(#g)"/>
    <rect x="22" y="22" width="${w - 44}" height="${h - 44}" fill="none" stroke="${GOLD}" stroke-opacity="0.35" stroke-width="1.5"/>
    <text x="${cx}" y="${h * 0.36}" text-anchor="middle" font-family="Engravers MT" font-size="${w * 0.045}" letter-spacing="${w * 0.009}" fill="#f5f2ec">${esc(head)}</text>
    <text x="${cx}" y="${h * 0.36 + w * 0.085}" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="${w * 0.062}" fill="${GOLD}">${esc(sub)}</text>
    <line x1="${cx - w * 0.22}" y1="${nameY - w * 0.05}" x2="${cx - w * 0.04}" y2="${nameY - w * 0.05}" stroke="${GOLD}" stroke-opacity="0.6"/>
    <rect x="${cx - 7}" y="${nameY - w * 0.05 - 7}" width="14" height="14" fill="none" stroke="${GOLD}" transform="rotate(45 ${cx} ${nameY - w * 0.05})"/>
    <line x1="${cx + w * 0.04}" y1="${nameY - w * 0.05}" x2="${cx + w * 0.22}" y2="${nameY - w * 0.05}" stroke="${GOLD}" stroke-opacity="0.6"/>
    ${lines.map((l, i) => `<text x="${cx}" y="${nameY + w * 0.06 + i * w * 0.085}" text-anchor="middle" font-family="Garamond" font-size="${w * 0.075}" fill="#f5f2ec">${esc(l)}</text>`).join("")}
    <text x="${cx}" y="${h - 70}" text-anchor="middle" font-family="Engravers MT" font-size="${w * 0.03}" letter-spacing="${w * 0.008}" fill="#c9ced6" fill-opacity="0.75">LAB-GROWN DIAMONDS</text>
  </svg>`;
  return sharp(Buffer.from(svg))
    .composite([{ input: logo, left: Math.round(cx - (w * 0.34) / 2), top: Math.round(h * 0.1) }])
    .png()
    .toBuffer()
    .then((b) => ({ buf: b, lh }));
}

for (const p of pieces) {
  if (ONLY && p.id !== ONLY) continue;
  const ph = p.photos;
  // grid: big hero + 2 stacked | detail, type panel, detail
  const topH = 1130, botH = H - topH - G * 3;
  const heroW = 1000, sideW = W - heroW - G * 3, sideH = (topH - G) / 2;
  const bW = Math.round((W - G * 4) * 0.32), pW = W - G * 4 - bW * 2;
  const comps = [
    { input: await tile(ph[0], heroW, topH), left: G, top: G },
    { input: await tile(ph[1], sideW, sideH), left: G * 2 + heroW, top: G },
    { input: await tile(ph[2], sideW, sideH), left: G * 2 + heroW, top: G * 2 + sideH },
    { input: await tile(ph[3], bW, botH), left: G, top: topH + G * 2 },
    { input: (await panel(p, pW, botH)).buf, left: G * 2 + bW, top: topH + G * 2 },
    { input: await tile(ph[4] ?? ph[0], bW, botH), left: G * 3 + bW + pW, top: topH + G * 2 },
  ];
  await sharp({ create: { width: W, height: H, channels: 3, background: NAVY } })
    .composite(comps)
    .webp({ quality: 84 })
    .toFile(`public/products/${p.id}/lookbook.webp`);
  console.log("lookbook", p.id);
}
