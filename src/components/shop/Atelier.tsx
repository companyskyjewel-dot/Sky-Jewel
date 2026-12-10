"use client";

import { useSearchParams } from "next/navigation";
import Configurator from "@/components/shop/Configurator";
import { getRing, getRings } from "@/lib/catalog";

export default function Atelier() {
  const id = useSearchParams().get("design");
  const product = (id && getRing(id)) || getRings()[0];
  return <Configurator product={product} atelier />;
}
