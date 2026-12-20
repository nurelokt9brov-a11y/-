// Ep8 background plates (remark 45: only characters are drawn, backgrounds are volumetric/realistic).
// Each frame of Ep8Plates is one still background; the 2D edit pans over them.
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { EffectComposer, N8AO, DepthOfField, Vignette, Noise, HueSaturation, BrightnessContrast } from "@react-three/postprocessing";
import { Cam, Env, std } from "../ep3/three/Scene2";
import { tex, Sky } from "../ep7/Sets7";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rnd = (s: number) => { let a = s; return () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; };
const nz = (x: CanvasRenderingContext2D, w: number, h: number, n: number, cols: string[], sz: [number, number], seed = 1) => { const r = rnd(seed); for (let i = 0; i < n; i++) { x.fillStyle = cols[Math.floor(r() * cols.length)]; x.globalAlpha = 0.25 + r() * 0.5; const s = sz[0] + r() * (sz[1] - sz[0]); x.fillRect(r() * w, r() * h, s, s * (0.4 + r())); } x.globalAlpha = 1; };

let TX: any = null;
const T = () => (TX ??= {
  water: tex(512, 512, (x) => { x.fillStyle = "#2f6f93"; x.fillRect(0, 0, 512, 512); const r = rnd(3); for (let i = 0; i < 900; i++) { x.strokeStyle = r() > 0.5 ? "rgba(190,230,250,0.35)" : "rgba(20,60,90,0.35)"; x.lineWidth = 1 + r() * 2; const xx = r() * 512, yy = r() * 512, l = 10 + r() * 40; x.beginPath(); x.moveTo(xx, yy); x.quadraticCurveTo(xx + l / 2, yy - 3, xx + l, yy); x.stroke(); } }, [40, 40]),
  planks: tex(512, 512, (x) => { const r = rnd(7); for (let i = 0; i < 16; i++) { const c = 0.85 + r() * 0.3; x.fillStyle = `rgb(${Math.floor(128 * c)},${Math.floor(92 * c)},${Math.floor(60 * c)})`; x.fillRect(0, i * 32, 512, 30); x.fillStyle = "rgba(40,24,12,0.7)"; x.fillRect(0, i * 32 + 30, 512, 2); x.fillRect(((i * 137) % 400) + 40, i * 32, 2, 30); } nz(x, 512, 512, 4000, ["#5a3c24", "#a07850"], [1, 4], 8); }, [4, 4]),
  hull: tex(512, 512, (x) => { x.fillStyle = "#1e2026"; x.fillRect(0, 0, 512, 512); x.fillStyle = "#8e1f22"; x.fillRect(0, 380, 512, 132); x.fillStyle = "#e9e2d0"; x.fillRect(0, 368, 512, 12); const r = rnd(5); for (let j = 0; j < 12; j++) { x.fillStyle = "rgba(255,255,255,0.05)"; x.fillRect(0, j * 30, 512, 1); } for (let i = 0; i < 6; i++) { x.fillStyle = "#c9c2b0"; x.beginPath(); x.arc(40 + i * 86, 160, 18, 0, 7); x.fill(); x.fillStyle = "#3a5a7a"; x.beginPath(); x.arc(40 + i * 86, 160, 12, 0, 7); x.fill(); } nz(x, 512, 512, 2500, ["#2a2c33", "#14151a", "#5a2a20"], [1, 5], 6); for (let i = 0; i < 40; i++) { x.fillStyle = "rgba(120,60,30,0.25)"; x.fillRect(r() * 512, 180 + r() * 200, 2, 10 + r() * 60); } }, [3, 1]),
  copper: tex(512, 512, (x) => { x.fillStyle = "#6fb39a"; x.fillRect(0, 0, 512, 512); nz(x, 512, 512, 6000, ["#5c9f88", "#86c7ad", "#4e8c78", "#9bd3bb"], [2, 10], 4); const r = rnd(2); x.strokeStyle = "rgba(40,90,75,0.35)"; for (let i = 0; i < 50; i++) { x.lineWidth = 1 + r() * 3; x.beginPath(); const xx = r() * 512; x.moveTo(xx, 0); x.bezierCurveTo(xx + 20, 170, xx - 20, 340, xx + 10, 512); x.stroke(); } }),
  stone: tex(512, 512, (x) => { x.fillStyle = "#c9b99a"; x.fillRect(0, 0, 512, 512); for (let j = 0; j < 16; j++) for (let i = 0; i < 8; i++) { x.strokeStyle = "rgba(110,96,74,0.5)"; x.lineWidth = 2; x.strokeRect(i * 64 + (j % 2) * 32, j * 32, 64, 32); } nz(x, 512, 512, 5000, ["#b8a888", "#ddd0b4", "#a8987a"], [2, 6], 9); }, [4, 4]),
  city: tex(256, 512, (x) => { x.fillStyle = "#9d8f80"; x.fillRect(0, 0, 256, 512); for (let j = 0; j < 40; j++) for (let i = 0; i < 10; i++) { x.fillStyle = (i * 7 + j * 3) % 5 ? "#3f4a58" : "#e9d9a0"; x.fillRect(10 + i * 24, 8 + j * 12.5, 14, 7); } nz(x, 256, 512, 1500, ["#8a7c6c", "#b0a290"], [1, 4], 3); }, [1, 1]),
});

// ---------- Statue of Liberty (stylised, built from primitives, copper patina) ----------
const Liberty: React.FC<{ p: [number, number, number]; s?: number; ry?: number }> = ({ p, s = 1, ry = 0 }) => {
  const M = useMemo(() => ({ cu: std({ map: T().copper, roughness: 0.75, metalness: 0.15 }), stone: std({ map: T().stone, roughness: 0.9 }), gold: std({ color: "#f0c25a", emissive: new THREE.Color("#a0601a"), roughness: 0.3, metalness: 0.6 }), grass: std({ color: "#5d9a3e", roughness: 1 }) }), []);
  const robe = useMemo(() => { const pts: THREE.Vector2[] = []; for (let i = 0; i <= 20; i++) { const y = i / 20 * 30; const r = 6.2 - y * 0.12 + Math.sin(y * 1.3) * 0.25 - (y > 24 ? (y - 24) * 0.35 : 0); pts.push(new THREE.Vector2(Math.max(r, 2.6), y)); } return new THREE.LatheGeometry(pts, 40); }, []);
  return <group position={p} scale={s} rotation={[0, ry, 0]}>
    {/* island + star fort + pedestal */}
    <mesh material={M.grass} position={[0, 1, 0]}><cylinderGeometry args={[46, 50, 2, 40]} /></mesh>
    <mesh material={M.stone} position={[0, 5, 0]}><cylinderGeometry args={[26, 28, 8, 11]} /></mesh>
    <mesh material={M.stone} position={[0, 14, 0]}><boxGeometry args={[19, 10, 19]} /></mesh>
    <mesh material={M.stone} position={[0, 30, 0]}><cylinderGeometry args={[7.2, 9.6, 26, 4, 1]} /></mesh>
    <mesh material={M.stone} position={[0, 43.5, 0]} rotation={[0, Math.PI / 4, 0]}><boxGeometry args={[10.8, 1.6, 10.8]} /></mesh>
    {/* figure */}
    <group position={[0, 44, 0]}>
      <mesh material={M.cu} geometry={robe} castShadow />
      {Array.from({ length: 9 }, (_, i) => { const a = i / 9 * Math.PI * 2; return <mesh key={i} material={M.cu} position={[Math.cos(a) * 5.4, 9, Math.sin(a) * 5.4]} rotation={[Math.sin(a) * 0.07, 0, -Math.cos(a) * 0.07]}><cylinderGeometry args={[0.6, 0.9, 18, 6]} /></mesh>; })}
      <mesh material={M.cu} position={[0, 31.5, 0]}><cylinderGeometry args={[1.4, 1.9, 3, 16]} /></mesh>
      <mesh material={M.cu} position={[0, 34.6, 0.2]} scale={[2.3, 2.9, 2.5]}><sphereGeometry args={[1, 24, 18]} /></mesh>
      <mesh material={M.cu} position={[0, 36.2, 0]}><cylinderGeometry args={[2.6, 2.5, 1.1, 24]} /></mesh>
      {Array.from({ length: 7 }, (_, i) => { const a = -Math.PI * 0.55 + i * Math.PI * 1.1 / 6 + Math.PI / 2; return <mesh key={i} material={M.cu} position={[Math.cos(a) * 3.6, 37.6, Math.sin(a) * 3.6]} rotation={[Math.sin(a) * 1.0, 0, -Math.cos(a) * 1.0]}><coneGeometry args={[0.45, 4.2, 6]} /></mesh>; })}
      {/* raised right arm with torch */}
      <group position={[-4.2, 29, 0]} rotation={[0, 0, 0.18]}>
        <mesh material={M.cu} position={[0, 7, 0]}><cylinderGeometry args={[1.0, 1.5, 14, 12]} /></mesh>
        <mesh material={M.cu} position={[0, 14.6, 0]}><sphereGeometry args={[1.3, 14, 10]} /></mesh>
        <mesh material={M.cu} position={[0, 16.4, 0]}><cylinderGeometry args={[1.6, 0.7, 3.2, 14]} /></mesh>
        <mesh material={M.gold} position={[0, 18.9, 0]} scale={[1.3, 2.2, 1.3]}><sphereGeometry args={[1, 14, 10]} /></mesh>
      </group>
      {/* left arm with tablet */}
      <group position={[4.4, 22, 1.2]} rotation={[0.3, 0, 0.25]}>
        <mesh material={M.cu} position={[0, -3, 0]}><cylinderGeometry args={[0.9, 1.2, 8, 12]} /></mesh>
        <mesh material={M.cu} position={[0.5, 0, 1.4]} rotation={[0.2, 0, -0.3]}><boxGeometry args={[3.2, 7.2, 0.9]} /></mesh>
      </group>
    </group>
  </group>;
};

const EveSky: React.FC = () => { const m = useMemo(() => new THREE.MeshBasicMaterial({ map: tex(16, 512, (x) => { const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#1f3566"); g.addColorStop(0.3, "#4a6aa0"); g.addColorStop(0.44, "#d99a74"); g.addColorStop(0.5, "#f4c07a"); g.addColorStop(1, "#f4c07a"); x.fillStyle = g; x.fillRect(0, 0, 16, 512); }), side: THREE.BackSide, fog: false, depthWrite: false }), []); return <mesh material={m} scale={1500} renderOrder={-1}><sphereGeometry args={[1, 32, 16]} /></mesh>; };
const Cloud: React.FC<{ p: number[]; s: number }> = ({ p, s }) => { const m = useMemo(() => new THREE.MeshStandardMaterial({ color: "#e8b8a0", emissive: new THREE.Color("#b07a62"), roughness: 1, fog: false }), []); return <group position={p as any} scale={[s * 1.6, s * 0.7, s]}>{[[0, 0, 0, 1.3], [1.4, -0.3, 0.2, 1], [-1.5, -0.35, 0, 0.95], [0.6, 0.5, -0.3, 0.9], [-0.6, 0.4, 0.3, 0.85], [2.4, -0.5, 0, 0.7]].map(([x, y, z, r], i) => <mesh key={i} material={m} position={[x, y, z]} scale={r}><sphereGeometry args={[1, 18, 12]} /></mesh>)}</group>; };
const Skyline: React.FC<{ z: number; x0: number; x1: number; seed?: number }> = ({ z, x0, x1, seed = 1 }) => {
  const M = useMemo(() => std({ map: T().city, roughness: 0.9 }), []);
  const b = useMemo(() => { const r = rnd(seed); const o: [number, number, number, number][] = []; for (let x = x0; x < x1; x += 14 + r() * 10) o.push([x, 12 + r() * 30 + (r() > 0.85 ? 26 : 0), 10 + r() * 8, r()]); return o; }, [x0, x1, seed]);
  return <group>{b.map(([x, h, w, k], i) => <group key={i} position={[x, h / 2, z + k * 20]}><mesh material={M}><boxGeometry args={[w, h, w]} /></mesh>{k > 0.8 && <mesh material={M} position={[0, h / 2 + 6, 0]}><coneGeometry args={[w * 0.4, 12, 4]} /></mesh>}</group>)}</group>;
};

let HG: THREE.BufferGeometry | null = null;
const hullGeo = () => (HG ??= (() => { const sh = new THREE.Shape(); sh.moveTo(-32, -7); sh.lineTo(18, -7); sh.quadraticCurveTo(30, -6, 36, 0); sh.quadraticCurveTo(30, 6, 18, 7); sh.lineTo(-32, 7); sh.quadraticCurveTo(-36, 0, -32, -7);
  const g = new THREE.ExtrudeGeometry(sh, { depth: 12, bevelEnabled: true, bevelSize: 0.4, bevelThickness: 0.4, bevelSegments: 2, curveSegments: 16 }); g.rotateX(-Math.PI / 2); // extrude goes up (+y)
  const pos = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) + 36) / 24, pos.getY(i) / 12); return g; })());
const Ship: React.FC<{ p: [number, number, number] }> = ({ p }) => {
  const M = useMemo(() => ({ hull: std({ map: T().hull, roughness: 0.7, metalness: 0.2 }), white: std({ color: "#ece6d6", roughness: 0.6 }), funnel: std({ color: "#c8352c", roughness: 0.6 }), black: std({ color: "#1a1a1e", roughness: 0.6 }), rope: std({ color: "#7a6040", roughness: 1 }) }), []);
  return <group position={p}>
    <mesh material={M.hull} geometry={hullGeo()} position={[0, -2, 0]} castShadow receiveShadow />
    <mesh material={M.white} position={[-4, 13, 0]} castShadow><boxGeometry args={[34, 6, 11]} /></mesh>
    <mesh material={M.white} position={[-6, 18, 0]} castShadow><boxGeometry args={[22, 4, 9]} /></mesh>
    {[-14, -2, 10].map((x) => <group key={x} position={[x, 26, 0]}><mesh material={M.funnel}><cylinderGeometry args={[2.2, 2.4, 12, 16]} /></mesh><mesh material={M.black} position={[0, 5.4, 0]}><cylinderGeometry args={[2.25, 2.25, 1.5, 16]} /></mesh></group>)}
    {/* gangway down to the pier */}
    <mesh material={M.rope} position={[22, 4.5, 8.6]} rotation={[0, 0, -0.42]}><boxGeometry args={[11, 0.3, 1.8]} /></mesh>
  </group>;
};

const Harbor: React.FC = () => {
  const M = useMemo(() => ({ water: std({ map: T().water, roughness: 0.15, metalness: 0.35, color: "#bfe0f0" }), planks: std({ map: T().planks, roughness: 0.85 }), post: std({ color: "#5a3c24", roughness: 0.9 }), rope: std({ color: "#b49a6a", roughness: 1 }), crate: std({ color: "#a77a46", roughness: 0.9 }), barrel: std({ color: "#7a4a28", roughness: 0.8 }), iron: std({ color: "#2a2a2e", roughness: 0.5, metalness: 0.6 }) }), []);
  const r = rnd(4);
  return <group>
    <EveSky />
    <mesh material={M.water} rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.6, 0]} receiveShadow><planeGeometry args={[2000, 2000]} /></mesh>
    {/* pier */}
    <mesh material={M.planks} position={[0, -0.15, -2]} receiveShadow castShadow><boxGeometry args={[16, 0.3, 40]} /></mesh>
    {Array.from({ length: 9 }, (_, i) => [-7.6, 7.6].map((x) => <mesh key={`${i}${x}`} material={M.post} position={[x, 0.2, 16 - i * 5]} castShadow><cylinderGeometry args={[0.3, 0.34, 2.4, 10]} /></mesh>))}
    {[[-5, 2], [-5.6, -3], [5.4, -7]].map(([x, z], i) => <group key={i} position={[x, 0, z]}><mesh material={M.crate} position={[0, 0.5, 0]} castShadow><boxGeometry args={[1, 1, 1]} /></mesh><mesh material={M.crate} position={[0.2, 1.4, 0.1]} rotation={[0, 0.3, 0]} castShadow><boxGeometry args={[0.8, 0.8, 0.8]} /></mesh></group>)}
    {[[5.6, 1.5], [6.2, 0.6], [-6.2, -9]].map(([x, z], i) => <mesh key={i} material={M.barrel} position={[x, 0.45, z]} castShadow><cylinderGeometry args={[0.38, 0.42, 0.9, 16]} /></mesh>)}
    {[[-6.8, 6], [6.8, -2]].map(([x, z], i) => <mesh key={i} material={M.iron} position={[x, 0.25, z]}><cylinderGeometry args={[0.22, 0.28, 0.5, 12]} /></mesh>)}
    <group rotation={[0, -0.55, 0]} position={[34, 0, -46]}><Ship p={[0, 0, 0]} /></group>
    <Liberty p={[-70, -1, -440]} s={1.35} ry={0.35} />
    {[[-200, 120, -700, 30], [120, 150, -800, 38], [-20, 190, -900, 26], [320, 130, -760, 30], [-420, 160, -820, 34]].map(([x, y, z, k], i) => <Cloud key={i} p={[x, y, z]} s={k} />)}
    <Skyline z={-760} x0={40} x1={700} seed={3} />
    {Array.from({ length: 5 }, (_, i) => <mesh key={i} material={M.post} position={[-40 + r() * 80, -0.3, -80 - r() * 120]} scale={[3, 0.6, 1]}><boxGeometry args={[2, 1, 1]} /></mesh>)}
  </group>;
};

type Plate = { world: React.ReactNode; pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; focus: THREE.Vector3; range: number };
const PLATES: Plate[] = [
  // 0: pier, Statue of Liberty far behind — Lustig arrives
  { world: <Harbor />, pos: V(1, 1.5, 20), tgt: V(-6, 7, -80), fov: 46, focus: V(0, 1.5, 17), range: 4 },
  // 1: low angle, looking up at the statue across the water
  { world: <Harbor />, pos: V(0, 1.2, 12), tgt: V(-40, 52, -260), fov: 30, focus: V(-40, 52, -260), range: 500 },
];
export const EP8_PLATES = PLATES.length;

export const Ep8Plates: React.FC = () => {
  const f = useCurrentFrame(); const P = PLATES[Math.min(f, PLATES.length - 1)];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 0.9 }} camera={{ fov: 40, near: 0.1, far: 3000 }}>
        <color attach="background" args={["#f4c07a"]} />
        <fog attach="fog" args={["#e7b48a", 60, 900]} />
        <Env />
        <Cam pos={P.pos} tgt={P.tgt} fov={P.fov} />
        <hemisphereLight args={["#8fa8d8", "#6a4a3a", 1.0]} />
        <directionalLight position={[-60, 18, -120]} intensity={2.8} color="#ffb070" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={200} shadow-bias={-0.0004} shadow-normalBias={0.02} />
        {P.world}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.8} intensity={1.0} distanceFalloff={1} />
          <HueSaturation saturation={0.02} />
          <BrightnessContrast brightness={-0.03} contrast={0.12} />
          <DepthOfField target={P.focus} worldFocusRange={P.range} bokehScale={6} />
          <Noise opacity={0.02} />
          <Vignette eskil={false} offset={0.25} darkness={0.45} />
        </EffectComposer>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
