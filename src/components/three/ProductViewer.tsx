"use client";

import { ContactShadows, Environment, OrbitControls, useProgress } from "@react-three/drei";
import { Canvas } from "@react-three/fiber";
import { Bloom, EffectComposer, Vignette } from "@react-three/postprocessing";
import { Suspense } from "react";
import type { MetalId, ShapeId } from "@/lib/catalog";
import { useRenderQuality as useQuality } from "@/lib/hooks";
import { ENV_URL, Jewel } from "./Jewel";


function Loader() {
  const { progress, active } = useProgress();
  return (
    <div
      className={`pointer-events-none absolute inset-0 flex flex-col items-center justify-center gap-4 transition-opacity duration-700 ${active ? "opacity-100" : "opacity-0"}`}
    >
      <div className="h-px w-40 overflow-hidden bg-white/10">
        <div className="h-full bg-champagne-300 transition-[width] duration-300" style={{ width: `${progress}%` }} />
      </div>
      <span className="eyebrow">Polishing facets</span>
    </div>
  );
}

export default function ProductViewer({
  productId,
  shape,
  metal,
  carat,
  autoRotate = true,
}: {
  productId: string;
  shape: ShapeId;
  metal: MetalId;
  carat: number;
  autoRotate?: boolean;
}) {
  const quality = useQuality();
  return (
    <div className="relative h-full w-full">
      <Canvas
        dpr={quality === "high" ? [1, 2] : [1, 1.5]}
        camera={{ position: [2.4, 1.5, 3.4], fov: 32 }}
        gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
      >
        <Suspense fallback={null}>
          <Environment files={ENV_URL} environmentIntensity={1} />
          <group position={[0, -0.25, 0]}>
            <Jewel productId={productId} shape={shape} metal={metal} carat={carat} quality={quality} />
          </group>
          <ContactShadows position={[0, -1.35, 0]} opacity={0.5} scale={6} blur={2.6} far={2} color="#000814" />
          <EffectComposer multisampling={quality === "high" ? 4 : 0}>
            <Bloom mipmapBlur luminanceThreshold={0.95} luminanceSmoothing={0.2} intensity={0.55} />
            <Vignette offset={0.3} darkness={0.55} />
          </EffectComposer>
        </Suspense>
        <OrbitControls
          enablePan={false}
          enableDamping
          dampingFactor={0.06}
          minDistance={2.2}
          maxDistance={7}
          autoRotate={autoRotate}
          autoRotateSpeed={0.9}
          target={[0, 0.1, 0]}
        />
      </Canvas>
      <Loader />
    </div>
  );
}
