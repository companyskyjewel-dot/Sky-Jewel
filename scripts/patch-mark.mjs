// Cover a leftover Gemini sparkle mark by blending in nearby background texture.
// usage: node scripts/patch-mark.mjs <image.jpg> <cx> <cy> [radius=70] [dx=-150]
import sharp from "sharp";
import { readFileSync } from "node:fs";

const [f, cxs, cys, rs = "70", dxs = "-150"] = process.argv.slice(2);
const cx = +cxs, cy = +cys, r = +rs, dx = +dxs;
const buf = readFileSync(f);
const src = await sharp(buf).extract({ left: cx - r + dx, top: cy - r, width: 2 * r, height: 2 * r }).blur(2).raw().toBuffer();
const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${2 * r}" height="${2 * r}"><defs><radialGradient id="g"><stop offset="0.6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient></defs><rect width="100%" height="100%" fill="#000"/><circle cx="${r}" cy="${r}" r="${r}" fill="url(#g)"/></svg>`;
const alpha = await sharp(Buffer.from(svg)).greyscale().extractChannel(0).raw().toBuffer();
const patch = await sharp(src, { raw: { width: 2 * r, height: 2 * r, channels: 3 } })
  .joinChannel(alpha, { raw: { width: 2 * r, height: 2 * r, channels: 1 } }).png().toBuffer();
const out = await sharp(buf).composite([{ input: patch, left: cx - r, top: cy - r }]).jpeg({ quality: 95 }).toBuffer();
await sharp(out).toFile(f);
console.log("patched", f);
