import type { Metadata } from "next";
import { Suspense } from "react";
import Atelier from "@/components/shop/Atelier";

export const metadata: Metadata = {
  title: "The Atelier — Design Your Own Diamond Ring in 3D",
  description: "Choose your setting, diamond shape, carat and metal, and watch your SJC ring come alive in real-time 3D.",
};

export default function CustomPage() {
  return (
    <Suspense fallback={<div className="h-[100svh] bg-navy-950" />}>
      <Atelier />
    </Suspense>
  );
}
