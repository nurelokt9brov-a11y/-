// Ep9 3D sets with real CC0 textures (Poly Haven) — approved style (remark 57).
import React, { useEffect, useMemo, useState } from "react";
import { staticFile, delayRender, continueRender } from "remotion";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";

export const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
export const rnd = (s: number) => { let a = s; return () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; };
export type Tex = Record<string, THREE.Texture>;
const FILES = ["cobblestone_floor_04", "red_brick_03", "rough_wood", "leather", "castle_wall_slates", "concrete_floor_02", "wood_floor", "plastered_wall_04", "dark_wooden_planks"];
export const useTextures = () => {
  const [tex, setTex] = useState<Tex | null>(null);
  const [h] = useState(() => delayRender("textures9"));
  useEffect(() => {
    const L = new THREE.TextureLoader(); const out: Tex = {};
    const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep9/tex/night.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
  return tex;
};
export const rep = (t: THREE.Texture | undefined, x: number, y: number) => { if (!t) return null; const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };
export const pbr = (T: Tex, n: string, rx: number, ry: number, o: THREE.MeshStandardMaterialParameters = {}) => new THREE.MeshStandardMaterial({ map: rep(T[`${n}_diff`], rx, ry), normalMap: rep(T[`${n}_nor_gl`], rx, ry), roughnessMap: rep(T[`${n}_rough`], rx, ry), ...o });
export const EnvSet: React.FC<{ hdr: THREE.Texture; k?: number }> = ({ hdr, k = 0.55 }) => { const { scene } = useThree(); useEffect(() => { scene.environment = hdr; (scene as any).environmentIntensity = k; }, [hdr, scene, k]); return null; };

// ---------------- rainy street ----------------
export const HOME = { x: 7.23, y: 1.4, z: -2.6 };  // lit ground-floor window where the kids wait (right building at z = -1)
export const DOOR = { x: 7.19, z: -8.8 };          // Tommy's front door (right building at z = -10)
export const POLICE_DOOR = { x: -7.19, z: -2.2 };  // police station door (left building at z = -1)
export const Street: React.FC<{ T: Tex; t: number; car?: boolean }> = ({ T, t, car }) => {
  const M = useMemo(() => ({
    cobble: pbr(T, "cobblestone_floor_04", 6, 36, { roughness: 0.45, metalness: 0.15, color: "#8a8a90", normalScale: new THREE.Vector2(1.2, 1.2) }),
    walk: pbr(T, "concrete_floor_02", 2, 40, { roughness: 0.6, color: "#77737c" }),
    brick: pbr(T, "red_brick_03", 3, 4, { roughness: 0.9, color: "#b09088" }),
    brick2: pbr(T, "red_brick_03", 3, 4, { roughness: 0.9, color: "#8a7a86" }),
    wood: pbr(T, "rough_wood", 1, 2, { roughness: 0.8, color: "#6a4a34" }),
    lit: new THREE.MeshStandardMaterial({ color: "#ffcf8a", emissive: new THREE.Color("#ffb860"), emissiveIntensity: 1.6, roughness: 0.4 }),
    dark: new THREE.MeshStandardMaterial({ color: "#10141c", roughness: 0.08, metalness: 0.7 }),
    iron: new THREE.MeshStandardMaterial({ color: "#1c1e22", roughness: 0.4, metalness: 0.8 }),
    lamp: new THREE.MeshStandardMaterial({ color: "#fff0c8", emissive: new THREE.Color("#ffc870"), emissiveIntensity: 3 }),
    puddle: new THREE.MeshStandardMaterial({ color: "#4a5262", roughness: 0.06, metalness: 0.35, transparent: true, opacity: 0.55 }),
    awning: new THREE.MeshStandardMaterial({ color: "#3a5a44", roughness: 0.7, side: THREE.DoubleSide }),
    home: new THREE.MeshStandardMaterial({ color: "#6a4a30", emissive: new THREE.Color("#c07a38"), emissiveIntensity: 0.55, roughness: 0.5 }),
    curtain: new THREE.MeshStandardMaterial({ color: "#8a3a2a", roughness: 0.85 }),
    blue: new THREE.MeshStandardMaterial({ color: "#9ac8ff", emissive: new THREE.Color("#3a8aff"), emissiveIntensity: 2.2 }),
    door: pbr(T, "dark_wooden_planks", 1, 2, { roughness: 0.7, color: "#7a5236" }),
  }), [T]);
  const blds = useMemo(() => { const r = rnd(5); const o: { x: number; z: number; w: number; h: number; side: number; alt: boolean; lit: boolean[] }[] = [];
    for (const side of [-1, 1]) for (let z = 8; z > -70; z -= 9) o.push({ x: side * 7.5, z, w: 8.6, h: 9 + r() * 6, side, alt: r() > 0.5, lit: Array.from({ length: 12 }, () => r() > 0.55) });
    const home = o.find((b) => b.side === 1 && b.z === -1); if (home) home.lit[11] = true;
    return o; }, []);
  const ripples = useMemo(() => { const r = rnd(9); return Array.from({ length: 40 }, () => ({ x: -4 + r() * 8, z: -14 + r() * 20, ph: r(), sp: 1.4 + r() })); }, []);
  const policeSign = useMemo(() => { const c = document.createElement("canvas"); c.width = 512; c.height = 128; const x = c.getContext("2d")!; x.fillStyle = "#0a1a3a"; x.fillRect(0, 0, 512, 128); x.fillStyle = "#e8f2ff"; x.font = "bold 92px Georgia"; x.textAlign = "center"; x.fillText("POLICE", 256, 100); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: tx, emissive: new THREE.Color("#ffffff"), emissiveMap: tx, emissiveIntensity: 1.3 }); }, []);
  return <group>
    <mesh material={M.cobble} rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0, -30]}><planeGeometry args={[11, 180]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.walk} position={[s * 5.4, 0.12, -30]} receiveShadow><boxGeometry args={[3.8, 0.24, 180]} /></mesh>)}
    {[[0.7, 2.0, 1.4, 0.9], [-1.4, -1.5, 2.2, 1.1], [1.6, -6, 1.6, 1.0], [-0.6, -12, 2.4, 1.2], [2.2, 4.5, 1.2, 0.7], [-2.0, -20, 2, 1]].map(([x, z, a, b], i) => <mesh key={i} material={M.puddle} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.004, z]} scale={[a, b, 1]}><circleGeometry args={[1, 40]} /></mesh>)}
    {ripples.map((r, i) => { const k = ((t * r.sp + r.ph) % 1); return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[r.x, 0.01, r.z]} scale={0.02 + k * 0.22}><ringGeometry args={[0.8, 1, 24]} /><meshBasicMaterial color="#c8d8f0" transparent opacity={0.45 * (1 - k)} depthWrite={false} /></mesh>; })}
    {blds.map((b, i) => <group key={i} position={[b.x, 0, b.z]} rotation={[0, -b.side * Math.PI / 2, 0]}>
      <mesh material={b.alt ? M.brick2 : M.brick} position={[0, b.h / 2, -0.01]} castShadow receiveShadow><boxGeometry args={[b.w, b.h, 0.5]} /></mesh>
      {[0, 1, 2].map((fl) => [-2.6, 0, 2.6].map((wx, k) => { const lit = b.lit[fl * 3 + k]; return <group key={`${fl}${k}`} position={[wx, 3.6 + fl * 2.8, 0.26]}><mesh material={M.wood}><boxGeometry args={[1.3, 1.8, 0.08]} /></mesh><mesh material={lit ? M.lit : M.dark} position={[0, 0, 0.05]}><boxGeometry args={[1.1, 1.6, 0.02]} /></mesh><mesh material={M.wood} position={[0, 0, 0.07]}><boxGeometry args={[0.06, 1.6, 0.03]} /></mesh><mesh material={M.wood} position={[0, 0.1, 0.07]}><boxGeometry args={[1.1, 0.06, 0.03]} /></mesh></group>; }))}
      <mesh material={M.wood} position={[1.2, 1.3, 0.27]}><boxGeometry args={[1.4, 2.6, 0.08]} /></mesh>
      <mesh material={M.door} position={[1.2, 1.25, 0.31]}><boxGeometry args={[1.2, 2.45, 0.06]} /></mesh>
      <mesh material={M.iron} position={[1.65, 1.2, 0.36]}><sphereGeometry args={[0.05, 10, 8]} /></mesh>
      <mesh material={M.wood} position={[-1.6, 1.4, 0.26]}><boxGeometry args={[2.6, 1.8, 0.06]} /></mesh>
      <mesh material={b.side === 1 && b.z === -1 ? M.home : b.lit[11] ? M.lit : M.dark} position={[-1.6, 1.4, 0.29]}><boxGeometry args={[2.4, 1.6, 0.03]} /></mesh>
      {b.side === 1 && b.z === -1 && <>{[-1, 1].map((k) => <mesh key={k} material={M.curtain} position={[-1.6 + k * 1.0, 1.4, 0.33]}><boxGeometry args={[0.4, 1.6, 0.03]} /></mesh>)}<mesh material={M.curtain} position={[-1.6, 2.1, 0.34]}><boxGeometry args={[2.4, 0.22, 0.03]} /></mesh><pointLight position={[-1.6, 1.6, 1.2]} intensity={3} distance={4} decay={1.6} color="#ffc070" /></>}
      <mesh material={M.wood} position={[-1.6, 0.56, 0.36]}><boxGeometry args={[2.7, 0.1, 0.22]} /></mesh>
      {b.alt && <mesh material={M.awning} position={[-1.6, 2.6, 0.8]} rotation={[0.45, 0, 0]}><planeGeometry args={[2.8, 1.2]} /></mesh>}
    </group>)}
    {/* police station sign over the left door of the building at z = -1 */}
    <group position={[-7.08, 3.0, -2.2]} rotation={[0, Math.PI / 2, 0]}><mesh material={policeSign}><boxGeometry args={[2.2, 0.55, 0.12]} /></mesh></group>
    <group position={[-6.7, 2.75, -0.9]}><mesh material={M.iron} position={[0, 0.2, 0]}><boxGeometry args={[0.04, 0.4, 0.04]} /></mesh><mesh material={M.blue}><sphereGeometry args={[0.16, 14, 10]} /></mesh><pointLight intensity={6} distance={6} decay={1.6} color="#6aa8ff" /></group>
    {[[-3.9, 1], [3.9, -5], [-3.9, -13], [3.9, -22]].map(([x, z], i) => <group key={i} position={[x, 0, z]}>
      <mesh material={M.iron} position={[0, 2.1, 0]} castShadow><cylinderGeometry args={[0.05, 0.09, 4.2, 10]} /></mesh>
      <mesh material={M.iron} position={[0, 0.2, 0]}><cylinderGeometry args={[0.16, 0.2, 0.4, 10]} /></mesh>
      <mesh material={M.lamp} position={[0, 4.35, 0]}><cylinderGeometry args={[0.18, 0.12, 0.4, 6]} /></mesh>
      <mesh material={M.iron} position={[0, 4.62, 0]}><coneGeometry args={[0.26, 0.22, 6]} /></mesh>
      <pointLight position={[0, 4.2, 0]} intensity={i < 2 ? 22 : 16} distance={15} decay={1.6} color="#ffbe6a" castShadow={i === 0} shadow-mapSize={[1024, 1024]} />
    </group>)}
    {car && <Car p={[2.3, 0, -1.2]} ry={-0.25} />}
  </group>;
};

// ---------------- 1920s car (glossy paint, chrome, spoked wheels) ----------------
export const Car: React.FC<{ p: [number, number, number]; ry?: number }> = ({ p, ry = 0 }) => {
  const M = useMemo(() => ({
    paint: new THREE.MeshPhysicalMaterial({ color: "#1a0c10", roughness: 0.25, metalness: 0.5, clearcoat: 1, clearcoatRoughness: 0.05 }),
    chrome: new THREE.MeshStandardMaterial({ color: "#e8e8ec", roughness: 0.08, metalness: 1 }),
    tire: new THREE.MeshStandardMaterial({ color: "#121212", roughness: 0.9 }),
    glass: new THREE.MeshPhysicalMaterial({ color: "#8aa0b8", roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.55 }),
    head: new THREE.MeshStandardMaterial({ color: "#fff6dc", emissive: new THREE.Color("#ffe0a0"), emissiveIntensity: 0.9 }),
    seat: new THREE.MeshStandardMaterial({ color: "#5a2a1a", roughness: 0.6 }),
  }), []);
  const wheel = (x: number, z: number) => <group key={`${x}${z}`} position={[x, 0.42, z]} rotation={[0, 0, Math.PI / 2]}>
    <mesh material={M.tire}><torusGeometry args={[0.34, 0.09, 12, 28]} /></mesh>
    <mesh material={M.chrome}><cylinderGeometry args={[0.1, 0.1, 0.16, 16]} /></mesh>
    {Array.from({ length: 10 }, (_, i) => <mesh key={i} material={M.chrome} rotation={[i * Math.PI / 10, 0, 0]}><boxGeometry args={[0.02, 0.6, 0.02]} /></mesh>)}
  </group>;
  return <group position={p} rotation={[0, ry, 0]}>
    <mesh material={M.paint} position={[0, 0.85, 0.2]} castShadow><boxGeometry args={[1.5, 0.55, 3.2]} /></mesh>
    <mesh material={M.paint} position={[0, 0.82, 2.05]} castShadow><boxGeometry args={[1.0, 0.5, 1.2]} /></mesh>
    <mesh material={M.paint} position={[0, 1.45, -0.2]} castShadow><boxGeometry args={[1.42, 0.75, 1.7]} /></mesh>
    <mesh material={M.glass} position={[0, 1.5, 0.66]} rotation={[0.12, 0, 0]}><boxGeometry args={[1.3, 0.55, 0.03]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.glass} position={[s * 0.72, 1.5, -0.2]}><boxGeometry args={[0.02, 0.5, 1.4]} /></mesh>)}
    <mesh material={M.chrome} position={[0, 0.82, 2.67]}><boxGeometry args={[0.95, 0.5, 0.04]} /></mesh>
    {Array.from({ length: 9 }, (_, i) => <mesh key={i} material={M.paint} position={[-0.4 + i * 0.1, 0.82, 2.69]}><boxGeometry args={[0.03, 0.44, 0.02]} /></mesh>)}
    {[-0.62, 0.62].map((x) => <group key={x} position={[x, 1.05, 2.55]}><mesh material={M.chrome} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.16, 0.16, 0.14, 20]} /></mesh><mesh material={M.head} position={[0, 0, 0.08]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.13, 0.13, 0.02, 20]} /></mesh></group>)}
    {[-1, 1].map((s) => <group key={s}>
      <mesh material={M.paint} position={[s * 0.8, 0.62, 1.6]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1.6]}><cylinderGeometry args={[0.42, 0.42, 0.3, 20, 1, false, 0, Math.PI]} /></mesh>
      <mesh material={M.paint} position={[s * 0.8, 0.62, -1.15]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1.6]}><cylinderGeometry args={[0.42, 0.42, 0.3, 20, 1, false, 0, Math.PI]} /></mesh>
      <mesh material={M.chrome} position={[s * 0.85, 0.42, 0.2]}><boxGeometry args={[0.22, 0.04, 2.2]} /></mesh>
    </group>)}
    {wheel(-0.8, 1.6)}{wheel(0.8, 1.6)}{wheel(-0.8, -1.15)}{wheel(0.8, -1.15)}
    <mesh material={M.chrome} position={[0, 0.48, 2.85]}><boxGeometry args={[1.6, 0.08, 0.08]} /></mesh>
  </group>;
};

// ---------------- suitcase with a hinged lid ----------------
export const CASE_P = V(0.55, 0, 1.9);
export const Suitcase: React.FC<{ T: Tex; open: number; glow: number; p?: THREE.Vector3; ry?: number }> = ({ T, open, glow, p = CASE_P, ry = -0.35 }) => {
  const M = useMemo(() => ({
    leather: pbr(T, "leather", 1, 1, { roughness: 0.35, color: "#a86a3a" }),
    brass: new THREE.MeshStandardMaterial({ color: "#d8a84a", roughness: 0.25, metalness: 0.9 }),
    cash: new THREE.MeshStandardMaterial({ color: "#7fc26a", emissive: new THREE.Color("#ffd060"), emissiveIntensity: 0.3, roughness: 0.6 }),
    band: new THREE.MeshStandardMaterial({ color: "#f2e6c0", roughness: 0.6 }),
  }), [T]);
  M.cash.emissiveIntensity = 0.05 + glow * 0.4;
  const W = 0.62, D = 0.42, H = 0.2;
  return <group position={p} rotation={[0, ry, 0]}>
    <mesh material={M.leather} position={[0, H / 2, 0]} castShadow receiveShadow><boxGeometry args={[W, H, D]} /></mesh>
    {Array.from({ length: 10 }, (_, i) => <group key={i} position={[-0.21 + (i % 5) * 0.105, H + 0.005 + Math.floor(i / 5) * 0.02, -0.08 + Math.floor(i / 5) * 0.12]}><mesh material={M.cash}><boxGeometry args={[0.1, 0.03, 0.17]} /></mesh><mesh material={M.band}><boxGeometry args={[0.102, 0.032, 0.03]} /></mesh></group>)}
    <group position={[0, H, -D / 2]} rotation={[-open * 1.9, 0, 0]}>
      <mesh material={M.leather} position={[0, 0.05, D / 2]} castShadow><boxGeometry args={[W + 0.01, 0.1, D + 0.01]} /></mesh>
      <mesh material={M.brass} position={[0, 0.07, D + 0.01]}><boxGeometry args={[0.18, 0.03, 0.03]} /></mesh>
      <mesh material={M.brass} position={[0, 0.1, D / 2]} rotation={[0, 0, Math.PI / 2]}><torusGeometry args={[0.05, 0.012, 8, 16, Math.PI]} /></mesh>
    </group>
    {[-1, 1].map((sx) => [-1, 1].map((sz) => <mesh key={`${sx}${sz}`} material={M.brass} position={[sx * (W / 2 - 0.02), 0.03, sz * (D / 2 - 0.02)]}><boxGeometry args={[0.05, 0.06, 0.05]} /></mesh>))}
    <pointLight position={[0.8, 0.9, 1.7]} intensity={4} distance={5} decay={1.6} color="#ffc27a" />
    <pointLight position={[0, 0.45, 0.05]} intensity={glow * 6} distance={3} decay={1.6} color="#ffcf60" />
  </group>;
};

// ---------------- banker's office (night) / bank (day, 10 years later) ----------------
export const Office: React.FC<{ T: Tex; day?: boolean; money?: boolean }> = ({ T, day, money }) => {
  const M = useMemo(() => ({
    floor: pbr(T, "wood_floor", 3, 3, { roughness: 0.35, color: "#c89a70" }),
    wains: pbr(T, "dark_wooden_planks", 6, 1, { roughness: 0.55, color: "#8a5a3a" }),
    plaster: pbr(T, "plastered_wall_04", 4, 2, { roughness: 0.9, color: day ? "#d8e0c8" : "#7f8a6e" }),
    desk: pbr(T, "dark_wooden_planks", 2, 1, { roughness: 0.4, color: "#6a3a22" }),
    green: new THREE.MeshStandardMaterial({ color: "#1f5a3a", roughness: 0.5 }),
    gshade: new THREE.MeshStandardMaterial({ color: "#2a8a4a", emissive: new THREE.Color("#0a3a1a"), roughness: 0.3, metalness: 0.3, side: THREE.DoubleSide }),
    brass: new THREE.MeshStandardMaterial({ color: "#d8a84a", roughness: 0.25, metalness: 0.9 }),
    iron: new THREE.MeshStandardMaterial({ color: "#2a2e34", roughness: 0.35, metalness: 0.8 }),
    win: new THREE.MeshStandardMaterial({ color: day ? "#dff0ff" : "#1a2a4a", emissive: new THREE.Color(day ? "#bfe0ff" : "#0c1a36"), emissiveIntensity: day ? 0.55 : 1 }),
    curtain: new THREE.MeshStandardMaterial({ color: "#7a1f2a", roughness: 0.85 }),
    bulb: new THREE.MeshStandardMaterial({ color: "#fff2c0", emissive: new THREE.Color("#ffcf70"), emissiveIntensity: 2.5 }),
    cash: new THREE.MeshStandardMaterial({ color: "#7fc26a", roughness: 0.6 }), gold: new THREE.MeshStandardMaterial({ color: "#f2c24a", roughness: 0.2, metalness: 1 }),
    books: ["#7a1f2a", "#1f3a6a", "#2a5a3a", "#8a6a2a", "#4a2a5a"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7 })),
    frame: new THREE.MeshStandardMaterial({ color: "#b8862a", roughness: 0.3, metalness: 0.8 }), canvas: new THREE.MeshStandardMaterial({ color: "#5a6a4a", roughness: 0.9 }),
  }), [T, day]);
  const r = rnd(4);
  const wall = (x: number, z: number, ry: number, w: number) => <group position={[x, 0, z]} rotation={[0, ry, 0]}>
    <mesh material={M.wains} position={[0, 0.6, 0]} receiveShadow><boxGeometry args={[w, 1.2, 0.12]} /></mesh>
    <mesh material={M.brass} position={[0, 1.22, 0.05]}><boxGeometry args={[w, 0.05, 0.06]} /></mesh>
    <mesh material={M.plaster} position={[0, 2.6, -0.02]} receiveShadow><boxGeometry args={[w, 2.8, 0.1]} /></mesh>
  </group>;
  return <group>
    <mesh material={M.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[14, 14]} /></mesh>
    {wall(0, -3.5, 0, 12)}{wall(-4.5, 0, Math.PI / 2, 10)}{wall(4.5, 0, -Math.PI / 2, 10)}
    {/* tall window with curtains on the back wall */}
    <group position={[2.2, 2.2, -3.42]}><mesh material={M.win}><boxGeometry args={[1.6, 2.2, 0.03]} /></mesh>{[0, 1].map((k) => <mesh key={k} material={M.desk} position={[0, 0, 0.03]} rotation={[0, 0, k * Math.PI / 2]}><boxGeometry args={[k ? 2.2 : 1.6, 0.06, 0.04]} /></mesh>)}
      {[-1, 1].map((s) => <group key={s} position={[s * 1.0, 0, 0.12]}>{Array.from({ length: 4 }, (_, i) => <mesh key={i} material={M.curtain} position={[(i - 1.5) * 0.08 * s, 0, 0]} castShadow><cylinderGeometry args={[0.06, 0.09, 2.8, 10]} /></mesh>)}</group>)}</group>
    {/* bookshelf */}
    <group position={[-2.6, 0, -3.2]}><mesh material={M.desk} position={[0, 1.4, 0]} castShadow><boxGeometry args={[1.8, 2.8, 0.4]} /></mesh>
      {[0.5, 1.2, 1.9, 2.5].map((y) => Array.from({ length: 9 }, (_, i) => <mesh key={`${y}${i}`} material={M.books[(i + Math.round(y * 3)) % 5]} position={[-0.75 + i * 0.18, y + 0.15, 0.12]} rotation={[0, 0, (r() - 0.5) * 0.12]}><boxGeometry args={[0.14, 0.36 + r() * 0.1, 0.25]} /></mesh>))}</group>
    {/* painting */}
    <group position={[-0.2, 2.6, -3.42]}><mesh material={M.frame}><boxGeometry args={[1.3, 0.95, 0.06]} /></mesh><mesh material={M.canvas} position={[0, 0, 0.035]}><planeGeometry args={[1.1, 0.75]} /></mesh></group>
    {/* safe */}
    <group position={[3.5, 0, -2.6]}><mesh material={M.iron} position={[0, 0.65, 0]} castShadow><boxGeometry args={[0.9, 1.3, 0.8]} /></mesh><mesh material={M.brass} position={[0, 0.8, 0.41]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.12, 0.12, 0.04, 24]} /></mesh><mesh material={M.brass} position={[0.25, 0.6, 0.42]}><boxGeometry args={[0.06, 0.25, 0.04]} /></mesh></group>
    {/* desk with green leather top and a banker's lamp */}
    <group position={[0.6, 0, -1.4]}>
      <mesh material={M.desk} position={[0, 0.72, 0]} castShadow receiveShadow><boxGeometry args={[2.2, 0.08, 1.0]} /></mesh>
      <mesh material={M.green} position={[0, 0.765, 0]}><boxGeometry args={[1.8, 0.01, 0.7]} /></mesh>
      {[-0.85, 0.85].map((x) => <mesh key={x} material={M.desk} position={[x, 0.36, 0]} castShadow><boxGeometry args={[0.45, 0.72, 0.9]} /></mesh>)}
      <group position={[-0.7, 0.77, -0.2]}><mesh material={M.brass} position={[0, 0.2, 0]}><cylinderGeometry args={[0.02, 0.08, 0.4, 12]} /></mesh><mesh material={M.gshade} position={[0, 0.42, 0.05]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.1, 0.1, 0.45, 20, 1, true, 0, Math.PI]} /></mesh><mesh material={M.bulb} position={[0, 0.38, 0.05]}><sphereGeometry args={[0.04, 10, 8]} /></mesh><pointLight position={[0, 0.3, 0.1]} intensity={day ? 3 : 9} distance={5} decay={1.6} color="#ffd890" /></group>
      {money && Array.from({ length: 12 }, (_, i) => <group key={i} position={[-0.1 + (i % 4) * 0.2, 0.8 + Math.floor(i / 4) * 0.035, 0.1 - (i % 3) * 0.08]}><mesh material={M.cash}><boxGeometry args={[0.16, 0.035, 0.08]} /></mesh></group>)}
      {money && [0, 1, 2].map((i) => <mesh key={`g${i}`} material={M.gold} position={[0.75, 0.8 + i * 0.045, 0.2 - i * 0.02]}><boxGeometry args={[0.2, 0.045, 0.1]} /></mesh>)}
    </group>
    {/* ceiling pendant */}
    <group position={[0, 3.6, 0]}><mesh material={M.bulb}><sphereGeometry args={[0.12, 14, 10]} /></mesh><pointLight intensity={day ? 6 : 10} distance={9} decay={1.5} color="#ffd9a0" castShadow shadow-mapSize={[1024, 1024]} /></group>
    {day && <directionalLight position={[3, 5, -8]} intensity={1.8} color="#fff2dc" />}
  </group>;
};

// ---------------- prison cell (bars are drawn on a separate front layer) ----------------
export const Prison: React.FC<{ T: Tex }> = ({ T }) => {
  const M = useMemo(() => ({
    stone: pbr(T, "castle_wall_slates", 3, 2, { roughness: 0.95, color: "#8a8a96" }),
    floor: pbr(T, "concrete_floor_02", 3, 3, { roughness: 0.85, color: "#6a6a70" }),
    plank: pbr(T, "dark_wooden_planks", 1, 1, { roughness: 0.7, color: "#6a4a34" }),
    iron: new THREE.MeshStandardMaterial({ color: "#2a2c30", roughness: 0.4, metalness: 0.8 }),
    moon: new THREE.MeshStandardMaterial({ color: "#c8dcff", emissive: new THREE.Color("#8aa8e8"), emissiveIntensity: 1.6 }),
    beam: new THREE.MeshBasicMaterial({ color: "#9ab8f0", transparent: true, opacity: 0.06, depthWrite: false, blending: THREE.AdditiveBlending }),
  }), [T]);
  return <group>
    <mesh material={M.floor} rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[10, 10]} /></mesh>
    <mesh material={M.stone} position={[0, 2, -2.2]} receiveShadow><boxGeometry args={[6, 4, 0.3]} /></mesh>
    <mesh material={M.stone} position={[-2.2, 2, 0]} rotation={[0, Math.PI / 2, 0]} receiveShadow><boxGeometry args={[6, 4, 0.3]} /></mesh>
    <mesh material={M.stone} position={[2.2, 2, 0]} rotation={[0, -Math.PI / 2, 0]} receiveShadow><boxGeometry args={[6, 4, 0.3]} /></mesh>
    <group position={[0.6, 2.9, -2.04]}><mesh material={M.moon}><boxGeometry args={[0.8, 0.55, 0.02]} /></mesh>{[-0.27, -0.09, 0.09, 0.27].map((x) => <mesh key={x} material={M.iron} position={[x, 0, 0.03]}><boxGeometry args={[0.035, 0.55, 0.035]} /></mesh>)}</group>
    <mesh material={M.beam} position={[0.3, 1.5, -1.0]} rotation={[0.7, 0, 0.1]}><boxGeometry args={[0.8, 3.2, 0.5]} /></mesh>
    <group position={[-1.2, 0, -1.4]}><mesh material={M.plank} position={[0, 0.5, 0]} castShadow receiveShadow><boxGeometry args={[1.8, 0.08, 0.6]} /></mesh>{[-0.75, 0.75].map((x) => <mesh key={x} material={M.iron} position={[x, 0.25, 0]}><boxGeometry args={[0.06, 0.5, 0.5]} /></mesh>)}</group>
    <mesh material={M.iron} position={[1.4, 0.2, -1.6]} castShadow><cylinderGeometry args={[0.18, 0.15, 0.4, 16, 1, true]} /></mesh>
    <spotLight position={[0.6, 2.9, -1.9]} angle={0.6} penumbra={0.6} intensity={30} distance={8} decay={1.5} color="#a8c4ff" castShadow target-position={[0, 0, 0.5]} />
    <pointLight position={[0, 2.5, 2.5]} intensity={2} distance={8} color="#4a5a8a" />
  </group>;
};
export const Bars: React.FC = () => { const m = useMemo(() => new THREE.MeshStandardMaterial({ color: "#26282c", roughness: 0.35, metalness: 0.85 }), []);
  return <group position={[0, 0, 1.6]}>{Array.from({ length: 11 }, (_, i) => <mesh key={i} material={m} position={[-2.0 + i * 0.4, 2, 0]} castShadow><cylinderGeometry args={[0.035, 0.035, 4, 12]} /></mesh>)}{[0.15, 2.1, 3.9].map((y) => <mesh key={y} material={m} position={[0, y, 0]}><boxGeometry args={[4.4, 0.08, 0.06]} /></mesh>)}</group>; };
