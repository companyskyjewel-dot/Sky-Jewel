"use client";

import { Environment, OrbitControls, useEnvironment, useGLTF, useProgress } from "@react-three/drei";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { Suspense, useEffect, useLayoutEffect, useMemo, useRef } from "react";
import * as THREE from "three";
import { useRenderQuality } from "@/lib/hooks";
import { createDiamondMaterial } from "./DiamondMaterial";
import { createDiamondEnv } from "./diamondEnv";
import { ENV_URL } from "./Jewel";

/** metal looks per piece (catalog `metal` text -> PBR) */
const METALS = {
  white: { color: "#e6e8eb", roughness: 0.07 },
  yellow: { color: "#f2c97d", roughness: 0.09 },
  rose: { color: "#f0b9a0", roughness: 0.09 },
} as const;
export type PieceMetal = keyof typeof METALS;

/** SJC navy velvet (legacy fitted busts / stands) */
const VELVET = { color: "#091636", sheenColor: "#3d5bb0" };
/** the display mannequin + pedestal: smooth matte navy with a soft sheen */
const NAVY = { color: "#081536", sheenColor: "#4f6cc0" };

type Mode = "mannequin" | "pedestal" | "display" | "stage" | "king";

type Fit = {
  mode: Mode;
  scale: number;
  offset: THREE.Vector3;
  /** stage / jewel extents in world units (after scale + offset) */
  bottom: number;
  top: number;
  radius: number;
  cx: number;
  cz: number;
  /** where the camera starts and looks (world) */
  target: THREE.Vector3;
  camera: THREE.Vector3;
};

/** the procedural studio seen inside the diamonds: built once per visit, shared by every viewer */
let diamondEnvCache: THREE.Texture | null = null;
const diamondEnv = () => (diamondEnvCache ??= createDiamondEnv());

/**
 * Gets a piece's 3D view ready before it is opened: downloads and unpacks the model (and the
 * mannequin it is worn on), the studio lighting, and builds the diamond environment. Called while
 * the visitor looks at the photos, so tapping "3D" only has to draw.
 */
export function preloadPiece(url: string, mannequin: boolean) {
  const version = url.includes("?") ? url.slice(url.indexOf("?")) : "";
  useGLTF.preload(url);
  if (mannequin) useGLTF.preload(`/models/stage/mannequin.glb${version}`);
  useEnvironment.preload({ files: ENV_URL });
  diamondEnv();
}

/**
 * A photographed piece rebuilt in Blender (blender/gen_pieces.py). Node contract:
 *   Metal_<key>           metal meshes (colour from the key)
 *   Stone_* / Gem_*       stones sharing one mesh per cut -> one instanced, ray-traced mesh
 *   StageRef_mannequin    worn on the shared SJC display mannequin (/models/stage/mannequin.glb)
 *   StageRef_pedestal     stands on a tall navy pedestal under a lamp (bangles)
 *   StageRef_king_<r*100> rings: hung, tilted, round the waist of a lacquered chess-king stand;
 *                         the marker sits at the band's centre, <r> = inner radius
 *   Focus / FocusCam      optional: where the camera looks / starts (earrings: the ear)
 *   Stage_*               legacy: the display mesh it sits on
 */
function Piece({ url, metal, quality, autoRotate }: { url: string; metal: PieceMetal; quality: "high" | "low"; autoRotate: boolean }) {
  const { scene } = useGLTF(url);
  const envMap = diamondEnv();
  const version = url.includes("?") ? url.slice(url.indexOf("?")) : "";

  const { metalMeshes, stageMeshes, stoneSets, mode, jewel, focus, focusCam, king } = useMemo(() => {
    scene.updateMatrixWorld(true);
    const metalMeshes: { mesh: THREE.Mesh; key: PieceMetal; frosted: boolean }[] = [];
    const stageMeshes: THREE.Mesh[] = [];
    // keyed by geometry AND gem: identical cuts (a diamond and a ruby of the same shape) can share one
    // deduplicated geometry in the GLB but still need their own material
    const sets = new Map<string, { geometry: THREE.BufferGeometry; matrices: THREE.Matrix4[]; gem?: string }>();
    const jewel = new THREE.Box3();
    let mode: Mode = "stage";
    let focus: THREE.Vector3 | undefined;
    let focusCam: THREE.Vector3 | undefined;
    let king: King | undefined;
    scene.traverse((o) => {
      const km = /^StageRef_king_(\d+)/.exec(o.name);
      if (km) {
        mode = "king";
        king = { centre: o.getWorldPosition(new THREE.Vector3()), r: Number(km[1]) / 100 };
      } else if (/^StageRef_mannequin/.test(o.name)) mode = "mannequin";
      else if (/^StageRef_pedestal/.test(o.name)) mode = "pedestal";
      else if (o.name === "Focus") focus = o.getWorldPosition(new THREE.Vector3());
      else if (o.name === "FocusCam") focusCam = o.getWorldPosition(new THREE.Vector3());
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      if (/^Stage/.test(m.name)) {
        stageMeshes.push(m);
        return;
      }
      jewel.expandByObject(m);
      const gem = /^Gem_([a-z]+)_/.exec(m.name);
      if (/^Stone/.test(m.name) || gem) {
        const key = `${m.geometry.uuid}|${gem?.[1] ?? ""}`;
        const set = sets.get(key) ?? { geometry: m.geometry, matrices: [], gem: gem?.[1] };
        set.matrices.push(m.matrixWorld.clone());
        sets.set(key, set);
      } else {
        const mk = /^Metal_(white|yellow|rose)(_frosted)?/.exec(m.name);
        const k = mk?.[1] as PieceMetal | undefined;
        metalMeshes.push({ mesh: m, key: k ?? metal, frosted: !!mk?.[2] });
      }
    });
    return {
      metalMeshes,
      stageMeshes,
      stoneSets: [...sets.values()],
      // a self-contained display (earring stand on its cushion + concrete block)
      mode: (stageMeshes.some((m) => /^Stage_(stone|velvet_stand)/.test(m.name)) ? "display" : mode) as Mode,
      jewel,
      focus: focus as THREE.Vector3 | undefined,
      focusCam: focusCam as THREE.Vector3 | undefined,
      king: king as King | undefined,
    };
  }, [scene, metal]);

  // pedestal (bangles) or a legacy stage mesh: frame the jewel
  const fit = useMemo<Fit>(() => {
    if (mode === "display") {
      // frame the earrings and their stand; the cushion and block run out of frame below
      const box = jewel.clone();
      stageMeshes.forEach((m) => {
        if (/^Stage_(velvet_stand|brass)/.test(m.name)) box.expandByObject(m);
      });
      const size = box.getSize(new THREE.Vector3());
      const s = 1.55 / Math.max(size.y, size.x * 0.8);
      const c = box.getCenter(new THREE.Vector3());
      return {
        mode,
        scale: s,
        offset: c.clone().multiplyScalar(-1),
        bottom: (box.min.y - c.y) * s,
        top: (box.max.y - c.y) * s,
        radius: Math.max(size.x, size.z) * 0.5 * s,
        cx: 0,
        cz: 0,
        target: new THREE.Vector3(0, -0.42, 0),
        camera: new THREE.Vector3(1.35, 0.25, 5.3),
      };
    }
    const stage = new THREE.Box3();
    stageMeshes.forEach((m) => stage.expandByObject(m));
    if (stage.isEmpty()) stage.copy(jewel);
    const js = jewel.getSize(new THREE.Vector3());
    const ss = stage.getSize(new THREE.Vector3());
    const s = 2.6 / (Math.max(js.x, js.y, js.z) * (mode === "pedestal" ? 1.9 : 1.65));
    const c = jewel.getCenter(new THREE.Vector3());
    return {
      mode,
      scale: s,
      offset: c.clone().multiplyScalar(-1),
      bottom: (stage.min.y - c.y) * s,
      top: (stage.max.y - c.y) * s,
      radius: Math.max(ss.x, ss.z) * 0.5 * s,
      cx: ((stage.min.x + stage.max.x) / 2 - c.x) * s,
      cz: ((stage.min.z + stage.max.z) / 2 - c.z) * s,
      target: new THREE.Vector3(0, mode === "pedestal" ? 0.05 : 0, 0),
      camera: mode === "pedestal" ? new THREE.Vector3(0, 0.9, 7.2) : new THREE.Vector3(0, 0.7, 5.6),
    };
  }, [stageMeshes, jewel, mode]);

  const jewelry = (
    <>
      {metalMeshes.map(({ mesh, key, frosted }) => (
        <mesh key={mesh.uuid} geometry={mesh.geometry} matrix={mesh.matrixWorld} matrixAutoUpdate={false} castShadow>
          <meshPhysicalMaterial
            color={METALS[key].color}
            metalness={1}
            roughness={frosted ? 0.42 : METALS[key].roughness}
            clearcoat={frosted ? 0 : 0.5}
            clearcoatRoughness={0.05}
            envMapIntensity={1.5}
          />
        </mesh>
      ))}
      {stoneSets.map((set, i) => (
        <Stones key={i} geometry={set.geometry} matrices={set.matrices} gem={set.gem} envMap={envMap} quality={quality} />
      ))}
    </>
  );

  if (mode === "king" && king)
    return (
      <KingScene king={king} metals={metalMeshes} autoRotate={autoRotate}>
        {jewelry}
      </KingScene>
    );

  if (mode === "mannequin")
    return (
      <MannequinScene url={`/models/stage/mannequin.glb${version}`} jewel={jewel} focus={focus} focusCam={focusCam} autoRotate={autoRotate}>
        {jewelry}
      </MannequinScene>
    );

  return (
    <>
      <Rig fit={fit} autoRotate={autoRotate} />
      <group scale={fit.scale}>
        <group position={fit.offset}>
          {stageMeshes.map((mesh) => (
            <mesh key={mesh.uuid} geometry={mesh.geometry} matrix={mesh.matrixWorld} matrixAutoUpdate={false} receiveShadow castShadow>
              <StageMaterial name={mesh.name} />
            </mesh>
          ))}
          {jewelry}
        </group>
      </group>
      {fit.mode === "display" ? <StudioLights height={fit.top} bottom={fit.bottom - 2.5} /> : <Spotlit fit={fit} quality={quality} />}
    </>
  );
}

/** display materials, from the Stage_<material>_* mesh name */
function StageMaterial({ name }: { name: string }) {
  const concrete = useMemo(() => (/^Stage_stone/.test(name) ? concreteTexture() : null), [name]);
  useEffect(() => () => concrete?.dispose(), [concrete]);
  if (/^Stage_brass/.test(name))
    return <meshPhysicalMaterial color="#d8b26a" metalness={1} roughness={0.26} clearcoat={0.3} clearcoatRoughness={0.2} envMapIntensity={1.3} />;
  if (/^Stage_wood/.test(name)) return <meshStandardMaterial color="#8a6646" roughness={0.65} envMapIntensity={0.4} />;
  if (concrete)
    return <meshStandardMaterial map={concrete} color="#a8a7a3" roughness={0.96} bumpMap={concrete} bumpScale={1.2} envMapIntensity={0.25} />;
  if (/^Stage_velvet/.test(name))
    return <meshPhysicalMaterial color="#0b1a46" roughness={0.9} sheen={0.9} sheenColor="#5571c4" sheenRoughness={0.45} envMapIntensity={0.15} />;
  return <meshPhysicalMaterial {...VELVET} roughness={0.95} sheen={0.85} sheenRoughness={0.38} envMapIntensity={0.12} />;
}

/** cast concrete: soft mottling + small air pores (procedural, tiling) */
function concreteTexture() {
  const n = 512;
  const c = document.createElement("canvas");
  c.width = c.height = n;
  const g = c.getContext("2d")!;
  g.fillStyle = "#b9b8b4";
  g.fillRect(0, 0, n, n);
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 2600; i++) {
    const r = 6 + rnd() * 40;
    const v = 150 + rnd() * 70;
    g.fillStyle = `rgba(${v},${v},${v - 4},0.06)`;
    g.beginPath();
    g.arc(rnd() * n, rnd() * n, r, 0, Math.PI * 2);
    g.fill();
  }
  for (let i = 0; i < 900; i++) {
    const r = 0.6 + rnd() * rnd() * 3.2;
    g.fillStyle = `rgba(40,40,38,${0.35 + rnd() * 0.4})`;
    g.beginPath();
    g.arc(rnd() * n, rnd() * n, r, 0, Math.PI * 2);
    g.fill();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

/** the orbit controls + where the camera starts and looks (once per piece) */
function Rig({ fit, autoRotate }: { fit: Fit; autoRotate: boolean }) {
  const camera = useThree((st) => st.camera);
  const ref = useRef<React.ComponentRef<typeof OrbitControls>>(null);
  useLayoutEffect(() => {
    camera.position.copy(fit.camera);
    camera.lookAt(fit.target);
    if (ref.current) {
      ref.current.target.copy(fit.target);
      ref.current.update();
    }
  }, [camera, fit]);
  const worn = fit.mode === "mannequin";
  const closeUp = worn || fit.mode === "display" || fit.mode === "king";
  return (
    <OrbitControls
      ref={ref}
      makeDefault
      enablePan={false}
      enableDamping
      dampingFactor={0.06}
      // worn pieces and earrings on their stand: zoom goes where the pointer is (into the piece you point at)
      zoomToCursor={closeUp}
      zoomSpeed={closeUp ? 1.8 : 1}
      minDistance={worn ? 0.35 : closeUp ? 0.25 : 1.0}
      maxDistance={worn ? 7 : 11}
      minPolarAngle={Math.PI * 0.12}
      maxPolarAngle={Math.PI * (worn ? 0.6 : 0.56)}
      // a worn piece is shown from the front half (the mannequin turns, the piece faces you)
      // slow turntable spin (necklaces on the neck form too); dragging still turns it by hand
      autoRotate={autoRotate}
      autoRotateSpeed={worn ? 1.2 : 0.5}
    />
  );
}

/**
 * Necklaces and earrings, worn on the SJC display mannequin: a sculpted navy head and
 * shoulders on a two-step round plinth, in soft studio light (like a jewellery campaign).
 */
function MannequinScene({
  url,
  jewel,
  focus,
  focusCam,
  autoRotate,
  children,
}: {
  url: string;
  jewel: THREE.Box3;
  focus?: THREE.Vector3;
  focusCam?: THREE.Vector3;
  autoRotate: boolean;
  children: React.ReactNode;
}) {
  const { scene } = useGLTF(url);
  const { geometries, fit } = useMemo(() => {
    scene.updateMatrixWorld(true);
    const geometries: { geometry: THREE.BufferGeometry; matrix: THREE.Matrix4 }[] = [];
    const box = new THREE.Box3();
    scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        geometries.push({ geometry: m.geometry, matrix: m.matrixWorld.clone() });
        box.expandByObject(m);
      }
    });
    const size = box.getSize(new THREE.Vector3());
    const s = 3.0 / size.y; // the whole mannequin ~3 units tall
    // origin: under the mannequin's centre, on its base (the plinth sits below y = 0)
    const base = new THREE.Vector3((box.min.x + box.max.x) / 2, box.min.y, (box.min.z + box.max.z) / 2);
    const toWorld = (p: THREE.Vector3) => p.clone().sub(base).multiplyScalar(s);
    const jc = toWorld(jewel.getCenter(new THREE.Vector3()));
    let target: THREE.Vector3, camera: THREE.Vector3;
    if (focus && focusCam) {
      target = toWorld(focus);
      camera = toWorld(focusCam);
    } else {
      // necklaces: aim at the front of the necklace (so zooming in goes to the piece, not the neck),
      // starting far enough back to show the whole bust
      const front = toWorld(
        new THREE.Vector3(jc.x / s + base.x, jewel.min.y + (jewel.max.y - jewel.min.y) * 0.64, jewel.max.z),
      );
      // spin about the neck's axis (the necklace loop's centre), at the necklace's height
      target = new THREE.Vector3(jc.x, front.y, jc.z);
      // start close: the necklace fills most of the frame (fov 32), seen straight from the front
      const hj = (jewel.max.y - jewel.min.y) * s;
      const wj = (jewel.max.x - jewel.min.x) * s;
      const dist = Math.max(hj * 1.5, wj * 1.25) / (2 * Math.tan(THREE.MathUtils.degToRad(16)));
      camera = target.clone().add(new THREE.Vector3(0.0, dist * 0.07, dist + (front.z - jc.z)));
    }
    const fit: Fit = {
      mode: "mannequin",
      scale: s,
      offset: base.clone().multiplyScalar(-1),
      bottom: 0,
      top: size.y * s,
      radius: Math.max(size.x, size.z) * 0.5 * s,
      cx: 0,
      cz: 0,
      target,
      camera,
    };
    return { geometries, fit };
  }, [scene, jewel, focus, focusCam]);

  const r = fit.radius;
  return (
    <>
      <Rig fit={fit} autoRotate={autoRotate} />
      <group scale={fit.scale}>
        <group position={fit.offset}>
          {geometries.map(({ geometry, matrix }, i) => (
            <mesh key={i} geometry={geometry} matrix={matrix} matrixAutoUpdate={false} castShadow receiveShadow>
              <meshPhysicalMaterial {...NAVY} roughness={0.58} sheen={0.45} sheenRoughness={0.55} clearcoat={0.08} clearcoatRoughness={0.6} envMapIntensity={0.35} />
            </mesh>
          ))}
          {children}
        </group>
      </group>
      {/* two-step round plinth */}
      <mesh position={[0, -0.06, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[r * 0.78, r * 0.78, 0.12, 128]} />
        <meshPhysicalMaterial {...NAVY} roughness={0.5} sheen={0.4} sheenRoughness={0.5} envMapIntensity={0.3} />
      </mesh>
      <mesh position={[0, -0.12 - 0.09, 0]} receiveShadow>
        <cylinderGeometry args={[r * 1.0, r * 1.0, 0.18, 128]} />
        <meshPhysicalMaterial {...NAVY} roughness={0.5} sheen={0.4} sheenRoughness={0.5} envMapIntensity={0.3} />
      </mesh>
      <StudioLights height={fit.top} />
    </>
  );
}

type King = { centre: THREE.Vector3; r: number };

/** the king's turned profile (radius, height), in units of the ring's inner radius; base at y = 0 */
const KING_PROFILE: [number, number][] = [
  [0, 0], [1.7, 0], [1.72, 0.04], [1.72, 0.3], [1.68, 0.37], [1.6, 0.42], [1.6, 0.47], [1.55, 0.56],
  [1.42, 0.74], [1.2, 1.04], [0.98, 1.45], [0.78, 1.95], [0.62, 2.5], [0.5, 3.0], [0.43, 3.5], [0.41, 3.82],
  // collar: a bead, then the wide lip
  [0.5, 3.95], [0.63, 4.03], [0.66, 4.1], [0.62, 4.18], [0.62, 4.24], [0.9, 4.33], [0.98, 4.42], [0.97, 4.53],
  [0.72, 4.63], [0.5, 4.72], [0.44, 4.84], [0.46, 5.0],
  // the crown flares to a domed top
  [0.56, 5.3], [0.7, 5.75], [0.82, 6.1], [0.86, 6.2], [0.81, 6.29], [0.58, 6.37], [0.36, 6.42], [0.22, 6.5],
  [0.19, 6.6], [0, 6.63],
];
const KING_TOP = 6.63;
const KING_SCALE = 0.42; // ring units -> world (the king stands ~3.2 tall)
const RING_TILT = 0.45; // rad: the ring hangs tilted, its front (the stone) raised so the stone looks up

/** the king's radius at height y (from the profile polyline) */
function kingRadius(y: number) {
  const p = KING_PROFILE;
  if (y <= 0 || y >= KING_TOP) return 0;
  for (let i = 1; i < p.length; i++) {
    if (p[i][1] >= y) {
      const [r0, y0] = p[i - 1];
      const [r1, y1] = p[i];
      return y1 === y0 ? Math.max(r0, r1) : r0 + ((r1 - r0) * (y - y0)) / (y1 - y0);
    }
  }
  return 0;
}

/**
 * Rings: hung round the waist of a glossy pearl-white chess king with a champagne-gold cross (SJC colours),
 * tilted, resting on the flare of its body; on a navy plinth in soft studio light.
 */
function KingScene({
  king,
  metals,
  autoRotate,
  children,
}: {
  king: King;
  metals: { mesh: THREE.Mesh }[];
  autoRotate: boolean;
  children: React.ReactNode;
}) {
  const { body, cross, ring } = useMemo(() => {
    const pts = new THREE.CatmullRomCurve3(
      KING_PROFILE.map(([r, y]) => new THREE.Vector3(r, y, 0)),
      false,
      "centripetal",
    )
      .getPoints(600)
      .map((v) => new THREE.Vector2(Math.max(0, v.x), v.y));
    const body = new THREE.LatheGeometry(pts, 160);

    // cross pattée: arms flaring out from the centre
    const a = 0.42, wi = 0.075, wo = 0.19;
    const sh = new THREE.Shape();
    const outline: [number, number][] = [
      [-wi, wi], [-wo, a], [wo, a], [wi, wi], [a, wo], [a, -wo],
      [wi, -wi], [wo, -a], [-wo, -a], [-wi, -wi], [-a, -wo], [-a, wo],
    ];
    outline.forEach(([x, y], i) => (i ? sh.lineTo(x, y) : sh.moveTo(x, y)));
    sh.closePath();
    const cross = new THREE.ExtrudeGeometry(sh, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.035, bevelSegments: 4 });
    cross.center();

    // the ring: band centre -> origin, inner radius -> 1, finger axis -> (tilted) vertical, head to the front
    const t = RING_TILT;
    const basis = new THREE.Matrix4().makeBasis(
      new THREE.Vector3(0, Math.cos(t), -Math.sin(t)), // finger axis
      new THREE.Vector3(0, Math.sin(t), Math.cos(t)), // up through the head -> the front, tipped upward
      new THREE.Vector3(1, 0, 0),
    );
    const local = basis
      .clone()
      .multiply(new THREE.Matrix4().makeScale(1 / king.r, 1 / king.r, 1 / king.r))
      .multiply(new THREE.Matrix4().makeTranslation(-king.centre.x, -king.centre.y, -king.centre.z));
    // drop it down the king until the metal (band, claws, galleries) rests on the body
    const pts3: THREE.Vector3[] = [];
    const v = new THREE.Vector3();
    metals.forEach(({ mesh }) => {
      const pos = mesh.geometry.attributes.position;
      const step = Math.max(1, Math.floor(pos.count / 6000));
      const m = local.clone().multiply(mesh.matrixWorld);
      for (let i = 0; i < pos.count; i += step) pts3.push(v.fromBufferAttribute(pos, i).applyMatrix4(m).clone());
    });
    const clear = (yc: number) =>
      pts3.every((p) => Math.hypot(p.x, p.z) >= kingRadius(p.y + yc) + 0.015);
    let lo = 0.6, hi = 3.0;
    for (let i = 0; i < 30; i++) {
      const mid = (lo + hi) / 2;
      if (clear(mid)) hi = mid;
      else lo = mid;
    }
    const ring = new THREE.Matrix4().makeTranslation(0, hi, 0).multiply(local);
    return { body, cross, ring };
  }, [king, metals]);
  useEffect(
    () => () => {
      body.dispose();
      cross.dispose();
    },
    [body, cross],
  );

  const top = (KING_TOP + 1.0) * KING_SCALE;
  // fixed framing (kept stable so a re-render never snaps the camera back)
  const fit = useMemo<Fit>(() => ({
    mode: "king",
    scale: KING_SCALE,
    offset: new THREE.Vector3(),
    bottom: 0,
    top,
    radius: 1.72 * KING_SCALE,
    cx: 0,
    cz: 0,
    // the canvas runs on below the fold: aim low so the whole king sits in the visible top part
    target: new THREE.Vector3(0, top * 0.3, 0),
    camera: new THREE.Vector3(0, top * 0.62, 9.6),
  }), [top]);
  // SJC colours: the king in the logo's white (a warm pearl lacquer), crowned in champagne gold
  const lacquer = (
    <meshPhysicalMaterial color="#efebe3" roughness={0.22} clearcoat={1} clearcoatRoughness={0.05} envMapIntensity={0.75} />
  );
  const champagne = (
    <meshPhysicalMaterial color="#d9ab6c" metalness={0.85} roughness={0.34} clearcoat={0.6} clearcoatRoughness={0.1} envMapIntensity={1.8} />
  );
  const r = fit.radius;
  return (
    <>
      <Rig fit={fit} autoRotate={autoRotate} />
      <group scale={KING_SCALE}>
        <mesh geometry={body} castShadow receiveShadow>
          {lacquer}
        </mesh>
        <mesh position={[0, KING_TOP - 0.06, 0]} castShadow>
          <cylinderGeometry args={[0.12, 0.15, 0.22, 48]} />
          {champagne}
        </mesh>
        <mesh geometry={cross} position={[0, KING_TOP + 0.04 + 0.42, 0]} castShadow>
          {champagne}
        </mesh>
        <group matrix={ring} matrixAutoUpdate={false}>
          {children}
        </group>
      </group>
      {/* two-step round navy plinth */}
      <mesh position={[0, -0.06, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[r * 1.5, r * 1.5, 0.12, 128]} />
        <meshPhysicalMaterial {...NAVY} roughness={0.5} sheen={0.4} sheenRoughness={0.5} envMapIntensity={0.3} />
      </mesh>
      <mesh position={[0, -0.12 - 0.09, 0]} receiveShadow>
        <cylinderGeometry args={[r * 1.9, r * 1.9, 0.18, 128]} />
        <meshPhysicalMaterial {...NAVY} roughness={0.5} sheen={0.4} sheenRoughness={0.5} envMapIntensity={0.3} />
      </mesh>
      <StudioLights height={top} />
    </>
  );
}

/** soft key from the front left, a cool fill and a rim behind (shadows from the key) */
function StudioLights({ height, bottom = -0.6 }: { height: number; bottom?: number }) {
  return (
    <>
      <hemisphereLight args={["#c9d6ff", "#0a1430", 0.22]} />
      <directionalLight
        position={[-2.6, height + 1.6, 3.2]}
        intensity={1.8}
        color="#f4f1ff"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-2.4}
        shadow-camera-right={2.4}
        shadow-camera-top={height + 0.6}
        shadow-camera-bottom={bottom}
        shadow-camera-near={0.1}
        shadow-camera-far={14}
        shadow-bias={-0.0003}
        shadow-normalBias={0.03}
        shadow-radius={6}
      />
      <directionalLight position={[3.0, height * 0.6, 2.0]} intensity={0.55} color="#9fb4ff" />
      <directionalLight position={[0.5, height + 1.0, -3.5]} intensity={1.1} color="#b9c8ff" />
    </>
  );
}

/** pedestal / plinth under the display + an overhead lamp throwing a soft beam of light onto it */
function Spotlit({ fit, quality }: { fit: Fit; quality: "high" | "low" }) {
  const pedestal = fit.mode === "pedestal";
  const r = pedestal ? fit.radius * 1.22 : Math.max(0.9, fit.radius * 1.12);
  const plinthH = pedestal ? r * 3.2 : r * 0.32;
  const lampY = fit.top + (pedestal ? 0.6 : 0.45);
  const beamH = lampY - fit.bottom;
  const light = useRef<THREE.SpotLight>(null);
  const housing = useRef<THREE.MeshStandardMaterial>(null);
  const glow = useRef<THREE.MeshBasicMaterial>(null);
  const beamMesh = useRef<THREE.Mesh>(null);
  const target = useMemo(() => new THREE.Object3D(), []);
  useLayoutEffect(() => {
    target.position.set(fit.cx, fit.bottom, fit.cz);
    target.updateMatrixWorld();
    if (light.current) light.current.target = target;
  }, [fit, target]);
  const beam = useMemo(
    () =>
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        side: THREE.DoubleSide,
        uniforms: { color: { value: new THREE.Color("#a9bcff") }, opacity: { value: 0.34 } },
        vertexShader: /* glsl */ `
          varying float vY; varying vec3 vN; varying vec3 vV;
          void main() {
            vY = uv.y;
            vec4 mv = modelViewMatrix * vec4(position, 1.0);
            vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz);
            gl_Position = projectionMatrix * mv;
          }`,
        fragmentShader: /* glsl */ `
          uniform vec3 color; uniform float opacity;
          varying float vY; varying vec3 vN; varying vec3 vV;
          void main() {
            float edge = pow(abs(dot(vN, vV)), 2.0);          // soft edges of the beam
            float a = opacity * edge * mix(0.25, 1.0, vY);   // brighter near the lamp
            gl_FragColor = vec4(color * a, a);
          }`,
      }),
    [],
  );
  useEffect(() => () => beam.dispose(), [beam]);
  // seen from above, the lamp would hide the piece: fade lamp, glow and beam out as the camera rises to it
  useFrame(({ camera }) => {
    const f = THREE.MathUtils.clamp((lampY + 0.35 - camera.position.y) / 0.9, 0, 1);
    if (housing.current) {
      housing.current.opacity = f;
      housing.current.visible = f > 0.01;
    }
    if (glow.current) {
      glow.current.opacity = f;
      glow.current.visible = f > 0.01;
    }
    const bm = beamMesh.current?.material as THREE.ShaderMaterial | undefined;
    if (bm) bm.uniforms.opacity.value = 0.34 * f;
  });
  return (
    <group position={[fit.cx, 0, fit.cz]}>
      {/* plinth */}
      <mesh position={[0, fit.bottom - plinthH / 2, 0]} receiveShadow>
        <cylinderGeometry args={[r, r, plinthH, 128]} />
        {pedestal ? (
          <meshPhysicalMaterial {...NAVY} roughness={0.55} sheen={0.45} sheenRoughness={0.5} clearcoat={0.1} clearcoatRoughness={0.5} envMapIntensity={0.3} />
        ) : (
          <meshPhysicalMaterial {...VELVET} roughness={0.95} sheen={0.85} sheenRoughness={0.45} envMapIntensity={0.12} />
        )}
      </mesh>
      {/* lamp housing with a glowing underside */}
      <mesh position={[0, lampY + 0.2, 0]}>
        <cylinderGeometry args={[r * 0.8, r * 0.8, 0.4, 96]} />
        <meshStandardMaterial ref={housing} color="#060d22" roughness={0.6} transparent />
      </mesh>
      <mesh position={[0, lampY - 0.001, 0]} rotation={[Math.PI / 2, 0, 0]}>
        <circleGeometry args={[r * 0.74, 96]} />
        <meshBasicMaterial ref={glow} color="#dfe6ff" toneMapped={false} transparent />
      </mesh>
      {/* the beam */}
      <mesh position={[0, fit.bottom + beamH / 2, 0]} ref={beamMesh} material={beam}>
        <cylinderGeometry args={[r * 0.74, r * 1.02, beamH, 96, 1, true]} />
      </mesh>
      <spotLight
        ref={light}
        position={[0, lampY, 0]}
        angle={0.55}
        penumbra={0.9}
        intensity={beamH * beamH * 6}
        decay={2}
        color="#dfe6ff"
        castShadow
        shadow-mapSize-width={quality === "high" ? 2048 : 1024}
        shadow-mapSize-height={quality === "high" ? 2048 : 1024}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
      />
      <primitive object={target} />
    </group>
  );
}

function Stones({
  geometry,
  matrices,
  envMap,
  quality,
  gem,
}: {
  geometry: THREE.BufferGeometry;
  matrices: THREE.Matrix4[];
  gem?: string;
  envMap: THREE.Texture;
  quality: "high" | "low";
}) {
  const ref = useRef<THREE.InstancedMesh>(null);
  const material = useMemo(() => createDiamondMaterial({ geometry, envMap, quality, envIntensity: 1, gem }), [geometry, envMap, quality, gem]);
  useEffect(() => () => material.dispose(), [material]);
  useLayoutEffect(() => {
    const im = ref.current;
    if (!im) return;
    matrices.forEach((mx, i) => im.setMatrixAt(i, mx));
    im.instanceMatrix.needsUpdate = true;
    im.computeBoundingSphere();
  }, [matrices]);
  return <instancedMesh ref={ref} args={[geometry, material, matrices.length]} frustumCulled={false} castShadow />;
}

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

export default function PieceViewer({ url, metal = "white", autoRotate = true }: { url: string; metal?: PieceMetal; autoRotate?: boolean }) {
  const quality = useRenderQuality();
  return (
    <div className="relative h-full w-full bg-[radial-gradient(ellipse_at_50%_35%,#14295c_0%,#081430_55%,#030817_100%)]">
      <Canvas
        shadows="soft"
        dpr={quality === "high" ? [1, 2] : [1, 1.5]}
        camera={{ position: [0, 0.7, 5.6], fov: 32 }}
        gl={{ antialias: true, powerPreference: "high-performance", alpha: true }}
      >
        <Suspense fallback={null}>
          <Environment files={ENV_URL} environmentIntensity={0.85} />
          <Piece url={url} metal={metal} quality={quality} autoRotate={autoRotate} />
        </Suspense>

      </Canvas>
      <Loader />
    </div>
  );
}
