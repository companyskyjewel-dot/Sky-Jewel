// Side-by-side centre crops of a few photos, for telling similar pieces apart.
// usage: node scripts/compare-photos.mjs <photoDir> <out.jpg> <crop 0-1> DSC08100 DSC08120 ...
import sharp from "sharp";
const [dir, out, cropArg, ...names] = process.argv.slice(2);
const crop = Number(cropArg);
const T = 520;
const comps = [];
for (let k = 0; k < names.length; k++) {
  const src = `${dir}/${names[k]}.jpg`;
  const { width, height } = await sharp(src).metadata();
  const w = Math.round(width * crop), h = Math.round(height * crop);
  const img = await sharp(src).extract({ left: Math.round((width - w) / 2), top: Math.round((height - h) / 2), width: w, height: h }).resize(T, T, { fit: "cover" }).toBuffer();
  comps.push({ input: img, left: k * T, top: 0 });
  comps.push({ input: Buffer.from(`<svg width="${T}" height="30"><text x="8" y="22" font-family="Arial" font-size="20" font-weight="bold" fill="#ffd27a">${names[k]}</text></svg>`), left: k * T, top: T });
}
await sharp({ create: { width: T * names.length, height: T + 30, channels: 3, background: "#111" } }).composite(comps).jpeg({ quality: 85 }).toFile(out);
