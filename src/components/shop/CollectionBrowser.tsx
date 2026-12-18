"use client";

import { SlidersHorizontal, X } from "lucide-react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useEffect, useMemo, useState } from "react";
import ProductCard from "@/components/shop/ProductCard";
import ShapeIcon from "@/components/ui/ShapeIcon";
import { getCollections, getProducts, SHAPES, SHOP_CATEGORIES, type Category, type ShapeId } from "@/lib/catalog";
import { formatINR, fromPrice } from "@/lib/pricing";

const PRICE_BANDS = [
  { id: "u75", label: `Under ${formatINR(75000)}`, test: (p: number) => p < 75000 },
  { id: "75-125", label: `${formatINR(75000)} – ${formatINR(125000)}`, test: (p: number) => p >= 75000 && p <= 125000 },
  { id: "o125", label: `Above ${formatINR(125000)}`, test: (p: number) => p > 125000 },
];

export default function CollectionBrowser() {
  const params = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();
  const q = (params.get("q") ?? "").trim().toLowerCase();
  const collection = params.get("collection");
  const price = params.get("price");
  const style = params.get("style");
  const sort = params.get("sort") ?? "featured";
  const shape = params.get("shape") as ShapeId | null;
  const category = params.get("category") as Category | null;
  // shape & style refine the 3D rings only
  const ringsOnly = Boolean(shape || style);
  const hasRings = getProducts().some((p) => p.kind === "ring");
  const showRingFilters = hasRings && (category === null || category === "rings");

  const [filtersOpen, setFiltersOpen] = useState(false);
  useEffect(() => {
    if (!filtersOpen) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setFiltersOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [filtersOpen]);

  const update = (k: string, v: string | null) => {
    const next = new URLSearchParams(params.toString());
    if (v === null || next.get(k) === v) next.delete(k);
    else next.set(k, v);
    router.replace(`${pathname}?${next.toString()}`, { scroll: false });
  };

  const items = useMemo(() => {
    let list = getProducts().map((p) => ({ p, from: fromPrice(p) }));
    if (category) list = list.filter(({ p }) => p.category === category);
    if (q)
      list = list.filter(({ p }) =>
        [
          p.name, p.collection, p.tagline, p.category,
          ...(p.kind === "ring"
            ? [p.defaultShape, p.features.halo ? "halo" : "solitaire", p.features.pave ? "pave pavé" : ""]
            : [p.metal, p.stones, p.description]),
        ]
          .join(" ")
          .toLowerCase()
          .includes(q),
      );
    if (collection) list = list.filter(({ p }) => p.collection === collection);
    if (ringsOnly) {
      let rings = list.flatMap((x) => (x.p.kind === "ring" ? [{ ...x, p: x.p }] : []));
      if (style === "halo") rings = rings.filter(({ p }) => p.features.halo);
      if (style === "solitaire") rings = rings.filter(({ p }) => !p.features.halo);
      if (style === "pave") rings = rings.filter(({ p }) => p.features.pave);
      // every design is available in every shape - favour designs whose signature shape matches
      if (shape) rings = [...rings].sort((a, b) => Number(b.p.defaultShape === shape) - Number(a.p.defaultShape === shape));
      list = rings;
    }
    if (price) {
      const band = PRICE_BANDS.find((b) => b.id === price);
      if (band) list = list.filter(({ from }) => from !== null && band.test(from));
    }
    // price-on-request pieces always sort last
    const val = (n: number | null, dir: 1 | -1) => (n === null ? Infinity : n * dir);
    if (sort === "price-asc") list = [...list].sort((a, b) => val(a.from, 1) - val(b.from, 1));
    if (sort === "price-desc") list = [...list].sort((a, b) => val(a.from, -1) - val(b.from, -1));
    return list;
  }, [q, category, collection, style, price, sort, shape, ringsOnly]);

  const active = [
    q && `“${q}”`, category, collection, style, price && PRICE_BANDS.find((b) => b.id === price)?.label, shape,
  ].filter(Boolean);

  return (
    <div className="mx-auto max-w-[1500px] px-6 pb-28 lg:px-12">
      {/* category tabs */}
      <div className="flex gap-7 overflow-x-auto border-b border-pearl/10 [scrollbar-width:none]" data-lenis-prevent role="tablist" aria-label="Category">
        {[{ id: null, label: "All Jewellery" }, ...SHOP_CATEGORIES].map((c) => {
          const on = category === c.id;
          return (
            <button
              key={c.label}
              role="tab"
              aria-selected={on}
              onClick={() => {
                const next = new URLSearchParams(params.toString());
                if (c.id) next.set("category", c.id);
                else next.delete("category");
                if (c.id && c.id !== "rings") {
                  next.delete("shape");
                  next.delete("style");
                }
                router.replace(`${pathname}?${next.toString()}`, { scroll: false });
              }}
              className={`relative shrink-0 pb-4 text-[15px] font-bold tracking-[0.12em] transition-colors after:absolute after:inset-x-0 after:-bottom-px after:h-px after:bg-champagne-300 after:transition-transform after:duration-500 ${
                on ? "text-champagne-200 after:scale-x-100" : "text-pearl/80 after:scale-x-0 hover:text-pearl"
              }`}
            >
              {c.label.toUpperCase()}
            </button>
          );
        })}
      </div>

      {/* shape rail (rings) */}
      {showRingFilters && (
        <div className="mt-6 flex gap-2 overflow-x-auto pb-2 [scrollbar-width:none]" data-lenis-prevent>
          {SHAPES.map((s) => (
            <button
              key={s.id}
              onClick={() => update("shape", s.id)}
              aria-pressed={shape === s.id}
              className={`flex shrink-0 items-center gap-2.5 border px-4 py-2.5 text-sm transition-all ${
                shape === s.id ? "border-champagne-300 text-champagne-200" : "border-pearl/12 text-pearl/70 hover:border-pearl/35"
              }`}
            >
              <ShapeIcon shape={s.id} className="h-5 w-5" /> {s.label}
            </button>
          ))}
        </div>
      )}

      {/* filters: one button opens a side panel with every option */}
      <div className={`fixed inset-0 z-[60] ${filtersOpen ? "" : "pointer-events-none"}`} aria-hidden={!filtersOpen}>
        <div
          onClick={() => setFiltersOpen(false)}
          className={`absolute inset-0 bg-ink/60 backdrop-blur-sm transition-opacity duration-500 ${filtersOpen ? "opacity-100" : "opacity-0"}`}
        />
        <aside
          role="dialog"
          aria-label="Filters"
          className={`absolute left-0 top-0 flex h-full w-full max-w-sm flex-col bg-navy-950 shadow-2xl transition-transform duration-500 ease-[var(--ease-lux)] ${filtersOpen ? "translate-x-0" : "-translate-x-full"}`}
        >
          <div className="flex items-center justify-between border-b border-pearl/8 px-7 py-6">
            <h2 className="flex items-center gap-3 font-display text-3xl">
              <SlidersHorizontal className="h-5 w-5" strokeWidth={1.4} /> Filters
            </h2>
            <button aria-label="Close filters" onClick={() => setFiltersOpen(false)} className="p-2 text-pearl/70 hover:text-pearl">
              <X className="h-5 w-5" strokeWidth={1.3} />
            </button>
          </div>
          <div className="flex-1 space-y-9 overflow-y-auto px-7 py-7" data-lenis-prevent>
            {showRingFilters && (
              <FilterGroup title="Ring style">
                {[["solitaire", "Solitaire"], ["halo", "Halo"], ["pave", "Pavé band"]].map(([id, label]) => (
                  <Chip key={id} active={style === id} onClick={() => update("style", id)}>{label}</Chip>
                ))}
              </FilterGroup>
            )}
            <FilterGroup title="Collection">
              <Chip active={!collection} onClick={() => update("collection", null)}>All</Chip>
              {getCollections(category ?? undefined).map((c) => (
                <Chip key={c} active={collection === c} onClick={() => update("collection", c)}>{c}</Chip>
              ))}
            </FilterGroup>
            <FilterGroup title="Starting price">
              <Chip active={!price} onClick={() => update("price", null)}>All</Chip>
              {PRICE_BANDS.map((b) => (
                <Chip key={b.id} active={price === b.id} onClick={() => update("price", b.id)}>{b.label}</Chip>
              ))}
            </FilterGroup>
          </div>
          <div className="flex gap-3 border-t border-pearl/8 px-7 py-5">
            {active.length > 0 && (
              <button onClick={() => router.replace(pathname, { scroll: false })} className="flex-1 border border-pearl/20 px-4 py-3.5 text-sm tracking-[0.12em] text-pearl/80 hover:border-pearl/45">
                CLEAR ALL
              </button>
            )}
            <button onClick={() => setFiltersOpen(false)} className="btn-gold flex-[2] !px-4">
              Show {items.length} {items.length === 1 ? "piece" : "pieces"}
            </button>
          </div>
        </aside>
      </div>

      <div className="mt-10">
        <div>
          {/* toolbar stays pinned under the header while the grid scrolls */}
          <div className="sticky top-16 z-30 -mx-6 mb-8 flex items-center justify-between gap-3 border-b border-pearl/8 bg-navy-950/95 px-6 py-3 backdrop-blur-xl lg:top-[67px] lg:-mx-12 lg:px-12">
            <div className="flex min-w-0 items-center gap-2.5 text-sm font-semibold text-pearl/90 sm:gap-5 sm:text-base">
              <button
                onClick={() => setFiltersOpen(true)}
                aria-expanded={filtersOpen}
                className="flex shrink-0 items-center gap-2 border border-pearl/30 px-3 py-2.5 text-[15px] font-bold tracking-[0.1em] text-pearl transition-colors hover:border-champagne-300 sm:gap-2.5 sm:px-4 sm:tracking-[0.12em]"
              >
                <SlidersHorizontal className="h-4 w-4" strokeWidth={1.4} /> FILTERS
                {active.length > 0 && (
                  <span className="flex h-5 min-w-5 items-center justify-center rounded-full bg-champagne-300 px-1.5 text-[11px] font-semibold text-navy-950">{active.length}</span>
                )}
              </button>
              <span className="whitespace-nowrap">{items.length}<span className="max-[379px]:hidden"> {items.length === 1 ? "piece" : "pieces"}</span></span>
              {active.length > 0 && (
                <button onClick={() => router.replace(pathname, { scroll: false })} className="hidden items-center gap-1 whitespace-nowrap text-champagne-200 sm:flex">
                  <X className="h-3.5 w-3.5" /> Clear {active.length} filter{active.length > 1 ? "s" : ""}
                </button>
              )}
            </div>
            <select
              value={sort}
              onChange={(e) => update("sort", e.target.value === "featured" ? null : e.target.value)}
              aria-label="Sort"
              className="w-[7.5rem] shrink-0 truncate border border-pearl/30 bg-navy-950 px-2.5 py-2.5 text-[15px] font-semibold text-pearl focus:outline-none sm:w-auto sm:px-4"
            >
              <option value="featured">Featured</option>
              <option value="price-asc">Price: low to high</option>
              <option value="price-desc">Price: high to low</option>
            </select>
          </div>

          {items.length === 0 ? (
            <div className="border border-pearl/10 py-24 text-center">
              <p className="font-display text-3xl">Nothing matches — yet.</p>
              <p className="mt-3 text-sm text-mist">Every design can be made bespoke. Try fewer filters or design your own.</p>
            </div>
          ) : (
            <div className="grid grid-cols-2 gap-x-5 gap-y-14 lg:grid-cols-3 xl:grid-cols-4">
              {items.map(({ p, from }, i) => (
                <ProductCard key={p.id} product={p} fromPrice={from} index={i} />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function FilterGroup({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div>
      <h3 className="mb-3 font-display text-xl">{title}</h3>
      <div className="flex flex-col items-start gap-3">{children}</div>
    </div>
  );
}

function Chip({ active, onClick, children }: { active: boolean; onClick: () => void; children: React.ReactNode }) {
  return (
    <button
      onClick={onClick}
      aria-pressed={active}
      className={`text-left text-sm transition-colors ${active ? "text-champagne-200" : "text-pearl/65 hover:text-pearl"}`}
    >
      <span className={`mr-2 inline-block h-1.5 w-1.5 rotate-45 border ${active ? "border-champagne-300 bg-champagne-300" : "border-pearl/40"}`} />
      {children}
    </button>
  );
}
