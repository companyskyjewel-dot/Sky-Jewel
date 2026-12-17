import { cacheLife, cacheTag } from "next/cache";
import { applyGoldRate, applyProductRows, type ProductRow } from "./catalog";
import { getGoldRate24k } from "./gold";

const SB_URL = process.env.NEXT_PUBLIC_SUPABASE_URL;
const KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;

/**
 * The editable product fields from Supabase, cached for a few minutes (edits in Supabase show up
 * within ~5 min; `revalidateTag('products')` refreshes at once). Empty when Supabase is not
 * configured or unreachable: the site then falls back to the built-in catalogue text.
 */
export async function getProductRows(): Promise<ProductRow[]> {
  "use cache";
  cacheLife("minutes");
  cacheTag("products");
  if (!SB_URL || !KEY) return [];
  try {
    const res = await fetch(
      `${SB_URL}/rest/v1/products?select=id,name,collection,tagline,description,metal,stones,specs,price,active,sort&order=sort`,
      { headers: { apikey: KEY, Authorization: `Bearer ${KEY}` } },
    );
    if (!res.ok) {
      console.error("[catalog] Supabase products:", res.status, await res.text());
      return [];
    }
    return (await res.json()) as ProductRow[];
  } catch (e) {
    console.error("[catalog] Supabase unreachable:", e);
    return [];
  }
}

/** call before reading the catalogue in a Server Component */
export async function loadCatalog() {
  const [rows, rate] = await Promise.all([getProductRows(), getGoldRate24k()]);
  applyProductRows(rows);
  applyGoldRate(rate);
  return { rows, rate };
}
