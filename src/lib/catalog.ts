import { piecePrices, PRICE_PENDING, type Karat } from "./piece-pricing";
import designsData from "@/data/designs.json";
import piecesData from "@/data/pieces.json";
// premium navy-velvet galleries per piece (scripts/build-looks.mjs); replaces the stand photos where present
import looksData from "@/data/looks.json";

const LOOKS = looksData as Record<string, { images: string[]; card: string; hover: string }>;

export type ShapeId = "round" | "oval" | "cushion" | "princess" | "pear" | "emerald";

export type MetalId =
  | "yellow-14k" | "white-14k" | "rose-14k"
  | "yellow-18k" | "white-18k" | "rose-18k"
  | "platinum";

export interface Metal {
  id: MetalId;
  label: string;
  short: string;
  /** physically-based base colour used by the 3D metal shader */
  color: string;
  roughness: number;
  /** multiplier on the 14K setting price */
  priceFactor: number;
}

export const METALS: Metal[] = [
  { id: "yellow-18k", label: "18K Yellow Gold", short: "18K Yellow", color: "#f2c97d", roughness: 0.09, priceFactor: 1.28 },
  { id: "white-18k", label: "18K White Gold", short: "18K White", color: "#e9ebee", roughness: 0.07, priceFactor: 1.3 },
  { id: "rose-18k", label: "18K Rose Gold", short: "18K Rose", color: "#f0b9a0", roughness: 0.09, priceFactor: 1.28 },
  { id: "yellow-14k", label: "14K Yellow Gold", short: "14K Yellow", color: "#e8c58c", roughness: 0.1, priceFactor: 1 },
  { id: "white-14k", label: "14K White Gold", short: "14K White", color: "#e4e5e7", roughness: 0.08, priceFactor: 1.02 },
  { id: "rose-14k", label: "14K Rose Gold", short: "14K Rose", color: "#ecb9a3", roughness: 0.1, priceFactor: 1 },
  { id: "platinum", label: "Platinum 950", short: "Platinum", color: "#dfe1e4", roughness: 0.06, priceFactor: 1.75 },
];

export const CARATS = [0.5, 0.75, 1, 1.25, 1.5, 2, 2.5, 3] as const;
export const RING_SIZES = Array.from({ length: 19 }, (_, i) => i + 6); // Indian sizes 6-24

export const SHAPES = Object.entries(designsData.shapes).map(([id, s]) => ({
  id: id as ShapeId,
  label: s.label,
  width: s.width,
  ratio: s.ratio,
}));

export type Category = "rings" | "earrings" | "necklaces" | "bracelets" | "brooches";

export const CATEGORIES: { id: Category; label: string }[] = [
  { id: "rings", label: "Rings" },
  { id: "necklaces", label: "Necklaces" },
  { id: "earrings", label: "Earrings" },
  { id: "bracelets", label: "Bangles & Bracelets" },
  { id: "brooches", label: "Brooches" },
];

interface BaseProduct {
  id: string;
  slug: string;
  name: string;
  category: Category;
  collection: string;
  tagline: string;
  /** card image + its hover image */
  thumbnail: string;
  hoverImage: string;
}

/** parametric ring with a live 3D configurator */
export interface RingProduct extends BaseProduct {
  kind: "ring";
  defaultShape: ShapeId;
  defaultCarat: number;
  defaultMetal: MetalId;
  settingPrice: number;
  features: { pave: boolean; halo: boolean; prongs: number };
}

/** photographed piece (3D model to follow) */
export interface PieceProduct extends BaseProduct {
  kind: "piece";
  description: string;
  metal: string;
  stones: string;
  images: string[];
  /** null = price on request; for computed pieces this is the 18K price */
  price: number | null;
  /** computed from the weights and today's gold rate (lib/piece-pricing), per purity */
  prices?: Record<Karat, number>;
  matching?: string;
  /** extra product details (label -> value), read from the photos or supplied by the owner */
  specs?: Record<string, string>;
  /** real-time 3D rebuild (blender/gen_*.py), when one exists */
  model?: { url: string; metal: "white" | "yellow" | "rose" };
}

/** pieces that already have a 3D model in public/models/pieces/<id>.glb */
/** bump when the GLBs are regenerated (busts browser caches) */
const MODEL_VERSION = 37;
const PIECE_MODELS = new Set([
  "classic-tennis-necklace",
  "graduated-riviera-necklace",
  "pear-riviera-necklace",
  "marquise-riviera-necklace",
  "solitaire-drop-tennis-necklace",
  "cascade-pear-necklace",
  "soleil-fringe-necklace",
  "emerald-teardrop-necklace",
  "grand-waterfall-necklace",
  "cascade-pear-earrings",
  "orbit-halo-earrings",
  "inside-out-hoop-earrings",
  "line-drop-earrings",
  "tennis-bangle-pair",
  "lattice-bangle-pair",
  // second shoot (27-11-2026)
  "emerald-pear-cluster-earrings",
  "twin-solitaire-drop-earrings",
  "rainbow-baguette-huggies",
  "rose-inside-out-hoops",
  "clover-pave-studs",
  "crescent-swirl-studs",
  "hexagon-halo-studs",
  "baguette-princess-studs",
  "flower-cluster-studs",
  "elephant-trio-brooch",
  "hummingbird-brooch",
  "pear-solitaire-studs",
  "emerald-cut-solitaire-studs",
  "marquise-solitaire-studs",
  "round-solitaire-studs-white",
  "oval-solitaire-studs",
  "half-bezel-solitaire-studs",
  "bezel-pear-drop-earrings",
  "trillion-halo-studs",
  "emerald-halo-studs",
  "emerald-illusion-studs",
  "yellow-inside-out-hoops",
  "rainbow-channel-hoops",
  "graduated-drop-earrings",
  "sapphire-halo-ring",
  // third shoot (2-12-2026)
  "oval-drop-huggies",
  "pear-solitaire-necklace",
  "emerald-baguette-halo-ring",
  "rainbow-sapphire-eternity-ring",
  "cushion-halo-ring-rose",
  "frosted-band-white",
  "wide-band-solitaire-yellow",
  "yellow-sapphire-baguette-halo-ring",
  "oval-halo-ring-rose",
  "emerald-bezel-baguette-ring",
  "sapphire-deco-ring",
  "ruby-halo-ring",
  "flush-solitaire-band-white",
  "crossover-pave-ring",
  "twist-pave-band",
  "twist-solitaire-ring",
  "princess-channel-ring",
  "cushion-halo-ring-yellow",
  "rose-solitaire-ring",
  "flower-halo-ring",
  "half-eternity-band-yellow",
  "pave-shoulder-solitaire-rose",
  "cushion-pave-solitaire-yellow",
  "bypass-halo-ring",
  "yellow-sapphire-three-stone-ring",
  "sunburst-halo-ring",
  "triple-row-solitaire-ring",
  "pink-crossover-cocktail-ring",
  "pear-halo-ring-rose",
  "radiant-vintage-ring",
  "oval-pave-solitaire-yellow",
  "split-shank-solitaire",
  "emerald-cut-halo-ring",
  "sculpted-pave-ring",
  "classic-solitaire-yellow",
  "pave-solitaire-yellow",
  "marquise-bypass-ring",
  "emerald-three-stone-white",
  "rainbow-baguette-band",
  "channel-band-rose",
  "x-link-eternity-ring",
  "twin-halo-split-ring",
  "oval-hidden-halo-yellow",
  "east-west-emerald-band",
  "princess-tension-band-white",
  "toi-et-moi-pear-radiant",
  "asscher-pave-ring-white",
  // fourth shoot
  "classic-tennis-bracelet-white",
  "rainbow-emerald-cut-bracelet",
  "slim-tennis-bracelet-white",
  "scatter-cut-bracelet-yellow",
  "double-row-tennis-bracelet-white",
  "rainbow-tennis-bracelet",
  "classic-tennis-bracelet-yellow",
  "double-row-tennis-bracelet-rose",
  "illusion-tennis-bracelet-yellow",
  "pink-baguette-cluster-bracelet",
  "baguette-round-tennis-bracelet",
  "bezel-station-link-bracelet",
  "marquise-garland-bracelet",
  "flexible-tennis-bangle-yellow",
  "pave-bar-bangle-yellow",
  "slim-tennis-bangle-yellow",
  "wave-cluster-bangle",
  "slim-tennis-bangle-white",
  "t-bar-diamond-bangle",
  "crown-set-bangle",
  "channel-eternity-bangle",
  "graduated-bar-pendant",
  "open-circle-cluster-pendant",
  "rainbow-sapphire-bar-necklace",
  "two-stone-drop-pendant",
  "wishbone-solitaire-pendant",
  "double-circle-halo-pendant",
  "pear-halo-pendant",
  "swan-pendant",
  "oval-solitaire-pendant",
  "petal-cluster-pendant",
  "pear-solitaire-pendant-rose",
  "rainbow-wave-pendant",
  "pink-cushion-halo-pendant",
  "cushion-solitaire-pendant",
  "ruby-halo-pendant",
  "swirl-pave-pendant",
  "emerald-halo-pendant",
  "citrine-halo-pendant",
  "pink-round-halo-pendant",
  "pink-emerald-cut-halo-pendant",
  "pink-classic-emerald-cut-pendant",
  "pink-round-halo-studs",
  "pink-cushion-halo-studs",
  "love-knot-studs",
  "mixed-cluster-studs",
  "pink-emerald-cut-halo-studs",
  "ruby-heart-halo-studs",
  "emerald-pear-drop-earrings",
  "sapphire-pear-drop-earrings",
  "mint-emerald-cut-drop-earrings",
  "sapphire-emerald-cut-drop-earrings",
]);
const metalKey = (metal: string) => (/yellow/i.test(metal) ? "yellow" : /rose/i.test(metal) ? "rose" : "white");

export type Product = RingProduct | PieceProduct;

export interface Config {
  shape: ShapeId;
  carat: number;
  metal: MetalId;
  size: number;
  engraving?: string;
}

const RINGS: RingProduct[] = designsData.designs.map((d) => ({
  kind: "ring",
  id: d.id,
  slug: d.id,
  name: d.name,
  category: "rings",
  collection: d.collection,
  tagline: d.tagline,
  defaultShape: d.defaultShape as ShapeId,
  defaultCarat: 1,
  defaultMetal: "yellow-18k",
  settingPrice: d.settingPrice,
  features: { pave: !!d.params.pave, halo: !!d.params.halo, prongs: d.params.prongs },
  thumbnail: `/models/thumbs/${d.id}.webp`,
  hoverImage: `/models/thumbs/${d.id}-alt.webp`,
}));

const PIECES: PieceProduct[] = piecesData.pieces.map((d) => ({
  kind: "piece",
  id: d.id,
  slug: d.id,
  name: d.name,
  category: d.category as Category,
  collection: d.collection,
  tagline: d.tagline,
  description: d.description,
  metal: d.metal,
  stones: d.stones,
  price: null, // TODO(owner): prices
  matching: "matching" in d ? d.matching : undefined,
  specs: "specs" in d ? (d.specs as unknown as Record<string, string>) : undefined,
  model: PIECE_MODELS.has(d.id) ? { url: `/models/pieces/${d.id}.glb?v=${MODEL_VERSION}`, metal: metalKey(d.metal) } : undefined,
  thumbnail: LOOKS[d.id]?.card ?? `/products/${d.id}/card.webp`,
  hoverImage: LOOKS[d.id]?.hover ?? `/products/${d.id}/card-alt.webp`,
  // with a look set: just those 5 images. Otherwise: the real (navy-restyled) photos, then the
  // campaign + editorial layouts
  images: LOOKS[d.id]?.images ?? [
    `/products/${d.id}/1.webp`,
    ...d.photos.slice(1).map((_, i) => `/products/${d.id}/${i + 2}.webp`),
    // the campaign + editorial layouts exist only for the first two shoots
    ...(("shoot" in d && (d.shoot ?? 0) >= 3) ? [] : [`/products/${d.id}/campaign.webp`, `/products/${d.id}/editorial.webp`]),
  ],
}));

// the shop shows only SJC's own photographed pieces. The 3D ring designs (RINGS) stay
// available to the ring builder (getRings/getRing) but are not listed as products.
const PRODUCTS: Product[] = [...PIECES];

/** categories that actually have products (drives the collection tabs) */
export const SHOP_CATEGORIES = CATEGORIES.filter((c) => PRODUCTS.some((p) => p.category === c.id));

/** a row of Supabase `products`: the fields the owner edits there (see supabase/schema.sql) */
export interface ProductRow {
  id: string;
  name: string;
  collection: string | null;
  tagline: string | null;
  description: string | null;
  metal: string | null;
  stones: string | null;
  specs: Record<string, string> | null;
  price: number | null;
  active: boolean;
  sort: number;
}

const HIDDEN = new Set<string>();
/** a price the owner typed into Supabase wins over the formula */
const OWNER_PRICE = new Map<string, number>();
let applied: ProductRow[] | null = null;

/**
 * Overlays the editable product text from Supabase on the built-in catalogue (photos, 3D models and
 * categories stay in code). Products switched off in Supabase are hidden from listings. Called with
 * the same cached rows on the server (lib/catalog-db) and in the browser (CatalogSync), so both
 * render the same catalogue. Without rows (Supabase unreachable) the built-in text is used.
 */
export function applyProductRows(rows: ProductRow[]) {
  if (applied === rows) return;
  applied = rows;
  const order = new Map<string, number>();
  for (const r of rows) {
    const p = PIECES.find((x) => x.id === r.id);
    if (!p) continue;
    p.name = r.name || p.name;
    if (r.collection) p.collection = r.collection;
    if (r.tagline) p.tagline = r.tagline;
    if (r.description) p.description = r.description;
    if (r.metal) p.metal = r.metal;
    if (r.stones) p.stones = r.stones;
    p.specs = r.specs && Object.keys(r.specs).length ? r.specs : undefined;
    p.price = r.price ?? null;
    if (r.price != null) OWNER_PRICE.set(r.id, r.price);
    else OWNER_PRICE.delete(r.id);
    if (r.active) HIDDEN.delete(r.id);
    else HIDDEN.add(r.id);
    order.set(r.id, r.sort);
  }
  if (order.size) PRODUCTS.sort((a, b) => (order.get(a.id) ?? 1e9) - (order.get(b.id) ?? 1e9));
}

/**
 * Prices every piece from its weights and today's 24K gold rate (same call on server and browser, so
 * both render identical prices). Pieces without a gold weight, or with a weight still pending, stay on request.
 */
export function applyGoldRate(rate24k: number) {
  for (const p of PIECES) {
    const owner = OWNER_PRICE.get(p.id);
    if (owner != null) {
      p.price = owner;
      p.prices = undefined;
      continue;
    }
    const prices = PRICE_PENDING.has(p.id) ? null : piecePrices(p.specs, rate24k);
    p.prices = prices ?? undefined;
    p.price = prices ? prices["18K"] : null;
  }
}

/** products on sale (hidden ones left out) */
export function getProducts(): Product[] {
  return HIDDEN.size ? PRODUCTS.filter((p) => !HIDDEN.has(p.id)) : PRODUCTS;
}

export const isHidden = (id: string) => HIDDEN.has(id);

export function getRings(): RingProduct[] {
  return RINGS;
}

export function getProduct(slug: string): Product | undefined {
  return PRODUCTS.find((p) => p.slug === slug);
}

export function getRing(slug: string): RingProduct | undefined {
  return RINGS.find((p) => p.slug === slug);
}

export function getCollections(category?: Category): string[] {
  return [...new Set(getProducts().filter((p) => !category || p.category === category).map((p) => p.collection))];
}

export const metalById = (id: MetalId) => METALS.find((m) => m.id === id) ?? METALS[0];
export const shapeById = (id: ShapeId) => SHAPES.find((s) => s.id === id) ?? SHAPES[0];

export function defaultConfig(p: RingProduct): Config {
  return { shape: p.defaultShape, carat: p.defaultCarat, metal: p.defaultMetal, size: 12 };
}

export const modelUrl = (productId: string, shape: ShapeId) => `/models/rings/${productId}-${shape}.glb`;
