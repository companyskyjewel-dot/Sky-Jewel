"use client";

import { useEffect } from "react";
import { useShop } from "@/lib/store";
import { supabase } from "@/lib/supabase";

/**
 * Keeps the wishlist in the customer's Supabase account while they are signed in:
 * on sign-in the saved and the on-device hearts are merged, then every heart tapped is written
 * through (row-level security limits each customer to their own rows). Signed out, the wishlist
 * stays on the device as before.
 */
export default function AuthSync() {
  useEffect(() => {
    const sb = supabase();
    if (!sb) return;
    let userId: string | null = null;
    let syncing = false;

    const pull = async (uid: string) => {
      const { data, error } = await sb.from("wishlists").select("product_id").eq("user_id", uid);
      if (error) return console.error("[wishlist]", error.message);
      const remote = data.map((r) => r.product_id as string);
      const local = useShop.getState().wishlist;
      const missing = local.filter((id) => !remote.includes(id));
      if (missing.length) {
        const { error: e } = await sb.from("wishlists").upsert(missing.map((product_id) => ({ user_id: uid, product_id })), { ignoreDuplicates: true });
        if (e) console.error("[wishlist]", e.message);
      }
      syncing = true;
      useShop.setState({ wishlist: [...new Set([...local, ...remote])] });
      syncing = false;
    };

    const { data: sub } = sb.auth.onAuthStateChange((_event, session) => {
      const uid = session?.user.id ?? null;
      if (uid && uid !== userId) void pull(uid);
      userId = uid;
    });

    // write each heart through to the account
    const unsub = useShop.subscribe((state, prev) => {
      if (syncing || !userId || state.wishlist === prev.wishlist) return;
      const added = state.wishlist.filter((id) => !prev.wishlist.includes(id));
      const removed = prev.wishlist.filter((id) => !state.wishlist.includes(id));
      const uid = userId;
      if (added.length)
        void sb.from("wishlists").upsert(added.map((product_id) => ({ user_id: uid, product_id })), { ignoreDuplicates: true }).then(({ error }) => error && console.error("[wishlist]", error.message));
      if (removed.length)
        void sb.from("wishlists").delete().eq("user_id", uid).in("product_id", removed).then(({ error }) => error && console.error("[wishlist]", error.message));
    });

    return () => {
      sub.subscription.unsubscribe();
      unsub();
    };
  }, []);
  return null;
}
