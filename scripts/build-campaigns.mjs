// Premium campaign + editorial layouts for every photographed piece, built only from the
// real navy-studio photos (scripts/restyle-all.mjs) - no AI, no paid tools.
//   public/products/<id>/campaign.webp   navy campaign grid      (1600 x 2000)
//   public/products/<id>/editorial.webp  ivory magazine editorial (1600 x 2000)
//   + full-quality JPGs in <export dir>
// usage: node scripts/build-campaigns.mjs "<navy photo dir>" "<export dir>" [only-id]
import sharp from "sharp";
import { mkdirSync, readFileSync } from "node:fs";

const SRC = process.argv[2] ?? "../product-photos/navy";
const EXPORT = process.argv[3] ?? "../SJC-campaigns";
const ONLY = process.argv[4];
mkdirSync(EXPORT, { recursive: true });
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));
const byId = Object.fromEntries(pieces.map((p) => [p.id, p]));

const W = 1600, H = 2000;
const NAVY = "#040a1d", INK = "#0b1a3d", GOLD = "#d9b77e", GOLD_DK = "#a8834c";
const IVORY = "#f3efe8", PAPER = "#e8e1d5";

const HEADLINES = {
  "Bridal Couture": ["TIMELESS ELEGANCE", "Crafted to Perfection"],
  Riviera: ["A LINE OF LIGHT", "Brilliance, Unbroken"],
  "Statement Earrings": ["FRAMED IN LIGHT", "Made to be Noticed"],
  Stackables: ["STACKED BRILLIANCE", "Worn Your Way"],
  "Colour Edit": ["A SPECTRUM OF LIGHT", "Colour, Crafted"],
  "Hoops & Huggies": ["CIRCLES OF LIGHT", "Brilliance All Around"],
  "Everyday Studs": ["EVERYDAY BRILLIANCE", "Small Stones, Big Light"],
  "Solitaire Studs": ["ONE PERFECT STONE", "Pure and Simple"],
  "Heirloom Brooches": ["MADE TO BE PASSED DOWN", "Heirloom Artistry"],
  "Cocktail Rings": ["A ROYAL STATEMENT", "Colour in Command"],
};

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const svg = (w, h, body) => Buffer.from(`<svg width="${w}" height="${h}" xmlns="http://www.w3.org/2000/svg">${body}</svg>`);
const diamond = (cx, cy, s, stroke, sw = 1.4) =>
  `<path d="M${cx} ${cy - s}L${cx + s * 0.8} ${cy}L${cx} ${cy + s}L${cx - s * 0.8} ${cy}Z" fill="none" stroke="${stroke}" stroke-width="${sw}"/>`;
const ornament = (cx, cy, half, c) =>
  `<line x1="${cx - half}" y1="${cy}" x2="${cx - 14}" y2="${cy}" stroke="${c}" stroke-opacity="0.7"/>${diamond(cx, cy, 7, c)}<line x1="${cx + 14}" y1="${cy}" x2="${cx + half}" y2="${cy}" stroke="${c}" stroke-opacity="0.7"/>`;

/** wrap words into lines of at most n characters */
function wrap(text, n) {
  const lines = [];
  for (const wd of text.split(" ")) {
    const last = lines[lines.length - 1];
    if (last && (last + " " + wd).length <= n) lines[lines.length - 1] = last + " " + wd;
    else lines.push(wd);
  }
  return lines;
}

// ---------------------------------------------------------------- photo tiles
const meta = new Map();
/** where the jewellery is: centroid of the bright (diamond / metal) pixels */
async function focus(name) {
  if (meta.has(name)) return meta.get(name);
  const img = sharp(`${SRC}/${name}.jpg`);
  const { width, height } = await img.metadata();
  const sw = 240, sh = Math.round((240 * height) / width);
  const px = await img.clone().resize(sw, sh).greyscale().raw().toBuffer();
  const bl = await sharp(px, { raw: { width: sw, height: sh, channels: 1 } }).blur(2).extractChannel(0).raw().toBuffer();
  // sparkle = bright AND locally contrasty, so smooth pale areas never count
  const weight = (i) => (px[i] > 130 ? (px[i] - 130) * Math.min(1, Math.abs(px[i] - bl[i]) / 18) : 0);
  let sx = 0, sy = 0, n = 0;
  for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
    const wgt = weight(y * sw + x);
    sx += x * wgt; sy += y * wgt; n += wgt;
  }
  // integral image of the sparkle weights, for "densest sparkle" window search
  const I = new Float64Array((sw + 1) * (sh + 1));
  for (let y = 0; y < sh; y++) for (let x = 0; x < sw; x++) {
    const wgt = weight(y * sw + x);
    I[(y + 1) * (sw + 1) + x + 1] = wgt + I[y * (sw + 1) + x + 1] + I[(y + 1) * (sw + 1) + x] - I[y * (sw + 1) + x];
  }
  const f = { width, height, sw, sh, I, fx: n ? sx / n / sw : 0.5, fy: n ? sy / n / sh : 0.5 };
  meta.set(name, f);
  return f;
}

/** centre (0-1) of the cw x ch window (image px) holding the most sparkle */
function densest(f, cw, ch) {
  const { width, height, sw, sh, I } = f;
  const ww = Math.max(1, Math.round((cw / width) * sw)), wh = Math.max(1, Math.round((ch / height) * sh));
  let best = -1, bx = 0, by = 0;
  for (let y = 0; y + wh <= sh; y += 2) for (let x = 0; x + ww <= sw; x += 2) {
    const s = I[(y + wh) * (sw + 1) + x + ww] - I[y * (sw + 1) + x + ww] - I[(y + wh) * (sw + 1) + x] + I[y * (sw + 1) + x];
    if (s > best) { best = s; bx = x; by = y; }
  }
  return { x: (bx + ww / 2) / sw, y: (by + wh / 2) / sh };
}

/** crop around the jewellery at w x h; zoom > 1 = macro detail. Soft vignette for depth. */
async function tile(name, w, h, zoom = 1, bias = { x: 0, y: 0 }) {
  const f = await focus(name);
  const { width, height } = f;
  const aspect = w / h;
  let cw = width, ch = width / aspect;
  if (ch > height) { ch = height; cw = height * aspect; }
  cw /= zoom; ch /= zoom;
  // full views stay centred on the piece; macro crops go where the stones are densest
  const { x: fx, y: fy } = zoom > 1.2 ? densest(f, cw, ch) : { x: f.fx, y: f.fy };
  const cx = Math.min(width - cw / 2, Math.max(cw / 2, (fx + bias.x) * width));
  const cy = Math.min(height - ch / 2, Math.max(ch / 2, (fy + bias.y) * height));
  const region = { left: Math.round(cx - cw / 2), top: Math.round(cy - ch / 2), width: Math.round(cw), height: Math.round(ch) };
  const vignette = svg(w, h, `<defs><radialGradient id="v" cx="50%" cy="46%" r="72%">
      <stop offset="0.6" stop-color="#020611" stop-opacity="0"/><stop offset="1" stop-color="#020611" stop-opacity="0.55"/>
    </radialGradient></defs><rect width="100%" height="100%" fill="url(#v)"/>`);
  return sharp(`${SRC}/${name}.jpg`)
    .extract(region)
    .resize(w, h, { kernel: "lanczos3" })
    .sharpen({ sigma: zoom > 1.5 ? 0.9 : 0.5 })
    .composite([{ input: vignette }])
    .toBuffer();
}

const logoWhite = (width) => sharp("public/brand/sjc-logo-white.png").resize({ width }).png().toBuffer();
async function logoInk(width, color) {
  const white = await logoWhite(width);
  const { height } = await sharp(white).metadata();
  return sharp({ create: { width, height, channels: 4, background: color } })
    .composite([{ input: white, blend: "dest-in" }]).png().toBuffer();
}

async function textPanel(w, h, bg, body, extra = []) {
  return sharp(svg(w, h, `<rect width="100%" height="100%" fill="${bg}"/>${body}`)).composite(extra).png().toBuffer();
}

// ---------------------------------------------------------------- A: navy campaign
async function campaign(p, num) {
  const ph = p.photos;
  const m = p.matching ? byId[p.matching]?.photos ?? [] : [];
  const G = 12;
  const topH = 1020, heroW = 1030, sideW = W - heroW - G, sideH = (topH - G) / 2;
  const botY = topH + G, botH = H - botY, colW = 520, smallH = Math.floor((botH - G * 2) / 3);
  const panelW = W - colW * 2 - G * 2;

  const [head, sub] = HEADLINES[p.collection] ?? HEADLINES["Bridal Couture"];
  const nameLines = wrap(p.name.toUpperCase(), 15);
  const nameSize = Math.min(58, Math.floor((panelW * 0.84) / (Math.max(...nameLines.map((l) => l.length)) * 0.74)));
  const cx = panelW / 2;
  const logoW = 190;
  const logo = await logoWhite(logoW);
  const nameY = 560;
  const panel = await textPanel(panelW, botH, NAVY, `
    <defs><radialGradient id="g" cx="50%" cy="38%" r="75%"><stop offset="0" stop-color="#10275a"/><stop offset="1" stop-color="${NAVY}"/></radialGradient></defs>
    <rect width="100%" height="100%" fill="url(#g)"/>
    <rect x="24" y="24" width="${panelW - 48}" height="${botH - 48}" fill="none" stroke="${GOLD}" stroke-opacity="0.45"/>
    <rect x="32" y="32" width="${panelW - 64}" height="${botH - 64}" fill="none" stroke="${GOLD}" stroke-opacity="0.18"/>
    <text x="${cx}" y="280" text-anchor="middle" font-family="Engravers MT" font-size="27" letter-spacing="5" fill="#f6f2ea">${esc(head)}</text>
    <text x="${cx}" y="350" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="46" fill="${GOLD}">${esc(sub)}</text>
    ${ornament(cx, 430, 120, GOLD)}
    ${nameLines.map((l, i) => `<text x="${cx}" y="${nameY + i * nameSize * 1.12}" text-anchor="middle" font-family="Bodoni MT" font-size="${nameSize}" letter-spacing="3" fill="#f6f2ea">${esc(l)}</text>`).join("")}
    ${wrap(p.tagline, 30).map((l, i) => `<text x="${cx}" y="${nameY + nameLines.length * nameSize * 1.12 + 30 + i * 36}" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="29" fill="#c9cfdb" fill-opacity="0.85">${esc(l)}</text>`).join("")}
    <line x1="${cx - 40}" y1="${botH - 150}" x2="${cx + 40}" y2="${botH - 150}" stroke="${GOLD}" stroke-opacity="0.6"/>
    <text x="${cx}" y="${botH - 105}" text-anchor="middle" font-family="Engravers MT" font-size="17" letter-spacing="5" fill="#c9cfdb" fill-opacity="0.8">LAB-GROWN DIAMONDS</text>
    <text x="${cx}" y="${botH - 75}" text-anchor="middle" font-family="Garamond" font-size="20" letter-spacing="3" fill="${GOLD}" fill-opacity="0.8">N° ${String(num).padStart(2, "0")}</text>`,
    [{ input: logo, left: Math.round(cx - logoW / 2), top: 90 }]);

  const pick = (i) => ph[i % ph.length];
  const comps = [
    { input: await tile(ph[0], heroW, topH), left: 0, top: 0 },
    { input: await tile(pick(1), sideW, Math.floor(sideH)), left: heroW + G, top: 0 },
    { input: await tile(m[0] ?? pick(2), sideW, Math.ceil(sideH)), left: heroW + G, top: Math.floor(sideH) + G },
    { input: await tile(ph[0], colW, smallH, 2.8), left: 0, top: botY },
    { input: await tile(pick(1), colW, smallH, 2.4), left: 0, top: botY + smallH + G },
    { input: await tile(pick(2), colW, botH - smallH * 2 - G * 2, 2.6), left: 0, top: botY + (smallH + G) * 2 },
    { input: panel, left: colW + G, top: botY },
    { input: await tile(m[1] ?? pick(3), colW, botH), left: W - colW, top: botY },
  ];
  return sharp({ create: { width: W, height: H, channels: 3, background: NAVY } }).composite(comps).png().toBuffer();
}

// ---------------------------------------------------------------- B: ivory editorial
async function editorial(p, num) {
  const ph = p.photos;
  const m = p.matching ? byId[p.matching]?.photos ?? [] : [];
  const pick = (i) => ph[i % ph.length];
  const N = String(num).padStart(2, "0");

  // T1 - statement + big faint number
  const t1 = await textPanel(380, 440, PAPER, `
    <text x="190" y="408" text-anchor="middle" font-family="Bodoni MT" font-size="230" fill="${INK}" fill-opacity="0.08">${N}</text>
    <text x="190" y="110" text-anchor="middle" font-family="Engravers MT" font-size="22" letter-spacing="4" fill="${INK}">A STATEMENT</text>
    <text x="190" y="150" text-anchor="middle" font-family="Engravers MT" font-size="22" letter-spacing="4" fill="${INK}">OF ELEGANCE</text>
    ${ornament(190, 196, 70, GOLD_DK)}`);

  // T2 - the product name, magazine cover style
  const nameLines = wrap(p.name.toUpperCase(), 14);
  const tagLines = wrap(p.tagline, 40);
  const nameSize = Math.min(nameLines.length > 2 ? 64 : 84, Math.floor(640 / (Math.max(...nameLines.map((l) => l.length)) * 0.74)));
  const lead = nameSize * 1.04;
  const nameTop = 96 + nameSize * 0.78;
  const ruleY = nameTop + (nameLines.length - 1) * lead + 34;
  const t2 = await textPanel(768, 440, IVORY, `
    <text x="64" y="66" font-family="Engravers MT" font-size="15" letter-spacing="5" fill="${GOLD_DK}">${esc(p.collection.toUpperCase())} · N° ${N}</text>
    ${nameLines.map((l, i) => `<text x="64" y="${nameTop + i * lead}" font-family="Bodoni MT" font-size="${nameSize}" letter-spacing="2" fill="${INK}">${esc(l)}</text>`).join("")}
    <line x1="64" y1="${ruleY}" x2="200" y2="${ruleY}" stroke="${GOLD_DK}" stroke-width="1.5"/>
    ${tagLines.map((l, i) => `<text x="64" y="${ruleY + 48 + i * 36}" font-family="Garamond" font-style="italic" font-size="30" fill="${INK}" fill-opacity="0.8">${esc(l)}</text>`).join("")}`);

  // T4 - crafted to be cherished
  const t4 = await textPanel(520, 324, PAPER, `
    <text x="260" y="128" text-anchor="middle" font-family="Engravers MT" font-size="21" letter-spacing="4" fill="${INK}">CRAFTED TO BE</text>
    <text x="260" y="166" text-anchor="middle" font-family="Engravers MT" font-size="21" letter-spacing="4" fill="${INK}">CHERISHED</text>
    <text x="260" y="234" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="50" fill="${GOLD_DK}">Forever.</text>`);

  // T3 - details
  const t3 = await textPanel(348, 324, NAVY, `
    <rect x="16" y="16" width="316" height="292" fill="none" stroke="${GOLD}" stroke-opacity="0.4"/>
    <text x="174" y="120" text-anchor="middle" font-family="Engravers MT" font-size="17" letter-spacing="4" fill="#f6f2ea">LUXURY IS</text>
    <text x="174" y="152" text-anchor="middle" font-family="Engravers MT" font-size="17" letter-spacing="4" fill="#f6f2ea">IN THE</text>
    <text x="174" y="206" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="46" fill="${GOLD}">Details</text>
    ${diamond(174, 252, 7, GOLD)}`);

  // T5 - brand column
  const logoW = 190, logo = await logoInk(logoW, INK);
  const quote = ["Where classic", "craftsmanship", "meets modern", "sophistication."];
  const t5 = await textPanel(268, 628, IVORY, `
    <line x1="134" y1="190" x2="134" y2="250" stroke="${GOLD_DK}"/>
    ${quote.map((l, i) => `<text x="134" y="${300 + i * 38}" text-anchor="middle" font-family="Garamond" font-style="italic" font-size="29" fill="${INK}">${l}</text>`).join("")}
    ${diamond(134, 480, 7, GOLD_DK)}
    <text x="134" y="560" text-anchor="middle" font-family="Engravers MT" font-size="12" letter-spacing="3" fill="${INK}" fill-opacity="0.75">LAB-GROWN</text>
    <text x="134" y="582" text-anchor="middle" font-family="Engravers MT" font-size="12" letter-spacing="3" fill="${INK}" fill-opacity="0.75">DIAMONDS</text>`,
    [{ input: logo, left: Math.round(134 - logoW / 2), top: 60 }]);

  const comps = [
    { input: t1, left: 0, top: 0 },
    { input: await tile(ph[0], 420, 440, 2.6), left: 396, top: 0 },
    { input: t2, left: 832, top: 0 },
    { input: await tile(pick(1), 520, 560), left: 0, top: 456 },
    { input: t4, left: 0, top: 1032 },
    { input: await tile(ph[0], 700, 900), left: 536, top: 456 },
    { input: await tile(m[0] ?? pick(2), 348, 560), left: 1252, top: 456 },
    { input: t3, left: 1252, top: 1032 },
    { input: await tile(pick(3), 780, 628), left: 0, top: 1372 },
    { input: await tile(pick(1), 520, 628, 2.4), left: 796, top: 1372 },
    { input: t5, left: 1332, top: 1372 },
  ];
  return sharp({ create: { width: W, height: H, channels: 3, background: IVORY } }).composite(comps).png().toBuffer();
}

for (const [i, p] of pieces.entries()) {
  if (ONLY && p.id !== ONLY) continue;
  const num = i + 1, N = String(num).padStart(2, "0");
  for (const [kind, make] of [["campaign", campaign], ["editorial", editorial]]) {
    const buf = await make(p, num);
    await sharp(buf).webp({ quality: 86 }).toFile(`public/products/${p.id}/${kind}.webp`);
    await sharp(buf).jpeg({ quality: 93, chromaSubsampling: "4:4:4" }).toFile(`${EXPORT}/${N}-${p.id}-${kind}.jpg`);
  }
  console.log(N, p.id);
}
