// Remove Gemini's visible sparkle mark by reversing its alpha blend.
// The mark is white (255) blended over the picture with a fixed per-pixel alpha:
//   shown = a*255 + (1-a)*orig   =>   orig = (shown - a*255) / (1 - a)
// The alpha map is measured once (calibrate) on an image whose mark sits on plain backdrop,
// then reused. Gemini's invisible SynthID stays in the pixels.
// usage: node scripts/gemini-clean.mjs calibrate <plain.png> <cx> <cy>
//        node scripts/gemini-clean.mjs <in.png> <out.jpg>
import sharp from "sharp";
import { existsSync, readFileSync, writeFileSync } from "node:fs";

const ALPHA = "scripts/gemini-mark-alpha.json";
const S = 150; // working box size around the mark centre

async function load(src) {
  const { data, info } = await sharp(src).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  return { data, W: info.width, H: info.height };
}

/** centre of the neutral-grey star blob nearest the bottom-right corner */
function findMark({ data, W, H }) {
  let best = null;
  const X0 = Math.round(W * 0.8), Y0 = Math.round(H * 0.82);
  let sx = 0, sy = 0, n = 0;
  for (let y = Y0; y < H; y++) for (let x = X0; x < W; x++) {
    const p = (y * W + x) * 3, r = data[p], g = data[p + 1], b = data[p + 2], L = (r + g + b) / 3;
    if (L > 95 && Math.abs(r - g) < 16 && Math.abs(g - b) < 20 && Math.abs(r - b) < 24) { sx += x; sy += y; n++; }
  }
  if (n > 600) best = { cx: Math.round(sx / n), cy: Math.round(sy / n), n };
  return best;
}

if (process.argv[2] === "calibrate") {
  const [, , , src, cxs, cys] = process.argv;
  const img = await load(src);
  const cx = +cxs, cy = +cys, h = S / 2;
  // backdrop under the mark: quadratic fit to the ring outside the star (star = grey pixels, grown)
  const inStar = (x, y) => {
    for (let dy = -6; dy <= 6; dy += 3) for (let dx = -6; dx <= 6; dx += 3) {
      const p = ((y + dy) * img.W + x + dx) * 3, r = img.data[p], g = img.data[p + 1], b = img.data[p + 2];
      if ((r + g + b) / 3 > 70 && Math.abs(r - b) < 40) return true;
    }
    return false;
  };
  const A = [], V = [[], [], []];
  const f = (x, y) => { const u = (x - cx) / S, v = (y - cy) / S; return [1, u, v, u * u, v * v, u * v]; };
  for (let y = cy - h; y < cy + h; y++) for (let x = cx - h; x < cx + h; x++) {
    if (inStar(x, y)) continue;
    A.push(f(x, y)); const p = (y * img.W + x) * 3; for (let k = 0; k < 3; k++) V[k].push(img.data[p + k]);
  }
  const solve = (b) => {
    const m = 6, M = Array.from({ length: m }, () => new Float64Array(m + 1));
    for (let r = 0; r < A.length; r++) for (let i = 0; i < m; i++) { for (let j = 0; j < m; j++) M[i][j] += A[r][i] * A[r][j]; M[i][m] += A[r][i] * b[r]; }
    for (let i = 0; i < m; i++) { let p = i; for (let r = i + 1; r < m; r++) if (Math.abs(M[r][i]) > Math.abs(M[p][i])) p = r; [M[i], M[p]] = [M[p], M[i]];
      for (let r = 0; r < m; r++) if (r !== i) { const q = M[r][i] / M[i][i]; for (let c = i; c <= m; c++) M[r][c] -= q * M[i][c]; } }
    return M.map((row, i) => row[m] / row[i]);
  };
  const coef = V.map(solve);
  const alpha = [];
  for (let y = cy - h; y < cy + h; y++) for (let x = cx - h; x < cx + h; x++) {
    const p = (y * img.W + x) * 3, ff = f(x, y);
    let a = 0;
    for (let k = 0; k < 3; k++) { const bg = coef[k].reduce((s, c, i) => s + c * ff[i], 0); a += (img.data[p + k] - bg) / Math.max(1, 255 - bg); }
    a /= 3;
    alpha.push(+(a < 0.02 ? 0 : Math.min(0.95, a)).toFixed(4));
  }
  // one calibration per Gemini output width (the mark's size/offset differ between sizes)
  writeFileSync(`scripts/gemini-mark-alpha-${img.W}.json`, JSON.stringify({ size: S, dx: cx - (img.W - 1), dy: cy - (img.H - 1), W: img.W, H: img.H, alpha }));
  console.log("calibrated, max alpha", Math.max(...alpha));
  process.exit(0);
}

const [src, out] = process.argv.slice(2);
const img = await load(src);
const out3 = Buffer.from(img.data);
const SIZED = `scripts/gemini-mark-alpha-${img.W}.json`;
const calFile = existsSync(SIZED) ? SIZED : ALPHA;
if (!existsSync(calFile)) throw new Error("run calibrate first");
const cal = JSON.parse(readFileSync(calFile, "utf8"));
const found = findMark(img);
// the mark sits at a fixed offset from the bottom-right corner (scaled to this image's size)
const sc = img.W / cal.W;
let cx = Math.round(img.W - 1 + cal.dx * sc), cy = Math.round(img.H - 1 + cal.dy * sc);
void found; // position is fixed; the small search below refines it
// refine by a small search: the offset whose un-blend leaves the smoothest result
const h = cal.size / 2;
const unblend = (ox, oy, write) => {
  let rough = 0;
  for (let y = 0; y < cal.size; y++) for (let x = 0; x < cal.size; x++) {
    const a = cal.alpha[y * cal.size + x];
    if (!a) continue;
    const tx = ox - h + x, ty = oy - h + y;
    if (tx < 0 || ty < 0 || tx >= img.W || ty >= img.H) continue;
    const p = (ty * img.W + tx) * 3;
    for (let k = 0; k < 3; k++) {
      const v = Math.max(0, Math.min(255, (img.data[p + k] - a * 255) / (1 - a)));
      if (write) out3[p + k] = Math.round(v);
      else if (k === 1) { const q = p - 3; rough += Math.abs(v - ((img.data[q + 1] - (cal.alpha[y * cal.size + x - 1] || 0) * 255) / (1 - (cal.alpha[y * cal.size + x - 1] || 0)))); }
    }
  }
  return rough;
};
// extra marks (e.g. a copy carried over from an earlier draft): node ... in out cx cy [cx cy ...]
const centres = [[cx, cy]];
// Gemini edits often carry a copy of the previous mark ~128px up-left of the real one
{
  const ex = cx - 128, ey = cy - 128;
  let sx = 0, sy = 0, n = 0;
  for (let y = ey - 70; y < ey + 70; y++) for (let x = ex - 70; x < ex + 70; x++) {
    if (x < 0 || y < 0 || x >= img.W || y >= img.H) continue;
    const p = (y * img.W + x) * 3, r = img.data[p], g = img.data[p + 1], b = img.data[p + 2];
    if ((r + g + b) / 3 > 80 && Math.abs(r - g) < 20 && Math.abs(g - b) < 24 && Math.abs(r - b) < 30) { sx += x; sy += y; n++; }
  }
  // NO_CARRY=1: fresh-chat images never carry a second mark (and light scenes false-trigger this test)
  if (n > 700 && process.argv.length <= 4 && process.env.NO_CARRY !== "1") { centres.push([Math.round(sx / n), Math.round(sy / n)]); console.log("carried-over mark at", centres[1].join(",")); }
}
for (let i = 4; i + 1 < process.argv.length; i += 2) centres.push([+process.argv[i], +process.argv[i + 1]]);
let best = { r: Infinity, x: cx, y: cy };
for (let oy = cy - 3; oy <= cy + 3; oy++) for (let ox = cx - 3; ox <= cx + 3; ox++) {
  const r = unblend(ox, oy, false);
  if (r < best.r) best = { r, x: ox, y: oy };
}
unblend(best.x, best.y, true);
// extra copies are a weaker / greyer blend: shown = k*a*C + (1 - k*a)*orig.
// Search strength k, colour C and a small offset for the smoothest un-blended result.
const src2 = Buffer.from(out3);
const unblendK = (ox, oy, kk, C, write) => {
  let rough = 0;
  const val = (p, a) => (src2[p] - kk * a * C) / (1 - kk * a);
  for (let y = 0; y < cal.size; y++) for (let x = 1; x < cal.size; x++) {
    const a = cal.alpha[y * cal.size + x];
    const a0 = cal.alpha[y * cal.size + x - 1];
    if (!a && !a0) continue;
    const tx = ox - h + x, ty = oy - h + y;
    if (tx < 1 || ty < 0 || tx >= img.W || ty >= img.H) continue;
    const p = (ty * img.W + tx) * 3;
    if (write) { for (let k = 0; k < 3; k++) out3[p + k] = Math.round(Math.max(0, Math.min(255, val(p + k, a)))); }
    else if ((a > 0.15) !== (a0 > 0.15)) {
      // across the star's edge the corrected inside must continue the untouched outside
      for (let k = 0; k < 3; k++) rough += Math.abs(val(p + k, a) - val(p - 3 + k, a0));
    }
  }
  return rough;
};
for (const [mx, my] of process.env.UNBLEND_EXTRA ? centres.slice(1) : []) {
  let bk = { r: Infinity };
  for (const C of [255, 210, 170, 130]) for (let kk = 0.3; kk <= 1.001; kk += 0.05)
    for (let oy = my - 4; oy <= my + 4; oy += 2) for (let ox = mx - 4; ox <= mx + 4; ox += 2) {
      const r = unblendK(ox, oy, kk, C, false);
      if (r < bk.r) bk = { r, ox, oy, kk, C };
    }
  for (let oy = bk.oy - 1; oy <= bk.oy + 1; oy++) for (let ox = bk.ox - 1; ox <= bk.ox + 1; ox++) {
    const r = unblendK(ox, oy, bk.kk, bk.C, false);
    if (r < bk.r) bk = { ...bk, r, ox, oy };
  }
  unblendK(bk.ox, bk.oy, bk.kk, bk.C, true);
  console.log("carried-over mark un-blended", JSON.stringify({ x: bk.ox, y: bk.oy, k: +bk.kk.toFixed(2), C: bk.C }));
}
// carried-over copies on plain backdrop: patch from the left, brightness matched
for (const [mx, my] of centres.slice(1)) {
  const pad = 24, size = cal.size + pad * 2;
  const m = Buffer.alloc(size * size);
  for (let y = 0; y < cal.size; y++) for (let x = 0; x < cal.size; x++) if (cal.alpha[y * cal.size + x] > 0.03) m[(y + pad) * size + x + pad] = 255;
  const one = { raw: { width: size, height: size, channels: 1 } };
  const soft9 = await sharp(m, one).blur(9).extractChannel(0).raw().toBuffer();
  const grown = Buffer.from(soft9.map((v) => (v > 4 ? 255 : 0)));
  const a = await sharp(grown, one).blur(2.5).extractChannel(0).raw().toBuffer();
  const ox = mx - h - pad, oy = my - h - pad, dy = 0, dx = -(size + 4);
  if (process.env.DEBUG) { let full = 0, any = 0; for (const v of a) { if (v > 240) full++; if (v) any++; } console.log("extra mask", size, full, any, ox, oy); }
  // match brightness: mean of the unmasked ring at the target vs at the source
  const off = [0, 0, 0];
  let cnt = 0;
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    if (a[y * size + x]) continue;
    const tx = ox + x, ty = oy + y;
    if (tx + dx < 0 || tx >= img.W || ty < 0 || ty >= img.H) continue;
    const tp = (ty * img.W + tx) * 3, sp = (ty * img.W + tx + dx) * 3;
    for (let k = 0; k < 3; k++) off[k] += img.data[tp + k] - img.data[sp + k];
    cnt++;
  }
  for (let k = 0; k < 3; k++) off[k] /= Math.max(1, cnt);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const al = a[y * size + x] / 255, tx = ox + x, ty = oy + y;
    if (!al || tx + dx < 0 || ty < 0 || tx >= img.W || ty >= img.H) continue;
    const tp = (ty * img.W + tx) * 3, sp = (ty * img.W + tx + dx) * 3;
    for (let k = 0; k < 3; k++) out3[tp + k] = Math.round(img.data[tp + k] * (1 - al) + (img.data[sp + k] + off[k]) * al);
  }
}
await sharp(out3, { raw: { width: img.W, height: img.H, channels: 3 } }).jpeg({ quality: 95, chromaSubsampling: "4:4:4" }).toFile(out);
console.log("mark removed at", best.x, best.y);
