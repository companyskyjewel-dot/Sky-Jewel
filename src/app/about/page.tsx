import type { Metadata } from "next";
import Link from "next/link";
import Reveal from "@/components/ui/Reveal";

export const metadata: Metadata = {
  title: "Our Story",
  description: "Sky Jewel Company — certified lab-grown diamond jewellery, designed in 3D and handcrafted in India.",
};

export default function AboutPage() {
  return (
    <>
      <section className="bg-[radial-gradient(ellipse_at_50%_0%,#132a5c_0%,#050c22_70%)] px-6 pb-24 pt-44 text-center">
        <p className="eyebrow animate-rise">Our story</p>
        <h1 className="mx-auto mt-5 max-w-4xl animate-rise font-display text-6xl font-light leading-[1.02] [animation-delay:120ms] sm:text-7xl">
          Brilliance, <em className="text-gold">without compromise.</em>
        </h1>
      </section>
      <div className="theme-light pb-px">
      <section className="mx-auto max-w-3xl space-y-8 px-6 py-20 text-lg leading-relaxed text-pearl/75">
        <Reveal>
          <p>
            Sky Jewel Company was founded on a simple belief: the most beautiful diamond is one you never have to
            question. Every SJC piece is set with a certified lab-grown diamond — physically, chemically and optically
            identical to a mined stone — and crafted in solid, hallmarked gold or platinum.
          </p>
        </Reveal>
        <Reveal>
          <p>
            We design every ring as a precise 3D model before a single gram of metal is cast. That is why you can turn,
            light and customise each piece on our website — and why what arrives in your hands is exactly what you chose.
          </p>
        </Reveal>
      </section>
      <section id="certification" className="mx-auto grid max-w-[1300px] gap-px border-y border-pearl/8 bg-pearl/8 md:grid-cols-3">
        {[
          ["Certified", "Every centre stone carries an independent IGI or GIA grading report."],
          ["Hallmarked", "BIS hallmark with HUID on every gold piece."],
          ["Conflict-free", "Lab-grown origin: fully traceable, no mining."],
        ].map(([t, d]) => (
          <Reveal key={t} className="bg-navy-950 p-12 text-center">
            <h2 className="font-display text-3xl">{t}</h2>
            <p className="mt-3 text-sm text-mist">{d}</p>
          </Reveal>
        ))}
      </section>
      <section className="px-6 py-28 text-center">
        <Link href="/custom" className="btn-gold">Design Your Piece</Link>
      </section>
      </div>
    </>
  );
}
