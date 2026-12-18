"use client";

import { Heart } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import type { Product } from "@/lib/catalog";
import { useHydrated, useTouchScreen } from "@/lib/hooks";
import { formatINR } from "@/lib/pricing";
import { useShop } from "@/lib/store";

const NOUN: Record<Product["category"], string> = {
  rings: "lab-grown diamond ring",
  necklaces: "lab-grown diamond necklace",
  earrings: "lab-grown diamond earrings",
  bracelets: "lab-grown diamond bangles",
  brooches: "lab-grown diamond brooch",
};

export default function ProductCard({ product, fromPrice, index = 0 }: { product: Product; fromPrice: number | null; index?: number }) {
  const wished = useShop((s) => s.wishlist.includes(product.id));
  const toggle = useShop((s) => s.toggleWishlist);
  const mounted = useHydrated();
  const is3d = product.kind === "ring";

  // touch screens: the card image is a swipeable strip of the piece's photos (the hover swap is for a mouse)
  const touch = useTouchScreen();
  const slides = touch
    ? [product.thumbnail, product.hoverImage, ...("images" in product ? product.images.slice(2) : [])].filter(
        (s) => !/(campaign|editorial)\.webp$/.test(s),
      )
    : [product.thumbnail];
  const [slide, setSlide] = useState(0);
  const [seen, setSeen] = useState(1); // slides up to here are loaded; the next one loads as you start swiping

  return (
    <article className="group relative">
      <Link href={`/product/${product.slug}`} className="block">
        <div className="keep-dark relative aspect-[4/5] overflow-hidden bg-navy-900">
          <div
            className="flex h-full w-full snap-x snap-mandatory overflow-x-auto overscroll-x-contain [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
            data-lenis-prevent-touch
            onScroll={(e) => {
              const el = e.currentTarget;
              const i = Math.round(el.scrollLeft / el.clientWidth);
              setSlide(i);
              setSeen((s) => Math.max(s, Math.ceil(el.scrollLeft / el.clientWidth) + 1));
            }}
          >
            {slides.map((src, i) => (
              <div key={src} className="relative h-full w-full shrink-0 snap-center snap-always">
                {i === 0 ? (
                  <>
                    <Image
                      src={src}
                      alt={`${product.name}, ${NOUN[product.category]}`}
                      fill
                      sizes="(max-width: 768px) 50vw, 25vw"
                      className="object-cover transition-all duration-[1400ms] ease-[var(--ease-lux)] pointer-fine:group-hover:scale-[1.06] pointer-fine:group-hover:opacity-0"
                      preload={index < 2}
                    />
                    {!touch && (
                      <Image
                        src={product.hoverImage}
                        alt=""
                        fill
                        sizes="(max-width: 768px) 50vw, 25vw"
                        className="scale-[1.06] object-cover opacity-0 transition-all duration-[1400ms] ease-[var(--ease-lux)] group-hover:scale-100 group-hover:opacity-100"
                      />
                    )}
                  </>
                ) : (
                  i <= seen && <Image src={src} alt="" fill sizes="(max-width: 768px) 50vw, 25vw" className="object-cover" />
                )}
              </div>
            ))}
          </div>
          <div className="pointer-events-none absolute inset-x-0 bottom-0 h-1/3 bg-gradient-to-t from-navy-950/80 to-transparent" />
          <span className="pointer-events-none absolute left-4 top-4 hidden border border-pearl/15 bg-navy-950/40 px-2.5 py-1 text-[10px] uppercase tracking-[0.2em] text-pearl/80 backdrop-blur sm:block">
            {is3d ? "3D · Customisable" : "Handcrafted"}
          </span>
          {slides.length > 1 && (
            <div className="pointer-events-none absolute inset-x-0 bottom-3 flex justify-center gap-1.5" aria-hidden>
              {slides.map((s, i) => (
                <span key={s} className={`h-1.5 rounded-full transition-all duration-300 ${i === slide ? "w-4 bg-champagne-200" : "w-1.5 bg-pearl/50"}`} />
              ))}
            </div>
          )}
          <span className="pointer-events-none absolute inset-x-4 bottom-4 translate-y-3 text-center text-xs tracking-[0.2em] text-champagne-200 opacity-0 transition-all duration-700 pointer-fine:group-hover:translate-y-0 pointer-fine:group-hover:opacity-100">
            {is3d ? "VIEW IN 3D →" : "VIEW DETAILS →"}
          </span>
        </div>
        <div className="mt-5 flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between sm:gap-3">
          <div className="min-w-0">
            <p className="text-[11px] uppercase tracking-[0.22em] text-mist">{product.collection}</p>
            <h3 className="mt-1.5 break-words font-display text-xl leading-tight text-pearl sm:text-2xl">{product.name}</h3>
          </div>
          <p className="whitespace-nowrap text-sm font-semibold sm:pt-5 text-champagne-200">
            {fromPrice === null ? "Price on request" : `${is3d ? "from " : ""}${formatINR(fromPrice)}`}
          </p>
        </div>
      </Link>
      <button
        onClick={() => toggle(product.id)}
        aria-label={wished ? "Remove from wishlist" : "Add to wishlist"}
        aria-pressed={mounted && wished}
        className="absolute right-3 top-3 rounded-full bg-navy-950/40 p-2.5 text-pearl backdrop-blur transition-transform hover:scale-110"
      >
        <Heart className={`h-4 w-4 ${mounted && wished ? "fill-champagne-300 text-champagne-300" : ""}`} strokeWidth={1.5} />
      </button>
    </article>
  );
}
