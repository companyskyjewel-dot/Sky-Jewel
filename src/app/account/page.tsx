import type { Metadata } from "next";
import Link from "next/link";
import AccountPanel from "@/components/shop/AccountPanel";

export const metadata: Metadata = { title: "Account", robots: { index: false } };

/** Customer accounts: Supabase Auth, email sign-in link. */
export default function AccountPage() {
  return (
    <div className="theme-light">
    <section className="mx-auto flex min-h-[80vh] max-w-md flex-col justify-center px-6 pb-20 pt-40">
      <p className="eyebrow">Your SJC account</p>
      <h1 className="mt-4 font-display text-5xl font-light">Welcome back</h1>
      <p className="mt-4 text-sm leading-relaxed text-mist">
        Sign in to keep your wishlist on every device and follow your enquiries and orders.
      </p>
      <AccountPanel />
      <Link href="/collections" className="mt-10 text-center text-sm text-champagne-200">Continue shopping →</Link>
    </section>
    </div>
  );
}
