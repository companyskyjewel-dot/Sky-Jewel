"use client";

import { Gem, Heart, MessageCircle, Rotate3d, ShieldCheck, Truck, Video } from "lucide-react";
import { PieceViewerLazy } from "@/components/three/Lazy";
import Image from "next/image";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { logEnquiry } from "@/app/actions";
import { getProduct, type PieceProduct } from "@/lib/catalog";
import { useHydrated } from "@/lib/hooks";
import { formatINR } from "@/lib/pricing";
import { SITE, whatsappLink } from "@/lib/site";
import { useShop } from "@/lib/store";

/** Product page for a photographed piece: gallery + enquiry-led purchase. */
export default function PieceView({ product }: { product: PieceProduct }) {
  // -1 = the live 3D model. The page opens on the first photo (instant); the 3D view is the last
  // thumbnail, and its model is fetched quietly once the page is idle so it opens fast when tapped.
  const [active, setActive] = useState(0);
  // the first photo loads alone at top priority; the rest of the gallery waits until it is on screen
  const [firstShown, setFirstShown] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setFirstShown(true), 2500); // never hold the gallery back for long
    return () => clearTimeout(t);
  }, []);
  const modelUrl = product.model?.url;
  const worn = product.category === "necklaces";
  useEffect(() => {
    if (!modelUrl || !firstShown) return;
    const conn = (navigator as Navigator & { connection?: { saveData?: boolean } }).connection;
    if (conn?.saveData) return;
    // after the main photo is up: fetch the 3D code, model, mannequin and lighting in the background
    const warm = () => void import("@/components/three/PieceViewer").then((m) => m.preloadPiece(modelUrl, worn)).catch(() => {});
    if ("requestIdleCallback" in window) {
      const id = window.requestIdleCallback(warm, { timeout: 3000 });
      return () => window.cancelIdleCallback(id);
    }
    const t = setTimeout(warm, 1500);
    return () => clearTimeout(t);
  }, [modelUrl, worn, firstShown]);
  const [zoom, setZoom] = useState<{ x: number; y: number } | null>(null);
  const swipe = useRef<{ x: number; y: number } | null>(null);
  const mounted = useHydrated();
  const wished = useShop((s) => s.wishlist.includes(product.id));
  const toggleWish = useShop((s) => s.toggleWishlist);
  const match = product.matching ? getProduct(product.matching) : undefined;

  // every piece is made to order in either gold purity; the choice travels with the enquiry
  const [karat, setKarat] = useState<"14K" | "18K">("18K");
  // computed pieces price per purity; owner-priced pieces have one price; otherwise on request
  const price = product.prices ? product.prices[karat] : product.price;
  const enquire = whatsappLink(
    price === null
      ? `Hi SJC, I'd love the price and availability of the ${product.name} in ${karat} gold.`
      : `Hi SJC, I'd like to order the ${product.name} in ${karat} gold (${formatINR(price)} on your website). Is it available?`,
  );
  const videoCall = whatsappLink(`Hi SJC, I'd like to see the ${product.name} (${karat} gold) on a live video call.`);
  // every tap is saved as a lead in Supabase (never blocks the chat opening)
  const lead = (kind: "whatsapp" | "video_call") => () => void logEnquiry(kind, product.id, `/product/${product.slug}`).catch(() => {});

  return (
    <div className="theme-light grid grid-cols-1 lg:grid-cols-[1.25fr_1fr]">
      {/* ---------------- gallery */}
      <div className="pt-28 lg:sticky lg:top-0 lg:h-[100svh] lg:pt-36">
        <div className="flex h-full flex-col gap-3 lg:flex-row-reverse lg:gap-4 lg:pb-8 lg:pl-8">
          <div
            className={`keep-dark relative aspect-[4/5] flex-1 cursor-zoom-in overflow-hidden bg-navy-950 lg:aspect-auto ${active === -1 ? "" : "touch-pan-y"}`}
            onPointerMove={(e) => {
              if (e.pointerType !== "mouse") return; // hover zoom is for a mouse only; a tap must not leave it zoomed
              const r = e.currentTarget.getBoundingClientRect();
              setZoom({ x: ((e.clientX - r.left) / r.width) * 100, y: ((e.clientY - r.top) / r.height) * 100 });
            }}
            onPointerLeave={() => setZoom(null)}
            onTouchStart={(e) => {
              const t = e.touches[0];
              swipe.current = e.touches.length === 1 && active !== -1 ? { x: t.clientX, y: t.clientY } : null;
            }}
            onTouchEnd={(e) => {
              const s = swipe.current;
              swipe.current = null;
              if (!s) return;
              const t = e.changedTouches[0];
              const dx = t.clientX - s.x;
              if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(t.clientY - s.y) * 1.2) return;
              // photos 0..n-1, then the 3D view (-1) at the end; the 3D view itself uses drags to rotate
              const order = [...product.images.map((_, i) => i), ...(product.model ? [-1] : [])];
              const at = order.indexOf(active);
              const next = order[Math.min(order.length - 1, Math.max(0, at + (dx < 0 ? 1 : -1)))];
              setFirstShown(true);
              setActive(next);
            }}
          >
            {!firstShown && (
              <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center gap-4 bg-[radial-gradient(ellipse_at_50%_40%,#17306a_0%,#08142f_55%,#030817_100%)]">
                <div className="h-px w-40 overflow-hidden bg-white/10">
                  <div className="h-full w-1/3 animate-[loadbar_1.1s_ease-in-out_infinite] bg-champagne-300" />
                </div>
                <span className="eyebrow">Polishing facets</span>
              </div>
            )}
            {product.images.map((src, i) =>
              i === 0 || i === active || firstShown ? (
              <Image
                key={src}
                src={src}
                alt={i === 0 ? `${product.name}, ${product.stones.toLowerCase()} in ${product.metal.toLowerCase()}` : ""}
                fill
                preload={i === 0}
                fetchPriority={i === 0 ? "high" : "low"}
                onLoad={i === 0 ? () => setFirstShown(true) : undefined}
                quality={90}
                sizes="(max-width: 1024px) 100vw, 55vw"
                className={`${/(campaign|editorial)\.webp$/.test(src) ? "bg-navy-950 object-contain" : "object-cover"} transition-[opacity,transform] duration-700 ease-[var(--ease-lux)] ${i === active ? "opacity-100" : "opacity-0"}`}
                style={i === active && zoom ? { transform: "scale(1.9)", transformOrigin: `${zoom.x}% ${zoom.y}%` } : undefined}
              />
              ) : null,
            )}
            {active === -1 && product.model && (
              <div className="absolute inset-0 cursor-grab active:cursor-grabbing" data-lenis-prevent onMouseMove={(e) => e.stopPropagation()}>
                <PieceViewerLazy url={product.model.url} metal={product.model.metal} />
                <span className="pointer-events-none absolute bottom-4 left-1/2 -translate-x-1/2 whitespace-nowrap text-[11px] tracking-[0.2em] text-pearl/60">
                  DRAG TO ROTATE · <span className="pointer-coarse:hidden">SCROLL</span><span className="hidden pointer-coarse:inline">PINCH</span> TO ZOOM
                </span>
              </div>
            )}
            {product.model && (
              <button
                type="button"
                onClick={() => {
                  setZoom(null);
                  setFirstShown(true);
                  setActive(active === -1 ? 0 : -1);
                }}
                onPointerMove={(e) => e.stopPropagation()}
                className={`absolute left-4 z-10 flex cursor-pointer items-center gap-2 border border-champagne-300/40 bg-navy-950/70 px-3.5 py-2 text-[11px] font-semibold tracking-[0.2em] text-champagne-200 backdrop-blur transition-colors hover:border-champagne-300 hover:bg-navy-950/90 ${active === -1 ? "top-4" : "bottom-4"}`}
              >
                <Rotate3d className="h-4 w-4" strokeWidth={1.4} />
                {active === -1 ? "PHOTOS" : "VIEW IN 3D"}
              </button>
            )}
            {active >= 0 && (
              <span className="pointer-events-none absolute bottom-4 right-4 bg-navy-950/55 px-3 py-1.5 text-[11px] tracking-[0.2em] text-pearl/85 backdrop-blur">
                {active + 1} / {product.images.length}
              </span>
            )}
          </div>

          <div className="flex gap-2 overflow-x-auto px-6 lg:w-20 lg:flex-col lg:overflow-visible lg:px-0" data-lenis-prevent>
            {product.images.map((src, i) => (
              <button
                key={src}
                onClick={() => setActive(i)}
                aria-label={`View image ${i + 1}`}
                aria-pressed={i === active}
                className={`relative aspect-square w-16 shrink-0 overflow-hidden border transition-all lg:w-full ${
                  i === active ? "border-champagne-300" : "border-transparent opacity-60 hover:opacity-100"
                }`}
              >
                {firstShown && <Image src={src} alt="" fill sizes="80px" className="object-cover" />}
              </button>
            ))}
            {product.model && (
              <button
                onClick={() => setActive(-1)}
                aria-label="View in 3D"
                aria-pressed={active === -1}
                className={`keep-dark flex aspect-square w-16 shrink-0 flex-col items-center justify-center gap-1 border bg-navy-900 text-[10px] tracking-[0.18em] text-champagne-200 transition-all lg:w-full ${
                  active === -1 ? "border-champagne-300" : "border-pearl/15 opacity-80 hover:opacity-100"
                }`}
              >
                <Rotate3d className="h-5 w-5" strokeWidth={1.3} />
                3D
              </button>
            )}
          </div>
        </div>
      </div>

      {/* ---------------- details */}
      <div className="px-6 pb-36 pt-10 lg:px-14 lg:pt-40">
        <p className="text-xs font-semibold uppercase tracking-[0.28em] text-champagne-200">{product.collection}</p>
        <div className="mt-3 flex items-start justify-between gap-4">
          <h1 className="font-display text-[2.6rem] font-medium leading-[1.08] tracking-[-0.01em] sm:text-5xl">{product.name}</h1>
          <button
            onClick={() => toggleWish(product.id)}
            aria-label="Wishlist"
            aria-pressed={mounted && wished}
            className="mt-2 rounded-full border border-pearl/15 p-3 hover:border-champagne-300"
          >
            <Heart className={`h-4 w-4 ${mounted && wished ? "fill-champagne-300 text-champagne-300" : ""}`} strokeWidth={1.4} />
          </button>
        </div>
        <div className="mt-5 h-px w-16 bg-champagne-300" />
        <p className="mt-4 font-display text-[1.35rem] italic leading-snug text-pearl/85">{product.tagline}</p>

        <div className="mt-7">
          {price === null ? (
            <>
              <p className="font-sans text-3xl font-semibold tracking-wide text-champagne-200">Price on request</p>
              <p className="mt-2 text-sm text-mist">
                For a better price, contact our enquiry number{" "}
                <a href={`tel:${SITE.phone.replace(/\s/g, "")}`} className="whitespace-nowrap font-semibold text-champagne-200 underline-offset-4 hover:underline">
                  {SITE.phone}
                </a>{" "}
                (call or{" "}
                <a href={enquire} onClick={lead("whatsapp")} target="_blank" rel="noopener noreferrer" className="font-semibold text-champagne-200 underline-offset-4 hover:underline">
                  WhatsApp
                </a>
                )
              </p>
            </>
          ) : (
            <>
              <div className="flex items-baseline gap-3">
                <span className="font-sans text-3xl font-semibold tracking-wide text-champagne-200">{formatINR(price)}</span>
                <span className="text-sm text-mist">incl. GST{product.prices ? ` · ${karat} gold` : ""}</span>
              </div>
              <p className="mt-2 text-sm text-mist">
                For a better price, contact our enquiry number{" "}
                <a href={`tel:${SITE.phone.replace(/\s/g, "")}`} className="whitespace-nowrap font-semibold text-champagne-200 underline-offset-4 hover:underline">
                  {SITE.phone}
                </a>{" "}
                (call or{" "}
                <a href={enquire} onClick={lead("whatsapp")} target="_blank" rel="noopener noreferrer" className="font-semibold text-champagne-200 underline-offset-4 hover:underline">
                  WhatsApp
                </a>
                )
              </p>
            </>
          )}
        </div>

        <div className="mt-7">
          <p className="text-xs uppercase tracking-[0.2em] text-mist">Gold purity</p>
          <div className="mt-3 flex gap-2" role="radiogroup" aria-label="Gold purity">
            {(["14K", "18K"] as const).map((k) => (
              <button
                key={k}
                role="radio"
                aria-checked={karat === k}
                onClick={() => setKarat(k)}
                className={`min-w-32 border px-6 py-3 text-[15px] transition-colors ${
                  karat === k
                    ? "border-[#0b1a3a] bg-[#0b1a3a] text-white"
                    : "border-pearl/15 bg-white/60 text-pearl/80 hover:border-pearl/40"
                }`}
              >
                {k} Gold
              </button>
            ))}
          </div>
        </div>

        <div className="hairline my-9" />

        <p className="text-[17px] leading-relaxed text-pearl">{product.description}</p>

        {/* spec sheet: one white card, a bold heading per group, a ruled row per value */}
        <div className="mt-8 border border-pearl/15 bg-white/70 px-6 py-2 text-[15px] shadow-[0_14px_34px_-26px_rgb(11_26_58/0.45)]">
          {specGroups(product).map(([title, rows]) => (
            <section key={title} className="py-4 [&+&]:border-t [&+&]:border-pearl/15">
              <h2 className="text-xs font-bold uppercase tracking-[0.22em] text-pearl">{title}</h2>
              <dl className="mt-2">
                {rows.map(([k, v]) => (
                  <div key={k} className="grid grid-cols-[7.5rem_1fr] gap-x-4 border-b sm:grid-cols-[9.5rem_1fr] sm:gap-x-6 border-pearl/10 py-2.5 last:border-b-0">
                    <dt className="text-mist">{k}</dt>
                    <dd className="font-medium text-pearl">{v}</dd>
                  </div>
                ))}
              </dl>
            </section>
          ))}
        </div>

        {/* CTA */}
        <div className="mt-10 flex flex-col gap-3">
          <a href={enquire} onClick={lead("whatsapp")} target="_blank" rel="noopener noreferrer" className="btn-gold w-full">
            <MessageCircle className="h-4 w-4" /> Enquire on WhatsApp
          </a>
          <a href={videoCall} onClick={lead("video_call")} target="_blank" rel="noopener noreferrer" className="btn-ghost w-full">
            <Video className="h-4 w-4" /> See it live on a video call
          </a>
        </div>

        <ul className="mt-9 grid grid-cols-3 gap-3 text-center text-[11px] leading-snug text-mist">
          <li className="flex flex-col items-center gap-2"><ShieldCheck className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />Certified lab-grown</li>
          <li className="flex flex-col items-center gap-2"><Truck className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />Free insured shipping</li>
          <li className="flex flex-col items-center gap-2"><Gem className="h-5 w-5 text-champagne-300" strokeWidth={1.2} />Lifetime exchange</li>
        </ul>

        {match && (
          <Link href={`/product/${match.slug}`} className="group mt-12 flex items-center gap-5 border border-pearl/10 p-4 transition-colors hover:border-champagne-300/50">
            <span className="relative h-24 w-20 shrink-0 overflow-hidden">
              <Image src={match.thumbnail} alt="" fill sizes="80px" className="object-cover transition-transform duration-700 group-hover:scale-105" />
            </span>
            <span>
              <span className="eyebrow">Complete the set</span>
              <span className="mt-1.5 block font-display text-2xl leading-tight">{match.name}</span>
              <span className="mt-1 block text-xs tracking-[0.15em] text-champagne-200">VIEW →</span>
            </span>
          </Link>
        )}

        <div className="mt-12 space-y-px">
          <Details title="Shipping & returns">
            <p className="text-sm leading-relaxed text-mist">
              Each piece is made to order and ships fully insured. Our team confirms timelines with your quote.
            </p>
          </Details>
          <Details title="Care">
            <p className="text-sm leading-relaxed text-mist">
              Store separately in the SJC pouch. Clean gently with warm water, mild soap and a soft brush. Complimentary professional cleaning, for life.
            </p>
          </Details>
        </div>
      </div>

      {/* mobile sticky CTA (CRO) */}
      <div data-sticky-cta="whatsapp" className="fixed inset-x-0 bottom-0 z-40 flex items-center gap-4 border-t border-pearl/10 bg-navy-950/90 px-5 py-3.5 backdrop-blur-xl lg:hidden">
        <div className="flex-1">
          <p className="font-sans text-lg font-semibold leading-none text-champagne-200">
            {price === null ? "Price on request" : formatINR(price)}
          </p>
          <p className="mt-1 text-[11px] text-mist">{price === null ? "Quote on WhatsApp" : `incl. GST${product.prices ? ` · ${karat} gold` : ""}`}</p>
        </div>
        <a href={enquire} onClick={lead("whatsapp")} target="_blank" rel="noopener noreferrer" className="btn-gold !px-6 !py-3.5">
          Enquire
        </a>
      </div>
    </div>
  );
}

const DIAMOND_KEYS = /diamond|stone|setting|carat|cut|clarity|colour|color/i;
const METAL_KEYS = /metal|gold|purity|karat|weight/i;

/** Product / diamond / metal detail tables; extra rows come from the piece's `specs`. */
function specGroups(p: PieceProduct): [string, [string, string][]][] {
  const extra = Object.entries(p.specs ?? {});
  const product: [string, string][] = [];
  const diamond: [string, string][] = [["Stones", p.stones]];
  const metal: [string, string][] = [["Metal", p.metal]];
  for (const row of extra) (DIAMOND_KEYS.test(row[0]) ? diamond : METAL_KEYS.test(row[0]) ? metal : product).push(row);
  product.push(["Made", "Handcrafted to order"]);
  return [
    ["Product details", product],
    ["Diamond details", diamond],
    ["Metal details", metal],
  ];
}

function Details({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <details className="group border-t border-pearl/10 py-5">
      <summary className="flex cursor-pointer list-none items-center justify-between font-display text-xl">
        {title}
        <span className="text-mist transition-transform group-open:rotate-45">+</span>
      </summary>
      <div className="mt-4">{children}</div>
    </details>
  );
}
