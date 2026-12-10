"use client";

import { ArrowRight } from "lucide-react";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { ProductViewerLazy } from "@/components/three/Lazy";
import Reveal from "@/components/ui/Reveal";
import ShapeIcon from "@/components/ui/ShapeIcon";
import { METALS, SHAPES, type MetalId, type ShapeId } from "@/lib/catalog";

const TEASER_METALS: MetalId[] = ["yellow-18k", "white-18k", "rose-18k", "platinum"];

export default function CreateTeaser() {
  const [metal, setMetal] = useState<MetalId>("yellow-18k");
  const [shape, setShape] = useState<ShapeId>("oval");
  const [visible, setVisible] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  // only mount WebGL when the section approaches the viewport
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => e.isIntersecting && setVisible(true), { rootMargin: "400px" });
    if (ref.current) io.observe(ref.current);
    return () => io.disconnect();
  }, []);

  return (
    <section className="relative overflow-hidden border-y border-pearl/8 bg-[radial-gradient(ellipse_at_30%_50%,#132a5c_0%,#050c22_60%)]">
      <div className="mx-auto grid max-w-[1500px] items-center gap-6 px-6 py-24 lg:grid-cols-2 lg:px-12">
        <div ref={ref} className="relative order-2 aspect-square w-full lg:order-1">
          {visible && <ProductViewerLazy productId="lyra" shape={shape} metal={metal} carat={1.5} />}
        </div>
        <Reveal className="order-1 lg:order-2">
          <p className="eyebrow">Create your piece</p>
          <h2 className="mt-4 font-display text-5xl font-light leading-[1.05] sm:text-6xl">
            Design it. Turn it. <br />
            <em className="text-gold">Watch it come alive.</em>
          </h2>
          <p className="mt-6 max-w-md leading-relaxed text-pearl/70">
            Every SJC design is a real-time 3D model. Change the metal, the diamond shape and the carat — what you see is
            exactly what our artisans make.
          </p>

          <div className="mt-10">
            <p className="text-xs uppercase tracking-[0.25em] text-mist">Metal</p>
            <div className="mt-4 flex gap-3">
              {TEASER_METALS.map((id) => {
                const m = METALS.find((x) => x.id === id)!;
                return (
                  <button
                    key={id}
                    onClick={() => setMetal(id)}
                    aria-label={m.label}
                    aria-pressed={metal === id}
                    className={`h-11 w-11 rounded-full border-2 p-1 transition-all ${metal === id ? "border-champagne-300" : "border-transparent"}`}
                  >
                    <span className="block h-full w-full rounded-full" style={{ background: `radial-gradient(circle at 30% 30%, #fff, ${m.color} 45%, #6b5a40)` }} />
                  </button>
                );
              })}
            </div>
          </div>
          <div className="mt-8">
            <p className="text-xs uppercase tracking-[0.25em] text-mist">Shape</p>
            <div className="mt-4 flex flex-wrap gap-2">
              {SHAPES.map((s) => (
                <button
                  key={s.id}
                  onClick={() => setShape(s.id)}
                  aria-pressed={shape === s.id}
                  className={`flex items-center gap-2 border px-3.5 py-2 text-xs tracking-wider transition-all ${
                    shape === s.id ? "border-champagne-300 text-champagne-200" : "border-pearl/15 text-pearl/70 hover:border-pearl/40"
                  }`}
                >
                  <ShapeIcon shape={s.id} className="h-5 w-5" />
                  {s.label}
                </button>
              ))}
            </div>
          </div>
          <Link href="/custom" className="btn-gold mt-12">
            Open the Atelier <ArrowRight className="h-4 w-4" />
          </Link>
        </Reveal>
      </div>
    </section>
  );
}
