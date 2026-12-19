// Ep7 sets in the reference look: stylised-realistic environments (textured stone, wood, tiles, soft light, haze),
// no ink outlines on the world — only the characters are outlined.
import React, { useMemo } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { std } from "../ep3/three/Scene2";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const rnd = (s: number) => { let a = s; return () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; };
export const tex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t;
};
const noise = (x: CanvasRenderingContext2D, w: number, h: number, n: number, cols: string[], sz: [number, number], seed = 1) => { const r = rnd(seed); for (let i = 0; i < n; i++) { x.fillStyle = cols[Math.floor(r() * cols.length)]; x.globalAlpha = 0.25 + r() * 0.5; const s = sz[0] + r() * (sz[1] - sz[0]); x.fillRect(r() * w, r() * h, s, s * (0.5 + r())); } x.globalAlpha = 1; };

// ---------- textures (cached) ----------
let TX: any = null;
const T = () => (TX ??= {
  grass: tex(512, 512, (x) => { x.fillStyle = "#5fb23a"; x.fillRect(0, 0, 512, 512); noise(x, 512, 512, 9000, ["#4fa32e", "#7fcc4e", "#6cbf40", "#3f9228", "#97d660"], [2, 6], 3); }, [60, 60]),
  gravel: tex(512, 512, (x) => { x.fillStyle = "#cdb88c"; x.fillRect(0, 0, 512, 512); noise(x, 512, 512, 12000, ["#bea676", "#dcc9a0", "#a8915f", "#e2d2ac"], [1.5, 4], 5); }, [3, 30]),
  facade: tex(512, 1024, (x) => {
    x.fillStyle = "#f2dcb0"; x.fillRect(0, 0, 512, 1024); noise(x, 512, 1024, 3000, ["#e6cc9c", "#f8e8c8", "#e2c690"], [3, 10], 7);
    x.strokeStyle = "rgba(150,128,96,0.35)"; x.lineWidth = 2; for (let y = 0; y < 1024; y += 26) { x.beginPath(); x.moveTo(0, y); x.lineTo(512, y); x.stroke(); }
    const floors = 6, fh = 1024 / floors;
    for (let f = 0; f < floors; f++) { const y0 = f * fh;
      if (f === floors - 1) { // ground floor: shop fronts
        x.fillStyle = "#1f6b4f"; x.fillRect(0, y0 + 20, 512, fh - 20); for (let i = 0; i < 3; i++) { x.fillStyle = "#e9b765"; x.fillRect(20 + i * 166, y0 + 40, 130, fh - 50); x.fillStyle = "rgba(255,255,255,0.18)"; x.fillRect(26 + i * 166, y0 + 46, 30, fh - 62); x.fillStyle = ["#b8323c", "#2f56c4", "#d9a13a"][i]; x.fillRect(10 + i * 166, y0 + 16, 150, 22); }
        continue; }
      for (let i = 0; i < 4; i++) { const wx = 36 + i * 120, wy = y0 + 30, ww = 64, wh = fh - 62;
        x.fillStyle = "#c9b791"; x.fillRect(wx - 8, wy - 10, ww + 16, wh + 18);
        x.fillStyle = "#2f5f86"; x.fillRect(wx, wy, ww, wh); x.fillStyle = "rgba(200,230,255,0.45)"; x.fillRect(wx + 4, wy + 4, ww / 2 - 6, wh - 8);
        x.fillStyle = "#e9e2d0"; x.fillRect(wx + ww / 2 - 2, wy, 4, wh); x.fillRect(wx, wy + wh * 0.45, ww, 4);
        if (f === 1 || f === 4) { x.fillStyle = "#4fa83a"; x.fillRect(wx - 8, wy + wh - 22, ww + 16, 14); x.fillStyle = "#e0384a"; for (let k = 0; k < 7; k++) { x.beginPath(); x.arc(wx - 4 + k * 12, wy + wh - 22, 5, 0, 7); x.fill(); } x.fillStyle = "#1e1e22"; x.fillRect(wx - 12, wy + wh - 8, ww + 24, 6); for (let k = 0; k < 10; k++) x.fillRect(wx - 10 + k * 9, wy + wh - 30, 2, 24); x.fillRect(wx - 12, wy + wh - 32, ww + 24, 3); }
      }
      if (f === 1 || f === 4) { x.fillStyle = "#1e1e22"; x.fillRect(0, y0 + fh - 10, 512, 5); }
    }
  }),
  slate: tex(256, 256, (x) => { x.fillStyle = "#4f6a8e"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "rgba(30,35,45,0.5)"; x.lineWidth = 2; for (let y = 0; y < 256; y += 16) { x.beginPath(); x.moveTo(0, y); x.lineTo(256, y); x.stroke(); for (let k = (y / 16) % 2 ? 0 : 12; k < 256; k += 24) { x.beginPath(); x.moveTo(k, y); x.lineTo(k, y + 16); x.stroke(); } } noise(x, 256, 256, 600, ["#6d7a8b", "#4f5a69"], [2, 8], 9); }, [3, 1]),
  sky: tex(16, 512, (x) => { const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, "#2a78e4"); g.addColorStop(0.4, "#62acf6"); g.addColorStop(0.5, "#a9d4fb"); g.addColorStop(1, "#a9d4fb"); x.fillStyle = g; x.fillRect(0, 0, 16, 512); }),
  pavers: tex(512, 512, (x) => { x.fillStyle = "#8f8a80"; x.fillRect(0, 0, 512, 512); const r = rnd(11); for (let j = 0; j < 16; j++) for (let i = 0; i < 8; i++) { const o = j % 2 ? 32 : 0; const c = 170 + Math.floor(r() * 40); x.fillStyle = `rgb(${c},${c - 6},${c - 16})`; x.fillRect(i * 64 + o + 2, j * 32 + 2, 60, 28); } noise(x, 512, 512, 3000, ["#9a948a", "#cfc8ba"], [1, 3], 12); }, [6, 6]),
  wood: tex(256, 512, (x) => { x.fillStyle = "#6a3f24"; x.fillRect(0, 0, 256, 512); const r = rnd(4); for (let i = 0; i < 70; i++) { x.strokeStyle = `rgba(${40 + r() * 30},${20 + r() * 15},10,${0.3 + r() * 0.4})`; x.lineWidth = 1 + r() * 3; x.beginPath(); const xx = r() * 256; x.moveTo(xx, 0); x.bezierCurveTo(xx + 10, 170, xx - 10, 340, xx + 5, 512); x.stroke(); } }),
  parquet: tex(512, 512, (x) => { const r = rnd(21); for (let j = -2; j < 18; j++) for (let i = -2; i < 10; i++) { const c = 1.05 + r() * 0.3; x.save(); x.translate(i * 64 + (j % 2) * 32, j * 32); x.rotate(Math.PI / 4 * (j % 2 ? 1 : -1)); x.fillStyle = `rgb(${Math.floor(150 * c)},${Math.floor(96 * c)},${Math.floor(56 * c)})`; x.fillRect(0, 0, 70, 22); x.strokeStyle = "rgba(50,28,14,0.6)"; x.lineWidth = 2; x.strokeRect(0, 0, 70, 22); x.restore(); } }, [5, 5]),
  damask: tex(256, 256, (x) => { x.fillStyle = "#94233a"; x.fillRect(0, 0, 256, 256); x.fillStyle = "#a8344a"; for (const [cx, cy] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { const p = new Path2D(`M${cx} ${cy - 50} C${cx + 34} ${cy - 20} ${cx + 34} ${cy + 20} ${cx} ${cy + 50} C${cx - 34} ${cy + 20} ${cx - 34} ${cy - 20} ${cx} ${cy - 50}Z`); x.fill(p); } x.fillStyle = "#c89a48"; for (const [cx, cy] of [[64, 64], [192, 192], [192, 64], [64, 192]]) { x.beginPath(); x.ellipse(cx, cy, 10, 22, 0, 0, 7); x.fill(); } }, [8, 3]),
  panel: tex(512, 256, (x) => { x.fillStyle = "#4a2a18"; x.fillRect(0, 0, 512, 256); for (let i = 0; i < 4; i++) { x.fillStyle = "#5a3520"; x.fillRect(i * 128 + 14, 24, 100, 208); x.strokeStyle = "#2e1a0e"; x.lineWidth = 6; x.strokeRect(i * 128 + 14, 24, 100, 208); x.strokeStyle = "#7a4a2c"; x.lineWidth = 2; x.strokeRect(i * 128 + 22, 32, 84, 192); } }, [6, 1]),
  stripes: tex(256, 64, (x) => { for (let i = 0; i < 8; i++) { x.fillStyle = i % 2 ? "#f3ece0" : "#b3262f"; x.fillRect(i * 32, 0, 32, 64); } }, [6, 1]),
  rattan: tex(128, 128, (x) => { x.fillStyle = "#c99a5b"; x.fillRect(0, 0, 128, 128); x.strokeStyle = "#8a5f2e"; x.lineWidth = 3; for (let i = -128; i < 256; i += 10) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + 128, 128); x.stroke(); x.beginPath(); x.moveTo(i + 128, 0); x.lineTo(i, 128); x.stroke(); } }, [2, 2]),
  marble: tex(256, 256, (x) => { x.fillStyle = "#f1eee8"; x.fillRect(0, 0, 256, 256); const r = rnd(8); x.strokeStyle = "rgba(150,145,150,0.35)"; for (let i = 0; i < 14; i++) { x.lineWidth = 1 + r() * 2; x.beginPath(); x.moveTo(r() * 256, 0); x.bezierCurveTo(r() * 256, 90, r() * 256, 170, r() * 256, 256); x.stroke(); } }),
  painting: tex(512, 360, (x) => { const g = x.createLinearGradient(0, 0, 0, 360); g.addColorStop(0, "#e9b77a"); g.addColorStop(0.6, "#f6dfb0"); x.fillStyle = g; x.fillRect(0, 0, 512, 360); x.fillStyle = "#6f8a4a"; x.beginPath(); x.moveTo(0, 260); x.bezierCurveTo(150, 190, 300, 280, 512, 220); x.lineTo(512, 360); x.lineTo(0, 360); x.fill(); x.fillStyle = "#4b6a3a"; x.beginPath(); x.moveTo(0, 310); x.bezierCurveTo(200, 260, 330, 330, 512, 290); x.lineTo(512, 360); x.lineTo(0, 360); x.fill(); x.fillStyle = "#3a2e26"; x.fillRect(300, 150, 6, 110); x.beginPath(); x.moveTo(270, 260); x.lineTo(303, 120); x.lineTo(336, 260); x.closePath(); x.lineWidth = 4; x.strokeStyle = "#3a2e26"; x.stroke(); }),
  chalk: tex(256, 360, (x) => { x.fillStyle = "#26302a"; x.fillRect(0, 0, 256, 360); x.fillStyle = "#f2efe6"; x.font = "bold 44px serif"; x.textAlign = "center"; x.fillText("MENU", 128, 60); x.font = "26px serif"; ["Café .... 2F", "Croissant .. 1F", "Vin ...... 3F", "Soupe .... 4F"].forEach((s, i) => x.fillText(s, 128, 120 + i * 52)); }),
});

// ---------- Eiffel-type tower: real lattice of beams, merged into one mesh ----------
const H = 60;
const wo = (y: number) => 0.6 + 11.4 * Math.exp(-y / 13);
const lw = (y: number) => wo(y) * (0.19 + 0.31 * Math.min(1, y / 21));
let TOWER: { beams: THREE.BufferGeometry; heavy: THREE.BufferGeometry } | null = null;
const beam = (a: THREE.Vector3, b: THREE.Vector3, r: number) => { const len = a.distanceTo(b); const g = new THREE.CylinderGeometry(r, r, len, 6, 1, true); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize())); const m = a.clone().add(b).multiplyScalar(0.5); g.translate(m.x, m.y, m.z); return g; };
const towerGeo = () => (TOWER ??= (() => {
  const thin: THREE.BufferGeometry[] = [], heavy: THREE.BufferGeometry[] = [];
  const loop = (c: (u: number, v: number, y: number) => THREE.Vector3, y0: number, y1: number, n: number, rr: number, rb: number) => {
    const UV = [[0, 0], [1, 0], [1, 1], [0, 1]];
    for (let i = 0; i < n; i++) { const ya = y0 + (y1 - y0) * i / n, yb = y0 + (y1 - y0) * (i + 1) / n;
      for (let k = 0; k < 4; k++) { const [u, v] = UV[k], [u2, v2] = UV[(k + 1) % 4];
        heavy.push(beam(c(u, v, ya), c(u, v, yb), rr));
        thin.push(beam(c(u, v, ya), c(u2, v2, yb), rb), beam(c(u2, v2, ya), c(u, v, yb), rb), beam(c(u, v, ya), c(u2, v2, ya), rb));
      } }
  };
  for (const [sx, sz] of [[1, 1], [1, -1], [-1, 1], [-1, -1]]) loop((u, v, y) => V(sx * (wo(y) - 2 * lw(y) * u), y, sz * (wo(y) - 2 * lw(y) * v)), 0, 21, 14, 0.2, 0.07);
  loop((u, v, y) => V((2 * u - 1) * wo(y), y, (2 * v - 1) * wo(y)), 21, 55, 22, 0.13, 0.05);
  // arches between legs under the first deck
  for (let s = 0; s < 4; s++) { const pts: THREE.Vector3[] = []; for (let i = 0; i <= 24; i++) { const a = Math.PI * i / 24; const p = V(Math.cos(a) * 3.9, 6.6 + Math.sin(a) * 3.9, 0); pts.push(p); }
    const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.28, 6, false); g.translate(0, 0, 7.0); g.rotateY(s * Math.PI / 2); heavy.push(g); }
  const toNI = (g: THREE.BufferGeometry) => (g.index ? g.toNonIndexed() : g);
  return { beams: mergeGeometries(thin.map(toNI)), heavy: mergeGeometries(heavy.map(toNI)) };
})());
export const Tower: React.FC<{ position?: [number, number, number] }> = ({ position = [0, 0, -35] }) => {
  const g = towerGeo();
  const M = useMemo(() => ({ iron: std({ color: "#9a5f3a", roughness: 0.65, metalness: 0.3 }), deck: std({ color: "#6e5240", roughness: 0.8, metalness: 0.2 }), cabin: std({ color: "#d8c9a8", roughness: 0.6 }), glass: std({ color: "#ffe9a8", emissive: new THREE.Color("#5a4420"), roughness: 0.3 }) }), []);
  const deck = (y: number, h: number) => { const w = wo(y) + 0.7; return <group position={[0, y, 0]}><mesh material={M.deck} castShadow><boxGeometry args={[w * 2, h, w * 2]} /></mesh>{[[0, 1], [0, -1], [1, 0], [-1, 0]].map(([a, b], i) => <mesh key={i} material={M.iron} position={[a * (w - 0.05), h / 2 + 0.5, b * (w - 0.05)]}><boxGeometry args={[a ? 0.08 : w * 2, 1, a ? w * 2 : 0.08]} /></mesh>)}</group>; };
  return (
    <group position={position}>
      <mesh geometry={g.heavy} material={M.iron} castShadow />
      <mesh geometry={g.beams} material={M.iron} />
      {deck(11.3, 1.1)}{deck(23, 0.8)}
      <group position={[0, 55, 0]}><mesh material={M.cabin}><boxGeometry args={[1.9, 1.6, 1.9]} /></mesh><mesh material={M.glass} position={[0, 0.1, 0]}><boxGeometry args={[1.95, 0.7, 1.95]} /></mesh><mesh material={M.deck} position={[0, 1.0, 0]}><cylinderGeometry args={[0.6, 1.2, 0.5, 4]} /></mesh><mesh material={M.iron} position={[0, 3.2, 0]}><cylinderGeometry args={[0.06, 0.18, 4.5, 6]} /></mesh></group>
    </group>
  );
};

// ---------- sky dome, trees, buildings, lamps ----------
export const Sky: React.FC = () => { const m = useMemo(() => new THREE.MeshBasicMaterial({ map: T().sky, side: THREE.BackSide, fog: false, depthWrite: false }), []); return <mesh material={m} scale={600} renderOrder={-1}><sphereGeometry args={[1, 32, 16]} /></mesh>; };
const Cloud: React.FC<{ p: [number, number, number]; s: number }> = ({ p, s }) => { const m = useMemo(() => new THREE.MeshStandardMaterial({ color: "#eef3fa", emissive: new THREE.Color("#7d90a8"), roughness: 1, fog: false }), []); return <group position={p} scale={s}>{[[0, 0, 0, 1.3], [1.4, -0.3, 0.2, 1], [-1.5, -0.35, 0, 0.95], [0.6, 0.6, -0.3, 0.9], [-0.6, 0.4, 0.3, 0.85]].map(([x, y, z, r], i) => <mesh key={i} material={m} position={[x, y, z]} scale={[r * 1.2, r * 0.8, r]}><sphereGeometry args={[1, 20, 14]} /></mesh>)}</group>; };
export const Tree: React.FC<{ p: [number, number, number]; s?: number; seed?: number }> = ({ p, s = 1, seed = 1 }) => {
  const M = useMemo(() => ({ trunk: std({ color: "#5b4130", roughness: 0.9 }), leaf: [std({ color: "#45a832", roughness: 0.8 }), std({ color: "#62c244", roughness: 0.8 }), std({ color: "#38952a", roughness: 0.8 })] }), []);
  const r = rnd(seed * 97 + 5); const blobs = Array.from({ length: 7 }, () => [(r() - 0.5) * 1.6, 2.6 + r() * 1.6, (r() - 0.5) * 1.6, 0.8 + r() * 0.5]);
  return <group position={p} scale={s}><mesh material={M.trunk} position={[0, 1.3, 0]} castShadow><cylinderGeometry args={[0.12, 0.2, 2.6, 8]} /></mesh>{blobs.map(([x, y, z, rr], i) => <mesh key={i} material={M.leaf[i % 3]} position={[x, y, z]} scale={rr} castShadow><icosahedronGeometry args={[1, 2]} /></mesh>)}</group>;
};
const Building: React.FC<{ p: [number, number, number]; w: number; d: number; h: number; ry?: number }> = ({ p, w, d, h, ry = 0 }) => {
  const M = useMemo(() => ({ wall: std({ map: T().facade, roughness: 0.85 }), roof: std({ map: T().slate, roughness: 0.6, metalness: 0.1 }), chim: std({ color: "#c8603a", roughness: 0.9 }), ledge: std({ color: "#f6e6c4", roughness: 0.8 }) }), []);
  return <group position={p} rotation={[0, ry, 0]}>
    <mesh material={M.wall} position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[w, h, d]} /></mesh>
    {[h * 5 / 6, h].map((y) => <mesh key={y} material={M.ledge} position={[0, y, 0]} castShadow><boxGeometry args={[w + 0.5, 0.35, d + 0.5]} /></mesh>)}
    <mesh material={M.roof} position={[0, h + 1.4, 0]} rotation={[0, Math.PI / 4, 0]} scale={[w * 0.707, 1, d * 0.707]}><cylinderGeometry args={[0.72, 1.02, 2.8, 4, 1]} /></mesh>
    {[-0.3, 0.3].map((k) => <mesh key={k} material={M.chim} position={[w * k, h + 2.9, d * 0.2]}><boxGeometry args={[0.6, 1.4, 0.6]} /></mesh>)}
  </group>;
};
const Lamp: React.FC<{ p: [number, number, number] }> = ({ p }) => { const M = useMemo(() => ({ iron: std({ color: "#1f2a24", roughness: 0.5, metalness: 0.6 }), glass: std({ color: "#fff4d0", emissive: new THREE.Color("#6a5a30"), roughness: 0.2 }) }), []);
  return <group position={p}><mesh material={M.iron} position={[0, 1.8, 0]} castShadow><cylinderGeometry args={[0.04, 0.08, 3.6, 8]} /></mesh><mesh material={M.iron} position={[0, 0.15, 0]}><cylinderGeometry args={[0.14, 0.18, 0.3, 8]} /></mesh><mesh material={M.glass} position={[0, 3.75, 0]}><cylinderGeometry args={[0.16, 0.1, 0.35, 6]} /></mesh><mesh material={M.iron} position={[0, 4.0, 0]}><coneGeometry args={[0.2, 0.18, 6]} /></mesh></group>; };
const Bench: React.FC<{ p: [number, number, number]; ry?: number }> = ({ p, ry = 0 }) => { const M = useMemo(() => ({ wood: std({ map: T().wood, color: "#9a6a3e", roughness: 0.8 }), iron: std({ color: "#1f2a24", roughness: 0.5, metalness: 0.6 }) }), []);
  return <group position={p} rotation={[0, ry, 0]}>{[0, 0.12, 0.24].map((z) => <mesh key={z} material={M.wood} position={[0, 0.45, z]} castShadow><boxGeometry args={[1.6, 0.04, 0.1]} /></mesh>)}{[0.55, 0.7].map((y) => <mesh key={y} material={M.wood} position={[0, y, 0.33]} rotation={[0.2, 0, 0]}><boxGeometry args={[1.6, 0.1, 0.04]} /></mesh>)}{[-0.7, 0.7].map((x) => <mesh key={x} material={M.iron} position={[x, 0.3, 0.15]}><boxGeometry args={[0.05, 0.6, 0.45]} /></mesh>)}</group>; };

export const Paris: React.FC<{ t: number }> = ({ t }) => {
  const M = useMemo(() => ({ grass: std({ map: T().grass, roughness: 0.95 }), gravel: std({ map: T().gravel, roughness: 1 }) }), []);
  const blocks = useMemo(() => { const out: { p: [number, number, number]; w: number; d: number; h: number; ry: number }[] = []; const r = rnd(33);
    for (const sx of [-1, 1]) for (let z = 30; z > -120; z -= 13) out.push({ p: [sx * (26 + r() * 3), 0, z], w: 12, d: 10 + r() * 2, h: 15 + r() * 4, ry: sx * Math.PI / 2 });
    for (let x = -60; x <= 60; x += 14) out.push({ p: [x, 0, -125 - r() * 6], w: 13, d: 10, h: 16 + r() * 4, ry: 0 });
    return out; }, []);
  return (
    <group>
      <Sky />
      <mesh material={M.grass} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[600, 600]} /></mesh>
      <mesh material={M.gravel} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, -20]} receiveShadow><planeGeometry args={[5, 80]} /></mesh>
      <mesh material={M.gravel} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, -35]} receiveShadow><planeGeometry args={[34, 34]} /></mesh>
      {blocks.map((b, i) => <Building key={i} {...b} />)}
      {Array.from({ length: 12 }, (_, i) => [-1, 1].map((sx) => <Tree key={`${i}${sx}`} p={[sx * (7 + (i % 2) * 2.5), 0, 10 - i * 4.5]} s={1.15} seed={i * 2 + (sx > 0 ? 1 : 0)} />))}
      {Array.from({ length: 6 }, (_, i) => [-1, 1].map((sx) => <Lamp key={`${i}${sx}`} p={[sx * 3.1, 0, 6 - i * 7]} />))}
      <Bench p={[-3.6, 0, -1.5]} ry={Math.PI / 2} /><Bench p={[3.6, 0, -4.5]} ry={-Math.PI / 2} />
      {[[-80, 70, -260, 9], [60, 85, -300, 11], [10, 100, -320, 8], [-140, 60, -200, 10], [140, 75, -220, 9]].map(([x, y, z, s], i) => <Cloud key={i} p={[x + t * 0.8, y, z]} s={s} />)}
    </group>
  );
};

// ---------- café terrace ----------
export const BistroChair: React.FC<{ p: [number, number, number]; ry?: number }> = ({ p, ry = 0 }) => { const M = useMemo(() => ({ seat: std({ map: T().rattan, roughness: 0.9 }), frame: std({ color: "#2b1d14", roughness: 0.5, metalness: 0.2 }) }), []);
  return <group position={p} rotation={[0, ry, 0]}>
    <mesh material={M.seat} position={[0, 0.45, 0]} castShadow><cylinderGeometry args={[0.21, 0.21, 0.04, 20]} /></mesh>
    {[[-0.15, 0.15], [0.15, 0.15], [-0.15, -0.15], [0.15, -0.15]].map(([x, z], i) => <mesh key={i} material={M.frame} position={[x, 0.22, z]} rotation={[z * 0.3, 0, -x * 0.3]}><cylinderGeometry args={[0.015, 0.015, 0.46, 6]} /></mesh>)}
    <mesh material={M.frame} position={[0, 0.72, -0.2]} rotation={[0.12, 0, 0]}><torusGeometry args={[0.19, 0.018, 6, 20, Math.PI]} /></mesh>
    <mesh material={M.seat} position={[0, 0.74, -0.2]} rotation={[0.12, 0, 0]}><boxGeometry args={[0.34, 0.12, 0.02]} /></mesh>
    {[-0.19, 0.19].map((x) => <mesh key={x} material={M.frame} position={[x, 0.6, -0.2]}><cylinderGeometry args={[0.016, 0.016, 0.3, 6]} /></mesh>)}
  </group>; };
export const BistroTable: React.FC<{ p: [number, number, number]; cup?: boolean }> = ({ p, cup }) => { const M = useMemo(() => ({ top: std({ map: T().marble, roughness: 0.35 }), iron: std({ color: "#1d1d20", roughness: 0.4, metalness: 0.7 }), cup: std({ color: "#ffffff", roughness: 0.3 }), coffee: std({ color: "#3a2214", roughness: 0.2 }) }), []);
  return <group position={p}><mesh material={M.top} position={[0, 0.74, 0]} castShadow receiveShadow><cylinderGeometry args={[0.36, 0.36, 0.03, 32]} /></mesh><mesh material={M.iron} position={[0, 0.37, 0]}><cylinderGeometry args={[0.025, 0.03, 0.72, 8]} /></mesh><mesh material={M.iron} position={[0, 0.02, 0]}><cylinderGeometry args={[0.22, 0.24, 0.04, 16]} /></mesh>
    {cup && <group position={[0.14, 0.76, 0.08]}><mesh material={M.cup} position={[0, 0.003, 0]}><cylinderGeometry args={[0.07, 0.07, 0.008, 20]} /></mesh><mesh material={M.cup} position={[0, 0.035, 0]}><cylinderGeometry args={[0.04, 0.032, 0.06, 16]} /></mesh><mesh material={M.coffee} position={[0, 0.064, 0]}><cylinderGeometry args={[0.036, 0.036, 0.004, 16]} /></mesh></group>}
  </group>; };
const Planter: React.FC<{ p: [number, number, number] }> = ({ p }) => { const M = useMemo(() => ({ box: std({ map: T().wood, color: "#b58a5a", roughness: 0.8 }), leaf: std({ color: "#4f8f3a", roughness: 0.85 }), flower: std({ color: "#ff3d5a", roughness: 0.7 }) }), []);
  return <group position={p}><mesh material={M.box} position={[0, 0.25, 0]} castShadow><boxGeometry args={[1.0, 0.5, 0.4]} /></mesh>{[-0.3, 0, 0.3].map((x, i) => <mesh key={x} material={M.leaf} position={[x, 0.62, 0]} scale={[0.26, 0.24 + i * 0.03, 0.2]}><icosahedronGeometry args={[1, 2]} /></mesh>)}{[-0.35, -0.1, 0.15, 0.35].map((x) => <mesh key={x} material={M.flower} position={[x, 0.78, 0.12]} scale={0.05}><sphereGeometry args={[1, 8, 6]} /></mesh>)}</group>; };

export const Cafe: React.FC = () => {
  const M = useMemo(() => ({ floor: std({ map: T().pavers, roughness: 0.9 }), wall: std({ map: T().facade, roughness: 0.85 }), green: std({ color: "#17775a", roughness: 0.5 }), glass: std({ color: "#3a6a8a", roughness: 0.08, metalness: 0.6, transparent: true, opacity: 0.55 }), gold: std({ color: "#d9a640", roughness: 0.35, metalness: 0.8 }), awning: std({ map: T().stripes, roughness: 0.8, side: THREE.DoubleSide }), chalk: std({ map: T().chalk, roughness: 0.9 }), easel: std({ color: "#5a3a22", roughness: 0.8 }), warm: std({ color: "#9a6238", emissive: new THREE.Color("#5a3016"), roughness: 0.7 }), bottleG: std({ color: "#1f9a52", roughness: 0.2 }), bottleR: std({ color: "#c0283a", roughness: 0.2 }), bottleY: std({ color: "#f0b030", roughness: 0.2 }), bulb: std({ color: "#fff3c8", emissive: new THREE.Color("#ffc860"), emissiveIntensity: 0.9 }) }), []);
  const sign = useMemo(() => std({ map: tex(512, 96, (x) => { x.fillStyle = "#17775a"; x.fillRect(0, 0, 512, 96); x.fillStyle = "#e8c06a"; x.font = "bold 64px serif"; x.textAlign = "center"; x.fillText("C A F É", 256, 72); }), roughness: 0.5 }), []);
  return (
    <group>
      <Sky />
      <mesh material={M.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 40]} /></mesh>
      {/* building: stone upper floors, green shop front with big windows */}
      <mesh material={M.wall} position={[0, 9, -3.4]} receiveShadow><boxGeometry args={[24, 18, 0.6]} /></mesh>
      <mesh material={M.green} position={[0, 1.75, -3.0]} receiveShadow><boxGeometry args={[24, 3.5, 0.3]} /></mesh>
      {[-6, -3, 0, 3, 6].map((x) => <group key={x} position={[x, 1.6, -2.66]}><mesh material={M.glass}><boxGeometry args={[2.3, 2.6, 0.04]} /></mesh><mesh material={M.green} position={[0, 0, 0.03]}><boxGeometry args={[0.06, 2.6, 0.04]} /></mesh><mesh material={M.green} position={[0, 0.5, 0.03]}><boxGeometry args={[2.3, 0.06, 0.04]} /></mesh></group>)}
      {[-6, -3, 0, 3, 6].map((x) => <group key={`s${x}`} position={[x, 0, -2.76]}><mesh material={M.warm} position={[0, 1.55, -0.07]}><boxGeometry args={[2.25, 2.5, 0.02]} /></mesh>{[1.2, 1.9].map((y) => <group key={y}><mesh material={M.easel} position={[0, y, 0]}><boxGeometry args={[2.1, 0.04, 0.12]} /></mesh>{Array.from({ length: 7 }, (_, i) => <mesh key={i} material={[M.bottleG, M.bottleR, M.bottleY][(i + Math.round(x)) % 3]} position={[-0.9 + i * 0.3, y + 0.13, 0]}><cylinderGeometry args={[0.035, 0.045, 0.22, 8]} /></mesh>)}</group>)}</group>)}
      {Array.from({ length: 25 }, (_, i) => { const x = -9 + i * 0.75; return <mesh key={`b${i}`} material={M.bulb} position={[x, 2.72 - Math.abs(Math.sin(i * 1.57)) * 0.12, -1.25]} scale={0.045}><sphereGeometry args={[1, 8, 6]} /></mesh>; })}
      <mesh material={M.easel} position={[0, 2.68, -1.25]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.005, 0.005, 19, 4]} /></mesh>
      <mesh material={sign} position={[0, 3.25, -2.83]}><planeGeometry args={[3.2, 0.6]} /></mesh>
      <mesh material={M.gold} position={[0, 3.25, -2.84]}><boxGeometry args={[3.35, 0.72, 0.02]} /></mesh>
      <mesh material={M.awning} position={[0, 3.55, -2.1]} rotation={[0.45, 0, 0]} castShadow><planeGeometry args={[24, 1.9]} /></mesh>
      {/* terrace */}
      <BistroTable p={[0.45, 0, 0.25]} cup />
      <BistroChair p={[-0.32, 0, 0.2]} ry={0.25} />
      <BistroTable p={[-2.6, 0, -1.4]} cup /><BistroChair p={[-2.0, 0, -1.4]} ry={-1.4} /><BistroChair p={[-3.2, 0, -1.3]} ry={1.6} />
      <BistroTable p={[2.4, 0, -1.6]} /><BistroChair p={[1.8, 0, -1.6]} ry={1.6} /><BistroChair p={[3.0, 0, -1.7]} ry={-1.5} />
      <BistroTable p={[-1.5, 0, 2.6]} />
      <Planter p={[-4.5, 0, -2.4]} /><Planter p={[4.6, 0, -2.4]} />
      <group position={[1.3, 0, -2.2]} rotation={[0, -0.3, 0]}><mesh material={M.chalk} position={[0, 0.85, 0]} rotation={[-0.15, 0, 0]}><boxGeometry args={[0.55, 0.78, 0.03]} /></mesh>{[-0.25, 0.25].map((x) => <mesh key={x} material={M.easel} position={[x, 0.6, 0.02]} rotation={[-0.15, 0, 0]}><boxGeometry args={[0.04, 1.2, 0.04]} /></mesh>)}</group>
      <Lamp p={[5.5, 0, 1.0]} /><Tree p={[-6.5, 0, 1.5]} s={1.2} seed={4} />
    </group>
  );
};

// ---------- hotel dining room ----------
export const Hotel: React.FC = () => {
  const M = useMemo(() => ({ floor: std({ map: T().parquet, roughness: 0.45 }), damask: std({ map: T().damask, roughness: 0.85 }), panel: std({ map: T().panel, roughness: 0.6 }), gold: std({ color: "#d4a548", roughness: 0.3, metalness: 0.85 }), cream: std({ color: "#efe3c8", roughness: 0.7 }), cloth: std({ color: "#ece6d8", roughness: 0.9 }), curtain: std({ color: "#8d1e2a", roughness: 0.9 }), sky: std({ color: "#bfe0f6", emissive: new THREE.Color("#7fa8c8"), roughness: 0.3 }), glass: new THREE.MeshPhysicalMaterial({ color: "#e8f4ff", roughness: 0.05, transmission: 0.6, transparent: true, opacity: 0.55 }), wine: std({ color: "#6a0f1c", roughness: 0.2 }), plate: std({ color: "#e6e4de", roughness: 0.5 }), bulb: std({ color: "#fff1c4", emissive: new THREE.Color("#ffcf7a"), emissiveIntensity: 1.2 }), paint: std({ map: T().painting, roughness: 0.8 }), candle: std({ color: "#f6efe0", roughness: 0.6 }) }), []);
  const wall = (z: number, x: number, ry: number, w: number) => <group position={[x, 0, z]} rotation={[0, ry, 0]}>
    <mesh material={M.panel} position={[0, 0.6, 0]} receiveShadow><boxGeometry args={[w, 1.2, 0.2]} /></mesh>
    <mesh material={M.gold} position={[0, 1.22, 0.06]}><boxGeometry args={[w, 0.06, 0.12]} /></mesh>
    <mesh material={M.damask} position={[0, 3.2, -0.02]} receiveShadow><boxGeometry args={[w, 4, 0.16]} /></mesh>
    <mesh material={M.cream} position={[0, 5.1, 0.08]}><boxGeometry args={[w, 0.25, 0.3]} /></mesh>
  </group>;
  return (
    <group>
      <mesh material={M.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /></mesh>
      {wall(-4, 0, 0, 16)}{wall(0, -6, Math.PI / 2, 12)}{wall(0, 6, -Math.PI / 2, 12)}
      {[-4.2, -1.4, 1.4, 4.2].map((x) => <mesh key={x} material={M.cream} position={[x, 2.6, -3.82]} castShadow><boxGeometry args={[0.35, 5.2, 0.2]} /></mesh>)}
      {[-2.8, 2.8].map((x) => <group key={x} position={[x, 0, -3.86]}>
        <mesh material={M.sky} position={[0, 2.7, 0]}><boxGeometry args={[1.5, 3.0, 0.02]} /></mesh>
        <mesh material={M.cream} position={[0, 2.7, 0.03]}><boxGeometry args={[0.06, 3.0, 0.04]} /></mesh>{[2.0, 3.0, 4.0].map((y) => <mesh key={y} material={M.cream} position={[0, y, 0.03]}><boxGeometry args={[1.5, 0.05, 0.04]} /></mesh>)}
        {[-1, 1].map((s) => <group key={s} position={[s * 0.85, 2.55, 0.12]}>{Array.from({ length: 5 }, (_, i) => <mesh key={i} material={M.curtain} position={[(i - 2) * 0.09 * s, 0, 0]} castShadow><cylinderGeometry args={[0.07, 0.1, 5.0, 10]} /></mesh>)}</group>)}
        <mesh material={M.gold} position={[0, 5.0, 0.15]}><cylinderGeometry args={[0.04, 0.04, 2.2, 8]} /></mesh>
      </group>)}
      <group position={[0, 2.75, -3.8]}><mesh material={M.gold}><boxGeometry args={[1.5, 1.1, 0.08]} /></mesh><mesh material={M.paint} position={[0, 0, 0.045]}><planeGeometry args={[1.3, 0.9]} /></mesh></group>
      {[-4.2, -1.4, 1.4, 4.2].map((x) => <group key={`sc${x}`} position={[x, 2.4, -3.6]}><mesh material={M.gold}><cylinderGeometry args={[0.05, 0.08, 0.25, 8]} /></mesh><mesh material={M.bulb} position={[0, 0.2, 0]} scale={[0.08, 0.12, 0.08]}><sphereGeometry args={[1, 10, 8]} /></mesh><pointLight position={[0, 0.3, 0.3]} intensity={1.6} distance={4} decay={1.5} color="#ffcf8a" /></group>)}
      {/* long dining table */}
      <mesh material={M.cloth} position={[0, 0.74, -0.3]} castShadow receiveShadow><boxGeometry args={[1.3, 0.05, 3.7]} /></mesh>
      <mesh material={M.cloth} position={[0, 0.45, -0.3]}><boxGeometry args={[1.32, 0.6, 3.72]} /></mesh>
      {[-1.2, 0, 1.2].map((z) => [-0.4, 0.4].map((x) => <group key={`${x}${z}`} position={[x, 0.77, z - 0.3]}><mesh material={M.plate}><cylinderGeometry args={[0.13, 0.11, 0.015, 24]} /></mesh><group position={[-Math.sign(x) * -0.18, 0, -0.18]}><mesh material={M.glass} position={[0, 0.1, 0]}><cylinderGeometry args={[0.035, 0.02, 0.1, 12]} /></mesh><mesh material={M.wine} position={[0, 0.07, 0]}><cylinderGeometry args={[0.026, 0.02, 0.04, 12]} /></mesh><mesh material={M.glass} position={[0, 0.03, 0]}><cylinderGeometry args={[0.006, 0.006, 0.06, 6]} /></mesh></group></group>))}
      {[-0.9, 0.5].map((z) => <group key={z} position={[0, 0.77, z]}><mesh material={M.gold} position={[0, 0.12, 0]}><cylinderGeometry args={[0.02, 0.06, 0.24, 10]} /></mesh>{[-0.1, 0, 0.1].map((x) => <group key={x} position={[x, 0.3, 0]}><mesh material={M.candle}><cylinderGeometry args={[0.012, 0.012, 0.12, 8]} /></mesh><mesh material={M.bulb} position={[0, 0.08, 0]} scale={[0.012, 0.022, 0.012]}><sphereGeometry args={[1, 8, 6]} /></mesh></group>)}<mesh material={M.gold} position={[0, 0.24, 0]}><boxGeometry args={[0.22, 0.015, 0.015]} /></mesh></group>)}
      {/* chandelier */}
      <group position={[0, 3.3, -0.4]}>
        <mesh material={M.gold} position={[0, 1.0, 0]}><cylinderGeometry args={[0.012, 0.012, 2, 6]} /></mesh>
        <mesh material={M.gold} rotation={[Math.PI / 2, 0, 0]}><torusGeometry args={[0.55, 0.03, 8, 40]} /></mesh>
        <mesh material={M.gold} rotation={[Math.PI / 2, 0, 0]} position={[0, 0.25, 0]}><torusGeometry args={[0.3, 0.025, 8, 32]} /></mesh>
        <mesh material={M.gold} position={[0, -0.1, 0]}><sphereGeometry args={[0.1, 16, 12]} /></mesh>
        {Array.from({ length: 10 }, (_, i) => { const a = i * Math.PI / 5; return <mesh key={i} material={M.bulb} position={[Math.cos(a) * 0.55, 0.1, Math.sin(a) * 0.55]} scale={[0.035, 0.06, 0.035]}><sphereGeometry args={[1, 10, 8]} /></mesh>; })}
        <pointLight position={[0, -0.2, 0]} intensity={6} distance={9} decay={1.6} color="#ffd9a0" />
      </group>
    </group>
  );
};
