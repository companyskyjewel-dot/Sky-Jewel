// Load the catalogue (src/data/pieces.json) into Supabase `products` (insert or update by id).
// Needs the tables from supabase/schema.sql, plus NEXT_PUBLIC_SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY
// in .env.local. Safe to run again: existing rows are updated, prices already set in Supabase are kept.
// Usage: node scripts/seed-products.mjs
import { readFileSync } from "node:fs";

const env = Object.fromEntries(
  readFileSync(".env.local", "utf8")
    .split(/\r?\n/)
    .map((l) => /^\s*([A-Z0-9_]+)\s*=(.*)$/.exec(l))
    .filter(Boolean)
    .map((m) => [m[1], m[2].trim()]),
);
const url = env.NEXT_PUBLIC_SUPABASE_URL;
const key = env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !key) throw new Error("NEXT_PUBLIC_SUPABASE_URL / SUPABASE_SERVICE_ROLE_KEY missing in .env.local");

const headers = { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json" };
const { pieces } = JSON.parse(readFileSync("src/data/pieces.json", "utf8"));

// pass 1: every product without its 'matching' link (the linked product may not exist yet)
const rows = pieces.map((p, i) => ({
  id: p.id,
  kind: "piece",
  name: p.name,
  category: p.category,
  collection: p.collection ?? null,
  tagline: p.tagline ?? null,
  description: p.description ?? null,
  metal: p.metal ?? null,
  stones: p.stones ?? null,
  specs: p.specs ?? {},
  photos: p.photos ?? [],
  shoot: p.shoot ?? 1,
  sort: i,
}));
const res = await fetch(`${url}/rest/v1/products?on_conflict=id`, {
  method: "POST",
  headers: { ...headers, Prefer: "resolution=merge-duplicates,return=minimal" },
  body: JSON.stringify(rows),
});
if (!res.ok) throw new Error(`products upsert failed: ${res.status} ${await res.text()}`);

// pass 2: the 'complete the set' links
let linked = 0;
for (const p of pieces.filter((x) => x.matching)) {
  const r = await fetch(`${url}/rest/v1/products?id=eq.${encodeURIComponent(p.id)}`, {
    method: "PATCH",
    headers: { ...headers, Prefer: "return=minimal" },
    body: JSON.stringify({ matching: p.matching }),
  });
  if (!r.ok) throw new Error(`matching ${p.id} failed: ${r.status} ${await r.text()}`);
  linked++;
}

const count = await fetch(`${url}/rest/v1/products?select=id`, { headers: { ...headers, Prefer: "count=exact", Range: "0-0" } });
console.log(`upserted ${rows.length} products, ${linked} 'complete the set' links; table now holds ${count.headers.get("content-range")?.split("/")[1]}`);
