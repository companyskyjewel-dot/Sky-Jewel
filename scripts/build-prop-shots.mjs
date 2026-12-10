// Place a jewellery cut-out (from a navy-studio photo) onto a Blender-rendered prop scene,
// with a soft contact shadow, like a necklace draped over a leather cylinder.
// usage: node scripts/build-prop-shots.mjs <prop.png> <navy photo dir> <out dir> <DSC...>
import sharp from "sharp";
import { mkdirSync } from "node:fs";
import { cutout } from "./cutout.mjs";

// where the necklace sits on each prop (fractions of the prop image)
const SPOTS = {
  "prop-cylinder.png": { cx: 0.53, top: 0.2, width: 0.42, maxH: 0.5 },
};

const [prop, dir, out, ...names] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const pm = await sharp(prop).metadata();
const spot = SPOTS[prop.split(/[\\/]/).pop()] ?? SPOTS["prop-cylinder.png"];

for (const n of names) {
  const c = await cutout(`${dir}/${n}.jpg`, 2000);
  const cut = await sharp(c.png).extract(c.bbox).png().toBuffer();
  let w = Math.round(pm.width * spot.width);
  let h = Math.round((w * c.bbox.height) / c.bbox.width);
  if (h > pm.height * spot.maxH) { h = Math.round(pm.height * spot.maxH); w = Math.round((h * c.bbox.width) / c.bbox.height); }
  // the chain ends run "over the top" of the prop: fade the top few percent
  const fade = Buffer.from(`<svg width="${w}" height="${h}"><defs><linearGradient id="f" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.06" stop-color="#fff" stop-opacity="1"/></linearGradient></defs>
    <rect width="100%" height="100%" fill="url(#f)"/></svg>`);
  const piece = await sharp(cut).resize(w, h, { kernel: "lanczos3" }).composite([{ input: fade, blend: "dest-in" }]).png().toBuffer();
  // contact shadow: the alpha, darkened, blurred, nudged down-right
  const alpha = await sharp(piece).extractChannel(3).toBuffer();
  const shadow = await sharp({ create: { width: w, height: h, channels: 3, background: "#000208" } })
    .joinChannel(await sharp(alpha).linear(0.75, 0).blur(5).toBuffer())
    .png().toBuffer();
  const left = Math.round(pm.width * spot.cx - w / 2), top = Math.round(pm.height * spot.top);
  await sharp(prop)
    .composite([
      { input: shadow, left: left + 9, top: top + 14 },
      { input: piece, left, top },
    ])
    .jpeg({ quality: 93, chromaSubsampling: "4:4:4" })
    .toFile(`${out}/${n}-cylinder.jpg`);
  console.log(n);
}
