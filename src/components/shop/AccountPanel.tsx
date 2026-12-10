"use client";

import type { User } from "@supabase/supabase-js";
import Link from "next/link";
import { useEffect, useState } from "react";
import { useShop } from "@/lib/store";
import { supabase } from "@/lib/supabase";

/** Sign in with a one-time email link (Supabase Auth); signed in: the account summary. */
export default function AccountPanel() {
  const [user, setUser] = useState<User | null | undefined>(undefined);
  const [email, setEmail] = useState("");
  const [state, setState] = useState<"idle" | "sending" | "sent" | "error">("idle");
  const [error, setError] = useState("");
  const saved = useShop((s) => s.wishlist.length);
  const sb = supabase();

  useEffect(() => {
    if (!sb) return;
    void sb.auth.getUser().then(({ data }) => setUser(data.user));
    const { data } = sb.auth.onAuthStateChange((_e, session) => setUser(session?.user ?? null));
    return () => data.subscription.unsubscribe();
  }, [sb]);

  if (!sb)
    return <p className="mt-10 text-sm text-mist">Account sign-in is not available yet.</p>;

  if (user === undefined) return <div className="mt-10 h-40 animate-pulse bg-pearl/5" />;

  if (user)
    return (
      <div className="mt-10 space-y-8">
        <div className="border border-pearl/10 p-6">
          <p className="text-xs uppercase tracking-[0.2em] text-mist">Signed in as</p>
          <p className="mt-2 break-all font-display text-2xl">{user.email}</p>
        </div>
        <Link href="/wishlist" className="flex items-center justify-between border border-pearl/10 p-6 transition-colors hover:border-champagne-300/50">
          <span>
            <span className="eyebrow">Wishlist</span>
            <span className="mt-1.5 block text-sm text-mist">{saved} saved {saved === 1 ? "piece" : "pieces"}, kept in your account on every device</span>
          </span>
          <span className="text-xs tracking-[0.15em] text-champagne-200">VIEW →</span>
        </Link>
        <button onClick={() => void sb.auth.signOut()} className="btn-ghost w-full">
          Sign out
        </button>
      </div>
    );

  const send = async (e: React.FormEvent) => {
    e.preventDefault();
    setState("sending");
    const { error } = await sb.auth.signInWithOtp({
      email: email.trim(),
      options: { emailRedirectTo: `${window.location.origin}/account` },
    });
    if (error) {
      setError(error.message);
      setState("error");
    } else setState("sent");
  };

  if (state === "sent")
    return (
      <div className="mt-10 border border-champagne-300/30 p-6">
        <p className="font-display text-2xl">Check your inbox</p>
        <p className="mt-3 text-sm leading-relaxed text-mist">
          We sent a sign-in link to <span className="text-pearl">{email}</span>. Open it on this device to finish signing in.
        </p>
        <button onClick={() => setState("idle")} className="mt-6 text-sm text-champagne-200">Use a different email</button>
      </div>
    );

  return (
    <form onSubmit={send} className="mt-10 space-y-6">
      <label className="block">
        <span className="text-xs uppercase tracking-[0.2em] text-mist">Email address</span>
        <input
          type="email"
          required
          autoComplete="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          placeholder="you@example.com"
          className="mt-2 w-full border-b border-pearl/20 bg-transparent py-3 focus:border-champagne-300 focus:outline-none"
        />
      </label>
      <button type="submit" disabled={state === "sending"} className="btn-gold w-full disabled:opacity-60">
        {state === "sending" ? "Sending…" : "Email me a sign-in link"}
      </button>
      {state === "error" && <p className="text-center text-xs text-red-300">{error}</p>}
      <p className="text-center text-xs text-mist">No password needed. We&apos;ll email you a secure one-time link.</p>
    </form>
  );
}
