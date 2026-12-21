// Ep11 sets: bathroom (mirror POV), kitchen, classroom, Grandpa's living room (fire + lamps), dusk sky dome.
// Real CC0 textures (Poly Haven, from ep9/tex) + canvas-drawn details. Each room sits at its own x so only one is drawn per shot.
import React, { useMemo } from "react";
import * as THREE from "three";
import { Tex, pbr, rnd } from "../ep9/Sets9";

export const BATH = new THREE.Vector3(100, 0, 0);
export const KITCH = new THREE.Vector3(200, 0, 0);
export const SCHOOL = new THREE.Vector3(300, 0, 0);
export const GRAN = new THREE.Vector3(400, 0, 0);

const cvs = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rx = 1, ry = 1) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, ry); t.anisotropy = 8; return t; };
const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.7, ...o });
const tiles = (col: string, grout: string, n = 8, rx = 1, ry = 1) => cvs(512, 512, (x) => { x.fillStyle = grout; x.fillRect(0, 0, 512, 512); const s = 512 / n; const r = rnd(3); for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const c = new THREE.Color(col).offsetHSL(0, 0, (r() - 0.5) * 0.04); x.fillStyle = `#${c.getHexString()}`; x.fillRect(i * s + 3, j * s + 3, s - 6, s - 6); x.fillStyle = "rgba(255,255,255,0.18)"; x.fillRect(i * s + 6, j * s + 6, s * 0.5, 4); } }, rx, ry);
const glow = (draw: (x: CanvasRenderingContext2D) => void, w = 512, h = 512, k = 1) => { const t = cvs(w, h, draw); return new THREE.MeshStandardMaterial({ map: t, emissive: new THREE.Color("#ffffff"), emissiveMap: t, emissiveIntensity: k, roughness: 1 }); };

// inward-facing box room: floor, ceiling, 4 walls (single sided, so a camera outside a wall sees through it)
const Room: React.FC<{ w: number; d: number; h: number; floor: THREE.Material; wall: THREE.Material; wallB?: THREE.Material; ceil?: THREE.Material }> = ({ w, d, h, floor, wall, wallB, ceil }) => <group>
  <mesh material={floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[w, d]} /></mesh>
  <mesh material={ceil ?? wall} rotation={[Math.PI / 2, 0, 0]} position={[0, h, 0]}><planeGeometry args={[w, d]} /></mesh>
  <mesh material={wallB ?? wall} position={[0, h / 2, -d / 2]} receiveShadow><planeGeometry args={[w, h]} /></mesh>
  <mesh material={wall} position={[0, h / 2, d / 2]} rotation={[0, Math.PI, 0]} receiveShadow><planeGeometry args={[w, h]} /></mesh>
  <mesh material={wall} position={[-w / 2, h / 2, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow><planeGeometry args={[d, h]} /></mesh>
  <mesh material={wall} position={[w / 2, h / 2, 0]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><planeGeometry args={[d, h]} /></mesh>
</group>;

const skyCanvas = (top: string, mid: string, bot: string, sun?: string) => (x: CanvasRenderingContext2D) => { const g = x.createLinearGradient(0, 0, 0, 512); g.addColorStop(0, top); g.addColorStop(0.6, mid); g.addColorStop(1, bot); x.fillStyle = g; x.fillRect(0, 0, 512, 512);
  if (sun) { const r = x.createRadialGradient(330, 380, 10, 330, 380, 160); r.addColorStop(0, sun); r.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = r; x.fillRect(0, 0, 512, 512); }
  x.fillStyle = "rgba(255,255,255,0.75)"; [[90, 120, 70], [180, 100, 50], [380, 160, 80], [450, 140, 40]].forEach(([cx, cy, r]) => { x.beginPath(); x.ellipse(cx, cy, r, r * 0.35, 0, 0, 7); x.fill(); }); };
// a window: frame + glowing sky behind + mullions + optional curtains
const Window: React.FC<{ p: [number, number, number]; ry?: number; w?: number; h?: number; sky: THREE.Material; frame: THREE.Material; curtain?: THREE.Material }> = ({ p, ry = 0, w = 1.4, h = 1.3, sky, frame, curtain }) => <group position={p} rotation={[0, ry, 0]}>
  <mesh material={sky} position={[0, 0, 0.005]}><planeGeometry args={[w, h]} /></mesh>
  {[[0, h / 2, w + 0.12, 0.08], [0, -h / 2, w + 0.12, 0.08], [0, 0, w, 0.04]].map(([x, y, ww, hh], i) => <mesh key={i} material={frame} position={[x, y, 0.04]} castShadow><boxGeometry args={[ww, hh, 0.08]} /></mesh>)}
  {[-w / 2, 0, w / 2].map((x, i) => <mesh key={`v${i}`} material={frame} position={[x, 0, 0.04]} castShadow><boxGeometry args={[i === 1 ? 0.04 : 0.08, h, 0.08]} /></mesh>)}
  <mesh material={frame} position={[0, -h / 2 - 0.04, 0.12]}><boxGeometry args={[w + 0.3, 0.05, 0.22]} /></mesh>
  {curtain && [-1, 1].map((s) => <mesh key={s} material={curtain} position={[s * (w / 2 + 0.12), -0.05, 0.14]} castShadow><boxGeometry args={[0.38, h + 0.4, 0.05]} /></mesh>)}
</group>;

// ---------------- bathroom: we look out of the mirror (camera sits in the mirror plane z = +1.5) ----------------
export const Bathroom: React.FC<{ T: Tex; night: number }> = ({ T, night }) => {
  const M = useMemo(() => ({
    wallTile: std({ map: tiles("#bfe6e4", "#e8f2f0", 10, 3, 1.2), roughness: 0.22, metalness: 0.05 }),
    paint: pbr(T, "plastered_wall_04", 2, 1, { color: "#f4e6c8", roughness: 0.9 }),
    floor: std({ map: tiles("#3a5a7a", "#c8d4dc", 6, 3, 3), roughness: 0.35 }),
    white: std({ color: "#fbfbf8", roughness: 0.18, metalness: 0.05 }), chrome: std({ color: "#dfe4ea", roughness: 0.12, metalness: 1 }),
    towel: std({ color: "#f2a33a", roughness: 1 }), towel2: std({ color: "#5aa8e0", roughness: 1 }), curtain: std({ color: "#ffe28a", roughness: 0.9, side: THREE.DoubleSide }),
    door: pbr(T, "dark_wooden_planks", 1, 2, { color: "#e8d8c0", roughness: 0.6 }), frame: std({ color: "#ffffff", roughness: 0.5 }),
    sky: glow(skyCanvas("#7fb8ee", "#cfe6fa", "#fff4dc", "rgba(255,236,190,0.9)"), 512, 512, 0.55),
    duck: std({ color: "#ffd52a", roughness: 0.4 }), beak: std({ color: "#ff7a2a", roughness: 0.5 }), plant: std({ color: "#4fa83a", roughness: 0.8 }), pot: std({ color: "#d97a4a", roughness: 0.7 }),
    cup: std({ color: "#ff6a8a", roughness: 0.35 }), brush: std({ color: "#3ac0a0", roughness: 0.4 }), brush2: std({ color: "#7a6ad8", roughness: 0.4 }),
  }), [T]);
  return <group position={BATH.toArray()}>
    <Room w={3.2} d={3.0} h={2.7} floor={M.floor} wall={M.paint} />
    {/* tiled lower walls */}
    <mesh material={M.wallTile} position={[0, 0.7, -1.49]}><planeGeometry args={[3.2, 1.4]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.wallTile} position={[s * 1.59, 0.7, 0]} rotation={[0, -s * Math.PI / 2, 0]}><planeGeometry args={[3.0, 1.4]} /></mesh>)}
    {/* window on back wall + door */}
    <Window p={[0.55, 1.75, -1.49]} sky={M.sky} frame={M.frame} w={1.0} h={0.9} />
    <mesh material={M.door} position={[1.58, 1.05, -0.4]} rotation={[0, -Math.PI / 2, 0]}><boxGeometry args={[0.85, 2.1, 0.05]} /></mesh>
    <mesh material={M.chrome} position={[1.52, 1.0, -0.1]}><sphereGeometry args={[0.04, 12, 8]} /></mesh>
    {/* bathtub + curtain on the left */}
    <mesh material={M.white} position={[-1.05, 0.28, -0.6]} castShadow receiveShadow><boxGeometry args={[1.0, 0.56, 1.75]} /></mesh>
    <mesh material={M.chrome} position={[-0.56, 2.05, -0.6]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.015, 0.015, 1.8, 8]} /></mesh>
    {Array.from({ length: 7 }, (_, i) => <mesh key={i} material={M.curtain} position={[-0.56 + (i % 2) * 0.05, 1.32, -1.35 + i * 0.13]} rotation={[0, Math.PI / 2 + (i % 2 ? 0.5 : -0.5), 0]}><planeGeometry args={[0.16, 1.45]} /></mesh>)}
    <group position={[-0.8, 0.6, 0.12]}><mesh material={M.duck}><sphereGeometry args={[0.07, 16, 12]} /></mesh><mesh material={M.duck} position={[0.05, 0.06, 0]}><sphereGeometry args={[0.045, 16, 12]} /></mesh><mesh material={M.beak} position={[0.1, 0.055, 0]} rotation={[0, 0, -Math.PI / 2]}><coneGeometry args={[0.02, 0.05, 8]} /></mesh></group>
    {/* towel rack on the back wall */}
    <mesh material={M.chrome} position={[-0.6, 1.55, -1.44]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.015, 0.015, 0.8, 8]} /></mesh>
    <mesh material={M.towel} position={[-0.75, 1.3, -1.43]} castShadow><boxGeometry args={[0.38, 0.55, 0.05]} /></mesh>
    <mesh material={M.towel2} position={[-0.38, 1.32, -1.43]} castShadow><boxGeometry args={[0.3, 0.5, 0.05]} /></mesh>
    <group position={[1.25, 0, -1.25]}><mesh material={M.pot} position={[0, 0.2, 0]} castShadow><cylinderGeometry args={[0.16, 0.12, 0.4, 14]} /></mesh>{[0, 1, 2, 3, 4].map((i) => <mesh key={i} material={M.plant} position={[Math.cos(i * 1.3) * 0.08, 0.6, Math.sin(i * 1.3) * 0.08]} rotation={[Math.cos(i * 1.3) * 0.5, 0, Math.sin(i * 1.3) * 0.5]} castShadow><coneGeometry args={[0.05, 0.6, 6]} /></mesh>)}</group>
    {/* sink right under the mirror (foreground) */}
    <mesh material={M.white} position={[0, 0.82, 1.28]} castShadow><boxGeometry args={[0.9, 0.12, 0.44]} /></mesh>
    <mesh material={M.chrome} position={[0, 0.98, 1.42]} rotation={[Math.PI / 2.4, 0, 0]}><cylinderGeometry args={[0.02, 0.02, 0.22, 10]} /></mesh>
    <group position={[0.34, 0.88, 1.36]}><mesh material={M.cup}><cylinderGeometry args={[0.045, 0.04, 0.12, 14]} /></mesh><mesh material={M.brush2} position={[0.01, 0.1, 0]} rotation={[0, 0, 0.2]}><boxGeometry args={[0.015, 0.18, 0.015]} /></mesh></group>
    <pointLight position={[0.55, 1.75, -1.2]} intensity={2.5 * (1 - night)} color="#fff0d8" distance={5} />
    <pointLight position={[0, 2.5, 0.6]} intensity={3.5 * (0.4 + 0.6 * night)} color="#ffe6c4" distance={6} />
  </group>;
};

// ---------------- kitchen ----------------
export const Kitchen: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({
    floor: pbr(T, "wood_floor", 3, 3, { roughness: 0.55, color: "#e8c8a0" }), wall: pbr(T, "plastered_wall_04", 3, 1.5, { color: "#fde2a8", roughness: 0.9 }),
    tile: std({ map: tiles("#ffffff", "#d8d0c8", 10, 4, 0.6), roughness: 0.2 }), cab: std({ color: "#7ac0a8", roughness: 0.5 }), top: pbr(T, "rough_wood", 2, 1, { color: "#d8a878", roughness: 0.5 }),
    fridge: std({ color: "#f4f4f0", roughness: 0.25, metalness: 0.1 }), chrome: std({ color: "#d8dde2", roughness: 0.15, metalness: 1 }), table: pbr(T, "rough_wood", 1, 1, { color: "#c88a58", roughness: 0.6 }),
    frame: std({ color: "#ffffff", roughness: 0.5 }), sky: glow(skyCanvas("#7fb8ee", "#cfe6fa", "#fff4dc"), 512, 512, 0.6), curtain: std({ color: "#e86a5a", roughness: 1 }),
    pot: std({ color: "#c8503a", roughness: 0.35, metalness: 0.4 }), fruit: ["#e8402a", "#f2c230", "#7ac03a"].map((c) => std({ color: c, roughness: 0.4 })), bowl: std({ color: "#3a6ad0", roughness: 0.3 }),
    cloth: std({ map: cvs(256, 256, (x) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.fillStyle = (i + j) % 2 ? "#ffffff" : "#e85a5a"; x.fillRect(i * 32, j * 32, 32, 32); } }, 3, 3), roughness: 0.9 }),
    mag: ["#ff5a7a", "#5ad87a", "#ffd34a", "#5ab4f0"].map((c) => std({ color: c, roughness: 0.5 })),
  }), [T]);
  return <group position={KITCH.toArray()}>
    <Room w={5} d={4.4} h={2.8} floor={M.floor} wall={M.wall} />
    <mesh material={M.tile} position={[0, 1.2, -2.19]}><planeGeometry args={[5, 0.7]} /></mesh>
    {/* counter run on the back wall */}
    <mesh material={M.cab} position={[-0.6, 0.43, -1.9]} castShadow receiveShadow><boxGeometry args={[3.2, 0.86, 0.6]} /></mesh>
    <mesh material={M.top} position={[-0.6, 0.88, -1.88]} castShadow><boxGeometry args={[3.3, 0.05, 0.66]} /></mesh>
    {[-1.8, -1.0, -0.2, 0.6].map((x) => <mesh key={x} material={M.chrome} position={[x + 0.3, 0.7, -1.59]}><boxGeometry args={[0.18, 0.02, 0.02]} /></mesh>)}
    <mesh material={M.cab} position={[-1.2, 2.15, -2.0]} castShadow><boxGeometry args={[1.8, 0.7, 0.36]} /></mesh>
    <Window p={[0.5, 1.75, -2.19]} sky={M.sky} frame={M.frame} curtain={M.curtain} w={1.1} h={0.9} />
    <mesh material={M.pot} position={[-1.3, 1.0, -1.85]} castShadow><cylinderGeometry args={[0.16, 0.14, 0.2, 18]} /></mesh>
    {/* fridge with magnets + a kid's drawing */}
    <mesh material={M.fridge} position={[1.8, 0.95, -1.85]} castShadow><boxGeometry args={[0.8, 1.9, 0.7]} /></mesh>
    <mesh material={M.chrome} position={[1.48, 1.2, -1.49]}><boxGeometry args={[0.03, 0.5, 0.03]} /></mesh>
    {M.mag.map((m, i) => <mesh key={i} material={m} position={[1.65 + (i % 2) * 0.25, 1.55 - Math.floor(i / 2) * 0.3, -1.495]}><circleGeometry args={[0.04, 14]} /></mesh>)}
    {/* table with check cloth + fruit bowl (behind the people) */}
    <group position={[0.2, 0, -0.9]}>
      <mesh material={M.cloth} position={[0, 0.76, 0]} castShadow receiveShadow><boxGeometry args={[1.5, 0.04, 0.9]} /></mesh>
      {[[-0.65, -0.35], [0.65, -0.35], [-0.65, 0.35], [0.65, 0.35]].map(([x, z], i) => <mesh key={i} material={M.table} position={[x, 0.37, z]} castShadow><boxGeometry args={[0.06, 0.74, 0.06]} /></mesh>)}
      <mesh material={M.bowl} position={[0.2, 0.83, 0]}><sphereGeometry args={[0.16, 18, 10, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /></mesh>
      {[[0.15, 0.06], [0.25, -0.05], [0.2, 0.0]].map(([x, z], i) => <mesh key={i} material={M.fruit[i]} position={[x, 0.86 + i * 0.03, z]}><sphereGeometry args={[0.06, 14, 10]} /></mesh>)}
    </group>
    <pointLight position={[0.2, 2.4, -0.6]} intensity={4} color="#fff0d8" distance={7} castShadow />
  </group>;
};

// ---------------- classroom: Milo at the blackboard ----------------
export const School: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({
    floor: pbr(T, "wood_floor", 4, 4, { roughness: 0.5, color: "#d8b088" }), wall: pbr(T, "plastered_wall_04", 3, 1.5, { color: "#cfe8c4", roughness: 0.9 }),
    board: std({ map: cvs(1024, 400, (x) => { x.fillStyle = "#24493a"; x.fillRect(0, 0, 1024, 400); x.fillStyle = "rgba(255,255,255,0.06)"; for (let i = 0; i < 40; i++) x.fillRect(Math.random() * 1024, Math.random() * 400, 120, 6);
      x.fillStyle = "#f4f4ec"; x.font = "bold 92px Comic Sans MS, Georgia"; x.fillText("2 + 2 = 4", 60, 140); x.font = "bold 64px Comic Sans MS, Georgia"; x.fillText("7 x 3 = 21", 80, 260); x.fillStyle = "#ffd34a"; x.fillText("☆ MATH ☆", 620, 120); x.strokeStyle = "#f4f4ec"; x.lineWidth = 6; x.beginPath(); x.arc(800, 280, 70, 0, 6.3); x.stroke(); }), roughness: 0.95 }),
    trim: pbr(T, "rough_wood", 2, 1, { color: "#a86a3a", roughness: 0.6 }), frame: std({ color: "#ffffff", roughness: 0.5 }), sky: glow(skyCanvas("#7fb8ee", "#d6ecfa", "#fff4dc"), 512, 512, 1.0),
    desk: pbr(T, "rough_wood", 1, 1, { color: "#c89060", roughness: 0.6 }), globe: std({ color: "#3a8ae0", roughness: 0.3 }), land: std({ color: "#5ac04a", roughness: 0.5 }), metal: std({ color: "#3a3a44", metalness: 0.8, roughness: 0.3 }),
    paper: ["#ff7a8a", "#ffd34a", "#7ac0ff", "#8ae08a", "#e0a0ff"].map((c) => std({ color: c, roughness: 0.9 })), clock: std({ map: cvs(256, 256, (x) => { x.fillStyle = "#fff"; x.beginPath(); x.arc(128, 128, 120, 0, 7); x.fill(); x.strokeStyle = "#222"; x.lineWidth = 12; x.stroke(); x.lineWidth = 8; x.beginPath(); x.moveTo(128, 128); x.lineTo(128, 50); x.moveTo(128, 128); x.lineTo(190, 140); x.stroke(); }), roughness: 0.5 }),
  }), [T]);
  return <group position={SCHOOL.toArray()}>
    <Room w={7} d={6} h={3} floor={M.floor} wall={M.wall} />
    <mesh material={M.trim} position={[0, 1.55, -2.97]}><boxGeometry args={[3.7, 1.45, 0.04]} /></mesh>
    <mesh material={M.board} position={[0, 1.55, -2.94]}><planeGeometry args={[3.5, 1.3]} /></mesh>
    <mesh material={M.trim} position={[0, 0.86, -2.88]}><boxGeometry args={[3.6, 0.05, 0.14]} /></mesh>
    <Window p={[2.65, 1.7, -2.99]} sky={M.sky} frame={M.frame} w={1.1} h={1.3} />
    <Window p={[-2.65, 1.7, -2.99]} sky={M.sky} frame={M.frame} w={1.1} h={1.3} />
    {M.paper.map((m, i) => <mesh key={i} material={m} position={[-3.48, 1.6 + (i % 2) * 0.5, -2 + i * 0.45]} rotation={[0, Math.PI / 2, (i % 3 - 1) * 0.08]}><planeGeometry args={[0.36, 0.42]} /></mesh>)}
    <mesh material={M.clock} position={[0, 2.62, -2.97]}><circleGeometry args={[0.2, 32]} /></mesh>
    {/* teacher's desk at the side with a globe */}
    <group position={[2.1, 0, -1.9]}><mesh material={M.desk} position={[0, 0.76, 0]} castShadow><boxGeometry args={[1.3, 0.06, 0.7]} /></mesh><mesh material={M.desk} position={[0, 0.38, 0]} castShadow><boxGeometry args={[1.2, 0.74, 0.6]} /></mesh>
      <mesh material={M.metal} position={[-0.3, 0.9, 0]}><cylinderGeometry args={[0.02, 0.06, 0.22, 10]} /></mesh><mesh material={M.globe} position={[-0.3, 1.13, 0]} castShadow><sphereGeometry args={[0.14, 24, 16]} /></mesh><mesh material={M.land} position={[-0.27, 1.16, 0.06]}><sphereGeometry args={[0.07, 12, 8]} /></mesh></group>
    <pointLight position={[0, 2.8, -1]} intensity={4} color="#fff6e8" distance={8} castShadow />
  </group>;
};

// ---------------- Grandpa's living room: fire, lamp, armchair, books, photos ----------------
export const GranRoom: React.FC<{ T: Tex; t: number }> = ({ T, t }) => {
  const M = useMemo(() => ({
    floor: pbr(T, "wood_floor", 3, 3, { roughness: 0.5, color: "#b88050" }),
    wall: std({ map: cvs(256, 256, (x) => { x.fillStyle = "#e9c99a"; x.fillRect(0, 0, 256, 256); x.fillStyle = "#dcb784"; for (let i = 0; i < 8; i++) x.fillRect(i * 32, 0, 12, 256); x.fillStyle = "#c79a64"; for (let i = 0; i < 8; i++) for (let j = 0; j < 4; j++) { x.beginPath(); x.arc(i * 32 + 22, j * 64 + 32, 4, 0, 7); x.fill(); } }, 8, 3), roughness: 0.9 }),
    brick: pbr(T, "red_brick_03", 1.5, 1.2, { color: "#d09080", roughness: 0.9 }), stone: pbr(T, "concrete_floor_02", 1, 0.3, { color: "#d8d0c4", roughness: 0.8 }),
    soot: std({ color: "#1a1410", roughness: 1 }), log: pbr(T, "rough_wood", 1, 1, { color: "#6a4028", roughness: 0.9 }),
    fire1: new THREE.MeshBasicMaterial({ color: "#ffb030" }), fire2: new THREE.MeshBasicMaterial({ color: "#ff6a1a" }), fire3: new THREE.MeshBasicMaterial({ color: "#fff0a0" }),
    leather: pbr(T, "leather", 1.5, 1.5, { color: "#9a3a2a", roughness: 0.45 }), wood: pbr(T, "dark_wooden_planks", 1, 2, { color: "#8a5a38", roughness: 0.55 }),
    rug: std({ map: cvs(512, 256, (x) => { x.fillStyle = "#8a2a3a"; x.fillRect(0, 0, 512, 256); x.strokeStyle = "#e8c070"; x.lineWidth = 14; x.strokeRect(20, 20, 472, 216); x.strokeStyle = "#2a4a7a"; x.lineWidth = 8; x.strokeRect(46, 46, 420, 164); x.fillStyle = "#e8c070"; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(100 + i * 80, 128); x.lineTo(130 + i * 80, 90); x.lineTo(160 + i * 80, 128); x.lineTo(130 + i * 80, 166); x.fill(); } }), roughness: 1 }),
    shade: new THREE.MeshStandardMaterial({ color: "#ffe0a0", emissive: new THREE.Color("#ffb860"), emissiveIntensity: 1.4, roughness: 0.9, side: THREE.DoubleSide }), brass: std({ color: "#c8a050", metalness: 0.9, roughness: 0.3 }),
    books: ["#b8323c", "#3a6fd0", "#3f8a4f", "#e8a23a", "#7a3fa8", "#2a2a33", "#d86a3a"].map((c) => std({ color: c, roughness: 0.7 })),
    frame: std({ color: "#c8a050", metalness: 0.6, roughness: 0.4 }), wframe: std({ color: "#f4ece0", roughness: 0.5 }),
    night: glow(skyCanvas("#1a2050", "#5a4a8a", "#ff9a5a"), 512, 512, 0.9), curtain: std({ color: "#3a6a5a", roughness: 1 }),
    photo1: std({ map: cvs(256, 200, (x) => { x.fillStyle = "#f2e2c0"; x.fillRect(0, 0, 256, 200); x.fillStyle = "#8ac0e8"; x.fillRect(12, 12, 232, 176); x.fillStyle = "#5ab04a"; x.fillRect(12, 140, 232, 48); [[90, 1.0], [160, 0.7]].forEach(([cx, k]) => { x.fillStyle = "#fff"; x.strokeStyle = "#1b1726"; x.lineWidth = 5; x.beginPath(); x.arc(cx, 150 - 70 * k, 22 * k, 0, 7); x.fill(); x.stroke(); x.beginPath(); x.moveTo(cx, 150 - 48 * k); x.lineTo(cx, 170); x.stroke(); }); }), roughness: 0.4 }),
    photo2: std({ map: cvs(200, 256, (x) => { x.fillStyle = "#f2e2c0"; x.fillRect(0, 0, 200, 256); x.fillStyle = "#e8b0b8"; x.fillRect(12, 12, 176, 232); x.fillStyle = "#fff"; x.strokeStyle = "#1b1726"; x.lineWidth = 5; x.beginPath(); x.arc(100, 110, 40, 0, 7); x.fill(); x.stroke(); x.fillStyle = "#7a4a2a"; x.beginPath(); x.arc(100, 90, 40, Math.PI, 0); x.fill(); x.fillStyle = "#ff5a7a"; x.beginPath(); x.arc(150, 200, 18, 0, 7); x.fill(); }), roughness: 0.4 }),
    clock: std({ map: cvs(256, 256, (x) => { x.fillStyle = "#f8f0dc"; x.beginPath(); x.arc(128, 128, 118, 0, 7); x.fill(); x.strokeStyle = "#5a3a20"; x.lineWidth = 14; x.stroke(); x.fillStyle = "#3a2a1a"; for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; x.fillRect(128 + Math.cos(a) * 95 - 5, 128 + Math.sin(a) * 95 - 5, 10, 10); } x.lineWidth = 8; x.beginPath(); x.moveTo(128, 128); x.lineTo(128, 60); x.moveTo(128, 128); x.lineTo(80, 150); x.stroke(); }), roughness: 0.5 }),
  }), [T]);
  const fl = 1 + 0.18 * Math.sin(t * 13) + 0.1 * Math.sin(t * 29 + 1) + 0.06 * Math.sin(t * 47);
  const flames = [[-0.12, 0.26, 0.09, 1], [0.08, 0.3, 0.1, 0], [0.0, 0.36, 0.08, 2], [0.18, 0.22, 0.07, 1], [-0.22, 0.2, 0.06, 0]];
  return <group position={GRAN.toArray()}>
    <Room w={5.4} d={4.6} h={2.8} floor={M.floor} wall={M.wall} />
    {/* fireplace on the back wall (left) */}
    <group position={[-1.15, 0, -2.2]}>
      <mesh material={M.brick} position={[0, 0.65, 0.05]} castShadow receiveShadow><boxGeometry args={[1.5, 1.3, 0.3]} /></mesh>
      <mesh material={M.soot} position={[0, 0.42, 0.16]}><boxGeometry args={[0.8, 0.62, 0.12]} /></mesh>
      <mesh material={M.stone} position={[0, 1.33, 0.12]} castShadow><boxGeometry args={[1.75, 0.08, 0.42]} /></mesh>
      <mesh material={M.stone} position={[0, 0.03, 0.42]} receiveShadow><boxGeometry args={[1.8, 0.06, 0.6]} /></mesh>
      {[-0.12, 0.12].map((x, i) => <mesh key={i} material={M.log} position={[x, 0.17, 0.26]} rotation={[0, i ? 0.4 : -0.4, Math.PI / 2]}><cylinderGeometry args={[0.05, 0.05, 0.45, 10]} /></mesh>)}
      {flames.map(([x, h, r, c], i) => { const k = 1 + 0.25 * Math.sin(t * (9 + i * 3) + i * 2); return <mesh key={i} material={[M.fire1, M.fire2, M.fire3][c]} position={[x + 0.02 * Math.sin(t * 7 + i), 0.2 + (h * k) / 2, 0.3 - i * 0.01]} scale={[1, k, 1]}><coneGeometry args={[r, h, 10]} /></mesh>; })}
      <pointLight position={[0, 0.45, 0.6]} intensity={5.5 * fl} color="#ff9a3a" distance={6} decay={1.6} castShadow shadow-mapSize={[1024, 1024]} />
      {/* mantel things: clock + candles + photos */}
      <mesh material={M.clock} position={[0, 1.62, 0.2]}><circleGeometry args={[0.2, 32]} /></mesh>
      <mesh material={M.frame} position={[-0.52, 1.5, 0.22]}><boxGeometry args={[0.26, 0.24, 0.03]} /></mesh><mesh material={M.photo1} position={[-0.52, 1.5, 0.24]}><planeGeometry args={[0.22, 0.18]} /></mesh>
      <mesh material={M.frame} position={[0.52, 1.52, 0.22]}><boxGeometry args={[0.2, 0.28, 0.03]} /></mesh><mesh material={M.photo2} position={[0.52, 1.52, 0.24]}><planeGeometry args={[0.16, 0.22]} /></mesh>
    </group>
    {/* window with dusk sky + curtains (back wall right) */}
    <Window p={[1.35, 1.6, -2.29]} sky={M.night} frame={M.wframe} curtain={M.curtain} w={1.2} h={1.2} />
    {/* bookshelf on the right wall */}
    <group position={[2.5, 0, -0.9]} rotation={[0, -Math.PI / 2, 0]}>
      <mesh material={M.wood} position={[0, 1.0, 0]} castShadow><boxGeometry args={[1.3, 2.0, 0.34]} /></mesh>
      {[0.3, 0.75, 1.2, 1.65].map((y, r) => Array.from({ length: 9 }, (_, i) => <mesh key={`${r}${i}`} material={M.books[(i * 3 + r) % 7]} position={[-0.52 + i * 0.12, y + 0.14, 0.12]} rotation={[0, 0, i === 6 ? 0.25 : 0]} castShadow><boxGeometry args={[0.09, 0.3 - (i % 3) * 0.03, 0.2]} /></mesh>))}
    </group>
    {/* big framed family photo */}
    <mesh material={M.frame} position={[0.15, 1.75, -2.28]}><boxGeometry args={[0.7, 0.55, 0.04]} /></mesh><mesh material={M.photo1} position={[0.15, 1.75, -2.25]}><planeGeometry args={[0.6, 0.45]} /></mesh>
    {/* armchair (right) + floor lamp */}
    <group position={[1.55, 0, -1.35]} rotation={[0, -0.5, 0]}>
      <mesh material={M.leather} position={[0, 0.25, 0]} castShadow receiveShadow><boxGeometry args={[0.85, 0.5, 0.8]} /></mesh>
      <mesh material={M.leather} position={[0, 0.75, -0.32]} castShadow><boxGeometry args={[0.85, 0.9, 0.2]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} material={M.leather} position={[s * 0.44, 0.55, 0.0]} castShadow><boxGeometry args={[0.16, 0.3, 0.8]} /></mesh>)}
      <mesh material={M.leather} position={[0, 0.55, 0.05]}><boxGeometry args={[0.7, 0.1, 0.65]} /></mesh>
    </group>
    <group position={[2.25, 0, -1.9]}><mesh material={M.brass} position={[0, 0.8, 0]}><cylinderGeometry args={[0.02, 0.02, 1.6, 8]} /></mesh><mesh material={M.brass} position={[0, 0.02, 0]}><cylinderGeometry args={[0.18, 0.2, 0.04, 16]} /></mesh>
      <mesh material={M.shade} position={[0, 1.65, 0]}><cylinderGeometry args={[0.16, 0.28, 0.3, 20, 1, true]} /></mesh><pointLight position={[0, 1.55, 0.1]} intensity={3.2} color="#ffc070" distance={5} decay={1.6} /></group>
    <mesh material={M.rug} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, -0.4]} receiveShadow><planeGeometry args={[3.0, 1.9]} /></mesh>
  </group>;
};

// gradient dome for the dusk street (replaces the day HDRI background)
export const DuskDome: React.FC = () => { const mat = useMemo(() => new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {}, vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }",
  fragmentShader: "varying vec3 vP; void main(){ float h = vP.y; vec3 top = vec3(0.16,0.18,0.42); vec3 mid = vec3(0.62,0.42,0.62); vec3 low = vec3(1.0,0.62,0.36); vec3 c = h > 0.15 ? mix(mid, top, smoothstep(0.15,0.7,h)) : mix(low, mid, smoothstep(-0.05,0.15,h)); float sun = pow(max(0.0, dot(vP, normalize(vec3(-0.2,0.06,-1.0)))), 60.0); c += vec3(1.0,0.75,0.4)*sun*1.2; gl_FragColor = vec4(c,1.0); }" }), []);
  return <mesh material={mat} scale={400}><sphereGeometry args={[1, 32, 16]} /></mesh>; };
