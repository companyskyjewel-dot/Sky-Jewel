"use client";

/**
 * ShinyImage - the React Bits <ShinyText /> sweep, applied to a product photo.
 *
 * ShinyText clips a moving light gradient to the glyphs (background-clip:text).
 * Here the same gradient engine is clipped to the product's silhouette with a
 * CSS mask (a PNG whose alpha is the product shape), and composited over the
 * photo so the band of light glides across the jewellery only.
 */
import { useEffect, useRef } from "react";

type Easing = "smooth" | "linear" | "snappy";

const EASINGS: Record<Easing, (t: number) => number> = {
  linear: (t) => t,
  smooth: (t) => 0.5 - Math.cos(Math.PI * t) / 2,
  snappy: (t) => (t < 0.5 ? 16 * Math.pow(t, 5) : 1 - Math.pow(-2 * t + 2, 5) / 2),
};
const FALLOFF = [0, 0.2, 0.4, 0.6, 0.8, 1];
const clamp = (v: number, min: number, max: number) => Math.min(max, Math.max(min, v));

function parseRGB(hex: string): [number, number, number] {
  const h = hex.replace("#", "");
  const n = h.length === 3 ? h.split("").map((c) => c + c).join("") : h;
  return [0, 2, 4].map((i) => parseInt(n.slice(i, i + 2), 16)) as [number, number, number];
}

export interface ShinyImageProps {
  /** silhouette mask (alpha = where the shine may appear) */
  maskSrc: string;
  shineColor?: string;
  /** seconds for one sweep */
  speed?: number;
  /** seconds of rest between sweeps */
  delay?: number;
  /** tilt of the band, degrees (90 upright) */
  angle?: number;
  /** band width, % of the element */
  shineWidth?: number;
  /** 0 crisp glint -> 1 soft sheen */
  softness?: number;
  /** 1-3 bands following each other */
  bands?: number;
  /** 0-1 bloom travelling with the band */
  glow?: number;
  /** peak strength of the light, 0-1 */
  intensity?: number;
  direction?: "left" | "right";
  easing?: Easing;
  className?: string;
}

export default function ShinyImage({
  maskSrc,
  shineColor = "#ffffff",
  speed = 2,
  delay = 0,
  angle = 120,
  shineWidth = 40,
  softness = 0.8,
  bands = 1,
  glow = 0,
  intensity = 1,
  direction = "left",
  easing = "smooth",
  className = "",
}: ShinyImageProps) {
  const bandRef = useRef<HTMLDivElement>(null);
  const glowRef = useRef<HTMLDivElement>(null);
  const settings = useRef({ shineColor, speed, delay, angle, shineWidth, softness, bands, glow, intensity, direction, easing });
  useEffect(() => {
    settings.current = { shineColor, speed, delay, angle, shineWidth, softness, bands, glow, intensity, direction, easing };
  });

  useEffect(() => {
    const band = bandRef.current;
    if (!band) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    let raf = 0;
    let timer = 0;
    let visible = true;
    let alive = true;
    let pending = false;

    const s = () => {
      const c = settings.current;
      return {
        ...c,
        speed: Math.max(0.1, c.speed),
        delay: Math.max(0, c.delay),
        shineWidth: clamp(c.shineWidth, 2, 200),
        softness: clamp(c.softness, 0, 1),
        bands: clamp(Math.round(c.bands), 1, 3),
        glow: clamp(c.glow, 0, 1),
        sign: c.direction === "right" ? 1 : -1,
        ease: EASINGS[c.easing] ?? EASINGS.smooth,
      };
    };
    const extent = () => {
      const c = s();
      return c.shineWidth / 2 + (c.bands - 1) * c.shineWidth * 1.3 + 2;
    };
    const entry = () => (s().sign > 0 ? -extent() : 100 + extent());
    const exit = () => (s().sign > 0 ? 100 + extent() : -extent());

    // same band construction as ShinyText (smoothstep falloff, trailing bands)
    const gradient = (pos: number) => {
      const c = s();
      const [r, g, b] = parseRGB(c.shineColor);
      const half = c.shineWidth / 2;
      const core = half * (1 - c.softness);
      const fade = half - core;
      const stops: [number, number][] = [];
      for (let i = 0; i < c.bands; i++) {
        const center = pos - c.sign * i * c.shineWidth * 1.3;
        const strength = 1 - i * 0.28;
        for (const side of [-1, 1]) {
          for (const f of FALLOFF) {
            stops.push([center + side * (core + fade * (1 - f)), f * f * (3 - 2 * f) * strength]);
          }
        }
      }
      stops.sort((a, b2) => a[0] - b2[0]);
      const col = (a: number) => `rgba(${r}, ${g}, ${b}, ${(a * c.intensity).toFixed(3)})`;
      const list = stops.map(([at, a]) => `${col(a)} ${at.toFixed(2)}%`);
      return `linear-gradient(${c.angle}deg, ${col(0)} 0%, ${list.join(", ")}, ${col(0)} 100%)`;
    };

    const draw = (pos: number | null) => {
      const img = pos === null ? "none" : gradient(pos);
      band.style.backgroundImage = img;
      if (glowRef.current) {
        glowRef.current.style.backgroundImage = img;
        glowRef.current.style.opacity = String(s().glow);
      }
    };

    const run = () => {
      if (!alive) return;
      const c = s();
      const from = entry();
      const to = exit();
      const start = performance.now();
      const dur = c.speed * 1000;
      const tick = (now: number) => {
        if (!alive) return;
        const t = clamp((now - start) / dur, 0, 1);
        draw(from + (to - from) * c.ease(t));
        if (t < 1) {
          raf = requestAnimationFrame(tick);
        } else {
          draw(null);
          timer = window.setTimeout(() => (visible ? run() : (pending = true)), c.delay * 1000);
        }
      };
      raf = requestAnimationFrame(tick);
    };

    // pause while off-screen
    const io = new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (visible && pending) {
        pending = false;
        run();
      }
    });
    io.observe(band);
    run();

    return () => {
      alive = false;
      cancelAnimationFrame(raf);
      clearTimeout(timer);
      io.disconnect();
    };
  }, []);

  const mask = {
    WebkitMaskImage: `url(${maskSrc})`,
    maskImage: `url(${maskSrc})`,
    WebkitMaskSize: "100% 100%",
    maskSize: "100% 100%",
    WebkitMaskRepeat: "no-repeat",
    maskRepeat: "no-repeat",
  } as const;

  return (
    <div aria-hidden className={`pointer-events-none absolute inset-0 ${className}`}>
      {/* bloom - unmasked & blurred so the light spills softly around the ring */}
      {glow > 0 && (
        <div className="absolute inset-0 blur-[18px]" style={{ mixBlendMode: "screen", ...mask }}>
          <div ref={glowRef} className="absolute inset-0" />
        </div>
      )}
      {/* the band of light, clipped to the product */}
      <div ref={bandRef} className="absolute inset-0" style={{ mixBlendMode: "plus-lighter", ...mask }} />
    </div>
  );
}
