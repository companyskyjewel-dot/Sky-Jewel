import { metalById, type Config, type Product, type RingProduct } from "./catalog";

/**
 * Placeholder pricing model (INR, GST inclusive) - replace the constants
 * once real diamond grading & rate cards are confirmed.
 *   centre stone: lab-grown, priced per carat on a gentle curve
 *   setting:      design price x metal factor
 */
const STONE_BASE_PER_CT = 42000;
const STONE_CURVE = 1.35;
const SHAPE_FACTOR: Record<string, number> = {
  round: 1.0, oval: 0.92, cushion: 0.9, princess: 0.88, pear: 0.9, emerald: 0.9,
};
export const GST_RATE = 0.03;

export function stonePrice(carat: number, shape: string) {
  return STONE_BASE_PER_CT * Math.pow(carat, STONE_CURVE) * (SHAPE_FACTOR[shape] ?? 1);
}

export function priceFor(p: RingProduct, c: Config): number {
  const setting = p.settingPrice * metalById(c.metal).priceFactor;
  const engraving = c.engraving ? 1500 : 0;
  const net = setting + stonePrice(c.carat, c.shape) + engraving;
  const gross = net * (1 + GST_RATE);
  return Math.round(gross / 100) * 100; // luxury rounding
}

/** lowest price a product can be bought for; null = price on request */
export function fromPrice(p: Product): number | null {
  if (p.kind === "piece") return p.price;
  return priceFor(p, { shape: p.defaultShape, carat: 0.5, metal: "yellow-14k", size: 12 });
}

/** No-cost EMI preview (12 months) - shown for CRO. */
export const emi = (price: number, months = 12) => Math.ceil(price / months / 10) * 10;

const inr = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 });
export const formatINR = (n: number) => inr.format(n);
