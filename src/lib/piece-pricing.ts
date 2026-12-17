/**
 * SJC price formula (owner, 17 Dec 2026), all INR:
 *   gold      = gold weight (g) x market gold rate for the purity x 1.02 (2% wastage)
 *   making    = gold weight (g) x 1,500
 *   diamonds  = diamond carats x 25,000   (solitaire + diamonds + small diamonds)
 *   gemstones = colour-stone carats x 3,000
 *   price     = (gold + making + diamonds + gemstones) x 1.03 (3% GST), shown to the rupee.
 * 14K and 18K use the same gold weight; a stone value written "a/b" counts its total, a.
 */
export const RATES = { wastage: 0.02, makingPerGram: 1500, diamondPerCt: 25000, gemPerCt: 3000, gst: 0.03 };
export const PURITY = { "14K": 0.585, "18K": 0.75 } as const;
export type Karat = keyof typeof PURITY;

/** pieces whose sheet still has a missing weight: keep "Price on request" until it is supplied */
export const PRICE_PENDING = new Set(["emerald-halo-pendant"]);

const DIAMOND_KEYS = ["Diamond weight", "Solitaire weight", "Small diamonds", "Radiant diamond", "Pear diamond"];
const GEM_KEYS = ["Gemstone weight"];

/** the number before any slash: "0.98/2 ct" -> 0.98, "4.832 g" -> 4.832 */
const num = (v: string | undefined) => {
  const m = v ? /\d+(?:\.\d+)?/.exec(v) : null;
  return m ? parseFloat(m[0]) : 0;
};

/** both purities' prices from a piece's weights, or null when its gold weight is not known */
export function piecePrices(specs: Record<string, string> | undefined, rate24k: number): Record<Karat, number> | null {
  const gold = num(specs?.["Gold weight"]);
  if (!specs || !gold || !rate24k) return null;
  const ct = (keys: string[]) => keys.reduce((s, k) => s + num(specs[k]), 0);
  const stones = ct(DIAMOND_KEYS) * RATES.diamondPerCt + ct(GEM_KEYS) * RATES.gemPerCt;
  const making = gold * RATES.makingPerGram;
  const price = (k: Karat) => Math.round((gold * rate24k * PURITY[k] * (1 + RATES.wastage) + making + stones) * (1 + RATES.gst));
  return { "14K": price("14K"), "18K": price("18K") };
}
