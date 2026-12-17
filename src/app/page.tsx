import { ArrowRight, Infinity as InfinityIcon, ShieldCheck, Truck, Video } from "lucide-react";
import Link from "next/link";
import ProductCard from "@/components/shop/ProductCard";
import CreateTeaser from "@/components/home/CreateTeaser";
import Hero from "@/components/home/Hero";
import Reveal from "@/components/ui/Reveal";
import { getProducts } from "@/lib/catalog";
import { loadCatalog } from "@/lib/catalog-db";
import { fromPrice } from "@/lib/pricing";
import { whatsappLink } from "@/lib/site";

const TRUST = [
  "IGI & GIA Certified Diamonds",
  "BIS Hallmarked Gold",
  "Free Insured Shipping Across India",
  "Made to Order in 21 Days",
  "No-Cost EMI Available",
  "Lifetime Exchange",
];

export default async function Home() {
  await loadCatalog();
  const products = getProducts();
  const signature = products.slice(0, 8);

  return (
    <>
      {/* ------------------------------------------------------------ HERO */}
      <Hero />

      {/* ------------------------------------------------------------ TRUST MARQUEE */}
      <div className="overflow-hidden border-y border-pearl/8 bg-navy-900/60 py-5">
        <div className="flex w-max animate-marquee gap-16 whitespace-nowrap text-xs uppercase tracking-[0.3em] text-pearl/60">
          {[...TRUST, ...TRUST].map((t, i) => (
            <span key={i} className="flex items-center gap-16">
              {t} <span className="text-champagne-300">◆</span>
            </span>
          ))}
        </div>
      </div>

      {/* ------------------------------------------------------------ SIGNATURE */}
      <div className="theme-light">
      <section className="mx-auto max-w-[1500px] px-6 py-28 lg:px-12">
        <Reveal className="flex flex-wrap items-end justify-between gap-6">
          <div>
            <p className="eyebrow">The Signature Edit</p>
            <h2 className="mt-4 font-display text-5xl font-light sm:text-6xl">
              Pieces that hold <em className="text-gold">the light</em>
            </h2>
          </div>
          <Link href="/collections" className="link-underline text-sm tracking-[0.15em] text-champagne-200">
            VIEW ALL JEWELLERY →
          </Link>
        </Reveal>
        <div className="mt-14 grid grid-cols-2 gap-x-5 gap-y-14 lg:grid-cols-4">
          {signature.map((p, i) => (
            <Reveal key={p.id} delay={(i % 4) * 90}>
              <ProductCard product={p} fromPrice={fromPrice(p)} index={i} />
            </Reveal>
          ))}
        </div>
      </section>
      </div>

      {/* ------------------------------------------------------------ CREATE YOUR PIECE */}
      <CreateTeaser />

      {/* ------------------------------------------------------------ WHY LAB-GROWN */}
      <div className="theme-light">
      <section className="mx-auto max-w-[1500px] px-6 py-32 lg:px-12" id="lab-grown">
        <div className="grid gap-16 lg:grid-cols-[1fr_1.2fr]">
          <Reveal>
            <p className="eyebrow">Why lab-grown</p>
            <h2 className="mt-4 font-display text-5xl font-light leading-[1.05] sm:text-6xl">
              The same diamond. <br />
              <em className="text-gold">A better origin.</em>
            </h2>
            <p className="mt-7 max-w-md leading-relaxed text-pearl/70">
              Lab-grown diamonds are real diamonds — pure crystallised carbon with the identical hardness, fire and
              brilliance of mined stones. Grown above ground under controlled conditions, every SJC centre stone is
              independently graded and laser-inscribed.
            </p>
          </Reveal>
          <div className="grid gap-px overflow-hidden border border-pearl/8 bg-pearl/8 sm:grid-cols-2">
            {[
              ["Chemically identical", "Pure carbon, cubic crystal — indistinguishable from mined diamond without lab equipment."],
              ["10 on the Mohs scale", "The hardest natural material, made for a lifetime of everyday wear."],
              ["Independently certified", "Graded by IGI or GIA for cut, colour, clarity and carat — report included."],
              ["Traceable origin", "Known provenance from growth to setting. No mining, no compromise."],
            ].map(([t, d], i) => (
              <Reveal key={t} delay={i * 90} className="bg-navy-950 p-9">
                <h3 className="font-display text-2xl text-pearl">{t}</h3>
                <p className="mt-3 text-sm leading-relaxed text-mist">{d}</p>
              </Reveal>
            ))}
          </div>
        </div>
      </section>
      </div>

      {/* ------------------------------------------------------------ PROCESS */}
      <section className="relative overflow-hidden border-y border-pearl/8 bg-navy-900/50 py-28">
        <div className="mx-auto max-w-[1500px] px-6 lg:px-12">
          <Reveal className="text-center">
            <p className="eyebrow">From screen to hand</p>
            <h2 className="mt-4 font-display text-5xl font-light sm:text-6xl">Made for you, in four acts</h2>
          </Reveal>
          <ol className="mt-20 grid gap-12 md:grid-cols-4">
            {[
              ["I", "Design in 3D", "Choose your setting, shape, carat and metal. See the exact ring in real-time 3D."],
              ["II", "Select your diamond", "We source a certified lab-grown stone matched to your choices."],
              ["III", "Handcrafted", "Master setters cast, set and polish your piece in solid gold or platinum."],
              ["IV", "Delivered, insured", "Hallmarked, certified and hand-delivered in the SJC box — fully insured."],
            ].map(([n, t, d], i) => (
              <Reveal as="li" key={n} delay={i * 120} className="relative">
                <span className="font-display text-6xl font-light italic text-champagne-300/60">{n}</span>
                <h3 className="mt-4 font-display text-2xl">{t}</h3>
                <p className="mt-3 text-sm leading-relaxed text-mist">{d}</p>
              </Reveal>
            ))}
          </ol>
        </div>
      </section>

      {/* ------------------------------------------------------------ PROMISE */}
      <div className="theme-light">
      <section className="mx-auto max-w-[1500px] px-6 py-28 lg:px-12" id="promise">
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          {[
            [ShieldCheck, "Certified & Hallmarked", "IGI/GIA report with every centre stone. BIS hallmark on every metal."],
            [Truck, "Free Insured Delivery", "Discreet, tamper-proof packaging with full transit insurance across India."],
            [InfinityIcon, "Lifetime Exchange", "Upgrade or exchange your SJC diamond at any time."],
            [Video, "Live Video Consultation", "See your ring on a live call with a diamond specialist before you buy."],
          ].map(([Icon, t, d], i) => {
            const I = Icon as typeof ShieldCheck;
            return (
              <Reveal key={t as string} delay={i * 90} className="glass p-8">
                <I className="h-7 w-7 text-champagne-300" strokeWidth={1.1} />
                <h3 className="mt-6 font-display text-2xl">{t as string}</h3>
                <p className="mt-3 text-sm leading-relaxed text-mist">{d as string}</p>
              </Reveal>
            );
          })}
        </div>
      </section>

      {/* ------------------------------------------------------------ CONSULT CTA */}
      <section className="relative overflow-hidden px-6 pb-32 lg:px-12">
        <Reveal className="keep-dark relative mx-auto max-w-[1500px] overflow-hidden border border-champagne-300/20 text-pearl bg-[radial-gradient(ellipse_at_top,#1d3a78_0%,#08142f_70%)] px-8 py-24 text-center">
          <p className="eyebrow">Private appointment</p>
          <h2 className="mx-auto mt-5 max-w-3xl font-display text-5xl font-light leading-[1.05] sm:text-6xl">
            Not sure where to begin? <em className="text-gold">Let us guide you.</em>
          </h2>
          <p className="mx-auto mt-6 max-w-xl text-pearl/70">
            Book a complimentary video consultation, or message a diamond specialist on WhatsApp. No pressure — just
            expert advice.
          </p>
          <div className="mt-10 flex flex-wrap justify-center gap-4">
            <a href={whatsappLink("Hi SJC, I'd like to book a video consultation.")} target="_blank" rel="noopener noreferrer" className="btn-gold">
              Book a Video Consultation <ArrowRight className="h-4 w-4" />
            </a>
            <Link href="/custom" className="btn-ghost">
              Start Designing
            </Link>
          </div>
        </Reveal>
      </section>
      </div>
    </>
  );
}
