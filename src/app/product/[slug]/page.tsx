import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import Reveal from "@/components/ui/Reveal";
import Configurator from "@/components/shop/Configurator";
import PieceView from "@/components/shop/PieceView";
import ProductCard from "@/components/shop/ProductCard";
import { getProduct, getProducts, isHidden, type Product } from "@/lib/catalog";
import { loadCatalog } from "@/lib/catalog-db";
import { fromPrice } from "@/lib/pricing";
import { SITE } from "@/lib/site";

export async function generateStaticParams() {
  await loadCatalog();
  return getProducts().map((p) => ({ slug: p.slug }));
}

export async function generateMetadata({ params }: PageProps<"/product/[slug]">): Promise<Metadata> {
  const { slug } = await params;
  await loadCatalog();
  const p = getProduct(slug);
  if (!p) return {};
  if (p.kind === "piece") {
    const noun = { rings: "Ring", necklaces: "Necklace", earrings: "Earrings", bracelets: "Bangles", brooches: "Brooch" }[p.category];
    return {
      title: `${p.name} — Lab-Grown Diamond ${noun}`,
      description: `${p.tagline} ${p.stones} in ${p.metal.toLowerCase()}, handcrafted to order by SJC.`,
      openGraph: { images: [p.images[0]] },
    };
  }
  return {
    title: `${p.name} — Lab-Grown Diamond Ring`,
    description: `${p.tagline} Customise shape, carat and metal in real-time 3D. From ${new Intl.NumberFormat("en-IN").format(fromPrice(p) ?? 0)} INR.`,
    openGraph: { images: [p.thumbnail] },
  };
}

export default function ProductPage({ params }: PageProps<"/product/[slug]">) {
  return (
    <Suspense
      fallback={
        <div className="grid min-h-[100svh] lg:grid-cols-[1.25fr_1fr]">
          <div className="bg-[radial-gradient(ellipse_at_50%_40%,#17306a_0%,#08142f_55%,#030817_100%)]" />
          <div className="space-y-6 px-14 pt-32">
            <div className="h-3 w-32 animate-pulse bg-pearl/10" />
            <div className="h-12 w-3/4 animate-pulse bg-pearl/10" />
            <div className="h-8 w-40 animate-pulse bg-champagne-300/15" />
          </div>
        </div>
      }
    >
      <ProductContent params={params} />
    </Suspense>
  );
}

async function ProductContent({ params }: { params: PageProps<"/product/[slug]">["params"] }) {
  const { slug } = await params;
  await loadCatalog();
  const product = getProduct(slug);
  if (!product || isHidden(product.id)) notFound();

  // same collection first, then same category, then the rest
  const score = (p: Product) => Number(p.collection === product.collection) * 2 + Number(p.category === product.category);
  const related = getProducts()
    .filter((p) => p.id !== product.id)
    .sort((a, b) => score(b) - score(a))
    .slice(0, 4);

  const low = fromPrice(product);
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    description: product.kind === "piece" ? product.description : product.tagline,
    image: (product.kind === "piece" ? product.images : [product.thumbnail]).map((src) => `${SITE.url}${src}`),
    brand: { "@type": "Brand", name: SITE.name },
    ...(low !== null && {
      offers: {
        "@type": "AggregateOffer",
        priceCurrency: "INR",
        lowPrice: low,
        availability: "https://schema.org/MadeToOrder",
      },
    }),
  };

  return (
    <>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
      {product.kind === "piece" ? <PieceView product={product} /> : <Configurator product={product} />}
      <div className="theme-light">
      <section className="mx-auto max-w-[1500px] border-t border-pearl/8 px-6 py-24 lg:px-12">
        <Reveal>
          <p className="eyebrow">You may also love</p>
          <h2 className="mt-4 font-display text-5xl font-light">Complete the story</h2>
        </Reveal>
        <div className="mt-12 grid grid-cols-2 gap-x-5 gap-y-12 lg:grid-cols-4">
          {related.map((p, i) => (
            <ProductCard key={p.id} product={p} fromPrice={fromPrice(p)} index={i} />
          ))}
        </div>
      </section>
      </div>
    </>
  );
}
