// Ep5 sets + props in the ink style. Module-level geometries/materials (shared).
import React, { useMemo } from "react";
import * as THREE from "three";
import { I, matte, flat, planks, damask, paint, INK_C } from "./Ink";

// ---------- shared geometry ----------
export const GEO = {
  box: new THREE.BoxGeometry(1, 1, 1),
  plane: new THREE.PlaneGeometry(1, 1),
  sph: new THREE.SphereGeometry(1, 32, 24),
  hemi: new THREE.SphereGeometry(1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2),
  cyl: new THREE.CylinderGeometry(1, 1, 1, 32),
  cone: new THREE.ConeGeometry(1, 1, 24),
  cap: new THREE.CapsuleGeometry(0.5, 1, 6, 14),
  torus: new THREE.TorusGeometry(1, 0.12, 10, 32),
  circle: new THREE.CircleGeometry(1, 48),
};
const C = {
  gold: matte("#f2b630"), silver: matte("#dfe5ee"), white: matte("#fbf7ee"), ink: flat(INK_C), red: matte("#c8323c"), darkred: matte("#8e1f2a"),
  stone: matte("#e9dcc0"), stoneD: matte("#cdb994"), roof: matte("#4a5a8a"), glass: flat("#9fdcff"), glassN: flat("#ffd36b"), grass: matte("#6fbf4f"), road: matte("#d8bf8a"),
  wood: matte("#a8693a"), woodD: matte("#6a3d1d"), iron: matte("#2a2630"), steel: matte("#c9d2de"), green: matte("#5aa04a"), turnip: matte("#e9e2f0"), turnipTop: matte("#7a3fa8"), leaf: matte("#5aa04a"),
  soup: matte("#e0a84a"), roast: matte("#b8642c"), roastD: matte("#8a4520"), salad: matte("#79c35a"), tomato: matte("#e0453c"), mutton: matte("#c67a5a"), ham: matte("#f08aa0"), hamRind: matte("#fbe3c8"),
  pastry: matte("#e8b464"), cream: matte("#fff6e8"), grape: matte("#7a3fa8"), apple: matte("#e0453c"), orange: matte("#f29a2e"), egg: matte("#fffdf6"), yolk: matte("#ffc83a"),
  coin: matte("#ffcf3a"), goat: matte("#f4f1ea"), goatD: matte("#6a5a4a"), pink: matte("#f0a5c0"), frost: matte("#e6f6ff"), napkin: matte("#ffffff", { side: THREE.DoubleSide }),
  bell: matte("#d9a23a"), clock: matte("#fbf7ee"), smoke: matte("#f4f1ea", { transparent: true, opacity: 0.85 }),
};
export const MAT = C;
const B: React.FC<{ s: [number, number, number]; p?: [number, number, number]; r?: [number, number, number]; m: THREE.Material; w?: "s" | "m" | "l" | null }> = ({ s, p, r, m, w = "s" }) => <I g={GEO.box} m={m} p={p} r={r} s={s} w={w} />;
const Cy: React.FC<{ s: [number, number, number]; p?: [number, number, number]; r?: [number, number, number]; m: THREE.Material; w?: "s" | "m" | "l" | null }> = ({ s, p, r, m, w = "s" }) => <I g={GEO.cyl} m={m} p={p} r={r} s={s} w={w} />;
const Sp: React.FC<{ s: [number, number, number] | number; p?: [number, number, number]; r?: [number, number, number]; m: THREE.Material; w?: "s" | "m" | "l" | null }> = ({ s, p, r, m, w = "s" }) => <I g={GEO.sph} m={m} p={p} r={r} s={typeof s === "number" ? [s, s, s] : s} w={w} />;

// ---------- props ----------
export const Sword: React.FC<{ len?: number }> = ({ len = 0.75 }) => (
  <group>
    <B s={[0.03, len, 0.012]} p={[0, -len / 2 - 0.06, 0]} m={C.steel} />
    <B s={[0.16, 0.03, 0.04]} p={[0, -0.05, 0]} m={C.gold} />
    <Cy s={[0.022, 0.1, 0.022]} p={[0, 0.01, 0]} m={C.woodD} />
    <Sp s={0.03} p={[0, 0.07, 0]} m={C.gold} />
  </group>
);
export const Halberd: React.FC = () => (
  <group>
    <Cy s={[0.025, 2.1, 0.025]} p={[0, 0.25, 0]} m={C.wood} />
    <group position={[0, 1.3, 0]}>
      <B s={[0.24, 0.16, 0.02]} p={[0.1, 0, 0]} m={C.steel} />
      <I g={GEO.cone} m={C.steel} p={[0, 0.16, 0]} s={[0.04, 0.22, 0.04]} w="s" />
    </group>
  </group>
);
export const Turnip: React.FC = () => (
  <group>
    <Sp s={[0.09, 0.1, 0.09]} m={C.turnip} />
    <Sp s={[0.06, 0.04, 0.06]} p={[0, 0.04, 0]} m={C.turnipTop} w={null} />
    {[-0.3, 0, 0.3].map((a, i) => <I key={i} g={GEO.cap} m={C.leaf} p={[Math.sin(a) * 0.04, 0.14, 0]} r={[0, 0, a]} s={[0.03, 0.1, 0.03]} w="s" />)}
  </group>
);
export const Coin: React.FC<{ s?: number }> = ({ s = 1 }) => <Cy s={[0.05 * s, 0.012 * s, 0.05 * s]} r={[Math.PI / 2, 0, 0]} m={C.coin} />;
export const Napkin: React.FC = () => <I g={GEO.plane} m={C.napkin} s={[0.38, 0.38, 1]} w="s" />;

export const Goat: React.FC<{ t: number }> = ({ t }) => {
  const s = Math.sin(t * 9) * 0.35;
  return (
    <group>
      <I g={GEO.cap} m={C.goat} p={[0, 0.55, 0]} r={[0, 0, Math.PI / 2]} s={[0.36, 0.5, 0.36]} w="m" />
      <group position={[0.42, 0.8, 0]}>
        <Sp s={[0.18, 0.16, 0.15]} m={C.goat} />
        {[1, -1].map((z) => <Sp key={z} s={0.035} p={[0.08, 0.05, 0.08 * z]} m={C.ink} w={null} />)}
        {[1, -1].map((z) => <I key={z} g={GEO.cone} m={C.goatD} p={[-0.05, 0.17, 0.06 * z]} r={[0, 0, 0.6]} s={[0.03, 0.14, 0.03]} w="s" />)}
        <I g={GEO.cone} m={C.goat} p={[0.1, -0.15, 0]} r={[0, 0, Math.PI]} s={[0.04, 0.1, 0.04]} w="s" />
      </group>
      {[[0.25, 0.1], [0.25, -0.1], [-0.25, 0.1], [-0.25, -0.1]].map(([x, z], i) => (
        <group key={i} position={[x, 0.42, z]} rotation={[0, 0, (i % 2 ? s : -s)]}>
          <Cy s={[0.03, 0.42, 0.03]} p={[0, -0.21, 0]} m={C.goatD} />
        </group>
      ))}
    </group>
  );
};

// dishes
export const Plate: React.FC<{ r?: number }> = ({ r = 0.3 }) => <Cy s={[r, 0.025, r]} m={C.silver} />;
export const Dish: React.FC<{ kind: string; t?: number; cold?: number; steam?: number }> = ({ kind, t = 0, cold = 0, steam = 1 }) => {
  switch (kind) {
    case "soup": return (
      <group>
        <Plate r={0.32} />
        <Cy s={[0.24, 0.12, 0.24]} p={[0, 0.07, 0]} m={C.white} />
        <Cy s={[0.21, 0.01, 0.21]} p={[0, 0.13, 0]} m={cold > 0.5 ? C.frost : C.soup} w={null} />
        {steam > 0.01 && [0, 1, 2].map((i) => { const k = ((t * 0.6 + i / 3) % 1); return <Sp key={i} s={0.05 + k * 0.05} p={[Math.sin(i * 2 + t) * 0.06, 0.2 + k * 0.45, 0]} m={C.smoke} w={null} />; })}
      </group>);
    case "pheasant": return (<group><Plate /><Sp s={[0.2, 0.13, 0.15]} p={[0, 0.1, 0]} m={C.roast} />{[1, -1].map((s) => <I key={s} g={GEO.cap} m={C.roastD} p={[0.15, 0.12, 0.07 * s]} r={[0, 0, -1]} s={[0.06, 0.12, 0.06]} w="s" />)}<I g={GEO.cone} m={C.darkred} p={[-0.22, 0.2, 0]} r={[0, 0, 0.9]} s={[0.04, 0.22, 0.04]} w="s" /></group>);
    case "partridge": return (<group><Plate r={0.24} /><Sp s={[0.13, 0.09, 0.1]} p={[0, 0.08, 0]} m={C.roastD} /><Sp s={0.035} p={[0.12, 0.14, 0]} m={C.roast} /></group>);
    case "salad": return (<group><Cy s={[0.26, 0.1, 0.26]} p={[0, 0.05, 0]} m={C.white} />{Array.from({ length: 9 }, (_, i) => <Sp key={i} s={0.07} p={[Math.cos(i * 0.7) * 0.13 * (i % 3) / 2, 0.12, Math.sin(i * 0.7) * 0.13 * (i % 3) / 2]} m={i % 4 === 0 ? C.tomato : C.salad} />)}</group>);
    case "mutton": return (<group><Plate /><Sp s={[0.2, 0.11, 0.14]} p={[0, 0.09, 0]} m={C.mutton} /><I g={GEO.cap} m={C.cream} p={[0.22, 0.1, 0]} r={[0, 0, Math.PI / 2]} s={[0.04, 0.12, 0.04]} w="s" /></group>);
    case "ham": return (<group><Plate /><I g={GEO.cone} m={C.ham} p={[0, 0.14, 0]} r={[0, 0, Math.PI / 2]} s={[0.15, 0.36, 0.15]} w="s" /><Cy s={[0.15, 0.02, 0.15]} p={[-0.18, 0.14, 0]} r={[0, 0, Math.PI / 2]} m={C.hamRind} /></group>);
    case "pastries": return (<group><Plate /><Cy s={[0.18, 0.1, 0.18]} p={[0, 0.07, 0]} m={C.pastry} /><Cy s={[0.13, 0.08, 0.13]} p={[0, 0.16, 0]} m={C.cream} /><Sp s={0.04} p={[0, 0.24, 0]} m={C.tomato} /></group>);
    case "fruit": return (<group><Plate /><Sp s={0.08} p={[0.08, 0.08, 0]} m={C.apple} /><Sp s={0.075} p={[-0.08, 0.08, 0.04]} m={C.orange} />{[0, 1, 2, 3].map((i) => <Sp key={i} s={0.035} p={[0.0 + (i % 2) * 0.05, 0.12 + Math.floor(i / 2) * 0.05, -0.1]} m={C.grape} />)}</group>);
    case "egg": return (<group><Plate r={0.48} /><Sp s={[0.05, 0.065, 0.05]} p={[0, 0.07, 0]} m={C.egg} /></group>);
    default: return null;
  }
};
export const Cloche: React.FC<{ r?: number }> = ({ r = 0.3 }) => (<group><I g={GEO.hemi} m={C.silver} s={[r, r * 0.8, r]} w="s" /><Sp s={0.035} p={[0, r * 0.8 + 0.02, 0]} m={C.gold} /></group>);

// ---------- EXTERIOR: palace facade, clock tower + bell, gate, booth, kitchen ----------
export const Exterior: React.FC<{ night: number; t: number; bell: number; shutter: number }> = ({ night, t, bell, shutter }) => {
  const T = useMemo(() => ({
    clock: paint(256, 256, (x) => { x.fillStyle = "#fbf7ee"; x.beginPath(); x.arc(128, 128, 124, 0, 7); x.fill(); x.strokeStyle = INK_C; x.lineWidth = 8; x.stroke(); x.fillStyle = INK_C; x.font = "bold 34px serif"; x.textAlign = "center"; x.textBaseline = "middle"; ["XII", "III", "VI", "IX"].forEach((s, i) => { const a = (i / 4) * Math.PI * 2 - Math.PI / 2; x.fillText(s, 128 + Math.cos(a) * 92, 128 + Math.sin(a) * 92); }); }),
    wall: paint(512, 512, (x) => { x.fillStyle = "#efe2c6"; x.fillRect(0, 0, 512, 512); x.strokeStyle = "#c7b08a"; x.lineWidth = 4; for (let r = 0; r < 8; r++) { x.beginPath(); x.moveTo(0, r * 64); x.lineTo(512, r * 64); x.stroke(); for (let c = 0; c < 5; c++) { const xx = c * 128 + (r % 2) * 64; x.beginPath(); x.moveTo(xx, r * 64); x.lineTo(xx, r * 64 + 64); x.stroke(); } } }, [6, 2]),
    sign: paint(512, 160, (x) => { x.fillStyle = "#fff2c4"; x.fillRect(0, 0, 512, 160); x.strokeStyle = INK_C; x.lineWidth = 10; x.strokeRect(5, 5, 502, 150); x.fillStyle = "#c8323c"; x.font = "bold 66px sans-serif"; x.textAlign = "center"; x.fillText("SWORDS", 256, 78); x.fillStyle = INK_C; x.font = "bold 44px sans-serif"; x.fillText("1 COIN", 256, 134); }),
  }), []);
  const M = useMemo(() => ({ wall: matte("#ffffff", { map: T.wall ?? undefined }), clock: flat("#ffffff", { map: T.clock ?? undefined }), sign: flat("#ffffff", { map: T.sign ?? undefined }) }), [T]);
  const win = night > 0.5 ? C.glassN : C.glass;
  const hourA = (10 / 12) * Math.PI * 2; const minA = 0;
  return (
    <group>
      {/* ground: grass + road */}
      <mesh geometry={GEO.plane} material={C.grass} rotation={[-Math.PI / 2, 0, 0]} scale={[120, 120, 1]} receiveShadow />
      <mesh geometry={GEO.plane} material={C.road} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, 6]} scale={[3.2, 30, 1]} receiveShadow />
      <mesh geometry={GEO.plane} material={C.road} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, -2]} scale={[30, 8, 1]} receiveShadow />
      {/* palace facade */}
      <group position={[0, 0, -6]}>
        <I g={GEO.box} m={M.wall} p={[0, 3.5, 0]} s={[30, 7, 2]} w="m" />
        <B s={[30.4, 0.3, 2.3]} p={[0, 7.1, 0]} m={C.stoneD} />
        <I g={GEO.box} m={C.roof} p={[0, 7.9, -0.2]} r={[0.5, 0, 0]} s={[30, 0.2, 2.2]} w="m" />
        {Array.from({ length: 14 }, (_, i) => i).filter((i) => i !== 6 && i !== 7).map((i) => [0, 1].map((r) => (
          <group key={`${i}${r}`} position={[-13 + i * 2, 1.8 + r * 3, 1.02]}>
            <B s={[1.0, 1.9, 0.1]} m={C.stoneD} />
            <mesh geometry={GEO.plane} material={win} position={[0, 0, 0.06]} scale={[0.75, 1.65, 1]} />
            <B s={[0.05, 1.65, 0.05]} p={[0, 0, 0.08]} m={C.gold} w={null} />
          </group>
        )))}
        {/* grand door */}
        <B s={[2.4, 3.6, 0.2]} p={[0, 1.8, 1.05]} m={C.woodD} />
        <B s={[2.6, 0.25, 0.3]} p={[0, 3.7, 1.05]} m={C.gold} />
        {/* clock tower */}
        <group position={[0, 7, 0]}>
          <I g={GEO.box} m={M.wall} p={[0, 2.2, 0]} s={[3.4, 4.4, 3.0]} w="m" />
          <mesh geometry={GEO.circle} material={M.clock} position={[0, 2.6, 1.52]} scale={[1.2, 1.2, 1]} />
          <B s={[0.1, 0.62, 0.04]} p={[Math.sin(hourA) * 0.28, 2.6 + Math.cos(hourA) * 0.28, 1.56]} r={[0, 0, -hourA]} m={C.ink} w={null} />
          <B s={[0.07, 0.95, 0.04]} p={[Math.sin(minA) * 0.44, 2.6 + Math.cos(minA) * 0.44, 1.57]} r={[0, 0, -minA]} m={C.ink} w={null} />
          {/* belfry */}
          {[[-1.4, -1.2], [1.4, -1.2], [-1.4, 1.2], [1.4, 1.2]].map(([x, z], i) => <B key={i} s={[0.35, 2.2, 0.35]} p={[x, 5.5, z]} m={C.stone} />)}
          <B s={[3.6, 0.3, 3.2]} p={[0, 4.45, 0]} m={C.stoneD} />
          <I g={GEO.cone} m={C.roof} p={[0, 7.4, 0]} s={[2.6, 1.8, 2.6]} r={[0, Math.PI / 4, 0]} w="m" />
          <group position={[0, 6.4, 0]} rotation={[bell, 0, 0]}>
            <Cy s={[0.04, 0.4, 0.04]} p={[0, -0.2, 0]} m={C.iron} />
            <I g={GEO.cone} m={C.bell} p={[0, -0.75, 0]} s={[0.6, 0.8, 0.6]} w="m" />
            <Sp s={0.12} p={[0, -1.2, 0]} m={C.iron} />
          </group>
        </group>
      </group>
      {/* fence + gate posts at z = 2 */}
      {Array.from({ length: 30 }, (_, i) => -14.5 + i).filter((x) => Math.abs(x) > 1.4).map((x) => <Cy key={x} s={[0.035, 1.6, 0.035]} p={[x, 0.8, 2]} m={C.iron} w={null} />)}
      <B s={[28, 0.06, 0.06]} p={[0, 1.4, 2]} m={C.iron} w={null} />
      {[-1.5, 1.5].map((x) => <group key={x}><B s={[0.5, 2.6, 0.5]} p={[x, 1.3, 2]} m={C.stone} /><Sp s={0.28} p={[x, 2.8, 2]} m={C.gold} /></group>)}
      {/* rental booth (right of gate) with shutter */}
      <group position={[2.6, 0, 2.7]} rotation={[0, -0.35, 0]}>
        <B s={[1.4, 1.0, 0.9]} p={[0, 0.5, 0]} m={C.wood} />
        <B s={[1.4, 0.1, 0.9]} p={[0, 1.05, 0]} m={C.woodD} />
        {[-0.65, 0.65].map((x) => <B key={x} s={[0.1, 1.2, 0.1]} p={[x, 1.6, 0.35]} m={C.woodD} />)}
        <I g={GEO.box} m={C.red} p={[0, 2.25, 0.1]} r={[-0.35, 0, 0]} s={[1.6, 0.08, 1.2]} w="s" />
        <mesh geometry={GEO.plane} material={M.sign} position={[0, 2.45, 0.62]} rotation={[-0.35, 0, 0]} scale={[1.2, 0.38, 1]} />
        {/* shutter: closed = vertical panel covering window; open = flipped up */}
        <group position={[0, 2.2, 0.46]} rotation={[-shutter * 1.45, 0, 0]}>
          <B s={[1.25, 1.05, 0.05]} p={[0, -0.53, 0]} m={C.woodD} />
        </group>
        {/* swords rack */}
        {[-0.35, -0.15, 0.05].map((x, i) => <group key={i} position={[x, 1.8, -0.3]} rotation={[0, 0, 0.1]}><Sword len={0.55} /></group>)}
      </group>
      {/* kitchen building (left), chimney smoke */}
      <group position={[-12, 0, -1]}>
        <I g={GEO.box} m={M.wall} p={[0, 1.8, 0]} s={[5, 3.6, 4]} w="m" />
        <I g={GEO.box} m={C.darkred} p={[0, 4.0, 0]} r={[0, 0, 0]} s={[5.4, 0.8, 4.4]} w="m" />
        <B s={[0.7, 1.6, 0.7]} p={[1.4, 4.8, 0]} m={C.stoneD} />
        {[0, 1, 2, 3].map((i) => { const k = ((t * 0.35 + i / 4) % 1); return <Sp key={i} s={0.35 + k * 0.6} p={[1.4 + k * 0.8, 5.8 + k * 3, Math.sin(i) * 0.3]} m={C.smoke} w={null} />; })}
        <B s={[1.2, 2.0, 0.1]} p={[0, 1.0, 2.02]} m={C.woodD} />
        {[-1.6, 1.6].map((x) => <group key={x} position={[x, 2.0, 2.02]}><B s={[0.9, 1.0, 0.08]} m={C.stoneD} /><mesh geometry={GEO.plane} material={C.glassN} position={[0, 0, 0.05]} scale={[0.7, 0.8, 1]} /></group>)}
      </group>
      {/* trees + bushes for density */}
      {[[-6, 5], [-9, 9], [6, 6], [9, 11], [-4, 12], [12, 3], [-15, 4]].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}><Cy s={[0.18, 1.6, 0.18]} p={[0, 0.8, 0]} m={C.woodD} /><Sp s={[1.1, 1.2, 1.1]} p={[0, 2.2, 0]} m={C.green} w="m" /></group>
      ))}
      {[-3, -2.2, 2.2, 3].map((x, i) => <Sp key={i} s={[0.5, 0.4, 0.5]} p={[x, 0.3, -4.6]} m={C.green} w="m" />)}
    </group>
  );
};

// ---------- GALLERY (procession) along -z ----------
export const Gallery: React.FC = () => {
  const T = useMemo(() => ({ floor: planks("#e8d2a6", "#a07848", 6, 5) }), []);
  if (T.floor) T.floor.repeat.set(3, 30);
  const M = useMemo(() => ({ floor: matte("#ffffff", { map: T.floor ?? undefined }), wall: matte("#f3e6c8"), mirror: matte("#bfe1f6"), ceil: matte("#f0d9a8") }), [T]);
  const LEN = 70, HW = 3.2;
  return (
    <group>
      <mesh geometry={GEO.plane} material={M.floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 4 - LEN / 2]} scale={[HW * 2, LEN, 1]} receiveShadow />
      <mesh geometry={GEO.plane} material={C.red} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 4 - LEN / 2]} scale={[1.6, LEN, 1]} />
      <B s={[HW * 2, 0.2, LEN]} p={[0, 5.6, 4 - LEN / 2]} m={M.ceil} w={null} />
      <B s={[HW * 2, 5.6, 0.3]} p={[0, 2.8, 4 - LEN]} m={M.wall} />
      {Array.from({ length: 18 }, (_, k) => 3 - k * 4).map((z, k) => (
        <group key={k} position={[0, 0, z]}>
          <B s={[0.3, 5.6, 4]} p={[-HW, 2.8, 0]} m={M.wall} w={null} />
          <mesh geometry={GEO.plane} material={C.glass} position={[-HW + 0.16, 2.8, 0]} rotation={[0, Math.PI / 2, 0]} scale={[1.7, 3.4, 1]} />
          <B s={[0.08, 3.6, 0.1]} p={[-HW + 0.2, 2.8, 0.9]} m={C.gold} />
          <B s={[0.08, 3.6, 0.1]} p={[-HW + 0.2, 2.8, -0.9]} m={C.gold} />
          <B s={[0.3, 5.6, 4]} p={[HW, 2.8, 0]} m={M.wall} w={null} />
          <B s={[0.05, 3.4, 1.7]} p={[HW - 0.17, 2.7, 0]} m={M.mirror} />
          <B s={[0.1, 0.12, 1.9]} p={[HW - 0.2, 4.45, 0]} m={C.gold} />
          <B s={[0.1, 0.12, 1.9]} p={[HW - 0.2, 0.95, 0]} m={C.gold} />
          {/* bench for courtiers */}
          <B s={[0.5, 0.42, 1.4]} p={[HW - 0.6, 0.21, 0]} m={C.red} />
          <group position={[0, 4.4, 0]}>
            <Cy s={[0.02, 1.2, 0.02]} p={[0, 0.6, 0]} m={C.gold} w={null} />
            <I g={GEO.torus} m={C.gold} r={[Math.PI / 2, 0, 0]} s={[0.45, 0.45, 0.45]} w="s" />
            {Array.from({ length: 6 }, (_, i) => { const a = (i / 6) * Math.PI * 2; return <Sp key={i} s={0.045} p={[Math.cos(a) * 0.45, 0.08, Math.sin(a) * 0.45]} m={C.glassN} w={null} />; })}
          </group>
        </group>
      ))}
    </group>
  );
};

// ---------- DINING HALL: long hall along -z; king's table at origin facing +z ----------
export const HALL = { HW: 6, Z0: 8, Z1: -34 };
export const DiningHall: React.FC = () => {
  const T = useMemo(() => ({ wall: damask("#c9473f", "#7d1f23"), wood: planks("#a8693a", "#5c3318", 5, 7), floor: planks("#b77b45", "#6a3d1d", 8, 11),
    art: paint(256, 320, (x) => { const g = x.createLinearGradient(0, 0, 0, 320); g.addColorStop(0, "#8fd0ff"); g.addColorStop(1, "#ffe1a8"); x.fillStyle = g; x.fillRect(0, 0, 256, 320); x.fillStyle = "#4f8f4a"; x.beginPath(); x.ellipse(128, 300, 220, 90, 0, 0, 7); x.fill(); x.fillStyle = "#fbeee2"; x.beginPath(); x.arc(128, 170, 46, 0, 7); x.fill(); x.strokeStyle = INK_C; x.lineWidth = 6; x.stroke(); x.fillStyle = "#f2b630"; for (let i = 0; i < 5; i++) { x.beginPath(); x.moveTo(90 + i * 19, 126); x.lineTo(99 + i * 19, 100); x.lineTo(108 + i * 19, 126); x.fill(); } }),
    cloth: paint(256, 256, (x) => { x.fillStyle = "#fbf6ea"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#d9cdb4"; x.lineWidth = 3; for (let i = 0; i < 8; i++) { x.beginPath(); x.moveTo(i * 32 + 10, 0); x.quadraticCurveTo(i * 32 + 22, 128, i * 32 + 8, 256); x.stroke(); } }) }), []);
  if (T.floor) T.floor.repeat.set(6, 20);
  if (T.wall) T.wall.repeat.set(8, 2);
  const M = useMemo(() => ({ wall: matte("#ffffff", { map: T.wall ?? undefined }), wood: matte("#ffffff", { map: T.wood ?? undefined }), floor: matte("#ffffff", { map: T.floor ?? undefined }), art: flat("#ffffff", { map: T.art ?? undefined }), cloth: matte("#ffffff", { map: T.cloth ?? undefined }) }), [T]);
  const { HW, Z0, Z1 } = HALL; const L = Z0 - Z1; const zc = (Z0 + Z1) / 2;
  return (
    <group>
      <mesh geometry={GEO.plane} material={M.floor} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, zc]} scale={[HW * 2, L, 1]} receiveShadow />
      {/* walls */}
      {[-1, 1].map((sd) => <mesh key={sd} geometry={GEO.plane} material={M.wall} position={[sd * HW, 3, zc]} rotation={[0, -sd * Math.PI / 2, 0]} scale={[L, 6, 1]} receiveShadow />)}
      <mesh geometry={GEO.plane} material={M.wall} position={[0, 3, Z1]} scale={[HW * 2, 6, 1]} />
      <mesh geometry={GEO.plane} material={M.wall} position={[0, 3, Z0]} rotation={[0, Math.PI, 0]} scale={[HW * 2, 6, 1]} />
      {[-1, 1].map((sd) => <group key={sd}><I g={GEO.box} m={M.wood} p={[sd * (HW - 0.05), 0.5, zc]} s={[0.1, 1.0, L]} w={null} /><B s={[0.08, 0.06, L]} p={[sd * (HW - 0.08), 1.02, zc]} m={C.gold} w={null} /></group>)}
      <I g={GEO.box} m={M.wood} p={[0, 0.5, Z1 + 0.05]} s={[HW * 2, 1.0, 0.1]} w={null} />
      <B s={[HW * 2, 0.3, L]} p={[0, 6.1, zc]} m={matte("#f0d9a8")} w={null} />
      {/* windows on left wall, paintings + sconces on right wall */}
      {Array.from({ length: 10 }, (_, i) => Z0 - 2 - i * 4.2).map((z, i) => (
        <group key={i}>
          <group position={[-HW + 0.06, 2.6, z]} rotation={[0, Math.PI / 2, 0]}>
            <B s={[1.4, 2.8, 0.08]} m={C.gold} />
            <mesh geometry={GEO.plane} material={C.glass} position={[0, 0, 0.05]} scale={[1.2, 2.6, 1]} />
            <B s={[0.05, 2.6, 0.04]} p={[0, 0, 0.07]} m={C.gold} w={null} />
          </group>
          <group position={[HW - 0.06, 2.6, z]} rotation={[0, -Math.PI / 2, 0]}>
            <B s={[1.0, 1.25, 0.08]} m={C.gold} />
            <mesh geometry={GEO.plane} material={M.art} position={[0, 0, 0.05]} scale={[0.82, 1.05, 1]} />
          </group>
          <group position={[0, 4.6, z]}>
            <Cy s={[0.02, 1.4, 0.02]} p={[0, 0.7, 0]} m={C.gold} w={null} />
            <I g={GEO.torus} m={C.gold} r={[Math.PI / 2, 0, 0]} s={[0.55, 0.55, 0.55]} w="s" />
            {Array.from({ length: 8 }, (_, k) => { const a = (k / 8) * Math.PI * 2; return <group key={k} position={[Math.cos(a) * 0.55, 0.06, Math.sin(a) * 0.55]}><Cy s={[0.03, 0.14, 0.03]} m={C.cream} w={null} /><Sp s={0.03} p={[0, 0.1, 0]} m={C.glassN} w={null} /></group>; })}
          </group>
        </group>
      ))}
      {/* king's table + throne-chair */}
      <group>
        <I g={GEO.box} m={M.cloth} p={[0, 0.8, 0.2]} s={[3.2, 0.08, 1.3]} w="s" />
        <I g={GEO.box} m={M.cloth} p={[0, 0.42, 0.2]} s={[3.1, 0.76, 1.22]} w="s" />
        <B s={[3.2, 0.05, 0.08]} p={[0, 0.06, 0.82]} m={C.gold} w={null} />
        {[-1.2, 1.2].map((x) => <group key={x} position={[x, 0.84, 0.0]}><Cy s={[0.05, 0.3, 0.05]} p={[0, 0.15, 0]} m={C.gold} /><Cy s={[0.025, 0.14, 0.025]} p={[0, 0.37, 0]} m={C.cream} /><Sp s={0.03} p={[0, 0.47, 0]} m={C.glassN} w={null} /></group>)}
        <group position={[0, 0, -0.75]}>
          <B s={[0.9, 0.12, 0.8]} p={[0, 0.5, 0]} m={C.red} />
          <B s={[0.9, 1.6, 0.14]} p={[0, 1.25, -0.36]} m={C.red} />
          <B s={[1.0, 0.12, 0.2]} p={[0, 2.1, -0.36]} m={C.gold} />
          {[-0.4, 0.4].map((x) => <B key={x} s={[0.08, 0.5, 0.08]} p={[x, 0.25, 0.3]} m={C.gold} />)}
        </group>
      </group>
      {/* velvet rope separating crowd */}
      {Array.from({ length: 9 }, (_, i) => { const a = -1.1 + i * 0.275; return <group key={i} position={[Math.sin(a) * 2.9, 0, 0.2 + Math.cos(a) * 2.4]}><Cy s={[0.03, 0.9, 0.03]} p={[0, 0.45, 0]} m={C.gold} /><Sp s={0.06} p={[0, 0.92, 0]} m={C.gold} /></group>; })}
      {/* tiny stools for duchesses */}
      {[[-1.9, 1.1], [-1.2, 1.7]].map(([x, z], i) => <group key={i} position={[x, 0, z]}><Cy s={[0.13, 0.05, 0.13]} p={[0, 0.2, 0]} m={C.red} />{[0, 1, 2].map((k) => { const a = k * 2.1; return <Cy key={k} s={[0.015, 0.2, 0.015]} p={[Math.cos(a) * 0.08, 0.1, Math.sin(a) * 0.08]} m={C.gold} w={null} />; })}</group>)}
    </group>
  );
};
