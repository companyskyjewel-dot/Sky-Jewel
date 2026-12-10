"use client";

import Link from "next/link";
import { useHydrated } from "@/lib/hooks";
import ProductCard from "@/components/shop/ProductCard";
import { getProduct } from "@/lib/catalog";
import { fromPrice } from "@/lib/pricing";
import { useShop } from "@/lib/store";

export default function WishlistGrid() {
  const ids = useShop((s) => s.wishlist);
  const mounted = useHydrated();
  if (!mounted) return <div className="h-64" />;
  const items = ids.map(getProduct).filter((p) => p !== undefined);

  if (!items.length)
    return (
      <div className="mt-14 border border-pearl/10 py-24 text-center">
        <p className="font-display text-3xl">Nothing saved yet</p>
        <p className="mt-3 text-sm text-mist">Tap the heart on any piece to keep it here.</p>
        <Link href="/collections" className="btn-gold mt-8">Explore Collections</Link>
      </div>
    );

  return (
    <div className="mt-14 grid grid-cols-2 gap-x-5 gap-y-14 lg:grid-cols-4">
      {items.map((p, i) => (
        <ProductCard key={p.id} product={p} fromPrice={fromPrice(p)} index={i} />
      ))}
    </div>
  );
}
