// Ep6 "What If You Were 100x Stronger… for 60 Seconds?" — cast sheet.
// Self-contained: own toon materials, own ink outlines, own characters, own scene.
import React, { useMemo, useState } from "react";
import { AbsoluteFill, Composition, delayRender, continueRender, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, N8AO, Vignette } from "@react-three/postprocessing";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";

// ---------- materials ----------
const INK = "#17131c";
const ramp = (() => {
  const d = new Uint8Array([190, 220, 242, 255]);
  const t = new THREE.DataTexture(d, 4, 1, THREE.RedFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
})();
const _mats = new Map<string, THREE.Material>();
const toon = (c: string) => { const k = "t" + c; if (!_mats.has(k)) _mats.set(k, new THREE.MeshToonMaterial({ color: c, gradientMap: ramp, side: THREE.DoubleSide })); return _mats.get(k)!; };
const flat = (c: string, o: Partial<THREE.MeshBasicMaterialParameters> = {}) => { const k = "f" + c + JSON.stringify(o); if (!_mats.has(k)) _mats.set(k, new THREE.MeshBasicMaterial({ color: c, side: THREE.DoubleSide, ...o })); return _mats.get(k)!; };
const hull = (w: number) => {
  const m = new THREE.MeshBasicMaterial({ color: INK, side: THREE.BackSide });
  m.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace("#include <project_vertex>", `
      vec4 mvPosition = modelViewMatrix * vec4(transformed, 1.0);
      vec3 nv = normalize(normalMatrix * normal);
      mvPosition.xyz += nv * ${w.toFixed(5)} * (-mvPosition.z);
      gl_Position = projectionMatrix * mvPosition;`);
  };
  m.customProgramCacheKey = () => "hull" + w; return m;
};
const HULL = { s: hull(0.0022), m: hull(0.0032), l: hull(0.0044) };
type V3 = [number, number, number];
// mesh + ink outline
const P: React.FC<{ g: THREE.BufferGeometry; c: string; p?: V3; r?: V3; s?: V3 | number; w?: "s" | "m" | "l" | null }> = ({ g, c, p, r, s, w = "s" }) => (
  <group position={p} rotation={r} scale={s as any}>
    <mesh geometry={g} material={toon(c)} castShadow receiveShadow />
    {w && <mesh geometry={g} material={HULL[w]} />}
  </group>
);

// ---------- shared geometry ----------
const HR = 0.36; // head radius
const G = {
  head: new THREE.SphereGeometry(HR, 48, 36),
  sph: new THREE.SphereGeometry(1, 32, 24),
  box: new THREE.BoxGeometry(1, 1, 1),
  plane: new THREE.PlaneGeometry(1, 1),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 32),
  cone: new THREE.ConeGeometry(1, 1, 16),
  cap: (r: number, l: number) => new THREE.CapsuleGeometry(r, l, 8, 16),
  torus: (r: number, t: number, arc = Math.PI * 2) => new THREE.TorusGeometry(r, t, 10, 40, arc),
  circle: (r: number) => new THREE.CircleGeometry(r, 32),
  lathe: (pr: [number, number][]) => new THREE.LatheGeometry(pr.map(([r, y]) => new THREE.Vector2(r, y)), 40),
  hairCap: (a0: number, a1: number, t1: number) => new THREE.SphereGeometry(HR + 0.025, 40, 24, a0, a1, 0, t1),
};
const GEO = {
  shirt: G.lathe([[0, 0.6], [0.2, 0.61], [0.22, 0.72], [0.235, 0.86], [0.25, 0.98], [0.24, 1.08], [0.18, 1.15], [0.09, 1.19], [0, 1.2]]),
  shirtBig: G.lathe([[0, 0.6], [0.24, 0.61], [0.28, 0.72], [0.3, 0.86], [0.28, 0.98], [0.25, 1.08], [0.18, 1.15], [0.09, 1.19], [0, 1.2]]),
  // V-shaped bare torso for the 100x mode: narrow waist, wide chest
  chest: G.lathe([[0, 0.6], [0.17, 0.61], [0.175, 0.72], [0.2, 0.86], [0.26, 0.99], [0.275, 1.07], [0.2, 1.15], [0.09, 1.19], [0, 1.2]]),
  waist: G.cyl,
  skirt: new THREE.CylinderGeometry(0.2, 0.36, 0.36, 40, 2, true),
  thigh: G.cap(0.075, 0.16), shin: G.cap(0.064, 0.2), shoe: G.cap(0.06, 0.13),
  upper: G.cap(0.07, 0.16), fore: G.cap(0.062, 0.16), hand: new THREE.SphereGeometry(0.072, 18, 14),
  bicep: new THREE.SphereGeometry(1, 24, 18), ab: new THREE.SphereGeometry(1, 20, 14),
  hood: G.torus(0.17, 0.065), collar: G.torus(0.105, 0.022), band: new THREE.CylinderGeometry(HR + 0.02, HR + 0.02, 0.085, 40, 1, true),
  sclera: G.circle(0.088), ring: G.circle(0.1), pupil: G.circle(0.036), glint: G.circle(0.011),
  lid: new THREE.CircleGeometry(0.102, 32, 0, Math.PI), brow: new THREE.PlaneGeometry(0.11, 0.026), lash: new THREE.PlaneGeometry(0.04, 0.014),
  mouthO: G.circle(0.075), teeth: new THREE.PlaneGeometry(0.1, 0.03), mouthC: G.cap(0.012, 0.075), smile: G.torus(0.055, 0.013, Math.PI * 0.75),
  cheek: G.circle(0.045), glass: G.torus(0.1, 0.012), stache: G.cap(0.035, 0.13),
  hairTop: G.hairCap(0, Math.PI * 2, Math.PI * 0.34), hairBack: G.hairCap(0, Math.PI * 2, Math.PI * 0.4),
  spike: new THREE.ConeGeometry(0.1, 0.24, 12), lock: G.cap(0.1, 0.36), tail: G.cap(0.08, 0.3), bun: new THREE.SphereGeometry(0.15, 24, 18),
  capTop: new THREE.SphereGeometry(HR + 0.03, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42), peak: new THREE.CylinderGeometry(0.22, 0.22, 0.025, 24, 1, false, -Math.PI / 2, Math.PI),
  tie: new THREE.ConeGeometry(0.05, 0.3, 4), pocket: new THREE.BoxGeometry(0.26, 0.12, 0.04), string: G.cap(0.01, 0.14),
};

// ---------- character ----------
export type Pose = {
  y?: number; bend?: number; headX?: number; headY?: number; headZ?: number;
  lSh?: V3; rSh?: V3; lEl?: number; rEl?: number; lElZ?: number; rElZ?: number;
  lHip?: number; rHip?: number; lKn?: number; rKn?: number;
  mouth?: number; smile?: number; blink?: number; lookX?: number; lookY?: number; brow?: number;
};
export type Look = {
  name: string;
  skin: string; top: string; topTrim?: string; legs: string; shoe: string;
  hair: "spiky" | "ponytail" | "bun" | "side" | "bald"; hairColor: string;
  hood?: boolean; bare?: boolean; skirt?: string; tie?: string; cap?: string; band?: string;
  glasses?: boolean; stache?: string; lashes?: boolean; big?: number; height?: number;
  headS?: number; leg?: number; browW?: number; // teen proportions: smaller head, longer legs, thicker brows
};
const HEAD_Y = 1.56;

export const Person: React.FC<{ look: Look; pose?: Pose; position?: V3; rotationY?: number; scale?: number }> = ({ look: L, pose = {}, position, rotationY = 0, scale = 1 }) => {
  const p: Required<Pose> = { y: 0, bend: 0, headX: 0, headY: 0, headZ: 0, lSh: [0, 0, 0.14], rSh: [0, 0, -0.14], lEl: 0.15, rEl: 0.15, lElZ: 0, rElZ: 0, lHip: 0, rHip: 0, lKn: 0, rKn: 0, mouth: 0, smile: 0, blink: 0, lookX: 0, lookY: 0, brow: 0, ...pose };
  const big = L.big ?? 1;
  const hs = L.headS ?? 1, leg = L.leg ?? 1, lift = 0.64 * (leg - 1);
  const torso = L.bare ? GEO.chest : big > 1 ? GEO.shirtBig : GEO.shirt;
  const armC = L.bare ? L.skin : L.top;
  const Arm = ({ sd }: { sd: 1 | -1 }) => {
    const sh = sd === 1 ? p.lSh : p.rSh, el = sd === 1 ? p.lEl : p.rEl, ez = sd === 1 ? p.lElZ : p.rElZ;
    return (
      <group position={[(L.bare ? 0.275 : 0.24 * big) * sd, 1.07, 0]} rotation={sh}>
        <P g={GEO.upper} c={armC} p={[0, -0.13, 0]} s={L.bare ? [1.25, 1, 1.25] : 1} />
        {L.bare && <P g={GEO.bicep} c={L.skin} p={[0, -0.11, 0.045]} s={[0.085, 0.1, 0.075]} />}
        <group position={[0, -0.27, 0]} rotation={[-el, 0, ez]}>
          <P g={GEO.fore} c={L.bare ? L.skin : L.top} p={[0, -0.11, 0]} s={L.bare ? [1.15, 1, 1.15] : 1} />
          {!L.bare && <P g={G.cyl} c={L.topTrim ?? L.top} p={[0, -0.2, 0]} s={[0.066, 0.04, 0.066]} />}
          <P g={GEO.hand} c={L.skin} p={[0, -0.27, 0]} s={[0.9, 1.05, 0.8]} />
        </group>
      </group>
    );
  };
  const Leg = ({ sd }: { sd: 1 | -1 }) => (
    <group position={[0.1 * sd * big, 0.64 * leg, 0]} rotation={[sd === 1 ? p.lHip : p.rHip, 0, 0]} scale={[1, leg, 1]}>
      <P g={GEO.thigh} c={L.skirt ? L.skin : L.legs} p={[0, -0.11, 0]} s={L.skirt ? 0.8 : [big, 1, big]} />
      <group position={[0, -0.26, 0]} rotation={[sd === 1 ? p.lKn : p.rKn, 0, 0]}>
        <P g={GEO.shin} c={L.skirt ? L.legs : L.legs} p={[0, -0.14, 0]} s={L.skirt ? 0.8 : 1} />
        <P g={GEO.shoe} c={L.shoe} p={[0, -0.33, 0.06]} r={[Math.PI / 2, 0, 0]} />
        <P g={G.box} c="#f4f1ea" p={[0, -0.37, 0.06]} s={[0.12, 0.03, 0.25]} w={null} />
      </group>
    </group>
  );
  const eye = (sd: 1 | -1) => {
    const dir = new THREE.Vector3(0.15 * sd, 0.05, 0.34).normalize();
    return { pos: dir.clone().multiplyScalar(HR + 0.004).toArray() as V3, rot: [-Math.asin(dir.y), Math.atan2(dir.x, dir.z), 0] as V3 };
  };
  const lid = Math.min(1, Math.max(0, p.blink));
  const md = new THREE.Vector3(0, -0.36, 0.93).normalize();
  const mpos = md.clone().multiplyScalar(HR + 0.004).toArray() as V3;
  const hc = L.hairColor;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale * (L.height ?? 1)}>
      <group position={[0, p.y, 0]}>
        {L.skirt ? (
          <group><P g={GEO.skirt} c={L.skirt} p={[0, 0.46, 0]} w="m" /><Leg sd={1} /><Leg sd={-1} /></group>
        ) : (<><Leg sd={1} /><Leg sd={-1} /></>)}
        <group position={[0, lift, 0]}>
        {/* belt / waistband */}
        <P g={G.cyl} c={L.skirt ?? L.legs} p={[0, 0.63, 0]} s={[0.205 * big, 0.08, 0.205 * big]} />
        <group rotation={[p.bend, 0, 0]}>
          <P g={torso} c={L.bare ? L.skin : L.top} w="m" />
          {L.bare && <>
            {/* pecs + six clear abs */}
            {[1, -1].map((sd) => <P key={sd} g={GEO.ab} c={L.skin} p={[0.11 * sd, 1.0, 0.205]} s={[0.12, 0.08, 0.07]} w="m" />)}
            {[[0.905, 0.2], [0.815, 0.188], [0.725, 0.172]].map(([y, z], i) => [1, -1].map((sd) => <P key={`${i}${sd}`} g={GEO.ab} c={L.skin} p={[0.058 * sd, y, z]} s={[0.055, 0.04, 0.035]} w="m" />))}
          </>}
          {L.hood && !L.bare && <>
            <P g={GEO.hood} c={L.top} p={[0, 1.16, -0.1]} r={[Math.PI / 2 - 0.35, 0, 0]} />
            <P g={GEO.pocket} c={L.topTrim ?? L.top} p={[0, 0.74, 0.2]} />
            {[1, -1].map((sd) => <P key={sd} g={GEO.string} c="#f4f1ea" p={[0.05 * sd, 1.07, 0.2]} />)}
          </>}
          {!L.hood && !L.bare && <P g={GEO.collar} c={L.topTrim ?? "#f4f1ea"} p={[0, 1.17, 0]} r={[Math.PI / 2, 0, 0]} />}
          {L.tie && <P g={GEO.tie} c={L.tie} p={[0, 0.98, 0.25 * big]} r={[0.08, Math.PI / 4, Math.PI]} s={[1, 1, 0.5]} />}
          <Arm sd={1} /><Arm sd={-1} />
          {/* head */}
          <group position={[0, HEAD_Y - (1 - hs) * HR * 0.8, 0]} rotation={[p.headX, p.headY, p.headZ]} scale={hs}>
            <P g={G.head} c={L.skin} w="l" />
            {([1, -1] as const).map((sd) => { const e = eye(sd); return (
              <group key={sd} position={e.pos} rotation={e.rot}>
                <mesh geometry={GEO.ring} material={flat(INK)} />
                <mesh geometry={GEO.sclera} material={flat("#ffffff")} position={[0, 0, 0.002]} />
                <group position={[p.lookX * 0.03, p.lookY * 0.03, 0.004]}>
                  <mesh geometry={GEO.pupil} material={flat(INK)} />
                  <mesh geometry={GEO.glint} material={flat("#ffffff")} position={[0.012, 0.014, 0.001]} />
                </group>
                {lid > 0.02 && <mesh geometry={GEO.lid} material={flat(L.skin)} position={[0, 0.1 - lid * 0.1, 0.006]} scale={[1, -1 * (0.2 + lid), 1]} />}
                <mesh geometry={GEO.brow} material={flat(INK)} position={[0, 0.135, 0.01]} rotation={[0, 0, sd * (0.12 + p.brow * 0.35)]} scale={[1.1, L.browW ?? 1, 1]} />
                {L.lashes && [0, 1].map((k) => <mesh key={k} geometry={GEO.lash} material={flat(INK)} position={[sd * (0.07 + k * 0.025), 0.06 + k * 0.02, 0.008]} rotation={[0, 0, sd * (0.5 + k * 0.4)]} />)}
                <mesh geometry={GEO.cheek} material={flat("#f4a7a7", { transparent: true, opacity: L.lashes ? 0.6 : 0.4, depthWrite: false })} position={[sd * 0.03, -0.14, 0.004]} scale={[1.2, 0.7, 1]} />
                {L.glasses && <mesh geometry={GEO.glass} material={toon(INK)} position={[0, 0, 0.03]} />}
              </group>
            ); })}
            {L.glasses && <P g={G.box} c={INK} p={[0, 0.05, HR + 0.02]} s={[0.07, 0.016, 0.016]} w={null} />}
            <group position={mpos} rotation={[Math.asin(0.36 / Math.hypot(0.36, 0.93)), 0, 0]}>
              {p.mouth > 0.15 ? (
                <group scale={[1, 0.35 + p.mouth * 0.65, 1]}>
                  <mesh geometry={GEO.ring} material={flat(INK)} scale={[0.9, 0.8, 1]} />
                  <mesh geometry={GEO.mouthO} material={flat("#5a1d24")} position={[0, 0, 0.002]} scale={[1, 0.9, 1]} />
                  <mesh geometry={GEO.teeth} material={flat("#ffffff")} position={[0, 0.045, 0.004]} />
                </group>
              ) : p.smile > 0.5 ? (
                <mesh geometry={GEO.smile} material={flat(INK)} rotation={[0, 0, Math.PI * 1.125]} position={[0, 0.035, 0.004]} />
              ) : (
                <mesh geometry={GEO.mouthC} material={flat(INK)} rotation={[0, 0, Math.PI / 2]} position={[0, 0, 0.004]} />
              )}
            </group>
            {L.stache && <group position={[0, -0.085, 0.345]} rotation={[0.35, 0, 0]}>{[1, -1].map((sd) => <P key={sd} g={GEO.stache} c={L.stache!} p={[0.06 * sd, 0, 0]} r={[0, 0, sd * 1.2]} />)}</group>}
            {/* hair */}
            {L.hair === "spiky" && <>
              <P g={GEO.hairTop} c={hc} r={[-0.25, 0, 0]} />
              <P g={GEO.hairBack} c={hc} r={[-0.85, 0, 0]} />
              {[[-0.16, 0.3, 0.16, 0.5, -0.5], [0, 0.36, 0.2, 0.55, 0], [0.16, 0.3, 0.16, 0.5, 0.5], [-0.1, 0.36, -0.05, 0.1, -0.35], [0.1, 0.37, -0.06, 0.1, 0.35], [0, 0.32, -0.22, -0.5, 0]].map(([x, y, z, rx, rz], i) =>
                <P key={i} g={GEO.spike} c={hc} p={[x, y, z]} r={[rx, 0, rz]} />)}
            </>}
            {L.hair === "ponytail" && <>
              <P g={GEO.hairTop} c={hc} r={[-0.3, 0, 0]} />
              <P g={GEO.hairBack} c={hc} r={[-0.05, 0, 0]} />
              {[1, -1].map((sd) => <P key={sd} g={GEO.lock} c={hc} p={[0.3 * sd, -0.12, 0.02]} r={[0, 0, sd * 0.12]} s={[0.7, 0.8, 0.7]} />)}
              <group position={[0, 0.12, -0.36]} rotation={[0.5, 0, 0]}><P g={GEO.tail} c={hc} p={[0, -0.24, -0.04]} /></group>
              <P g={G.box} c="#f2c84b" p={[0.2, 0.25, 0.22]} r={[0, 0.5, 0.4]} s={[0.12, 0.04, 0.04]} />
            </>}
            {L.hair === "bun" && <>
              <P g={GEO.hairTop} c={hc} r={[-0.2, 0, 0]} />
              <P g={GEO.hairBack} c={hc} r={[-0.05, 0, 0]} />
              <P g={GEO.bun} c={hc} p={[0, 0.36, -0.1]} />
            </>}
            {L.hair === "side" && <>
              <P g={GEO.hairTop} c={hc} r={[-0.18, 0, 0.12]} />
              <P g={GEO.hairBack} c={hc} r={[-0.1, 0, 0]} />
              <P g={GEO.lock} c={hc} p={[-0.12, 0.27, 0.16]} r={[1.2, 0, 1.25]} s={[0.55, 0.6, 0.45]} />
            </>}
            {L.band && <P g={GEO.band} c={L.band} p={[0, 0.13, 0]} r={[-0.18, 0, 0]} />}
            {L.cap && <><P g={GEO.capTop} c={L.cap} p={[0, 0.02, 0]} r={[-0.15, 0, 0]} /><P g={GEO.peak} c={L.cap} p={[0, 0.16, 0.29]} r={[0.15, 0, 0]} /></>}
          </group>
        </group>
        </group>
      </group>
    </group>
  );
};

// ---------- cast ----------
export const HERO: Look = { name: "KAI · 16", skin: "#fbe8d8", top: "#2f6fd6", topTrim: "#2559b0", legs: "#3b4a6b", shoe: "#e23b3b", hair: "spiky", hairColor: "#22232e", hood: true, band: "#e23b3b", height: 1.06, headS: 0.86, leg: 1.22, browW: 1.6 };
export const HERO_100: Look = { ...HERO, name: "KAI · 100× MODE", bare: true, skin: "#f6dcc6" };
export const DRIVER: Look = { name: "BUS DRIVER", skin: "#e8b98f", top: "#f2c84b", topTrim: "#2b3f7a", legs: "#2b3f7a", shoe: "#2a2228", hair: "bald", hairColor: "#3a2618", cap: "#2b3f7a", stache: "#3a2618", big: 1.25, height: 1.08 };
export const MIA: Look = { name: "MIA · 16", skin: "#fbe8d8", top: "#f3a6c4", topTrim: "#ffffff", legs: "#fbe8d8", shoe: "#ffffff", hair: "ponytail", hairColor: "#7a4524", skirt: "#5b4bb8", lashes: true, height: 0.98 };
export const GRANNY: Look = { name: "GRANDMA ROSE", skin: "#f6dfcf", top: "#7fb88a", topTrim: "#ffffff", legs: "#7fb88a", shoe: "#5a3a2a", hair: "bun", hairColor: "#dfe2ea", skirt: "#7fb88a", glasses: true, lashes: true, height: 0.86 };
export const OFFICE: Look = { name: "MR. GRANT", skin: "#c98b62", top: "#3c4250", topTrim: "#ffffff", legs: "#3c4250", shoe: "#1e1a20", hair: "side", hairColor: "#1e1a20", tie: "#d23a3a", glasses: true, height: 1.1 };
export const CAST = [HERO, HERO_100, MIA, DRIVER, GRANNY, OFFICE];

// ---------- scene ----------
const Cam: React.FC<{ pos: V3; tgt: V3; fov: number }> = ({ pos, tgt, fov }) => {
  const { camera } = useThree();
  camera.position.set(...pos); (camera as THREE.PerspectiveCamera).fov = fov; camera.lookAt(...tgt); (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  return null;
};
const Street: React.FC = () => (
  <group>
    <mesh geometry={G.plane} material={toon("#8a8f9c")} rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.001, 2]} scale={[40, 8, 1]} receiveShadow />
    {Array.from({ length: 10 }, (_, i) => <mesh key={i} geometry={G.plane} material={toon("#f2c84b")} rotation={[-Math.PI / 2, 0, 0]} position={[-9 + i * 2, 0.002, 3.2]} scale={[1.1, 0.12, 1]} />)}
    <P g={G.box} c="#cfc8bb" p={[0, 0.06, -1.2]} s={[40, 0.12, 4]} />
    <P g={G.box} c="#a9a293" p={[0, 0.07, 0.8]} s={[40, 0.14, 0.12]} w={null} />
    {/* buildings */}
    {[["#e7a46a", -6.5, 4.2], ["#8fc3e8", -3.6, 5.4], ["#e57f73", -0.6, 3.8], ["#b9d58c", 2.4, 5.0], ["#f2d67a", 5.4, 4.4], ["#a99ad8", 8.2, 5.6]].map(([c, x, h], i) => (
      <group key={i} position={[x as number, 0, -4.2]}>
        <P g={G.box} c={c as string} p={[0, (h as number) / 2, 0]} s={[2.8, h as number, 2]} w="m" />
        {Array.from({ length: Math.floor((h as number) / 1.1) }, (_, k) => [-0.7, 0, 0.7].map((wx, j) => (
          <P key={`${k}${j}`} g={G.box} c="#dff1ff" p={[wx, 0.9 + k * 1.05, 1.01]} s={[0.42, 0.55, 0.04]} />
        )))}
      </group>
    ))}
  </group>
);

const useFont = () => {
  const [h] = useState(() => delayRender("font"));
  useMemo(() => {
    const f = new FontFace("CastFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`);
    f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h));
  }, [h]);
};

const X = [-3.55, -2.1, -0.65, 0.75, 2.05, 3.4];
const POSES: Pose[] = [
  { smile: 1, lookX: 0.2, lSh: [0, 0, 0.12], rSh: [-0.2, 0, -0.18], rEl: 0.5, headZ: -0.05 },
  { mouth: 0.55, brow: 0.6, lSh: [0, 0, 1.35], rSh: [0, 0, -1.35], lEl: 0, rEl: 0, lElZ: 1.7, rElZ: -1.7 },
  { smile: 1, headZ: 0.08, lookX: -0.3, lSh: [-0.1, 0, 0.2], rSh: [-1.9, 0, -0.35], rEl: 0.9 },
  { smile: 1, lookX: 0.1, lSh: [-0.35, 0, 0.12], rSh: [-0.35, 0, -0.12], lEl: 1.3, rEl: 1.3 },
  { mouth: 0.4, brow: -0.3, lookX: 0.2, lSh: [-0.5, 0, 0.1], rSh: [-0.5, 0, -0.1], lEl: 0.9, rEl: 0.9 },
  { brow: 0.4, lookX: -0.3, lSh: [0, 0, 0.12], rSh: [-0.5, 0, -0.1], rEl: 1.6 },
];

export const Ep6Cast: React.FC = () => {
  useFont();
  return (
    <AbsoluteFill style={{ background: "#9fdcff" }}>
      <ThreeCanvas width={1920} height={1080} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0 }} camera={{ fov: 30, near: 0.05, far: 200 }}>
        <color attach="background" args={["#9fdcff"]} />
        <Cam pos={[0, 1.6, 9.2]} tgt={[0, 1.05, 0]} fov={30} />
        <hemisphereLight args={["#e6f4ff", "#c9a57a", 1.35]} />
        <directionalLight position={[-5, 8, 7]} intensity={1.45} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} shadow-bias={-0.0005} />
        <directionalLight position={[5, 4, -4]} intensity={0.6} color="#bfe3ff" />
        <Street />
        {CAST.map((L, i) => <Person key={i} look={L} pose={POSES[i]} position={[X[i], 0.12, 0]} rotationY={i === 0 ? 0.25 : i === 5 ? -0.25 : 0} />)}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.35} intensity={0.9} distanceFalloff={0.5} />
          <Vignette eskil={false} offset={0.35} darkness={0.3} />
        </EffectComposer>
      </ThreeCanvas>
      <AbsoluteFill>
        {CAST.map((L, i) => (
          <div key={i} style={{ position: "absolute", left: 960 + X[i] * 221 - 150, width: 300, top: 800, textAlign: "center", fontFamily: "CastFont", fontSize: 30, color: "#fff", WebkitTextStroke: "7px #17131c", paintOrder: "stroke fill" }}>{L.name}</div>
        ))}
        <div style={{ position: "absolute", top: 40, width: "100%", textAlign: "center", fontFamily: "CastFont", fontSize: 64, color: "#f2c84b", WebkitTextStroke: "12px #17131c", paintOrder: "stroke fill" }}>100× STRONGER — CAST</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- Kai: turnaround + 100x mode ----------
const Studio: React.FC<{ cam: V3; tgt: V3; fov: number; children: React.ReactNode }> = ({ cam, tgt, fov, children }) => (
  <ThreeCanvas width={1920} height={1080} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0 }} camera={{ fov, near: 0.05, far: 200 }}>
    <color attach="background" args={["#bfe6ff"]} />
    <Cam pos={cam} tgt={tgt} fov={fov} />
    <hemisphereLight args={["#e6f4ff", "#c9a57a", 1.35]} />
    <directionalLight position={[-4, 7, 8]} intensity={1.45} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} shadow-bias={-0.0005} />
    <directionalLight position={[4, 3, -4]} intensity={0.6} color="#bfe3ff" />
    <mesh geometry={G.plane} material={toon("#d9d3c7")} rotation={[-Math.PI / 2, 0, 0]} scale={[40, 20, 1]} receiveShadow />
    {children}
    <EffectComposer multisampling={4}>
      <N8AO aoRadius={0.35} intensity={0.9} distanceFalloff={0.5} />
      <Vignette eskil={false} offset={0.35} darkness={0.25} />
    </EffectComposer>
  </ThreeCanvas>
);
const Label: React.FC<{ x: number; y: number; t: string; size?: number; color?: string }> = ({ x, y, t, size = 30, color = "#fff" }) => (
  <div style={{ position: "absolute", left: x - 450, width: 900, top: y, textAlign: "center", fontFamily: "CastFont", fontSize: size, color, WebkitTextStroke: `${Math.round(size / 4.5)}px #17131c`, paintOrder: "stroke fill" }}>{t}</div>
);
const KX = [-3.5, -2.1, -0.7, 0.7, 2.1, 3.5];
const KAI_VIEWS: { look: Look; rot: number; pose: Pose; t: string }[] = [
  { look: HERO, rot: 0, pose: { smile: 1 }, t: "FRONT" },
  { look: HERO, rot: 0.75, pose: { smile: 1, lookX: -0.5 }, t: "3/4" },
  { look: HERO, rot: Math.PI / 2, pose: {}, t: "SIDE" },
  { look: HERO, rot: Math.PI, pose: {}, t: "BACK" },
  { look: HERO_100, rot: 0, pose: { mouth: 0.5, brow: 0.6, lSh: [0, 0, 1.35], rSh: [0, 0, -1.35], lEl: 0, rEl: 0, lElZ: 1.7, rElZ: -1.7 }, t: "100× FRONT" },
  { look: HERO_100, rot: 0.6, pose: { smile: 1, brow: 0.5, lookX: -0.4, lSh: [0, 0, 0.2], rSh: [0, 0, -1.35], rEl: 0, rElZ: -1.7 }, t: "100× 3/4" },
];
export const KaiSheet: React.FC = () => {
  useFont();
  return (
    <AbsoluteFill>
      <Studio cam={[0, 1.25, 9.4]} tgt={[0, 1.0, 0]} fov={28}>
        {KAI_VIEWS.map((v, i) => <Person key={i} look={v.look} pose={v.pose} position={[KX[i], 0, 0]} rotationY={v.rot} />)}
      </Studio>
      <AbsoluteFill>
        <Label x={960} y={36} t="KAI · 16 · TOPVERSE HERO" size={62} color="#f2c84b" />
        {KAI_VIEWS.map((v, i) => <Label key={i} x={960 + KX[i] * 232} y={905} t={v.t} />)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const FACES: { t: string; pose: Pose }[] = [
  { t: "HAPPY", pose: { smile: 1, brow: -0.1 } },
  { t: "SHOCKED", pose: { mouth: 1, brow: -0.6, lookY: 0.4 } },
  { t: "FOCUSED", pose: { brow: 0.7, lookX: 0.4, blink: 0.3 } },
  { t: "SCARED", pose: { mouth: 0.45, brow: -0.9, lookX: -0.6, lookY: -0.2 } },
  { t: "STRAINING", pose: { mouth: 0.7, brow: 0.9, blink: 0.55 } },
  { t: "CALM / COOL", pose: { brow: 0.2, blink: 0.4 } },
];
export const KaiFaces: React.FC = () => {
  useFont();
  return (
    <AbsoluteFill>
      <Studio cam={[0, 1.66, 7.6]} tgt={[0, 1.52, 0]} fov={24}>
        {FACES.map((f, i) => <Person key={i} look={HERO} pose={f.pose} position={[(i - 2.5) * 0.95, 0, 0]} />)}
      </Studio>
      <AbsoluteFill>
        <Label x={960} y={36} t="KAI · FACES" size={62} color="#f2c84b" />
        {FACES.map((f, i) => <Label key={i} x={960 + (i - 2.5) * 322} y={235} t={f.t} />)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Ep6Root: React.FC = () => (
  <>
    <Composition id="Ep6Cast" component={Ep6Cast} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="KaiSheet" component={KaiSheet} durationInFrames={1} fps={30} width={1920} height={1080} />
    <Composition id="KaiFaces" component={KaiFaces} durationInFrames={1} fps={30} width={1920} height={1080} />
  </>
);
