"use client";

import { Check, Heart, Info, Rotate3d, ShieldCheck, Truck, Video } from "lucide-react";
import { useRouter } from "next/navigation";
import { useMemo, useState } from "react";
import { useHydrated } from "@/lib/hooks";
import { ProductViewerLazy } from "@/components/three/Lazy";
import ShapeIcon from "@/components/ui/ShapeIcon";
import {
  CARATS, METALS, RING_SIZES, SHAPES, defaultConfig, getRings, metalById, shapeById,
  type Config, type RingProduct,
} from "@/lib/catalog";
import { emi, formatINR, priceFor } from "@/lib/pricing";
import { whatsappLink } from "@/lib/site";
import { useShop } from "@/lib/store";

const METAL_GROUPS = [
  { tone: "Yellow", ids: ["yellow-14k", "yellow-18k"] },
  { tone: "White", ids: ["white-14k", "white-18k"] },
  { tone: "Rose", ids: ["rose-14k", "rose-18k"] },
  { tone: "Platinum", ids: ["platinum"] },
] as const;

export default function Configurator({ product: initial, atelier = false }: { product: RingProduct; atelier?: boolean }) {
  const router = useRouter();
  const [product, setProduct] = useState(initial);
  const [config, setConfig] = useState<Config>(() => defaultConfig(initial));
  const [engrave, setEngrave] = useState(false);
  const [added, setAdded] = useState(false);
  const mounted = useHydrated();
  const addToCart = useShop((s) => s.addToCart);
  const wished = useShop((s) => s.wishlist.includes(product.id));
  const toggleWish = useShop((s) => s.toggleWishlist);

  const set = <K extends keyof Config>(k: K, v: Config[K]) => setConfig((c) => ({ ...c, [k]: v }));
  const finalConfig = useMemo(() => ({ ...config, engraving: engrave ? config.engraving?.trim() || undefined : undefined }), [config, engrave]);
  const price = priceFor(product, finalConfig);
  const metal = metalById(config.metal);
  const tone = METAL_GROUPS.find((g) => (g.ids as readonly string[]).includes(config.metal))!;

  const add = () => {
    addToCart(product.id, finalConfig, price);
    setAdded(true);
    setTimeout(() => setAdded(false), 2200);
  };

  return (
    <div className="theme-light grid grid-cols-1 lg:grid-cols-[1.25fr_1fr]">
      {/* ---------------- viewer */}
      <div className="keep-dark relative h-[62svh] bg-[radial-gradient(ellipse_at_50%_40%,#17306a_0%,#08142f_55%,#030817_100%)] lg:sticky lg:top-0 lg:h-[100svh]">
        <ProductViewerLazy productId={product.id} shape={config.shape} metal={config.metal} carat={config.carat} />
        <div className="pointer-events-none absolute bottom-6 left-1/2 flex -translate-x-1/2 items-center gap-2 whitespace-nowrap text-[11px] uppercase tracking-[0.25em] text-pearl/50">
          <Rotate3d className="h-4 w-4" strokeWidth={1.2} /> Drag to rotate · <span className="pointer-coarse:hidden">Scroll</span><span className="hidden pointer-coarse:inline">Pinch</span> to zoom
        </div>
        <div className="absolute left-6 top-28 hidden text-xs text-mist lg:block">
          <p className="eyebrow">Live 3D</p>
          <p className="mt-2 max-w-[12rem] leading-relaxed">
            {config.carat} ct {shapeById(config.shape).label.toLowerCase()} · {metal.label}
          </p>
        </div>
      </div>

      {/* ---------------- options */}
      <div className="px-6 pb-36 pt-10 lg:px-14 lg:pt-32">
        <p className="eyebrow">{product.collection}</p>
        <div className="mt-3 flex items-start justify-between gap-4">
          <h1 className="font-display text-5xl font-light leading-[1.02]">{product.name}</h1>
          <button
            onClick={() => toggleWish(product.id)}
            aria-label="Wishlist"
            aria-pressed={mounted && wished}
            className="mt-2 rounded-full border border-pearl/15 p-3 hover:border-champagne-300"
          >
            <Heart className={`h-4 w-4 ${mounted && wished ? "fill-champagne-300 text-champagne-300" : ""}`} strokeWidth={1.4} />
          </button>
        </div>
        <p className="mt-4 font-display text-xl italic text-pearl/70">{product.tagline}</p>

        <div className="mt-7 flex items-baseline gap-4">
          <span className="font-display text-4xl text-champagne-200" aria-live="polite">{formatINR(price)}</span>
          <span className="text-xs text-mist">incl. GST</span>
        </div>
        <p className="mt-1 text-sm text-mist">
          or <span className="text-pearl">{formatINR(emi(price))}/month</span> with no-cost EMI
        </p>

        <div className="hairline my-9" />

        {atelier && (
          <Section title="Setting" value={product.name}>
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
              {getRings().map((p) => (
                <button
                  key={p.id}
                  onClick={() => {
                    setProduct(p);
                    router.replace(`/custom?design=${p.id}`, { scroll: false });
                  }}
                  aria-pressed={p.id === product.id}
                  className={`border px-3 py-2.5 text-left text-xs transition-all ${
                    p.id === product.id ? "border-champagne-300 bg-champagne-300/5 text-champagne-50" : "border-pearl/12 text-pearl/75 hover:border-pearl/35"
                  }`}
                >
                  {p.name}
                </button>
              ))}
            </div>
          </Section>
        )}

        <Section title="Diamond shape" value={shapeById(config.shape).label}>
          <div className="grid grid-cols-6 gap-2">
            {SHAPES.map((s) => (
              <button
                key={s.id}
                onClick={() => set("shape", s.id)}
                aria-label={s.label}
                aria-pressed={config.shape === s.id}
                className={`flex aspect-square items-center justify-center border transition-all ${
                  config.shape === s.id ? "border-champagne-300 text-champagne-200" : "border-pearl/12 text-pearl/60 hover:border-pearl/35"
                }`}
              >
                <ShapeIcon shape={s.id} className="h-8 w-8" />
              </button>
            ))}
          </div>
        </Section>

        <Section title="Carat weight" value={`${config.carat} ct`}>
          <div className="flex flex-wrap gap-2">
            {CARATS.map((c) => (
              <button
                key={c}
                onClick={() => set("carat", c)}
                aria-pressed={config.carat === c}
                className={`min-w-14 border px-3 py-2.5 text-sm transition-all ${
                  config.carat === c ? "border-champagne-300 text-champagne-200" : "border-pearl/12 text-pearl/70 hover:border-pearl/35"
                }`}
              >
                {c}
              </button>
            ))}
          </div>
        </Section>

        <Section title="Metal" value={metal.label}>
          <div className="flex gap-3">
            {METAL_GROUPS.map((g) => {
              const m = METALS.find((x) => x.id === g.ids[g.ids.length - 1])!;
              const active = g.tone === tone.tone;
              return (
                <button
                  key={g.tone}
                  onClick={() => set("metal", g.ids[g.ids.length - 1])}
                  aria-label={g.tone}
                  aria-pressed={active}
                  className={`flex flex-col items-center gap-2 text-[11px] tracking-wider ${active ? "text-champagne-200" : "text-pearl/60"}`}
                >
                  <span className={`h-12 w-12 rounded-full border-2 p-1 ${active ? "border-champagne-300" : "border-transparent"}`}>
                    <span className="block h-full w-full rounded-full" style={{ background: `radial-gradient(circle at 30% 30%, #fff, ${m.color} 45%, #5d5040)` }} />
                  </span>
                  {g.tone}
                </button>
              );
            })}
          </div>
          {tone.ids.length > 1 && (
            <div className="mt-4 inline-flex border border-pearl/12">
              {tone.ids.map((id) => (
                <button
                  key={id}
                  onClick={() => set("metal", id)}
                  aria-pressed={config.metal === id}
                  className={`px-5 py-2 text-xs tracking-wider ${config.metal === id ? "bg-pearl/10 text-pearl" : "text-pearl/55"}`}
                >
                  {id.endsWith("18k") ? "18K" : "14K"}
                </button>
              ))}
            </div>
          )}
        </Section>

        <Section title="Ring size" value={`Size ${config.size} (IN)`} id="size">
          <select
            value={config.size}
            onChange={(e) => set("size", Number(e.target.value))}
            className="w-full border border-pearl/15 bg-navy-950 px-4 py-3 text-sm focus:border-champagne-300 focus:outline-none"
          >
            {RING_SIZES.map((s) => (
              <option key={s} value={s}>
                Indian size {s} · {(12.5 + s * 0.333).toFixed(1)} mm inner diameter
              </option>
            ))}
          </select>
          <p className="mt-2 flex items-center gap-1.5 text-xs text-mist">
            <Info className="h-3.5 w-3.5" /> Unsure? We send a free ring sizer with every order and resize once for free.
          </p>
        </Section>

        <Section title="Engraving" value={engrave ? "Added · ₹1,500" : "Optional"}>
          <label className="flex cursor-pointer items-center gap-3 text-sm text-pearl/80">
            <input type="checkbox" checked={engrave} onChange={(e) => setEngrave(e.target.checked)} className="h-4 w-4 accent-champagne-400" />
            Add a private message inside the band
          </label>
          {engrave && (
            <input
              maxLength={18}
              value={config.engraving ?? ""}
              onChange={(e) => set("engraving", e.target.value)}
              placeholder="e.g. Forever · 14.02.27"
              className="mt-3 w-full border border-pearl/15 bg-transparent px-4 py-3 font-display text-lg italic focus:border-champagne-300 focus:outline-none"
            />
          )}
        </Section>

        {/* CTA */}
        <div className="mt-10 hidden gap-3 lg:flex">
          <button onClick={add} className="btn-gold flex-1">
            {added ? <><Check className="h-4 w-4" /> Added to Bag</> : <>Add to Bag · {formatINR(price)}</>}
          </button>
        </div>
        <a
          href={whatsappLink(`Hi SJC, I'm interested in the ${product.name} (${config.carat} ct ${config.shape}, ${metal.label}, size ${config.size}).`)}
          target="_blank"
          rel="noopener noreferrer"
          className="btn-ghost mt-3 w-full"
        >
          <Video className="h-4 w-4" /> See it live on a video call
        </a>

        <ul className="mt-9 grid grid-cols-3 gap-3 text-center text-[11px] leading-snug text-mist">
          <li className="flex flex-col items-center gap-2"><ShieldCheck className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />IGI/GIA certified</li>
          <li className="flex flex-col items-center gap-2"><Truck className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />Free insured shipping</li>
          <li className="flex flex-col items-center gap-2"><Rotate3d className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />Made to order · 21 days</li>
        </ul>

        <div className="mt-12 space-y-px">
          <Details title="Specifications" open>
            <dl className="grid grid-cols-2 gap-y-2.5 text-sm">
              <dt className="text-mist">Centre stone</dt><dd>{config.carat} ct {shapeById(config.shape).label}, lab-grown</dd>
              <dt className="text-mist">Setting</dt><dd>{product.features.prongs}-claw{product.features.halo ? " with halo" : ""}{product.features.pave ? ", pavé band" : ""}</dd>
              <dt className="text-mist">Metal</dt><dd>{metal.label}</dd>
              <dt className="text-mist">Certification</dt><dd>IGI / GIA report</dd>
              <dt className="text-mist">Hallmark</dt><dd>BIS HUID</dd>
            </dl>
          </Details>
          <Details title="Shipping & returns">
            <p className="text-sm leading-relaxed text-mist">
              Each piece is made to order and ships fully insured within 21 days. Free resizing once within 60 days.
            </p>
          </Details>
          <Details title="Care">
            <p className="text-sm leading-relaxed text-mist">
              Clean gently with warm water, mild soap and a soft brush. Complimentary professional cleaning, for life.
            </p>
          </Details>
        </div>
      </div>

      {/* mobile sticky CTA (CRO) */}
      <div data-sticky-cta className="fixed inset-x-0 bottom-0 z-40 flex items-center gap-4 border-t border-pearl/10 bg-navy-950/90 px-5 py-3.5 backdrop-blur-xl lg:hidden">
        <div className="flex-1">
          <p className="font-display text-2xl leading-none text-champagne-200">{formatINR(price)}</p>
          <p className="mt-1 text-[11px] text-mist">{formatINR(emi(price))}/mo EMI</p>
        </div>
        <button onClick={add} className="btn-gold !px-6 !py-3.5">
          {added ? "Added ✓" : "Add to Bag"}
        </button>
      </div>
    </div>
  );
}

function Section({ title, value, children, id }: { title: string; value: string; children: React.ReactNode; id?: string }) {
  return (
    <div className="mb-9" id={id}>
      <div className="mb-4 flex items-baseline justify-between">
        <h2 className="text-xs uppercase tracking-[0.25em] text-mist">{title}</h2>
        <span className="text-sm text-pearl/85">{value}</span>
      </div>
      {children}
    </div>
  );
}

function Details({ title, children, open }: { title: string; children: React.ReactNode; open?: boolean }) {
  return (
    <details open={open} className="group border-t border-pearl/10 py-5">
      <summary className="flex cursor-pointer list-none items-center justify-between font-display text-xl">
        {title}
        <span className="text-mist transition-transform group-open:rotate-45">+</span>
      </summary>
      <div className="mt-4">{children}</div>
    </details>
  );
}
