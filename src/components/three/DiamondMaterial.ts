import * as THREE from "three";

/**
 * Physically based real-time diamond for CONVEX cut stones (brilliants, pears,
 * marquises, emeralds...). The stone's facets are passed as planes, so a ray can be
 * traced through the stone exactly: refraction on entry, total internal reflection
 * inside, Fresnel-weighted exits, and dispersion ("fire") by tracing red, green and
 * blue separately with diamond's real refractive indices.
 *
 * Works on a Mesh or an InstancedMesh whose geometry is the stone in its own local
 * space (the planes are computed from that geometry).
 */

const MAX_PLANES = 160;

/** Facet planes (outward normal, offset) of a convex mesh, coplanar triangles merged. */
export function facetPlanes(geometry: THREE.BufferGeometry): THREE.Vector4[] {
  const g = geometry.index ? geometry.toNonIndexed() : geometry;
  const pos = g.getAttribute("position");
  const planes: THREE.Vector4[] = [];
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const centroid = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) centroid.add(a.fromBufferAttribute(pos, i));
  centroid.divideScalar(pos.count);
  for (let i = 0; i < pos.count; i += 3) {
    a.fromBufferAttribute(pos, i);
    b.fromBufferAttribute(pos, i + 1);
    c.fromBufferAttribute(pos, i + 2);
    const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a));
    if (n.lengthSq() < 1e-14) continue;
    n.normalize();
    if (n.dot(new THREE.Vector3().subVectors(a, centroid)) < 0) n.negate(); // outward
    const w = n.dot(a) - n.dot(centroid);
    const dup = planes.some((p) => Math.abs(p.x - n.x) + Math.abs(p.y - n.y) + Math.abs(p.z - n.z) < 1e-3 && Math.abs(p.w - w) < 1e-4);
    if (!dup) planes.push(new THREE.Vector4(n.x, n.y, n.z, w));
  }
  // planes are relative to the centroid; shift back to mesh space
  return planes.slice(0, MAX_PLANES).map((p) => new THREE.Vector4(p.x, p.y, p.z, p.w + p.x * centroid.x + p.y * centroid.y + p.z * centroid.z));
}

const vertex = /* glsl */ `
  varying vec3 vPos;      // stone-local position on the surface
  varying vec3 vNrm;      // stone-local facet normal
  varying vec3 vCam;      // camera position in stone-local space
  varying mat3 vToWorld;  // stone-local -> world directions
  void main() {
    mat4 m = modelMatrix;
    #ifdef USE_INSTANCING
      m = modelMatrix * instanceMatrix;
    #endif
    vPos = position;
    vNrm = normal;
    vCam = (inverse(m) * vec4(cameraPosition, 1.0)).xyz;
    vToWorld = mat3(m);
    gl_Position = projectionMatrix * viewMatrix * m * vec4(position, 1.0);
  }
`;

const fragment = /* glsl */ `
  #define PI 3.141592653589793
  uniform sampler2D envMap;
  uniform vec4 planes[${MAX_PLANES}];
  uniform int planeCount;
  uniform vec3 iors;          // r, g, b refractive indices
  uniform float envIntensity;
  uniform float envRotation;
  uniform vec3 tint;          // body colour of a coloured gem (white for diamond)
  varying vec3 vPos;
  varying vec3 vNrm;
  varying vec3 vCam;
  varying mat3 vToWorld;

  vec3 env(vec3 localDir) {
    vec3 d = normalize(vToWorld * localDir);
    float c = cos(envRotation), s = sin(envRotation);
    d = vec3(c * d.x - s * d.z, d.y, s * d.x + c * d.z);
    vec2 uv = vec2(atan(d.z, d.x) * (0.5 / PI) + 0.5, asin(clamp(d.y, -1.0, 1.0)) / PI + 0.5);
    return texture2D(envMap, uv).rgb * envIntensity;
  }

  // unpolarised dielectric Fresnel reflectance
  float fresnel(float cosi, float n1, float n2) {
    float sint = n1 / n2 * sqrt(max(0.0, 1.0 - cosi * cosi));
    if (sint >= 1.0) return 1.0;
    float cost = sqrt(max(0.0, 1.0 - sint * sint));
    float rs = (n1 * cosi - n2 * cost) / (n1 * cosi + n2 * cost);
    float rp = (n2 * cosi - n1 * cost) / (n2 * cosi + n1 * cost);
    return 0.5 * (rs * rs + rp * rp);
  }

  // trace one wavelength through the stone; returns that channel's radiance
  float traceChannel(vec3 p, vec3 dir, float ior, int ch) {
    float result = 0.0;
    float through = 1.0;
    for (int b = 0; b < BOUNCES; b++) {
      // exit point: nearest facet plane the ray is heading out of (convex stone)
      float tMin = 1e9;
      vec3 nOut = vec3(0.0);
      for (int i = 0; i < ${MAX_PLANES}; i++) {
        if (i >= planeCount) break;
        vec4 pl = planes[i];
        float dn = dot(dir, pl.xyz);
        if (dn > 1e-5) {
          float t = (pl.w - dot(p, pl.xyz)) / dn;
          if (t > 1e-5 && t < tMin) { tMin = t; nOut = pl.xyz; }
        }
      }
      if (tMin > 1e8) break;
      p += dir * tMin;
      float cosi = dot(dir, nOut);
      float F = fresnel(cosi, ior, 1.0);
      if (F < 1.0) {
        vec3 outDir = refract(dir, -nOut, ior);
        result += through * (1.0 - F) * env(outDir)[ch];
      }
      through *= F;
      dir = reflect(dir, -nOut);
      if (through < 0.01) break;
    }
    return result + through * env(dir)[ch] * 0.25;
  }

  void main() {
    // TRUE flat facet normal (from the surface itself): interpolated vertex normals
    // would bend every pixel of a facet differently and smear it into streaks
    vec3 n = normalize(cross(dFdx(vPos), dFdy(vPos)));
    if (dot(n, vNrm) < 0.0) n = -n;
    vec3 v = normalize(vPos - vCam);
    if (dot(v, n) > 0.0) n = -n;
    float cosi = -dot(v, n);
    // surface reflection (same for all wavelengths, ~17% at normal incidence)
    float Fr = fresnel(cosi, 1.0, iors.g);
    vec3 col = Fr * env(reflect(v, n));
    // light that enters: one ray per colour channel -> dispersion / fire
    #ifdef DISPERSION
      col.r += (1.0 - Fr) * traceChannel(vPos, refract(v, n, 1.0 / iors.r), iors.r, 0);
      col.g += (1.0 - Fr) * traceChannel(vPos, refract(v, n, 1.0 / iors.g), iors.g, 1);
      col.b += (1.0 - Fr) * traceChannel(vPos, refract(v, n, 1.0 / iors.b), iors.b, 2);
    #else
      vec3 d = refract(v, n, 1.0 / iors.g);
      col += (1.0 - Fr) * vec3(traceChannel(vPos, d, iors.g, 0), traceChannel(vPos, d, iors.g, 1), traceChannel(vPos, d, iors.g, 2));
    #endif
    // body colour: light that travelled through the stone is filtered, the surface glint is not
    vec3 surf = Fr * env(reflect(v, n));
    col = surf + (col - surf) * tint;
    gl_FragColor = vec4(col, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }
`;

/** coloured gems: refractive index + transmitted body colour (linear) */
const GEMS: Record<string, { ior: number; tint: string; gain?: number }> = {
  emerald: { ior: 1.58, tint: "#0f8a3c" },
  sapphire: { ior: 1.77, tint: "#1d3fae" },
  ruby: { ior: 1.77, tint: "#b0102a" },
  // rainbow sapphires
  pink: { ior: 1.77, tint: "#d8407a" },
  orange: { ior: 1.77, tint: "#e8661a" },
  yellow: { ior: 1.77, tint: "#e8b81a" },
  green: { ior: 1.77, tint: "#2aa040" },
  teal: { ior: 1.77, tint: "#14a0a0" },
  violet: { ior: 1.77, tint: "#6a2ab8" },
  black: { ior: 2.42, tint: "#1a1a1e" },
  // third shoot: a pale mint emerald, a soft pink (padparadscha-like) sapphire
  mint: { ior: 1.58, tint: "#3cc49a" },
  // the pink crossover cocktail ring: a light peachy pink (matched to its photos)
  blush: { ior: 1.77, tint: "#ffc2b8", gain: 1.55 },
  // a soft light rose-pink with a peach cast (the classic pink emerald-cut pendant)
  rosepink: { ior: 1.77, tint: "#ff9cc0", gain: 1.35 }, // pale stones pass more light: a little brighter
};

export function createDiamondMaterial(opts: {
  geometry: THREE.BufferGeometry;
  envMap: THREE.Texture;
  quality: "high" | "low";
  envIntensity?: number;
  /** coloured gem name (from the GLB node name Gem_<name>_###); undefined = diamond */
  gem?: string;
}) {
  const g = opts.gem ? GEMS[opts.gem] ?? GEMS.emerald : undefined;
  const planes = facetPlanes(opts.geometry);
  const padded = [...planes];
  while (padded.length < MAX_PLANES) padded.push(new THREE.Vector4(0, 0, 0, 1e6));
  const high = opts.quality === "high";
  return new THREE.ShaderMaterial({
    vertexShader: vertex,
    fragmentShader: fragment,
    defines: { BOUNCES: high ? 6 : 4, ...(high ? { DISPERSION: "" } : {}) },
    uniforms: {
      envMap: { value: opts.envMap },
      planes: { value: padded },
      planeCount: { value: planes.length },
      // diamond: n_C (656nm) 2.410, n_D (589nm) 2.417, n_F (486nm) 2.435 - widened slightly for visible fire
      iors: { value: g ? new THREE.Vector3(g.ior - 0.004, g.ior, g.ior + 0.006) : new THREE.Vector3(2.404, 2.418, 2.452) },
      tint: { value: new THREE.Color(g ? g.tint : "#ffffff") },
      envIntensity: { value: (opts.envIntensity ?? 1) * (g?.gain ?? 1) },
      envRotation: { value: 0 },
    },
    toneMapped: true,
  });
}
