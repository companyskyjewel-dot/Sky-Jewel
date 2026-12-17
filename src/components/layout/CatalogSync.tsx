"use client";

import { applyGoldRate, applyProductRows, type ProductRow } from "@/lib/catalog";

/**
 * Gives the browser the same Supabase product text the server rendered with. Applied during render
 * (not in an effect) and placed before the rest of the page, so every client component that reads
 * the catalogue (cart, wishlist, collection grid…) sees it on its first render.
 */
export default function CatalogSync({ rows, rate }: { rows: ProductRow[]; rate: number }) {
  applyProductRows(rows);
  applyGoldRate(rate);
  return null;
}
