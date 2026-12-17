import type { Metadata } from "next";
import { Suspense } from "react";
import CollectionBrowser from "@/components/shop/CollectionBrowser";

export const metadata: Metadata = {
  title: "Collections — Lab-Grown Diamond Jewellery",
  description:
    "Explore SJC lab-grown diamond necklaces, earrings, bangles and rings. Bridal couture, rivieras and statement pieces, plus engagement rings you can customise in real-time 3D.",
};

export default function CollectionsPage() {
  return (
    <>
      <section className="relative overflow-hidden bg-[radial-gradient(ellipse_at_50%_0%,#132a5c_0%,#050c22_70%)] px-6 pb-16 pt-44 text-center">
        <p className="eyebrow animate-rise">The SJC Collections</p>
        <h1 className="mx-auto mt-5 max-w-4xl animate-rise font-display text-6xl font-light leading-[1] [animation-delay:120ms] sm:text-7xl">
          Every piece, <em className="text-gold">in your hands.</em>
        </h1>
        <p className="mx-auto mt-6 max-w-xl animate-rise text-pearl/70 [animation-delay:240ms]">
          Necklaces, earrings and bangles handcrafted in lab-grown diamonds — and rings you can design in live 3D.
        </p>
      </section>
      <div className="theme-light pt-4">
        <Suspense fallback={<div className="h-[60vh]" />}>
          <CollectionBrowser />
        </Suspense>
      </div>
    </>
  );
}
