// Builds web assets from the brand source images in public/brand/.
//   hero-reference.png -> public/brand/hero-ring.webp (ring + box + velvet, no baked text)
//   sjc-logo.png       -> public/brand/sjc-logo-white.png (transparent, white strokes)
import sharp from "sharp";

const SRC_HERO = process.argv[2] ?? "public/brand/hero-reference.png";

// ---- hero: keep everything right of the copy column; mask the baked nav row
const CROP_X = 840;
const hero = sharp(SRC_HERO);
const { width, height } = await hero.metadata();
const w = width - CROP_X;
const { data } = await sharp(SRC_HERO).extract({ left: 1450, top: 120, width: 1, height: 1 }).raw().toBuffer({ resolveWithObject: true });
const bg = `rgb(${data[0]},${data[1]},${data[2]})`;
const navMask = Buffer.from(
  `<svg width="${w}" height="${height}" xmlns="http://www.w3.org/2000/svg">
     <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
       <stop offset="0" stop-color="${bg}" stop-opacity="1"/>
       <stop offset="0.72" stop-color="${bg}" stop-opacity="1"/>
       <stop offset="1" stop-color="${bg}" stop-opacity="0"/>
     </linearGradient></defs>
     <rect x="0" y="0" width="${w}" height="112" fill="url(#g)"/>
   </svg>`,
);
await sharp(SRC_HERO)
  .extract({ left: CROP_X, top: 0, width: w, height })
  .composite([{ input: navMask, top: 0, left: 0 }])
  .webp({ quality: 92 })
  .toFile("public/brand/hero-ring.webp");

// ---- ring mask: silhouette of the metal + diamonds, used to clip the shine
//      band to the ring (the image equivalent of ShinyText's background-clip:text)
{
  const lum = await sharp(SRC_HERO)
    .extract({ left: CROP_X, top: 0, width: w, height })
    .greyscale()
    .linear(3.4, -95)
    .blur(1.2)
    .raw()
    .toBuffer();
  const clear = (x0, y0, x1, y1) => {
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) lum[y * w + x] = 0;
  };
  clear(0, 0, w, 430); // everything above the ring (box, logo, nav row)
  clear(0, 430, 250, 540); // box edge left of the stone
  clear(420, 430, w, 495); // box face above the right shoulder
  clear(0, 595, 165, height); // velvet, left of the ring
  clear(165, 655, 320, height); // velvet under the left shoulder
  clear(320, 672, w, height); // velvet under the band
  clear(690, 430, w, height); // box / velvet right of the ring
  // feather the cut lines so no rectangle edges ever show in the light
  const soft = await sharp(lum, { raw: { width: w, height, channels: 1 } }).blur(3.5).extractChannel(0).raw().toBuffer();
  await sharp({ create: { width: w, height, channels: 3, background: "#ffffff" } })
    .joinChannel(soft, { raw: { width: w, height, channels: 1 } })
    .png()
    .toFile("public/brand/hero-ring-mask.png");
}

// ---- logo: the approved artwork, unchanged. Exact un-mixing of white over the
//      navy ground (alpha = (lum - navy) / (255 - navy)) keeps every stroke at its
//      original weight; upscaled 3x first so the edges stay smooth on retina.
{
  const SRC = "public/brand/sjc-logo.png";
  const { width: lw, height: lh } = await sharp(SRC).metadata();
  const S = 3;
  const W = lw * S;
  const H = lh * S;
  const lum = await sharp(SRC).resize(W, H, { kernel: "lanczos3" }).greyscale().extractChannel(0).raw().toBuffer();
  const navy = (await sharp(SRC).extract({ left: 6, top: 6, width: 1, height: 1 }).greyscale().extractChannel(0).raw().toBuffer())[0];
  const alpha = Buffer.alloc(W * H);
  for (let i = 0; i < alpha.length; i++) alpha[i] = Math.max(0, Math.min(255, Math.round(((lum[i] - navy) / (255 - navy)) * 255)));
  const png = await sharp({ create: { width: W, height: H, channels: 3, background: "#ffffff" } })
    .joinChannel(alpha, { raw: { width: W, height: H, channels: 1 } })
    .png()
    .toBuffer();
  const info = await sharp(png).trim({ threshold: 4 }).png({ compressionLevel: 9 }).toFile("public/brand/sjc-logo-white.png");
  console.log("logo", info.width, "x", info.height, "navy", navy);

  // favicon / touch icon: the original square artwork, untouched
  await sharp(SRC).resize(512, 512, { kernel: "lanczos3" }).png().toFile("src/app/icon.png");
  await sharp(SRC).resize(180, 180, { kernel: "lanczos3" }).png().toFile("src/app/apple-icon.png");
}

console.log("hero", w, "x", height, "bg", bg);
