// Contact sheets: 6x4 labelled thumbnails per sheet.
import sharp from "sharp";
import { readdirSync } from "node:fs";
const dir = process.argv[2];
const out = process.argv[3];
const files = readdirSync(dir).filter((f) => f.endsWith(".jpg")).sort();
const C = 6, R = 4, TW = 300, TH = 220, LH = 26;
for (let s = 0; s * C * R < files.length; s++) {
  const batch = files.slice(s * C * R, (s + 1) * C * R);
  const comps = [];
  for (let k = 0; k < batch.length; k++) {
    const x = (k % C) * TW, y = Math.floor(k / C) * (TH + LH);
    const img = await sharp(`${dir}/${batch[k]}`).rotate().resize(TW - 6, TH - 6, { fit: "contain", background: "#222" }).toBuffer();
    comps.push({ input: img, left: x + 3, top: y + 3 });
    const label = Buffer.from(`<svg width="${TW}" height="${LH}"><text x="8" y="19" font-family="Arial" font-size="17" font-weight="bold" fill="#ffd27a">${batch[k].replace(".jpg", "").replace("DSC0", "")}</text></svg>`);
    comps.push({ input: label, left: x, top: y + TH });
  }
  await sharp({ create: { width: C * TW, height: R * (TH + LH), channels: 3, background: "#111" } })
    .composite(comps).jpeg({ quality: 80 }).toFile(`${out}/sheet-${String(s + 1).padStart(2, "0")}.jpg`);
}
console.log("sheets", Math.ceil(files.length / (C * R)), "first", files[0], "last", files.at(-1));
