// Cut the jewellery out of a navy-studio photo (scripts/navy-studio.mjs output):
// diamonds and metal are bright / saturated-warm and much brighter than the local velvet.
// export cutout(src, width) -> { png (RGBA buffer), width, height, bbox }
import sharp from "sharp";

export async function cutout(src, width = 1600) {
  const { data, info } = await sharp(src).resize({ width }).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width: W, height: H } = info, N = W * H;
  const luma = Buffer.alloc(N);
  for (let i = 0; i < N; i++) luma[i] = Math.round(0.299 * data[i * 3] + 0.587 * data[i * 3 + 1] + 0.114 * data[i * 3 + 2]);
  // local background level (velvet) = heavy blur of a "dark-biased" copy
  const local = await sharp(luma, { raw: { width: W, height: H, channels: 1 } })
    .median(9).blur(W / 60).extractChannel(0).raw().toBuffer();
  const m = Buffer.alloc(N);
  for (let i = 0; i < N; i++) {
    const r = data[i * 3], g = data[i * 3 + 1], b = data[i * 3 + 2];
    const warm = r > b + 18 && r > 70; // gold metal
    const lift = luma[i] - local[i];
    const v = Math.max(0, Math.min(1, (lift - 22) / 40)) + (warm && lift > 8 ? 0.8 : 0);
    m[i] = Math.min(255, v * 255);
  }
  // close tiny gaps between stones / along the chain, then soften the edge
  const alpha = await sharp(m, { raw: { width: W, height: H, channels: 1 } })
    .dilate(1).erode(1).blur(0.8).extractChannel(0).raw().toBuffer();
  // drop isolated specks (velvet sparkle): keep pixels with enough masked neighbours
  const dens = await sharp(alpha, { raw: { width: W, height: H, channels: 1 } }).blur(6).extractChannel(0).raw().toBuffer();
  let x0 = W, y0 = H, x1 = 0, y1 = 0;
  const rgba = Buffer.alloc(N * 4);
  for (let i = 0; i < N; i++) {
    const a = dens[i] < 14 ? 0 : alpha[i];
    rgba[i * 4] = data[i * 3]; rgba[i * 4 + 1] = data[i * 3 + 1]; rgba[i * 4 + 2] = data[i * 3 + 2]; rgba[i * 4 + 3] = a;
    if (a > 128) { const x = i % W, y = (i / W) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  const png = await sharp(rgba, { raw: { width: W, height: H, channels: 4 } }).png().toBuffer();
  return { png, width: W, height: H, bbox: { left: x0, top: y0, width: x1 - x0 + 1, height: y1 - y0 + 1 } };
}

// CLI: node scripts/cutout.mjs <src.jpg> <out.png>  (preview on white + on navy)
if (process.argv[1]?.endsWith("cutout.mjs")) {
  const [src, out] = process.argv.slice(2);
  const c = await cutout(src);
  const cut = await sharp(c.png).extract(c.bbox).png().toBuffer();
  const { width: w, height: h } = c.bbox;
  const bgW = await sharp({ create: { width: w, height: h, channels: 3, background: "#f2efe9" } }).composite([{ input: cut }]).png().toBuffer();
  const bgN = await sharp({ create: { width: w, height: h, channels: 3, background: "#0a1a40" } }).composite([{ input: cut }]).png().toBuffer();
  await sharp({ create: { width: w * 2 + 20, height: h, channels: 3, background: "#000" } })
    .composite([{ input: bgW, left: 0, top: 0 }, { input: bgN, left: w + 20, top: 0 }]).jpeg().toFile(out);
  console.log(c.bbox);
}
