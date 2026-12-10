// Wait for the newest Gemini download, move it into AI-shots/<name>.png, write a cleaned JPG
// (scripts/gemini-clean.mjs) and a side-by-side check sheet next to the original photo.
// usage: node scripts/grab-gemini.mjs <name> <original photo> <check sheet out>
import sharp from "sharp";
import { readdirSync, statSync, renameSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { homedir } from "node:os";

const [name, original, sheet] = process.argv.slice(2);
const DL = `${homedir()}/Downloads`;
const DIR = "c:/Users/dines/Downloads/sky diamond/SJC-campaigns/AI-shots";
const since = Date.now() - Number(process.env.SINCE_MS ?? 120_000);
let file;
for (let t = 0; t < 90 && !file; t++) {
  const f = readdirSync(DL).filter((n) => /^Gemini_Generated_Image_.*\.(png|jpe?g)$/.test(n))
    .map((n) => ({ n, s: statSync(`${DL}/${n}`) })).filter((x) => x.s.mtimeMs > since && x.s.size > 100_000)
    .sort((a, b) => b.s.mtimeMs - a.s.mtimeMs)[0];
  if (f) { await new Promise((r) => setTimeout(r, 1500)); file = f.n; } else await new Promise((r) => setTimeout(r, 1000));
}
if (!file) { console.log("no download found"); process.exit(1); }
// raw download kept beside the cleaned JPG (Gemini sometimes saves .jpg instead of .png)
const png = file.endsWith(".png") ? `${DIR}/${name}.png` : `${DIR}/${name}.orig.jpg`;
renameSync(`${DL}/${file}`, png);
execFileSync("node", ["scripts/gemini-clean.mjs", png, `${DIR}/${name}.jpg`], { stdio: "inherit" });
// on JPG downloads the un-blend leaves a dark star: cover it with neighbouring texture
if (!file.endsWith(".png")) {
  const { width, height } = await sharp(`${DIR}/${name}.jpg`).metadata();
  execFileSync("node", ["scripts/patch-mark.mjs", `${DIR}/${name}.jpg`, String(width - 112), String(height - 112)], { stdio: "inherit" });
}
const [a, b] = await Promise.all([sharp(`${DIR}/${name}.jpg`).resize({ height: 1000 }).toBuffer(), sharp(original).resize({ height: 1000 }).toBuffer()]);
const [ma, mb] = await Promise.all([sharp(a).metadata(), sharp(b).metadata()]);
await sharp({ create: { width: ma.width + mb.width + 10, height: 1000, channels: 3, background: "#000" } })
  .composite([{ input: a, left: 0, top: 0 }, { input: b, left: ma.width + 10, top: 0 }]).jpeg().toFile(sheet);
console.log("saved", png);
