"use client";

import { Environment, Float } from "@react-three/drei";
import { Canvas, useFrame } from "@react-three/fiber";
import { Bloom, EffectComposer, Vignette } from "@react-three/postprocessing";
import { Suspense, useMemo, useRef } from "react";
import * as THREE from "three";
import { ENV_URL, Jewel } from "./Jewel";

/** Draped velvet: a displaced plane with a sheen BRDF (true cloth response). */
function Velvet() {
  const geometry = useMemo(() => {
    const g = new THREE.PlaneGeometry(14, 10, 220, 160);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const y = p.getY(i);
      const fold =
        Math.sin(x * 0.9 + y * 0.35) * 0.32 +
        Math.sin(x * 2.1 - y * 0.8 + 1.3) * 0.09 +
        Math.cos(y * 1.4 + x * 0.25) * 0.18 +
        Math.exp(-((x - 1.2) ** 2 + (y + 0.6) ** 2) * 0.35) * 0.55; // cushion under the ring
      p.setZ(i, fold);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geometry} rotation={[-Math.PI / 2.35, 0, 0]} position={[0, -1.7, -1.2]}>
      <meshPhysicalMaterial
        color="#030a1f"
        roughness={0.95}
        sheen={1}
        sheenColor="#24407f"
        sheenRoughness={0.32}
        envMapIntensity={0.12}
      />
    </mesh>
  );
}

function Rig() {
  const group = useRef<THREE.Group>(null);
  const holder = useRef<THREE.Group>(null);
  useFrame((state, dt) => {
    const g = group.current;
    if (!g) return;
    g.rotation.y += dt * 0.22;
    // desktop: ring sits in the right third; mobile: centred below the copy
    const wide = state.viewport.aspect > 1.1;
    if (holder.current) {
      holder.current.position.x = wide ? state.viewport.width * 0.24 : 0;
      holder.current.position.y = wide ? 0 : -0.55;
    }
    // pointer parallax on the camera
    const { pointer, camera } = state;
    camera.position.x = THREE.MathUtils.damp(camera.position.x, pointer.x * 0.45, 2, dt);
    camera.position.y = THREE.MathUtils.damp(camera.position.y, 0.65 + pointer.y * 0.25, 2, dt);
    camera.lookAt(0, -0.1, 0);
  });
  return (
    <group ref={holder}>
      <group ref={group} rotation={[0.18, 0, -0.12]}>
        <Jewel productId="aurora" shape="round" metal="yellow-18k" carat={1.25} scale={0.055} />
      </group>
    </group>
  );
}

export default function HeroScene() {
  return (
    <Canvas dpr={[1, 2]} camera={{ position: [0, 0.65, 4.6], fov: 30 }} gl={{ antialias: true, alpha: true }}>
      <Suspense fallback={null}>
        <Environment files={ENV_URL} environmentIntensity={1} />
        <spotLight position={[3, 6, 3]} angle={0.45} penumbra={1} intensity={22} color="#dfe8ff" />
        <pointLight position={[-4, 1, -2]} intensity={12} color="#e7c48c" />
        <Float speed={1.2} rotationIntensity={0.15} floatIntensity={0.35}>
          <Rig />
        </Float>
        <Velvet />
        <EffectComposer multisampling={4}>
          <Bloom mipmapBlur luminanceThreshold={0.92} luminanceSmoothing={0.2} intensity={0.7} />
          <Vignette offset={0.25} darkness={0.7} />
        </EffectComposer>
      </Suspense>
    </Canvas>
  );
}
