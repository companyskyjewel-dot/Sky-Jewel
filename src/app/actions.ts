"use server";

import { getProduct } from "@/lib/catalog";

const KINDS = ["whatsapp", "video_call", "contact", "custom"] as const;
export type EnquiryKind = (typeof KINDS)[number];

/**
 * Records an enquiry (a lead) in Supabase `enquiries` when a visitor taps "Enquire on WhatsApp" /
 * "video call". Runs on the server with the secret key; the browser never sees it. Best effort: a
 * failure is logged and never blocks the visitor's WhatsApp chat.
 */
export async function logEnquiry(kind: EnquiryKind, productId: string | null, source: string) {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) return;
  if (!KINDS.includes(kind)) return;
  // only known products; free text is trimmed (this is reachable by anyone)
  const product = productId && getProduct(productId) ? productId : null;
  try {
    const res = await fetch(`${url}/rest/v1/enquiries`, {
      method: "POST",
      headers: { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json", Prefer: "return=minimal" },
      body: JSON.stringify({ kind, product_id: product, source: String(source).slice(0, 200) }),
    });
    if (!res.ok) console.error("[enquiry]", res.status, await res.text());
  } catch (e) {
    console.error("[enquiry]", e);
  }
}
