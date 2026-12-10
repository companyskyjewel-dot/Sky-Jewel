// "Navy studio" restyle of a real product photo - no AI, the jewellery pixels are untouched:
//   1. find the lilac paper backdrop: smooth, lilac-tinted pixels connected to the frame edge
//   2. replace it with a deep navy studio sweep (radial light + fine velvet grain)
//   3. tint the black velvet bust / stand towards navy velvet
// Exported as restyle(srcPath, width) -> Buffer (sRGB, 3 channels)
import sharp from "sharp";

const smooth = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

export async function restyle(src, width = 1600) {
  const { data, info } = await sharp(src).rotate().resize({ width }).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const { width: W, height: H } = info;
  const N = W * H;

  // ---- backdrop colour = median of the brightest sample patch: the top strip, or a corner
  //      (in close-ups the top strip is velvet and the paper only shows in a corner)
  const patch = (x0, y0, x1, y1) => {
    const s = [];
    for (let y = y0; y < y1; y += 4) for (let x = x0; x < x1; x += 4) s.push((y * W + x) * 3);
    return s;
  };
  const cw = Math.round(W * 0.06), chh = Math.round(H * 0.06);
  const patches = [
    patch(0, 2, W, Math.min(40, H)),
    patch(0, 0, cw, chh), patch(W - cw, 0, W, chh), patch(0, H - chh, cw, H), patch(W - cw, H - chh, W, H),
  ];
  const medOf = (s, k) => s.map((i) => data[i + k]).sort((a, b) => a - b)[s.length >> 1];
  const meds = patches.map((s) => [medOf(s, 0), medOf(s, 1), medOf(s, 2)]);
  const bg = meds.reduce((a, b) => (b[0] + b[1] + b[2] > a[0] + a[1] + a[2] ? b : a));
  const bgSum = bg[0] + bg[1] + bg[2];
  const bgChroma = [bg[0] / bgSum, bg[1] / bgSum, bg[2] / bgSum];

  // ---- local contrast (sparkle detector) on a 5x5 box via luma
  const luma = new Float32Array(N);
  for (let i = 0; i < N; i++) luma[i] = (0.299 * data[i * 3] + 0.587 * data[i * 3 + 1] + 0.114 * data[i * 3 + 2]) / 255;
  const detail = new Float32Array(N);
  for (let y = 2; y < H - 2; y++)
    for (let x = 2; x < W - 2; x++) {
      let mn = 1, mx = 0;
      for (let dy = -2; dy <= 2; dy += 2) for (let dx = -2; dx <= 2; dx += 2) { const v = luma[(y + dy) * W + x + dx]; if (v < mn) mn = v; if (v > mx) mx = v; }
      detail[y * W + x] = mx - mn;
    }

  // ---- candidate backdrop pixels: same chroma as the paper, not too dark, smooth
  const cand = new Uint8Array(N);
  for (let i = 0; i < N; i++) {
    const r = data[i * 3], g = data[i * 3 + 1], b = data[i * 3 + 2];
    const s = r + g + b + 1;
    const dc = Math.abs(r / s - bgChroma[0]) + Math.abs(g / s - bgChroma[1]) + Math.abs(b / s - bgChroma[2]);
    const rel = s / bgSum; // brightness relative to the paper (shadows on paper ~0.4)
    if (dc < 0.06 && rel > 0.33 && detail[i] < 0.09) cand[i] = 1;
  }

  // ---- connected regions of candidates: keep those touching the frame edge, plus large
  //      enclosed ones (paper seen through a hoop or under a stand). Sparkly diamonds never
  //      form large smooth regions, so they are never selected.
  const mask = new Uint8Array(N);
  const label = new Int32Array(N).fill(-1);
  const MIN_ENCLOSED = N * 0.0015;
  for (let s0 = 0; s0 < N; s0++) {
    if (!cand[s0] || label[s0] >= 0) continue;
    const region = [];
    let edge = false;
    const stack = [s0];
    label[s0] = s0;
    while (stack.length) {
      const i = stack.pop();
      region.push(i);
      const x = i % W, y = (i / W) | 0;
      if (x === 0 || y === 0 || x === W - 1 || y === H - 1) edge = true;
      for (const j of [x > 0 ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) {
        if (j >= 0 && j < N && cand[j] && label[j] < 0) { label[j] = s0; stack.push(j); }
      }
    }
    if (edge || region.length > MIN_ENCLOSED) for (const i of region) mask[i] = 1;
  }
  // grow 2-3 px into the anti-aliased rim (kills the pale outline), then feather
  const grown = await sharp(Buffer.from(mask.map((v) => v * 255)), { raw: { width: W, height: H, channels: 1 } })
    .blur(1.6).threshold(40).extractChannel(0).raw().toBuffer();
  const soft = await sharp(grown, { raw: { width: W, height: H, channels: 1 } })
    .blur(1.4).extractChannel(0).raw().toBuffer();
  // rim zone: a few px either side of the backdrop boundary, where paper-coloured light
  // spills onto the edge of the bust / stand
  const zone = await sharp(grown, { raw: { width: W, height: H, channels: 1 } })
    .blur(4).extractChannel(0).raw().toBuffer();
  const chromaDist = (p) => {
    const s = data[p] + data[p + 1] + data[p + 2] + 1;
    return Math.abs(data[p] / s - bgChroma[0]) + Math.abs(data[p + 1] / s - bgChroma[1]) + Math.abs(data[p + 2] / s - bgChroma[2]);
  };

  // ---- compose
  const out = Buffer.alloc(N * 3);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let y = 0; y < H; y++)
    for (let x = 0; x < W; x++) {
      const i = y * W + x, p = i * 3;
      let r = data[p], g = data[p + 1], b = data[p + 2];
      const L = luma[i];
      const mx = Math.max(r, g, b), mn = Math.min(r, g, b);
      const sat = mx ? (mx - mn) / mx : 0;

      // velvet: dark, unsaturated -> navy velvet with the same light falloff.
      // In the rim zone, paper-tinted edge pixels of any brightness are treated as velvet too.
      let wv = (1 - smooth(0.22, 0.42, L)) * (1 - smooth(0.18, 0.4, sat));
      let rim = 0;
      if (zone[i] > 6 && soft[i] < 250) {
        rim = (1 - smooth(0.05, 0.1, chromaDist(p))) * smooth(6, 60, zone[i]);
        if (rim > wv) wv = rim;
      }
      if (wv > 0) {
        // rim light is spill from the paper: pull it down to velvet brightness
        const k = (rim > 0 ? L + (Math.min(L * 0.45, 0.13) - L) * rim : L) * 255;
        const nr = k * 0.5, ng = k * 0.7, nb = Math.min(255, k * 1.42 + 5);
        r += (nr - r) * wv; g += (ng - g) * wv; b += (nb - b) * wv;
      }

      // backdrop -> navy sweep, lit from upper centre, keeping the paper's own shading
      const m = soft[i] / 255;
      if (m > 0) {
        const dx = (x / W - 0.5) * 1.2, dy = y / H - 0.32;
        const light = Math.max(0, 1 - Math.sqrt(dx * dx + dy * dy) * 1.15);
        const shade = Math.min(1.2, (data[p] + data[p + 1] + data[p + 2]) / bgSum); // stand shadows
        const grain = (rnd() - 0.5) * 6;
        const br = (5 + 16 * light) * shade + grain, bgG = (11 + 27 * light) * shade + grain, bb = (26 + 56 * light) * shade + grain;
        r += (br - r) * m; g += (bgG - g) * m; b += (bb - b) * m;
      }
      out[p] = Math.max(0, Math.min(255, r));
      out[p + 1] = Math.max(0, Math.min(255, g));
      out[p + 2] = Math.max(0, Math.min(255, b));
    }
  return sharp(out, { raw: { width: W, height: H, channels: 3 } })
    .linear(1.08, -4) // a touch more contrast so diamonds pop
    .sharpen({ sigma: 0.6 })
    .toBuffer({ resolveWithObject: false })
    .then((b) => sharp(b, { raw: { width: W, height: H, channels: 3 } }).png().toBuffer());
}

// CLI test: node scripts/navy-studio.mjs <photoDir> <outDir> DSC08163 DSC08120 ...
if (process.argv[1]?.endsWith("navy-studio.mjs")) {
  const [dir, outDir, ...names] = process.argv.slice(2);
  for (const n of names) {
    const buf = await restyle(`${dir}/${n}.jpg`, 1200);
    await sharp(buf).jpeg({ quality: 88 }).toFile(`${outDir}/${n}-navy.jpg`);
    console.log(n);
  }
}
