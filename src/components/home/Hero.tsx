import { ArrowRight, Gem, Infinity as InfinityIcon, Leaf, Sparkles } from "lucide-react";
import Image from "next/image";
import Link from "next/link";
import ShinyImage from "@/components/ui/ShinyImage";

const PILLARS = [
  { icon: Leaf, label: "Ethically\nCreated" },
  { icon: Gem, label: "Certified\nLab-Grown" },
  { icon: InfinityIcon, label: "Timeless\nDesigns" },
  { icon: Sparkles, label: "Sustainable\nLuxury" },
];

/** Hero - matches the approved SJC design (ring on velvet with the SJC box). */
export default function Hero() {
  return (
    <section className="relative isolate overflow-hidden bg-[#071322] lg:min-h-[100svh]">
      {/* ring photograph: right column on desktop, top on mobile */}
      <div className="relative ml-auto aspect-[934/887] w-full max-w-[620px] sm:max-w-none lg:absolute lg:inset-y-0 lg:right-0 lg:w-auto lg:max-w-none">
        <div className="absolute inset-0 [mask-image:linear-gradient(to_right,transparent_0%,black_22%),linear-gradient(to_top,transparent_0%,black_12%)] [mask-composite:intersect] lg:[mask-image:linear-gradient(to_right,transparent_0%,black_20%)]">
          {/* everything inside zooms together so the shine stays locked to the ring */}
          <div className="absolute inset-0 origin-[40%_60%] animate-[heroZoom_18s_var(--ease-silk)_infinite_alternate]">
            <Image
              src="/brand/hero-ring.webp"
              alt="SJC lab-grown diamond solitaire ring resting on navy velvet beside the SJC ring box"
              fill
              preload
              sizes="(max-width: 1024px) 100vw, 60vw"
              quality={90}
              className="object-cover"
            />
            {/* ShinyText-style band of light, clipped to the ring */}
            <ShinyImage
              maskSrc="/brand/hero-ring-mask.png?v=4"
              shineColor="#fff4dc"
              speed={2.4}
              delay={1.2}
              angle={115}
              shineWidth={12}
              softness={0.5}
              bands={2}
              glow={0.45}
              intensity={0.85}
              direction="right"
            />
          </div>
        </div>
      </div>

      {/* soft left shading so the copy always reads */}
      <div className="pointer-events-none absolute inset-0 -z-10 bg-[radial-gradient(ellipse_at_15%_50%,#0b1b33_0%,#071322_55%)]" />

      <div className="relative mx-auto flex w-full max-w-[1500px] flex-col justify-center px-6 pb-16 pt-6 max-sm:-mt-24 max-sm:text-center sm:px-10 lg:min-h-[100svh] lg:px-[5.9vw] lg:pb-16 lg:pt-28">
        <div className="max-w-[46rem] max-sm:mx-auto">
          <p className="animate-rise text-[clamp(0.8rem,1.15vw,1.25rem)] font-medium uppercase tracking-[0.24em] text-[#c9ced6] max-sm:text-[0.72rem] max-sm:tracking-[0.3em] max-sm:text-[#e7c48c]">
            Sky Jewel Company
          </p>
          <h1 className="mt-[1.6vw] animate-rise font-display text-[clamp(2.15rem,4.3vw,5.1rem)] max-sm:mt-3 max-sm:leading-[1.08] font-medium leading-[1.02] tracking-[-0.012em] text-white [animation-delay:120ms] sm:w-max">
            <span className="block sm:whitespace-nowrap">Lab-Grown Diamond</span>
            <span className="block sm:whitespace-nowrap">
              Jewellery, <span className="hero-gold font-semibold italic">Redefined.</span>
            </span>
          </h1>
          <p className="mt-[2vw] max-w-[39rem] animate-rise text-[clamp(1rem,1.38vw,1.5rem)] leading-[1.48] text-[#c9ced6] [animation-delay:240ms] max-sm:mx-auto max-sm:mt-4 max-sm:max-w-[22rem] max-sm:text-[0.95rem] max-sm:leading-relaxed">
            Where brilliance meets responsibility — premium lab-grown diamond jewellery crafted for a more sustainable
            tomorrow.
          </p>

          <ul className="mt-[3vw] grid max-w-[37rem] animate-rise grid-cols-4 [animation-delay:360ms] max-sm:mx-auto max-sm:mt-8 max-sm:max-w-[22rem] max-sm:grid-cols-2 max-sm:gap-2.5">
            {PILLARS.map(({ icon: Icon, label }, i) => (
              <li
                key={label}
                className={`flex flex-col items-center gap-3 px-1 text-center max-sm:flex-row max-sm:gap-2.5 max-sm:rounded-[4px] max-sm:border max-sm:border-white/15 max-sm:bg-white/[0.04] max-sm:px-3 max-sm:py-3 max-sm:text-left ${i ? "sm:border-l sm:border-white/20" : ""}`}
              >
                <Icon className="h-[clamp(1.4rem,1.9vw,2.1rem)] w-[clamp(1.4rem,1.9vw,2.1rem)] text-white" strokeWidth={1.1} />
                <span className="whitespace-pre-line text-[clamp(0.72rem,0.98vw,1.06rem)] leading-[1.35] text-white/90 max-sm:text-[0.78rem]">{label}</span>
              </li>
            ))}
          </ul>

          <div className="mt-[3vw] flex animate-rise flex-wrap gap-[1.4vw] [animation-delay:480ms] max-sm:mx-auto max-sm:mt-8 max-sm:max-w-[22rem] max-sm:flex-col max-sm:gap-3">
            <Link
              href="/collections"
              className="group inline-flex items-center justify-center gap-4 rounded-[4px] bg-gradient-to-b from-[#f8dcaa] via-[#e8bb78] to-[#d9a45f] hover:from-[#fbe5bd] hover:to-[#e2b06c] px-[clamp(1.4rem,2vw,2.2rem)] py-[clamp(0.85rem,1.1vw,1.15rem)] text-[clamp(0.9rem,1.1vw,1.2rem)] font-semibold text-[#0a1426] shadow-[0_14px_38px_-16px_rgba(232,187,120,0.6)] transition-all duration-500 hover:-translate-y-0.5 hover:shadow-[0_20px_46px_-14px_rgba(232,187,120,0.75)] max-sm:py-4"
            >
              Explore Collections
              <ArrowRight className="h-5 w-5 transition-transform duration-500 group-hover:translate-x-1" strokeWidth={2} />
            </Link>
            <Link
              href="/custom"
              className="inline-flex items-center justify-center rounded-[4px] border border-white/85 max-sm:py-4 px-[clamp(1.4rem,2.1vw,2.3rem)] py-[clamp(0.85rem,1.1vw,1.15rem)] text-[clamp(0.9rem,1.1vw,1.2rem)] font-medium text-white transition-all duration-500 hover:border-[#e7c48c] hover:text-[#f1d9ae]"
            >
              Create Your Piece
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}
