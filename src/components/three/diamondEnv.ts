import * as THREE from "three";

/**
 * Procedural jewellery-studio environment, seen only inside the diamonds.
 * Equirectangular, linear HDR. A soft grey tent broken by black flags, tall white
 * strip lights, an overhead softbox ring and a few small hot points: this is how
 * jewellery photographers light diamonds so they read as a crisp mosaic of white
 * and black facets with sparkle - never a flat white blob or a dark grey one.
 */
export function createDiamondEnv({ width = 1024, height = 512 } = {}) {
  const data = new Float32Array(width * height * 4);
  const TAU = Math.PI * 2;
  // hot points: [azimuth, elevation, radius(rad), intensity]
  const sparks: [number, number, number, number][] = [];
  for (let i = 0; i < 22; i++) {
    const h = (n: number) => Math.abs(Math.sin((i + 1) * n) * 43758.5453) % 1;
    sparks.push([h(12.99) * TAU, 0.15 + h(78.23) * 1.2, 0.018 + h(39.4) * 0.02, 35 + h(5.17) * 45]);
  }
  for (let y = 0; y < height; y++) {
    const el = (y / (height - 1) - 0.5) * Math.PI; // -pi/2 (down) .. +pi/2 (up)
    for (let x = 0; x < width; x++) {
      const az = (x / width) * TAU;
      // base: dim tent, darker below (the "floor"), brighter above
      let v = 0.12 + 0.18 * Math.max(0, Math.sin(el));
      // 14 broad panels of uneven width/brightness around the horizon (softbox / black
      // flag / grey card): broad so each flat facet reads as ONE solid tone, like a
      // real stone, uneven so the mosaic is not a regular pinwheel
      const k = (az / TAU) * 14 + 0.3 * Math.sin(az * 3.0);
      const f = k - Math.floor(k);
      const idx = ((Math.floor(k) % 14) + 14) % 14;
      const hash = Math.abs(Math.sin((idx + 1) * 12.9898) * 43758.5453) % 1;
      const top = 0.35 + 0.55 * hash; // panels end at different heights
      if (el > -0.8 && el < top) {
        const kind = idx % 3;
        if (kind === 0 && f > 0.08 && f < 0.92) v = 0.8 + 1.4 * hash; // softbox
        else if (kind === 1 && f > 0.05 && f < 0.95) v = 0.0; // black flag
        else if (kind === 2) v = 0.25 + 0.35 * hash; // grey card
      }
      // overhead ring of 6 softboxes
      if (el > 0.95 && el < 1.3) {
        const k6 = (az / TAU) * 6;
        const f6 = k6 - Math.floor(k6);
        if (f6 > 0.2 && f6 < 0.8) v = 3.0;
      }
      // black flag straight overhead (dark table reflections give contrast)
      if (el > 1.38) v = 0.02;
      let r = v, g = v, b = v;
      // small hot points -> sparkle
      for (const [sa, se, sr, si] of sparks) {
        const cosd = Math.sin(el) * Math.sin(se) + Math.cos(el) * Math.cos(se) * Math.cos(az - sa);
        const d = Math.acos(Math.min(1, Math.max(-1, cosd)));
        if (d < sr) {
          const w = 1 - d / sr;
          r += si * w * w;
          g += si * w * w * 0.98;
          b += si * w * w * 0.95;
        }
      }
      // a faint navy cast in the low areas keeps the brand colour in the shadows
      if (v < 0.2) {
        r = r * 0.7 + 0.01;
        g = g * 0.8 + 0.02;
        b = b * 1.0 + 0.05;
      }
      const i = (y * width + x) * 4;
      data[i] = r;
      data[i + 1] = g;
      data[i + 2] = b;
      data[i + 3] = 1;
    }
  }
  // half float: linearly filterable on (almost) every GPU, unlike 32-bit float
  const half = new Uint16Array(data.length);
  for (let i = 0; i < data.length; i++) half[i] = THREE.DataUtils.toHalfFloat(data[i]);
  const tex = new THREE.DataTexture(half, width, height, THREE.RGBAFormat, THREE.HalfFloatType);
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.colorSpace = THREE.LinearSRGBColorSpace;
  tex.magFilter = THREE.LinearFilter;
  tex.minFilter = THREE.LinearFilter;
  tex.wrapS = THREE.RepeatWrapping;
  tex.needsUpdate = true;
  return tex;
}
