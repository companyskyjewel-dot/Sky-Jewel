import { cacheLife, cacheTag } from "next/cache";

/**
 * Today's Indian market rate for 24K gold, INR per gram (owner: "current price as per market", updated
 * automatically). World spot (gold-api.com, USD/troy oz) x USD->INR (open.er-api.com) x the Indian market
 * premium (import duty etc.), calibrated on 17 Dec 2026 against the published Indian rate (Groww
 * ₹12,774/g vs spot ₹10,904/g). Refreshed hourly; if a feed fails the last good value is kept by the
 * cache, and FALLBACK covers a cold start.
 */
const INDIA_PREMIUM = 1.1715;
const FALLBACK_24K = 12774; // 17 Dec 2026
const TROY_OZ_G = 31.1034768;

export async function getGoldRate24k(): Promise<number> {
  "use cache";
  cacheLife("hours");
  cacheTag("gold");
  try {
    const [g, fx] = await Promise.all([
      fetch("https://api.gold-api.com/price/XAU").then((r) => r.json()),
      fetch("https://open.er-api.com/v6/latest/USD").then((r) => r.json()),
    ]);
    const usdPerOz = Number(g?.price);
    const inrPerUsd = Number(fx?.rates?.INR);
    const rate = (usdPerOz * inrPerUsd * INDIA_PREMIUM) / TROY_OZ_G;
    if (Number.isFinite(rate) && rate > 3000 && rate < 60000) return Math.round(rate);
    console.error("[gold] implausible rate", { usdPerOz, inrPerUsd, rate });
  } catch (e) {
    console.error("[gold] rate feeds unreachable:", e);
  }
  return FALLBACK_24K;
}
