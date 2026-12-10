"use client";

import { useEffect, useRef, useState, type ElementType, type ReactNode } from "react";

/** Fades + rises children into view once (blur-to-sharp, luxury easing). */
export default function Reveal({
  children,
  delay = 0,
  as: Tag = "div",
  className = "",
}: {
  children: ReactNode;
  delay?: number;
  as?: ElementType;
  className?: string;
}) {
  const ref = useRef<HTMLElement>(null);
  const [shown, setShown] = useState(false);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const io = new IntersectionObserver(
      ([e]) => {
        if (e.isIntersecting) {
          setShown(true);
          io.disconnect();
        }
      },
      { rootMargin: "0px 0px -10% 0px" },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);
  return (
    <Tag
      ref={ref}
      className={`${className} transition-[opacity,transform,filter] duration-[1400ms] ease-[var(--ease-lux)] ${
        shown ? "translate-y-0 opacity-100 blur-0" : "translate-y-7 opacity-0 blur-[6px]"
      }`}
      style={{ transitionDelay: `${delay}ms` }}
    >
      {children}
    </Tag>
  );
}
