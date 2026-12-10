import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = { title: "Account", robots: { index: false } };

/** Sign-in arrives with Supabase Auth (phone OTP + email). */
export default function AccountPage() {
  return (
    <section className="mx-auto flex min-h-[80vh] max-w-md flex-col justify-center px-6 pb-20 pt-40">
      <p className="eyebrow">Your SJC account</p>
      <h1 className="mt-4 font-display text-5xl font-light">Welcome back</h1>
      <p className="mt-4 text-sm leading-relaxed text-mist">
        Sign in with your mobile number to track orders, view certificates and manage your wishlist.
      </p>
      <form className="mt-10 space-y-6">
        <label className="block">
          <span className="text-xs uppercase tracking-[0.2em] text-mist">Mobile number</span>
          <input type="tel" placeholder="+91" className="mt-2 w-full border-b border-pearl/20 bg-transparent py-3 focus:border-champagne-300 focus:outline-none" />
        </label>
        <button type="button" disabled className="btn-gold w-full opacity-60" title="Activates when Supabase is connected">
          Send OTP
        </button>
        <p className="text-center text-xs text-mist">Account sign-in activates once the store backend is connected.</p>
      </form>
      <Link href="/collections" className="mt-10 text-center text-sm text-champagne-200">Continue shopping →</Link>
    </section>
  );
}
