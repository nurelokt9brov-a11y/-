import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";

type V3 = [number, number, number];

// ---------- waves (shared by the GPU ocean and CPU bobbing) ----------
// [dirAngle, wavelength, amplitude, steepness]
const WAVES: [number, number, number, number][] = [
  [0.3, 34, 0.55, 0.5],
  [-0.5, 21, 0.38, 0.55],
  [1.1, 13, 0.22, 0.6],
  [2.3, 8.5, 0.13, 0.6],
  [-1.6, 5.6, 0.08, 0.6],
  [0.8, 3.7, 0.05, 0.5],
];
const G = 9.8;
export const waveH = (x: number, z: number, t: number, amp = 1) => {
  let y = 0;
  for (const [a, L, A] of WAVES) {
    const k = (2 * Math.PI) / L;
    const w = Math.sqrt(G * k);
    y += A * amp * Math.sin(k * (Math.cos(a) * x + Math.sin(a) * z) - w * t);
  }
  return y;
};
// pitch/roll for a hull of length L, beam B, heading `rot`
export const bob = (p: V3, t: number, amp = 1, L = 10, B = 3, rot = 0): { y: number; rx: number; rz: number } => {
  const c = Math.cos(rot), s = Math.sin(rot);
  const f = (dx: number, dz: number) => waveH(p[0] + dx * c + dz * s, p[2] - dx * s + dz * c, t, amp);
  const y = (f(0, 0) + f(L / 2, 0) + f(-L / 2, 0) + f(0, B / 2) + f(0, -B / 2)) / 5;
  const pitch = Math.atan2(f(L / 2, 0) - f(-L / 2, 0), L) * 0.8;
  const roll = Math.atan2(f(0, B / 2) - f(0, -B / 2), B) * 0.7;
  return { y, rx: roll, rz: pitch };
};

const WAVE_GLSL = `
  const int NW = ${WAVES.length};
  uniform vec4 uW[NW];
  uniform float uAmp;
  uniform float uTime;
  void gerstner(vec2 xz, out vec3 P, out vec3 N, out float h){
    P = vec3(xz.x, 0.0, xz.y);
    vec3 n = vec3(0.0, 1.0, 0.0);
    h = 0.0;
    for (int i = 0; i < NW; i++){
      vec2 D = vec2(cos(uW[i].x), sin(uW[i].x));
      float k = 6.2831853 / uW[i].y;
      float A = uW[i].z * uAmp;
      float Q = uW[i].w / (k * A * float(NW) + 1e-4);
      Q = min(Q, 1.0 / (k * A * float(NW) + 1e-4));
      float w = sqrt(9.8 * k);
      float f = k * dot(D, xz) - w * uTime;
      float cf = cos(f), sf = sin(f);
      P.x += Q * A * D.x * cf;
      P.z += Q * A * D.y * cf;
      P.y += A * sf;
      n.x -= D.x * k * A * cf;
      n.z -= D.y * k * A * cf;
      n.y -= Q * k * A * sf;
      h += A * sf;
    }
    N = normalize(n);
  }
`;

export type SeaLook = {
  deep: string;
  shallow: string;
  horizon: string;
  zenith: string;
  sun: V3;
  sunColor: string;
  fog: string;
  fogNear: number;
  fogFar: number;
  foam?: number;
};
export const SEA: Record<string, SeaLook> = {
  storm: { deep: "#05131a", shallow: "#1b4c56", horizon: "#3e5a64", zenith: "#1b2c36", sun: [0.2, 0.25, -1], sunColor: "#9fd0e0", fog: "#33505a", fogNear: 60, fogFar: 900, foam: 1 },
  fog: { deep: "#0d2229", shallow: "#3a6a70", horizon: "#a9b8b6", zenith: "#7d8f92", sun: [0.4, 0.35, -1], sunColor: "#e6eee8", fog: "#a3b2b0", fogNear: 8, fogFar: 260, foam: 0.5 },
  day: { deep: "#08324a", shallow: "#2c8a9a", horizon: "#cfe2ee", zenith: "#5d93c4", sun: [0.5, 0.45, -1], sunColor: "#fff1d0", fog: "#b8cfe0", fogNear: 120, fogFar: 2500, foam: 0.5 },
  dusk: { deep: "#0a1a2c", shallow: "#2a4c6a", horizon: "#8a6a6a", zenith: "#2c3050", sun: [0.3, 0.08, -1], sunColor: "#ffb070", fog: "#5a5060", fogNear: 100, fogFar: 1600, foam: 0.6 },
  night: { deep: "#020810", shallow: "#0f2a3c", horizon: "#203448", zenith: "#050a14", sun: [-0.3, 0.4, -1], sunColor: "#9db8e0", fog: "#0e1a26", fogNear: 60, fogFar: 900, foam: 0.4 },
};

// Gerstner ocean on a grid that is dense near the centre and stretches to the horizon
export const Ocean: React.FC<{ t: number; look?: SeaLook; amp?: number; center?: [number, number]; flash?: number; R?: number }> = ({ t, look = SEA.storm, amp = 1, center = [0, 0], flash = 0, R = 3000 }) => {
  const geo = useMemo(() => new THREE.PlaneGeometry(2, 2, 480, 480), []);
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.DoubleSide,
        uniforms: {
          uW: { value: WAVES.map(([a, L, A, Q]) => new THREE.Vector4(a, L, A, Q)) },
          uAmp: { value: 1 },
          uTime: { value: 0 },
          uR: { value: R },
          uCenter: { value: new THREE.Vector2() },
          uDeep: { value: new THREE.Color() },
          uShallow: { value: new THREE.Color() },
          uHorizon: { value: new THREE.Color() },
          uZenith: { value: new THREE.Color() },
          uSun: { value: new THREE.Vector3() },
          uSunCol: { value: new THREE.Color() },
          uFog: { value: new THREE.Color() },
          uFogNF: { value: new THREE.Vector2() },
          uFoam: { value: 1 },
          uFlash: { value: 0 },
        },
        vertexShader: `
          ${WAVE_GLSL}
          uniform float uR;
          uniform vec2 uCenter;
          varying vec3 vW; varying vec3 vN; varying float vH; varying vec2 vXZ;
          void main(){
            vec2 u = position.xy;
            vec2 xz = sign(u) * pow(abs(u), vec2(2.4)) * uR + uCenter;
            vec3 P; vec3 N; float h;
            gerstner(xz, P, N, h);
            vW = P; vN = N; vH = h; vXZ = xz;
            gl_Position = projectionMatrix * viewMatrix * vec4(P, 1.0);
          }`,
        fragmentShader: `
          uniform vec3 uDeep, uShallow, uHorizon, uZenith, uSunCol, uFog, uSun;
          uniform vec2 uFogNF; uniform float uFoam, uFlash, uTime, uAmp;
          varying vec3 vW; varying vec3 vN; varying float vH; varying vec2 vXZ;
          float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
          float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
            return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
          void main(){
            vec3 V = normalize(cameraPosition - vW);
            float dist = length(cameraPosition - vW);
            // small ripples fade out with distance
            float det = 1.0 - smoothstep(20.0, 160.0, dist);
            vec2 q = vXZ * 1.7 + vec2(uTime * 0.6, uTime * 0.3);
            vec3 N = normalize(vN + det * 0.22 * vec3(noise(q) - 0.5, 0.0, noise(q + 17.3) - 0.5));
            float fres = 0.02 + 0.98 * pow(1.0 - max(dot(N, V), 0.0), 5.0);
            vec3 R = reflect(-V, N);
            vec3 sky = mix(uHorizon, uZenith, smoothstep(0.0, 0.5, R.y));
            sky += vec3(0.7, 0.85, 1.0) * uFlash;
            float crest = clamp(vH / (1.2 * uAmp + 1e-3) * 0.5 + 0.5, 0.0, 1.0);
            vec3 body = mix(uDeep, uShallow, pow(crest, 1.6) * 0.9);
            vec3 L = normalize(uSun);
            body += uShallow * 0.25 * max(dot(N, L), 0.0);
            vec3 col = mix(body, sky, fres);
            col += uSunCol * pow(max(dot(R, L), 0.0), 220.0) * 2.2;
            col += uSunCol * pow(max(dot(R, L), 0.0), 12.0) * 0.08;
            float fn = noise(vXZ * 0.9 + uTime * 0.2) * 0.6 + noise(vXZ * 3.1 - uTime * 0.3) * 0.4;
            float foam = smoothstep(0.66, 0.92, crest + (fn - 0.5) * 0.5) * uFoam;
            foam *= 0.4 + 0.6 * det;
            col = mix(col, vec3(0.86, 0.92, 0.94) * (0.7 + 0.5 * uFlash), foam * 0.85);
            float fogF = smoothstep(uFogNF.x, uFogNF.y, dist);
            col = mix(col, uFog + vec3(0.5, 0.6, 0.7) * uFlash * 0.3, fogF);
            gl_FragColor = vec4(col, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      }),
    [],
  );
  const u = mat.uniforms;
  u.uTime.value = t;
  u.uAmp.value = amp;
  u.uR.value = R;
  u.uCenter.value.set(center[0], center[1]);
  u.uDeep.value.set(look.deep);
  u.uShallow.value.set(look.shallow);
  u.uHorizon.value.set(look.horizon);
  u.uZenith.value.set(look.zenith);
  u.uSun.value.set(...look.sun).normalize();
  u.uSunCol.value.set(look.sunColor);
  u.uFog.value.set(look.fog);
  u.uFogNF.value.set(look.fogNear, look.fogFar);
  u.uFoam.value = look.foam ?? 1;
  u.uFlash.value = flash;
  return <mesh geometry={geo} material={mat} frustumCulled={false} />;
};

// Storm dome: layered fbm clouds, optional glowing vortex (the hero image)
export const StormSky: React.FC<{ t: number; vortex?: number; vdir?: V3; flash?: number; tint?: string; dark?: number; horizon?: string }> = ({ t, vortex = 0, vdir = [0, 0.32, -1], flash = 0, tint = "#9fd8e6", dark = 1, horizon = "#3e5a64" }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        side: THREE.BackSide,
        depthWrite: false,
        fog: false,
        uniforms: { uT: { value: 0 }, uV: { value: 0 }, uDir: { value: new THREE.Vector3() }, uFlash: { value: 0 }, uTint: { value: new THREE.Color() }, uDark: { value: 1 }, uHor: { value: new THREE.Color() } },
        vertexShader: "varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_Position = p.xyww; }",
        fragmentShader: `
          varying vec3 vD; uniform float uT, uV, uFlash, uDark; uniform vec3 uDir, uTint, uHor;
          float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
          float noise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
            return mix(mix(hash(i), hash(i+vec2(1,0)), f.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), f.x), f.y); }
          float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 6; i++){ s += a * noise(p); p = p * 2.03 + 11.7; a *= 0.5; } return s; }
          void main(){
            vec3 d = normalize(vD);
            float h = d.y;
            vec2 uv = d.xz / (0.18 + max(h, 0.0)) * 0.9;
            vec3 D = normalize(uDir);
            // swirl around the vortex direction
            vec3 ax1 = normalize(cross(D, vec3(0.0, 1.0, 0.0)));
            vec3 ax2 = cross(ax1, D);
            vec2 vp = vec2(dot(d, ax1), dot(d, ax2));
            float r = length(vp);
            float ang = atan(vp.y, vp.x);
            float inV = step(0.0, dot(d, D));
            float sw = uV * inV * smoothstep(0.3, 0.03, r);
            float a2 = ang + sw * 0.3 / (r + 0.05) + uT * 0.3 * sw;
            vec2 vuv = vec2(cos(a2), sin(a2)) * (r * 9.0 + 0.5);
            uv = mix(uv, vuv, sw);
            float c = fbm(uv * 1.3 + vec2(uT * 0.03, 0.0));
            float c2 = fbm(uv * 3.1 - vec2(uT * 0.05, uT * 0.02));
            float cl = smoothstep(0.32, 0.78, c * 0.75 + c2 * 0.35);
            vec3 dark = vec3(0.035, 0.06, 0.08) * uDark;
            vec3 lit = uTint * 0.32 * uDark;
            vec3 col = mix(dark, lit, cl * (0.35 + 0.65 * smoothstep(-0.05, 0.5, 1.0 - h)));
            col = mix(col, uHor, smoothstep(0.2, -0.02, h) * 0.8);
            // vortex rings and glowing eye
            float ring = 0.5 + 0.5 * sin(r * 90.0 - ang * 2.0 + c * 6.0 - uT * 1.5);
            float vband = sw * smoothstep(0.035, 0.14, r) * (0.3 + 0.7 * ring) * (0.4 + 0.6 * cl);
            col = mix(col, uTint * (0.45 + 0.75 * ring * cl), clamp(vband, 0.0, 1.0) * 0.85);
            float eye = uV * inV * smoothstep(0.075, 0.02, r);
            col = mix(col, vec3(0.85, 0.97, 1.0) * 1.6, eye);
            col += uTint * uV * inV * exp(-r * 22.0) * 0.9;
            col += vec3(0.6, 0.75, 0.9) * uFlash * (0.3 + 0.7 * cl);
            gl_FragColor = vec4(col, 1.0);
            #include <tonemapping_fragment>
            #include <colorspace_fragment>
          }`,
      }),
    [],
  );
  const u = mat.uniforms;
  u.uT.value = t;
  u.uV.value = vortex;
  u.uDir.value.set(...vdir);
  u.uFlash.value = flash;
  u.uTint.value.set(tint);
  u.uDark.value = dark;
  u.uHor.value.set(horizon);
  return (
    <mesh material={mat} frustumCulled={false} renderOrder={-1}>
      <sphereGeometry args={[3000, 64, 32]} />
    </mesh>
  );
};

// Jagged lightning bolt from the clouds, visible for a few frames
export const Bolt: React.FC<{ from: V3; to: V3; seed: number; on: number; width?: number }> = ({ from, to, seed, on, width = 1.2 }) => {
  const geo = useMemo(() => {
    let s = seed * 9301 + 49297;
    const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280) - 0.5;
    const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to);
    const pts: THREE.Vector3[] = [];
    const n = 22;
    const len = a.distanceTo(b);
    for (let i = 0; i <= n; i++) {
      const p = a.clone().lerp(b, i / n);
      if (i > 0 && i < n) p.add(new THREE.Vector3(rnd() * len * 0.08, rnd() * len * 0.02, rnd() * len * 0.05));
      pts.push(p);
    }
    const curve = new THREE.CatmullRomCurve3(pts, false, "catmullrom", 0.1);
    return new THREE.TubeGeometry(curve, 120, width, 5, false);
  }, [seed, ...from, ...to, width]);
  if (on <= 0.01) return null;
  return (
    <mesh geometry={geo}>
      <meshBasicMaterial color={new THREE.Color(0.8 * on * 4, 0.92 * on * 4, 1.0 * on * 4)} toneMapped={false} fog={false} />
    </mesh>
  );
};

// lightning envelope: list of strike frames -> brightness 0..1
export const strikes = (f: number, at: number[]) => Math.max(0, ...at.map((s) => (f >= s && f < s + 9 ? [1, 0.3, 0.9, 0.6, 0.2, 0.5, 0.15, 0.05, 0][f - s] : 0)));

// far camera plane for ocean horizons
export const Far: React.FC<{ far?: number }> = ({ far = 6000 }) => {
  const { camera } = useThree();
  const pc = camera as THREE.PerspectiveCamera;
  if (pc.far !== far) {
    pc.far = far;
    pc.near = 0.1;
    pc.updateProjectionMatrix();
  }
  return null;
};
