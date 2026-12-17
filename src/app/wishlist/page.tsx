import type { Metadata } from "next";
import WishlistGrid from "@/components/shop/WishlistGrid";

export const metadata: Metadata = { title: "Wishlist" };

export default function WishlistPage() {
  return (
    <div className="theme-light">
    <section className="mx-auto min-h-[80vh] max-w-[1500px] px-6 pb-28 pt-40 lg:px-12">
      <p className="eyebrow">Saved for later</p>
      <h1 className="mt-4 font-display text-6xl font-light">Your Wishlist</h1>
      <WishlistGrid />
    </section>
    </div>
  );
}
