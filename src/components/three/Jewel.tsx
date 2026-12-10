"use client";

import { MeshRefractionMaterial, useEnvironment, useGLTF } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import * as THREE from "three";
import { metalById, modelUrl, type MetalId, type ShapeId } from "@/lib/catalog";

export const ENV_URL = "/env/sjc-studio.hdr";
/** bright light-tent seen only through the diamonds (blender/gen_diamond_hdr.py) */
export const DIAMOND_ENV_URL = "/env/sjc-diamond.hdr";

// three r18x removed the `cube_uv_reflection_fragment` chunk; drei's
// MeshRefractionMaterial still #includes it but only samples the equirect map,
// so an empty stub is a safe compatibility shim.
const chunks = THREE.ShaderChunk as Record<string, string>;
if (chunks.cube_uv_reflection_fragment === undefined) chunks.cube_uv_reflection_fragment = "";

/**
 * A glTF mesh node rendered with our own material. Keeps the node's local
 * transform - meshopt quantization stores each mesh's scale/offset there.
 */
function Part({ node, children }: { node: THREE.Object3D; children: React.ReactNode }) {
  return (
    <mesh geometry={(node as THREE.Mesh).geometry} position={node.position} quaternion={node.quaternion} scale={node.scale}>
      {children}
    </mesh>
  );
}

/** Real-time diamond: ray-traced refraction inside the stone + dispersion ("fire"). */
function Diamond({ node, envMap, quality }: { node: THREE.Object3D; envMap: THREE.Texture; quality: "high" | "low" }) {
  return (
    <Part node={node}>
      <MeshRefractionMaterial
        envMap={envMap}
        bounces={quality === "high" ? 4 : 2}
        ior={2.42}
        fresnel={0.9}
        aberrationStrength={quality === "high" ? 0.018 : 0}
        fastChroma
        color="#ffffff"
        toneMapped={false}
      />
    </Part>
  );
}

function MetalMaterial({ metal }: { metal: MetalId }) {
  const m = metalById(metal);
  return (
    <meshPhysicalMaterial
      color={m.color}
      metalness={1}
      roughness={m.roughness}
      clearcoat={0.4}
      clearcoatRoughness={0.08}
      envMapIntensity={1.35}
    />
  );
}

type GLTFNodes = Record<string, THREE.Object3D>;

export interface JewelProps {
  productId: string;
  shape: ShapeId;
  metal: MetalId;
  carat?: number;
  quality?: "high" | "low";
  scale?: number;
}

/**
 * Renders one SJC ring. Node contract (from blender/gen_ring.py):
 * Band, Pave?, Setting{ Head, CenterStone, Halo? }
 */
export function Jewel({ productId, shape, metal, carat = 1, quality = "high", scale = 0.06 }: JewelProps) {
  const { nodes } = useGLTF(modelUrl(productId, shape)) as unknown as { nodes: GLTFNodes };
  const envMap = useEnvironment({ files: DIAMOND_ENV_URL });
  const setting = nodes.Setting;
  // carat -> linear size is the cube root of the mass ratio
  const caratScale = Math.cbrt(carat / 1);

  return (
    <group scale={scale}>
      <Part node={nodes.Band}>
        <MetalMaterial metal={metal} />
      </Part>
      {nodes.Pave && <Diamond node={nodes.Pave} envMap={envMap} quality={quality} />}
      <group position={setting.position} quaternion={setting.quaternion} scale={caratScale}>
        <Part node={nodes.Head}>
          <MetalMaterial metal={metal} />
        </Part>
        <Diamond node={nodes.CenterStone} envMap={envMap} quality={quality} />
        {nodes.Halo && <Diamond node={nodes.Halo} envMap={envMap} quality={quality} />}
        <Glints count={quality === "high" ? 7 : 4} radius={2.4} height={3.5} />
      </group>
    </group>
  );
}

/* -------------------------------------------------------------------------- */
/* Glints: small four-point stars that flare on the crown as the stone turns.  */
/* -------------------------------------------------------------------------- */

const glintVertex = /* glsl */ `
  attribute float aSeed;
  uniform float uTime;
  uniform float uSize;
  varying float vAlpha;
  void main() {
    vec4 mv = modelViewMatrix * vec4(position, 1.0);
    float phase = fract(uTime * (0.18 + aSeed * 0.25) + aSeed * 7.31);
    float flare = pow(max(0.0, 1.0 - abs(phase - 0.5) * 2.0), 10.0);
    vAlpha = flare;
    gl_PointSize = uSize * (0.35 + flare) * (300.0 / -mv.z);
    gl_Position = projectionMatrix * mv;
  }
`;
const glintFragment = /* glsl */ `
  varying float vAlpha;
  void main() {
    vec2 p = gl_PointCoord - 0.5;
    float d = length(p);
    float core = exp(-d * d * 120.0);
    float rays = exp(-abs(p.x) * 60.0) * exp(-abs(p.y) * 6.0) + exp(-abs(p.y) * 60.0) * exp(-abs(p.x) * 6.0);
    float a = (core + rays * 0.8) * vAlpha;
    gl_FragColor = vec4(vec3(1.0, 0.98, 0.94) * a * 2.2, a);
  }
`;

export function Glints({ count = 6, radius = 3, height = 4.5 }: { count?: number; radius?: number; height?: number }) {
  const mat = useRef<THREE.ShaderMaterial>(null);
  const geometry = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const pos = new Float32Array(count * 3);
    const seed = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      const a = (i / count) * Math.PI * 2 + i * 1.7;
      const r = radius * (0.25 + ((i * 0.618) % 1) * 0.7);
      pos.set([Math.cos(a) * r, height + ((i * 0.37) % 1) * 0.6, Math.sin(a) * r], i * 3);
      seed[i] = (i * 0.7548776662) % 1;
    }
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("aSeed", new THREE.BufferAttribute(seed, 1));
    return g;
  }, [count, radius, height]);
  const uniforms = useMemo(() => ({ uTime: { value: 0 }, uSize: { value: 2.4 } }), []);
  useFrame((_, dt) => {
    if (mat.current) mat.current.uniforms.uTime.value += dt;
  });
  return (
    <points geometry={geometry}>
      <shaderMaterial
        ref={mat}
        vertexShader={glintVertex}
        fragmentShader={glintFragment}
        uniforms={uniforms}
        transparent
        depthWrite={false}
        blending={THREE.AdditiveBlending}
        toneMapped={false}
      />
    </points>
  );
}

export function preloadJewel(productId: string, shape: ShapeId) {
  useGLTF.preload(modelUrl(productId, shape));
}
