// Ep10 sets: sunny festival town (CC0 Poly Haven textures + day sky HDRI) with a cloud layer high above.
import React, { useEffect, useMemo, useState } from "react";
import { staticFile, delayRender, continueRender } from "remotion";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { Tex, rnd, pbr } from "../ep9/Sets9";

const FILES = ["cobblestone_floor_04", "red_brick_03", "rough_wood", "concrete_floor_02", "plastered_wall_04", "dark_wooden_planks"];
export const useTextures10 = () => {
  const [tex, setTex] = useState<Tex | null>(null);
  const [h] = useState(() => delayRender("textures10"));
  useEffect(() => {
    const L = new THREE.TextureLoader(); const out: Tex = {}; const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep10/tex/day.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); });
  }, [h]);
  return tex;
};

const canvasMat = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, emi = 0.15) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: tx, roughness: 0.8, emissive: new THREE.Color("#ffffff"), emissiveMap: tx, emissiveIntensity: emi, side: THREE.DoubleSide }); };
const banner = (text: string, bg: string, fg: string) => canvasMat(1024, 192, (x) => { x.fillStyle = bg; x.fillRect(0, 0, 1024, 192); x.strokeStyle = "#1b1726"; x.lineWidth = 14; x.strokeRect(7, 7, 1010, 178); x.fillStyle = fg; x.font = "bold 128px Georgia"; x.textAlign = "center"; x.fillText(text, 512, 140); });
const checker = () => canvasMat(512, 64, (x) => { for (let i = 0; i < 16; i++) for (let j = 0; j < 2; j++) { x.fillStyle = (i + j) % 2 ? "#111" : "#f4f4f4"; x.fillRect(i * 32, j * 32, 32, 32); } }, 0.1);

export const START_Z = 4, FINISH_Z = -6;
export const HOME_DOOR = { x: 7.19, z: -35.8 };
export const PASTEL = ["#f2c6a0", "#a8d0e6", "#f4e3a1", "#c9e4b4", "#e8b4c8", "#f6d0b0"];

// ribbon: two halves fly apart after `snap` (seconds since break)
export const Town: React.FC<{ T: Tex; snap?: number; plain?: boolean; dusk?: boolean }> = ({ T, snap = -1, plain, dusk }) => {
  const M = useMemo(() => ({
    cobble: pbr(T, "cobblestone_floor_04", 6, 36, { roughness: 0.75, color: "#b8b0a8" }),
    walk: pbr(T, "concrete_floor_02", 2, 40, { roughness: 0.8, color: "#d8d2c8" }),
    plaster: PASTEL.map((c) => pbr(T, "plastered_wall_04", 3, 3, { roughness: 0.9, color: c })),
    brick: pbr(T, "red_brick_03", 3, 4, { roughness: 0.9, color: "#e0b0a0" }),
    wood: pbr(T, "rough_wood", 1, 2, { roughness: 0.8, color: "#f4f0e8" }),
    door: pbr(T, "dark_wooden_planks", 1, 2, { roughness: 0.7, color: "#4a7ac8" }),
    door2: pbr(T, "dark_wooden_planks", 1, 2, { roughness: 0.7, color: "#a85a3a" }),
    glass: dusk ? new THREE.MeshStandardMaterial({ color: "#ffcf80", roughness: 0.2, metalness: 0.1, emissive: new THREE.Color("#ffb050"), emissiveIntensity: 1.3 }) : new THREE.MeshStandardMaterial({ color: "#7aa8d8", roughness: 0.05, metalness: 0.6, emissive: new THREE.Color("#2a4a6a"), emissiveIntensity: 0.25 }),
    roof: new THREE.MeshStandardMaterial({ color: "#b8553a", roughness: 0.7 }),
    iron: new THREE.MeshStandardMaterial({ color: "#2a3a34", roughness: 0.4, metalness: 0.7 }),
    white: new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.6 }),
    leaf: new THREE.MeshStandardMaterial({ color: "#4fa83a", roughness: 0.8 }), leaf2: new THREE.MeshStandardMaterial({ color: "#3d9230", roughness: 0.8 }),
    trunk: new THREE.MeshStandardMaterial({ color: "#6a4a30", roughness: 0.9 }), pot: new THREE.MeshStandardMaterial({ color: "#c8703a", roughness: 0.7 }),
    flower: ["#e0384a", "#f2c230", "#e86ab0"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 })),
    awn: ["#d84a3a", "#3a8a5a", "#3a6ad0", "#e8a23a"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, side: THREE.DoubleSide })),
    flags: ["#e0384a", "#f2c230", "#3a8ae0", "#4fb83a", "#ffffff"].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.7, side: THREE.DoubleSide })),
    paint: new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.8 }),
    ribbon: new THREE.MeshStandardMaterial({ color: "#e0303a", roughness: 0.6, side: THREE.DoubleSide }),
    race: banner("TOWN RACE", "#f2c230", "#1b1726"), finish: banner("FINISH", "#ffffff", "#c8202a"), check: checker(),
  }), [T, dusk]);
  const blds = useMemo(() => { const r = rnd(11); const o: { x: number; z: number; h: number; side: number; c: number; brick: boolean; awn: number }[] = [];
    for (const side of [-1, 1]) for (let z = 8; z > -75; z -= 9) o.push({ x: side * 7.5, z, h: 8 + r() * 3.5, side, c: Math.floor(r() * PASTEL.length), brick: r() > 0.72, awn: Math.floor(r() * 4) });
    return o; }, []);
  const arch = (z: number, mat: THREE.Material, check?: boolean) => <group position={[0, 0, z]}>
    {[-4.9, 4.9].map((x) => <mesh key={x} material={M.iron} position={[x, 2.4, 0]} castShadow><cylinderGeometry args={[0.07, 0.09, 4.8, 12]} /></mesh>)}
    <mesh material={mat} position={[0, 4.4, 0]} castShadow><boxGeometry args={[6.2, 1.15, 0.06]} /></mesh>
    {check && <mesh material={M.check} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, 0]}><planeGeometry args={[9.6, 0.6]} /></mesh>}
  </group>;
  const bunting = (z: number, y: number) => <group position={[0, y, z]}>{Array.from({ length: 22 }, (_, i) => { const x = -6.9 + i * 0.66; const sag = -0.9 * (1 - (x / 7) ** 2); return <mesh key={i} material={M.flags[i % 5]} position={[x, sag, 0]}><circleGeometry args={[0.26, 3, -Math.PI / 2]} /></mesh>; })}</group>;
  const tree = (x: number, z: number, k: number) => <group key={`t${x}${z}`} position={[x, 0.24, z]}>
    <mesh material={M.pot} position={[0, 0.3, 0]} castShadow><cylinderGeometry args={[0.45, 0.35, 0.6, 14]} /></mesh>
    <mesh material={M.trunk} position={[0, 1.3, 0]} castShadow><cylinderGeometry args={[0.07, 0.1, 1.6, 8]} /></mesh>
    <mesh material={k ? M.leaf : M.leaf2} position={[0, 2.5, 0]} castShadow><icosahedronGeometry args={[0.85, 1]} /></mesh>
    <mesh material={M.leaf2} position={[0.4, 2.2, 0.2]} castShadow><icosahedronGeometry args={[0.55, 1]} /></mesh>
  </group>;
  const rib = snap < 0 ? <mesh material={M.ribbon} position={[0, 1.1, FINISH_Z]}><boxGeometry args={[9.8, 0.08, 0.01]} /></mesh>
    : [-1, 1].map((s) => { const k = Math.min(1, snap * 1.6); return <mesh key={s} material={M.ribbon} position={[s * (2.45 + 2.4 * k), 1.1 - 0.9 * k, FINISH_Z - k * 0.4]} rotation={[0, 0, s * k * 1.2]}><boxGeometry args={[4.9, 0.08, 0.01]} /></mesh>; });
  return <group>
    <mesh material={M.cobble} rotation={[-Math.PI / 2, 0, 0]} receiveShadow position={[0, 0, -30]}><planeGeometry args={[11, 200]} /></mesh>
    {[-1, 1].map((s) => <mesh key={s} material={M.walk} position={[s * 5.4, 0.12, -30]} receiveShadow><boxGeometry args={[3.8, 0.24, 200]} /></mesh>)}
    {!plain && <><mesh material={M.paint} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.012, START_Z]}><planeGeometry args={[9.6, 0.14]} /></mesh>
    {[-3.6, -1.2, 1.2, 3.6].map((x) => <mesh key={x} material={M.paint} rotation={[-Math.PI / 2, 0, 0]} position={[x, 0.011, -1]}><planeGeometry args={[0.07, 10]} /></mesh>)}
    {arch(START_Z + 5, M.race)}{arch(FINISH_Z - 0.2, M.finish, true)}{rib}</>}
    {[10, 1, -14, -22, -31].map((z, i) => <React.Fragment key={z}>{bunting(z, 7.6 - (i % 2) * 0.6)}</React.Fragment>)}
    {blds.map((b, i) => <group key={i} position={[b.x, 0, b.z]} rotation={[0, -b.side * Math.PI / 2, 0]}>
      <mesh material={b.brick ? M.brick : M.plaster[b.c]} position={[0, b.h / 2, -0.01]} castShadow receiveShadow><boxGeometry args={[8.6, b.h, 0.5]} /></mesh>
      <mesh material={M.roof} position={[0, b.h + 0.15, -0.3]}><boxGeometry args={[8.8, 0.3, 1.2]} /></mesh>
      {[0, 1].map((fl) => [-2.6, 0, 2.6].map((wx, k) => <group key={`${fl}${k}`} position={[wx, 3.6 + fl * 2.8, 0.26]}>
        <mesh material={M.wood}><boxGeometry args={[1.3, 1.8, 0.08]} /></mesh><mesh material={M.glass} position={[0, 0, 0.05]}><boxGeometry args={[1.1, 1.6, 0.02]} /></mesh>
        <mesh material={M.wood} position={[0, 0, 0.07]}><boxGeometry args={[0.06, 1.6, 0.03]} /></mesh>
        {(fl + k + i) % 2 === 0 && <group position={[0, -0.95, 0.18]}><mesh material={M.pot}><boxGeometry args={[1.2, 0.2, 0.25]} /></mesh>{[-0.4, -0.15, 0.1, 0.35].map((fx, j) => <mesh key={j} material={M.flower[(j + i) % 3]} position={[fx, 0.16, 0]}><sphereGeometry args={[0.1, 8, 6]} /></mesh>)}</group>}
      </group>))}
      <mesh material={M.wood} position={[1.2, 1.3, 0.27]}><boxGeometry args={[1.4, 2.6, 0.08]} /></mesh>
      <mesh material={i % 2 ? M.door : M.door2} position={[1.2, 1.25, 0.31]}><boxGeometry args={[1.2, 2.45, 0.06]} /></mesh>
      <mesh material={M.iron} position={[1.65, 1.2, 0.36]}><sphereGeometry args={[0.05, 10, 8]} /></mesh>
      <mesh material={M.wood} position={[-1.6, 1.4, 0.26]}><boxGeometry args={[2.6, 1.8, 0.06]} /></mesh>
      <mesh material={M.glass} position={[-1.6, 1.4, 0.29]}><boxGeometry args={[2.4, 1.6, 0.03]} /></mesh>
      <mesh material={M.awn[b.awn]} position={[-1.6, 2.6, 0.8]} rotation={[0.45, 0, 0]}><planeGeometry args={[2.8, 1.2]} /></mesh>
    </group>)}
    {[[-4.6, 6], [4.6, -3], [-4.6, -16], [4.6, -24.5], [-4.6, -30], [4.6, -44]].map(([x, z], i) => tree(x, z, i % 2))}
  </group>;
};

// cloud sea high above the town (puffy, sunlit), tops ≈ 22-23 m
export const Clouds: React.FC = () => {
  const M = useMemo(() => [new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 1, emissive: new THREE.Color("#eef3fa"), emissiveIntensity: 0.5 }), new THREE.MeshStandardMaterial({ color: "#f4f6fa", roughness: 1, emissive: new THREE.Color("#e2eaf4"), emissiveIntensity: 0.45 })], []);
  const puffs = useMemo(() => { const r = rnd(21); const o: { x: number; y: number; z: number; s: number; m: number }[] = [];
    for (let c = 0; c < 110; c++) { const cx = -80 + r() * 160, cz = -130 + r() * 150, cy = 19.5 + r() * 1.5; if (Math.hypot(cx - 0.6, cz + 10) < 12) continue;
      const n = 5 + Math.floor(r() * 5); for (let i = 0; i < n; i++) o.push({ x: cx + (r() - 0.5) * 10, y: cy + r() * 1.2, z: cz + (r() - 0.5) * 7, s: 1.8 + r() * 2.6, m: i % 2 }); }
    return o; }, []);
  return <group>{puffs.map((p, i) => <mesh key={i} material={M[p.m]} position={[p.x, p.y, p.z]} scale={[p.s * 1.4, p.s * 0.6, p.s * 1.1]}><icosahedronGeometry args={[1, 2]} /></mesh>)}</group>;
};
