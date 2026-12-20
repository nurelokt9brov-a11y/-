// Ep8 background plates (remark 45: only characters are drawn, backgrounds are volumetric/realistic).
// Each frame of Ep8Plates is one still background; the 2D edit pans over them.
import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { EffectComposer, N8AO, DepthOfField, Vignette, Noise, HueSaturation, BrightnessContrast } from "@react-three/postprocessing";
import { Cam, Env, std } from "../ep3/three/Scene2";
import { tex, Sky, Hotel } from "../ep7/Sets7";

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
      <group position={[-2.3, 27.5, 0]} rotation={[0, 0, 0.14]}>
        <mesh material={M.cu} position={[0, 7, 0]}><cylinderGeometry args={[1.0, 1.5, 14, 12]} /></mesh>
        <mesh material={M.cu} position={[0, 14.6, 0]}><sphereGeometry args={[1.3, 14, 10]} /></mesh>
        <mesh material={M.cu} position={[0, 16.4, 0]}><cylinderGeometry args={[1.6, 0.7, 3.2, 14]} /></mesh>
        <mesh material={M.gold} position={[0, 18.9, 0]} scale={[1.3, 2.2, 1.3]}><sphereGeometry args={[1, 14, 10]} /></mesh>
      </group>
      {/* left arm with tablet */}
      <group position={[2.9, 23, 1.0]} rotation={[0.3, 0, 0.2]}>
        <mesh material={M.cu} position={[0, -3, 0]}><cylinderGeometry args={[0.9, 1.2, 8, 12]} /></mesh>
        <mesh material={M.cu} position={[0.5, 0, 1.4]} rotation={[0.2, 0, -0.3]}><boxGeometry args={[3.2, 7.2, 0.9]} /></mesh>
      </group>
    </group>
  </group>;
};

const EveSky: React.FC<{ stops?: string[] }> = ({ stops = ["#1f3566", "#4a6aa0", "#d99a74", "#f4c07a"] }) => { const m = useMemo(() => new THREE.MeshBasicMaterial({ map: tex(16, 512, (x) => { const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, stops[0]); g.addColorStop(0.3, stops[1]); g.addColorStop(0.44, stops[2]); g.addColorStop(0.5, stops[3]); g.addColorStop(1, stops[3]); x.fillStyle = g; x.fillRect(0, 0, 16, 512); }), side: THREE.BackSide, fog: false, depthWrite: false }), [stops.join()]); return <mesh material={m} scale={1500} renderOrder={-1}><sphereGeometry args={[1, 32, 16]} /></mesh>; };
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

const Harbor: React.FC<{ sky?: string[]; crane?: boolean }> = ({ sky, crane }) => {
  const M = useMemo(() => ({ water: std({ map: T().water, roughness: 0.15, metalness: 0.35, color: "#bfe0f0" }), planks: std({ map: T().planks, roughness: 0.85 }), post: std({ color: "#5a3c24", roughness: 0.9 }), rope: std({ color: "#b49a6a", roughness: 1 }), crate: std({ color: "#a77a46", roughness: 0.9 }), barrel: std({ color: "#7a4a28", roughness: 0.8 }), iron: std({ color: "#2a2a2e", roughness: 0.5, metalness: 0.6 }) }), []);
  const r = rnd(4);
  return <group>
    <EveSky stops={sky} />
    {crane && <Crane />}{crane && <PoliceCar p={[2.5, 0, 6]} ry={-0.4} />}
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


// ---------- extra textures ----------
let TX2: any = null;
const T2 = () => (TX2 ??= {
  brick: tex(512, 512, (x) => { x.fillStyle = "#5a2e22"; x.fillRect(0, 0, 512, 512); const r = rnd(12); for (let j = 0; j < 32; j++) for (let i = 0; i < 9; i++) { const c = 0.8 + r() * 0.4; x.fillStyle = `rgb(${Math.floor(150 * c)},${Math.floor(70 * c)},${Math.floor(50 * c)})`; x.fillRect(i * 60 + (j % 2) * 30 - 30, j * 16 + 1, 56, 13); } nz(x, 512, 512, 3000, ["#3a1e16", "#a06a50"], [1, 4], 13); }, [4, 2]),
  winNight: tex(256, 512, (x) => { x.fillStyle = "#4a2a22"; x.fillRect(0, 0, 256, 512); const r = rnd(5); for (let j = 0; j < 8; j++) for (let i = 0; i < 4; i++) { x.fillStyle = "#2a1a16"; x.fillRect(16 + i * 60, 20 + j * 62, 40, 44); x.fillStyle = r() > 0.45 ? `rgb(255,${190 + Math.floor(r() * 40)},${110 + Math.floor(r() * 40)})` : "#1a2232"; x.fillRect(20 + i * 60, 24 + j * 62, 32, 36); x.fillStyle = "#2a1a16"; x.fillRect(35 + i * 60, 24 + j * 62, 2, 36); } nz(x, 256, 512, 1500, ["#3a2018", "#6a3a2a"], [1, 4], 2); }, [1, 1]),
  asphalt: tex(512, 512, (x) => { x.fillStyle = "#24262c"; x.fillRect(0, 0, 512, 512); nz(x, 512, 512, 9000, ["#1a1c20", "#34363c", "#2c2e34"], [1, 4], 21); }, [6, 30]),
  papers: tex(256, 256, (x) => { x.fillStyle = "#efe6cf"; x.fillRect(0, 0, 256, 256); x.fillStyle = "#3a3230"; for (let i = 0; i < 12; i++) x.fillRect(24, 20 + i * 18, 200 - (i % 3) * 40, 6); }),
  sign: tex(512, 128, (x) => { x.fillStyle = "#1a0e0e"; x.fillRect(0, 0, 512, 128); x.shadowColor = "#ff4a3a"; x.shadowBlur = 24; x.fillStyle = "#ff7a62"; x.font = "bold 84px Georgia"; x.textAlign = "center"; x.fillText("HOTEL", 256, 96); }),
  sign2: tex(512, 128, (x) => { x.fillStyle = "#0e1418"; x.fillRect(0, 0, 512, 128); x.shadowColor = "#3ad0ff"; x.shadowBlur = 24; x.fillStyle = "#9ae6ff"; x.font = "bold 76px Georgia"; x.textAlign = "center"; x.fillText("JAZZ CLUB", 256, 92); }),
});

const Crane: React.FC = () => {
  const M = useMemo(() => ({ y: std({ color: "#d9a326", roughness: 0.6, metalness: 0.3 }), d: std({ color: "#2a2a2e", roughness: 0.5, metalness: 0.6 }), cab: std({ color: "#b8862a", roughness: 0.6 }) }), []);
  const lat = (len: number, n: number) => Array.from({ length: n }, (_, i) => <mesh key={i} material={M.y} position={[0, (i + 0.5) * len / n, 0]} rotation={[0, 0, i % 2 ? 0.7 : -0.7]}><boxGeometry args={[0.12, len / n * 1.3, 0.12]} /></mesh>);
  return <group position={[-3, 0, -6]} rotation={[0, 0.6, 0]}>
    <mesh material={M.d} position={[0, 0.6, 0]} castShadow><boxGeometry args={[4, 1.2, 6]} /></mesh>
    {[-1.6, 1.6].map((x) => [-2.2, 0, 2.2].map((z) => <mesh key={`${x}${z}`} material={M.d} position={[x, 0.45, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.45, 0.45, 0.5, 16]} /></mesh>))}
    <mesh material={M.cab} position={[0, 2.2, 1.4]} castShadow><boxGeometry args={[2.6, 2, 2.4]} /></mesh>
    <group position={[0, 1.6, -1]} rotation={[-0.75, 0, 0]}>
      {[-0.6, 0.6].map((x) => <mesh key={x} material={M.y} position={[x, 13, 0]} castShadow><boxGeometry args={[0.22, 26, 0.22]} /></mesh>)}
      <group position={[0, 0, 0]}>{lat(26, 22)}</group>
      <mesh material={M.d} position={[0, 26.2, 0]}><cylinderGeometry args={[0.5, 0.5, 1.6, 12]} /></mesh>
    </group>
    {/* cable + hook hanging from boom tip */}
    <mesh material={M.d} position={[0, 12, -20.6]}><cylinderGeometry args={[0.04, 0.04, 9, 6]} /></mesh>
    <mesh material={M.d} position={[0, 7.3, -20.6]} rotation={[0, 0, 0]}><torusGeometry args={[0.6, 0.15, 8, 16, Math.PI * 1.4]} /></mesh>
  </group>;
};

const PoliceCar: React.FC<{ p: [number, number, number]; ry?: number }> = ({ p, ry = 0 }) => {
  const M = useMemo(() => ({ b: std({ color: "#15181f", roughness: 0.35, metalness: 0.4 }), w: std({ color: "#e8e4da", roughness: 0.5 }), t: std({ color: "#111", roughness: 0.9 }), gl: std({ color: "#9ab8c8", roughness: 0.1, metalness: 0.5 }), red: std({ color: "#ff3a2a", emissive: new THREE.Color("#c01808"), roughness: 0.3 }), chrome: std({ color: "#ccc", roughness: 0.2, metalness: 0.9 }) }), []);
  return <group position={p} rotation={[0, ry, 0]}>
    <mesh material={M.b} position={[0, 0.75, 0]} castShadow><boxGeometry args={[1.8, 0.6, 4.2]} /></mesh>
    <mesh material={M.w} position={[0, 0.76, 0]}><boxGeometry args={[1.82, 0.25, 1.8]} /></mesh>
    <mesh material={M.b} position={[0, 1.35, -0.2]} castShadow><boxGeometry args={[1.6, 0.7, 2.0]} /></mesh>
    <mesh material={M.gl} position={[0, 1.38, -0.2]}><boxGeometry args={[1.62, 0.45, 1.7]} /></mesh>
    <mesh material={M.red} position={[0, 1.8, -0.2]}><sphereGeometry args={[0.16, 12, 8]} /></mesh>
    <mesh material={M.chrome} position={[0, 0.6, 2.12]}><boxGeometry args={[1.7, 0.18, 0.08]} /></mesh>
    {[-0.6, 0.6].map((x) => <mesh key={x} material={M.chrome} position={[x, 0.85, 2.1]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.17, 0.17, 0.1, 14]} /></mesh>)}
    {[-0.9, 0.9].map((x) => [-1.3, 1.3].map((z) => <mesh key={`${x}${z}`} material={M.t} position={[x, 0.38, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.38, 0.38, 0.3, 18]} /></mesh>))}
  </group>;
};

const PrintShop: React.FC = () => {
  const M = useMemo(() => ({ brick: std({ map: T2().brick, roughness: 0.9 }), floor: std({ map: T().planks, roughness: 0.8, color: "#a08070" }), iron: std({ color: "#2b2e33", roughness: 0.45, metalness: 0.7 }), brass: std({ color: "#c89a48", roughness: 0.3, metalness: 0.8 }), paper: std({ map: T2().papers, roughness: 0.9 }), plain: std({ color: "#efe6cf", roughness: 0.9 }), wood: std({ color: "#6a4228", roughness: 0.8 }), shade: std({ color: "#2f5a3a", roughness: 0.5, metalness: 0.3, side: THREE.DoubleSide }), bulb: std({ color: "#fff2c0", emissive: new THREE.Color("#ffcf70"), emissiveIntensity: 2 }), night: std({ color: "#1a2a4a", emissive: new THREE.Color("#0c1a36"), roughness: 0.2 }) }), []);
  return <group>
    <mesh material={M.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[20, 20]} /></mesh>
    <mesh material={M.brick} position={[0, 4, -4]} receiveShadow><boxGeometry args={[16, 8, 0.3]} /></mesh>
    <mesh material={M.brick} position={[-6, 4, 2]} rotation={[0, Math.PI / 2, 0]} receiveShadow><boxGeometry args={[14, 8, 0.3]} /></mesh>
    <mesh material={M.brick} position={[6, 4, 2]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><boxGeometry args={[14, 8, 0.3]} /></mesh>
    <group position={[3.2, 2.6, -3.82]}><mesh material={M.night}><boxGeometry args={[1.8, 2.2, 0.05]} /></mesh>{[0, 1].map((k) => <mesh key={k} material={M.wood} position={[0, 0, 0.05]} rotation={[0, 0, k * Math.PI / 2]}><boxGeometry args={[k ? 2.2 : 1.8, 0.07, 0.05]} /></mesh>)}</group>
    {/* printing press */}
    <group position={[-0.6, 0, -1.6]}>
      <mesh material={M.iron} position={[0, 0.5, 0]} castShadow><boxGeometry args={[2.6, 1, 1.4]} /></mesh>
      {[-1.1, 1.1].map((x) => <mesh key={x} material={M.iron} position={[x, 1.6, 0]} castShadow><boxGeometry args={[0.25, 2.2, 0.9]} /></mesh>)}
      {[1.3, 1.75, 2.2].map((y, i) => <mesh key={y} material={i === 1 ? M.brass : M.iron} position={[0, y, 0]} rotation={[0, 0, Math.PI / 2]} castShadow><cylinderGeometry args={[0.22, 0.22, 2.1, 20]} /></mesh>)}
      <group position={[1.35, 1.75, 0]} rotation={[0, Math.PI / 2, 0]}><mesh material={M.iron}><torusGeometry args={[0.75, 0.06, 8, 32]} /></mesh>{[0, 1, 2, 3].map((k) => <mesh key={k} material={M.iron} rotation={[0, 0, k * Math.PI / 4]}><boxGeometry args={[1.5, 0.05, 0.05]} /></mesh>)}</group>
      <mesh material={M.paper} position={[0, 1.02, 0.55]} rotation={[-1.2, 0, 0]}><planeGeometry args={[1.4, 0.9]} /></mesh>
    </group>
    {/* table with stacks of fake papers */}
    <group position={[1.6, 0, 0.6]}>
      <mesh material={M.wood} position={[0, 0.85, 0]} castShadow receiveShadow><boxGeometry args={[2.2, 0.08, 1.1]} /></mesh>
      {[[-1, -0.5], [1, -0.5], [-1, 0.5], [1, 0.5]].map(([x, z], i) => <mesh key={i} material={M.wood} position={[x, 0.42, z]}><boxGeometry args={[0.08, 0.84, 0.08]} /></mesh>)}
      {[[-0.6, 0, 8], [0.1, 0.1, 14], [0.7, -0.15, 5]].map(([x, z, n], i) => <group key={i} position={[x, 0.89, z]} rotation={[0, i * 0.3, 0]}>{Array.from({ length: n }, (_, k) => <mesh key={k} material={k === n - 1 ? M.paper : M.plain} position={[0, k * 0.012, 0]} rotation={[-Math.PI / 2, 0, k * 0.03]}><planeGeometry args={[0.42, 0.56]} /></mesh>)}</group>)}
    </group>
    {[[-4.5, -3], [-4.8, 0]].map(([x, z], i) => <group key={i} position={[x, 0, z]}>{[0, 1, 2].map((k) => <mesh key={k} material={M.wood} position={[0.1 * k, 0.35 + k * 0.7, 0]} castShadow><boxGeometry args={[0.9, 0.7, 0.9]} /></mesh>)}</group>)}
    {/* hanging lamps */}
    {[[-0.6, -1.2], [1.6, 0.8]].map(([x, z], i) => <group key={i} position={[x, 4.2, z]}><mesh material={M.iron} position={[0, 1.6, 0]}><cylinderGeometry args={[0.01, 0.01, 3.2, 4]} /></mesh><mesh material={M.shade}><coneGeometry args={[0.45, 0.35, 20, 1, true]} /></mesh><mesh material={M.bulb} position={[0, -0.12, 0]}><sphereGeometry args={[0.1, 12, 8]} /></mesh><pointLight position={[0, -0.3, 0]} intensity={14} distance={9} decay={1.7} color="#ffcf80" castShadow /></group>)}
  </group>;
};

const Chicago: React.FC = () => {
  const M = useMemo(() => ({ asph: std({ map: T2().asphalt, roughness: 0.25, metalness: 0.35 }), walk: std({ map: T().stone, roughness: 0.8, color: "#7a7880" }), brick: std({ map: T2().winNight, roughness: 0.85, emissive: new THREE.Color("#ffffff"), emissiveMap: T2().winNight, emissiveIntensity: 0.35 }), iron: std({ color: "#1a1c20", roughness: 0.5, metalness: 0.6 }), glow: std({ color: "#fff0c8", emissive: new THREE.Color("#ffd080"), emissiveIntensity: 2.5 }), sign: std({ map: T2().sign, emissive: new THREE.Color("#ffffff"), emissiveMap: T2().sign, emissiveIntensity: 1.4 }), sign2: std({ map: T2().sign2, emissive: new THREE.Color("#ffffff"), emissiveMap: T2().sign2, emissiveIntensity: 1.4 }), car: std({ color: "#3a1a1e", roughness: 0.3, metalness: 0.5 }), tire: std({ color: "#111", roughness: 0.9 }) }), []);
  const r = rnd(9);
  const blds = Array.from({ length: 7 }, (_, i) => i);
  return <group>
    <EveSky stops={["#05070f", "#0e1630", "#1c2440", "#262c44"]} />
    <mesh material={M.asph} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[12, 200]} /></mesh>
    {[-1, 1].map((sx) => <mesh key={sx} material={M.walk} position={[sx * 8, 0.1, 0]} receiveShadow><boxGeometry args={[4, 0.2, 200]} /></mesh>)}
    {[-1, 1].map((sx) => blds.map((i) => { const h = 18 + r() * 16; return <mesh key={`${sx}${i}`} material={M.brick} position={[sx * 14, h / 2, 10 - i * 16]}><boxGeometry args={[8, h, 15.6]} /></mesh>; }))}
    <mesh material={M.sign} position={[-9.9, 6, -6]} rotation={[0, Math.PI / 2, 0]}><boxGeometry args={[5, 1.25, 0.2]} /></mesh>
    <mesh material={M.sign2} position={[9.9, 5, -20]} rotation={[0, -Math.PI / 2, 0]}><boxGeometry args={[5, 1.25, 0.2]} /></mesh>
    {[4, -10, -24, -38].map((z, i) => [-1, 1].map((sx) => <group key={`${z}${sx}`} position={[sx * 6.6, 0, z + (sx > 0 ? 6 : 0)]}><mesh material={M.iron} position={[0, 2.2, 0]}><cylinderGeometry args={[0.06, 0.1, 4.4, 8]} /></mesh><mesh material={M.glow} position={[0, 4.5, 0]}><sphereGeometry args={[0.24, 14, 10]} /></mesh>{i < 3 && <pointLight position={[0, 4.2, 0]} intensity={18} distance={16} decay={1.6} color="#ffc070" />}</group>))}
    <group position={[-4.8, 0, -4]} rotation={[0, 0.05, 0]}>
      <mesh material={M.car} position={[0, 0.85, 0]} castShadow><boxGeometry args={[1.9, 0.7, 4.6]} /></mesh>
      <mesh material={M.car} position={[0, 1.5, -0.3]} castShadow><boxGeometry args={[1.7, 0.7, 2.1]} /></mesh>
      {[-0.95, 0.95].map((x) => [-1.5, 1.5].map((z) => <mesh key={`${x}${z}`} material={M.tire} position={[x, 0.42, z]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.42, 0.42, 0.3, 18]} /></mesh>))}
      {[-0.6, 0.6].map((x) => <mesh key={x} material={M.glow} position={[x, 0.95, 2.32]}><sphereGeometry args={[0.14, 12, 8]} /></mesh>)}
    </group>
  </group>;
};

type Light = "eve" | "morning" | "night" | "indoor";
type Plate = { world: React.ReactNode; pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; focus: THREE.Vector3; range: number; light: Light; fogFar?: number };
const MORNING = ["#5a8ac0", "#9cc0dc", "#e8e0cc", "#f2e6cc"];
const PLATES: Plate[] = [
  { world: <Harbor />, pos: V(1, 1.5, 20), tgt: V(-6, 7, -80), fov: 46, focus: V(0, 1.5, 17), range: 4, light: "eve" },                       // 0 pier arrival
  { world: <Harbor />, pos: V(0, 0.9, 12), tgt: V(-70, 70, -440), fov: 13, focus: V(-70, 70, -440), range: 600, light: "eve", fogFar: 4000 },                      // 1 looking up at the statue
  { world: <PrintShop />, pos: V(2.6, 1.7, 4.6), tgt: V(-0.4, 1.3, -1.6), fov: 50, focus: V(0.8, 1.3, 1.2), range: 2.5, light: "indoor" },     // 2 print shop wide
  { world: <PrintShop />, pos: V(1.0, 1.4, 2.4), tgt: V(1.6, 0.9, 0.5), fov: 44, focus: V(1.4, 1.0, 1.4), range: 1.2, light: "indoor" },        // 3 print shop close on papers
  { world: <Hotel />, pos: V(0.2, 1.9, 5.2), tgt: V(0, 1.1, -1.2), fov: 48, focus: V(0, 1.0, 2.4), range: 2.5, light: "indoor" },              // 4 hotel meeting wide
  { world: <Hotel />, pos: V(-2.4, 1.5, 2.6), tgt: V(1.5, 1.4, -2.5), fov: 44, focus: V(-1, 1.3, 1.2), range: 1.6, light: "indoor" },           // 5 hotel close / side
  { world: <Harbor sky={MORNING} crane />, pos: V(4, 1.6, 22), tgt: V(-4, 7, -40), fov: 50, focus: V(2, 1.5, 15), range: 6, light: "morning" }, // 6 morning crane + police
  { world: <Harbor sky={MORNING} crane />, pos: V(-1, 1.0, 14), tgt: V(-40, 40, -300), fov: 38, focus: V(0, 1.5, 10), range: 4, light: "morning" }, // 7 crane vs statue
  { world: <Chicago />, pos: V(1.5, 1.6, 14), tgt: V(-1, 3, -30), fov: 50, focus: V(0, 1.5, 9), range: 5, light: "night" },                   // 8 chicago street
  { world: <Chicago />, pos: V(-1.2, 1.4, 5), tgt: V(-8, 3.6, -8), fov: 46, focus: V(-3, 1.5, 1), range: 3, light: "night" },                // 9 chicago under the hotel sign
];
export const EP8_PLATES = PLATES.length;

const LIGHT: Record<Light, { bg: string; fog: [string, number, number]; hemi: [string, string, number]; sun: [number, number, number]; sunI: number; sunC: string; exp: number }> = {
  eve: { bg: "#f4c07a", fog: ["#e7b48a", 60, 900], hemi: ["#8fa8d8", "#6a4a3a", 1.0], sun: [-60, 18, -120], sunI: 2.8, sunC: "#ffb070", exp: 0.9 },
  morning: { bg: "#e8e0cc", fog: ["#d8dde0", 50, 800], hemi: ["#c8daf0", "#6a6a5a", 1.25], sun: [60, 40, 40], sunI: 2.2, sunC: "#fff2dc", exp: 0.88 },
  night: { bg: "#0e1630", fog: ["#1a2236", 14, 110], hemi: ["#4a5a90", "#2a2028", 0.8], sun: [-20, 40, -30], sunI: 0.5, sunC: "#8aa0ff", exp: 1.15 },
  indoor: { bg: "#1a1008", fog: ["#2a1a10", 8, 40], hemi: ["#ffd9a8", "#4a2a18", 0.75], sun: [-3, 6, 5], sunI: 1.1, sunC: "#ffd9a8", exp: 0.95 },
};

export const Ep8Plates: React.FC = () => {
  const f = useCurrentFrame(); const P = PLATES[Math.min(f, PLATES.length - 1)]; const L = LIGHT[P.light]; const out = P.light === "eve" || P.light === "morning";
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: L.exp }} camera={{ fov: 40, near: 0.05, far: 3000 }}>
        <color attach="background" args={[L.bg]} />
        <fog attach="fog" args={[L.fog[0], L.fog[1], P.fogFar ?? L.fog[2]]} />
        <Env />
        <Cam pos={P.pos} tgt={P.tgt} fov={P.fov} />
        <hemisphereLight args={L.hemi} />
        <directionalLight position={L.sun} intensity={L.sunI} color={L.sunC} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={out ? -40 : -10} shadow-camera-right={out ? 40 : 10} shadow-camera-top={out ? 40 : 10} shadow-camera-bottom={out ? -40 : -10} shadow-camera-far={out ? 200 : 60} shadow-bias={-0.0004} shadow-normalBias={0.02} />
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
