// Ep9 «He Had One Choice… Good vs Bad Ending» — approved Test9 style (remark 57):
// real CC0 textures + HDRI, one continuous camera inside each place (time-based Hermite spline, no jerks),
// drawn characters projected into the 3D scene (feet, size, hands follow the 3D camera), smooth dips between places.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK, SuitcaseProp, PaperProp, POLICE, D1 } from "../ep7/Draw2D";
import { useTextures, EnvSet, Street, Suitcase, Office, Prison, Bars, Tex, V, rnd, CASE_P, HOME, DOOR } from "./Sets9";
import WJ from "../../public/ep9/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
export const EP9_FRAMES = Math.round(((WJ as any).dur + 1.0) * FPS);
const END = EP9_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const lerpV = (a: V3, b: V3, k: number) => a.clone().lerp(b, Math.max(0, Math.min(1, k)));
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][]) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 : 0;

// ---------------- cast ----------------
const TOMMY: Look = { coat: "#6b5a46", shade: "#5a4a38", deco: "btns", trim: "#c9b48a", hat: "cap", hatCol: "#4a4640" };
const TOMMY_RICH: Look = { coat: "#23262f", shade: "#1b1d25", deco: "tie", tie: "#d8a840", hat: "top", hatCol: "#141218", stache: true, w: 1.08 };
const TOMMY_FLASH: Look = { coat: "#8a2236", shade: "#721a2c", deco: "suit", hat: "bowler", hatCol: "#16141a" };
const TOMMY_JAIL: Look = { coat: "#8f8b80", shade: "#7a766c", deco: "btns", trim: "#4a463e", hat: "none", hatCol: "#000" };
const BANKER: Look = { coat: "#3d4f44", shade: "#324238", deco: "suit", hat: "top", hatCol: "#16141c", stache: true, w: 1.18 };
const DETECTIVE: Look = { coat: "#7a6a4a", shade: "#66583c", deco: "btns", trim: "#3a3226", hat: "bowler", hatCol: "#1c1a18", stache: true, w: 1.1 };
const KID1: Look = { coat: "#c8503c", shade: "#a8402f", deco: "none", hat: "hair", hatCol: "#4a2a18" };
const KID2: Look = { coat: "#3c78c8", shade: "#2f64a8", deco: "btns", trim: "#e8e1d0", hat: "cap", hatCol: "#6a5a40" };
const KID3: Look = { coat: "#e0b030", shade: "#c49a24", deco: "none", hat: "hair", hatCol: "#2a1a10" };

// ---------------- actors: drawn characters placed in the 3D world ----------------
type Act = { lk: Look; at: V3; h?: number; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; crouch?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wL?: V3; wLk?: number; wR?: V3; wRk?: number; dL?: number[]; dR?: number[]; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 500); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
};
const sOf = (P: Proj, at: V3, h = 1.68) => (h * P.ppm(at)) / 786;
const headOf = (P: Proj, at: V3, h = 1.68, cr = 0): [number, number, number] => { const [x, y] = P.scr(at); const s = sOf(P, at, h); return [x, y + (190 - 866 + 250 * cr) * s, s]; };
const ActorSvg: React.FC<{ A: Act; P: Proj; bri: number; sat: number }> = ({ A, P, bri, sat }) => {
  const [fx, fy] = P.scr(A.at); const s = sOf(P, A.at, A.h); const cr = A.crouch ?? 0; const sg = A.flip ? -1 : 1;
  const arms = A.arms ?? "down"; const b = A.armsB ? HANDS[arms].map((v, i) => v + (HANDS[A.armsB!][i] - v) * (A.am ?? 0)) : HANDS[arms];
  const toD = (w: V3, shx: number) => { const [hx, hy] = P.scr(w); let dx = 211 + (sg * (hx - fx)) / s, dy = (hy - fy) / s + 866 - 250 * cr; const ex = dx - shx, ey = dy - 330, L = Math.hypot(ex, ey); if (L > 360) { dx = shx + (ex / L) * 360; dy = 330 + (ey / L) * 360; } return [dx, dy]; };
  let handL = A.dL, handR = A.dR;
  if (A.wL && (A.wLk ?? 1) > 0) { const [dx, dy] = toD(A.wL, 292); const k = A.wLk ?? 1; handL = [b[3] + (dx - b[3]) * k, b[4] + (dy - b[4]) * k, 30]; }
  if (A.wR && (A.wRk ?? 1) > 0) { const [dx, dy] = toD(A.wR, 128); const k = A.wRk ?? 1; handR = [b[0] + (dx - b[0]) * k, b[1] + (dy - b[1]) * k, -30]; }
  const shoes = A.lk === TOMMY || A.lk === TOMMY_JAIL ? "holes" : A.lk === TOMMY_RICH || A.lk === TOMMY_FLASH ? "shine" : undefined;
  return <g style={{ filter: `brightness(${A.bri ?? bri}) saturate(${sat})` }} opacity={A.op ?? 1}>
    <Char lk={A.lk} vol emo={A.emo} arms={arms} armsB={A.armsB} am={A.am} x={fx} y={fy} s={s} walk={A.walk} crouch={cr} lean={A.lean} tilt={A.tilt} talk={A.talk} blink={A.blink} flip={A.flip} handL={handL} handR={handR} prop={A.prop} propL={A.propL} shoes={shoes} />
  </g>;
};

// ---------------- camera: time-based cubic Hermite through keys (C1-smooth, starts/ends at rest) ----------------
type Key = [number, number[], number[], number];
const herm = (ts: number[], vals: number[][], t: number) => {
  const n = ts.length; if (t <= ts[0]) return vals[0]; if (t >= ts[n - 1]) return vals[n - 1];
  let i = 0; while (t > ts[i + 1]) i++;
  const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h;
  const tan = (j: number) => j === 0 || j === n - 1 ? vals[j].map(() => 0) : vals[j].map((_, c) => (vals[j + 1][c] - vals[j - 1][c]) / (ts[j + 1] - ts[j - 1]));
  const m0 = tan(i), m1 = tan(i + 1); const u2 = u * u, u3 = u2 * u;
  return vals[i].map((p0, c) => (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * m0[c] + (-2 * u3 + 3 * u2) * vals[i + 1][c] + (u3 - u2) * h * m1[c]);
};
const camAt = (K: Key[], t: number) => { const ts = K.map((k) => k[0]); const v = herm(ts, K.map((k) => [...k[1], ...k[2], k[3]]), t); return { pos: V(v[0], v[1], v[2]), tgt: V(v[3], v[4], v[5]), fov: v[6] }; };

// ---------------- sets: light/look per place ----------------
type SetK = "street" | "office" | "day" | "prison";
const SETS: Record<SetK, { bg: string; fog?: [string, number, number]; env: number; bri: number; sat: number; hemi: [string, string, number]; sun: [number, string] }> = {
  street: { bg: "#0a0f1a", fog: ["#141b2a", 6, 55], env: 0.55, bri: 0.66, sat: 0.85, hemi: ["#3a4a70", "#1a1410", 0.5], sun: [0.55, "#8aa0d8"] },
  office: { bg: "#120d0a", env: 0.35, bri: 0.84, sat: 0.95, hemi: ["#6a5a48", "#1a1410", 0.45], sun: [0.15, "#8aa0d8"] },
  day: { bg: "#cfe0f0", env: 0.6, bri: 1.0, sat: 1.0, hemi: ["#fff4e0", "#6a5a48", 1.0], sun: [1.2, "#fff2dc"] },
  prison: { bg: "#05070c", fog: ["#0a0e18", 4, 14], env: 0.25, bri: 0.6, sat: 0.7, hemi: ["#2a3a60", "#0a0a10", 0.35], sun: [0.1, "#8aa0d8"] },
};
type Shot = { a: number; b: number; set: SetK; keys: Key[]; acts: (t: number, f: number) => Act[]; extra?: (t: number, T: Tex) => React.ReactNode; over?: (t: number, P: Proj, f: number) => React.ReactNode; dof: (t: number) => V3; bars?: boolean; rain?: boolean; car?: boolean };

// ---------------- small drawn effects ----------------
const Title: React.FC<{ text: string; k: number; o?: number; y?: number; size?: number; color?: string }> = ({ text, k, o = 1, y = 560, size = 150, color = "#ffe9b0" }) => k <= 0 || o <= 0 ? null : <text x={540} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`translate(540,${y}) scale(${k}) translate(-540,${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b: number) => ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]);
const Puff: React.FC<{ x: number; y: number; k: number; s: number }> = ({ x, y, k, s }) => k <= 0 || k >= 1 ? null : <g opacity={0.6 * (1 - k)}>{Array.from({ length: 9 }, (_, i) => { const a = i * 0.7; const r = (60 + k * 260) * s; return <circle key={i} cx={x + Math.cos(a) * r} cy={y + Math.sin(a) * r * 0.8} r={80 * s * (1 - k * 0.4)} fill="#e8e2d6" stroke={INK} strokeWidth={6} />; })}</g>;
const Bills: React.FC<{ t: number; a: number; x: number; y: number }> = ({ t, a, x, y }) => t < a ? null : <g>{Array.from({ length: 10 }, (_, i) => { const k = t - a; const bx = x + Math.sin(i * 2.3) * 300 + Math.sin(k * 2 + i) * 40; const by = y + k * (260 + (i % 4) * 70) - (i % 5) * 60; return <g key={i} opacity={ip(k, [0.6, 1.3], [1, 0])} transform={`translate(${bx},${by}) rotate(${Math.sin(k * 3 + i) * 40})`}><rect x={-50} y={-22} width={100} height={44} rx={5} fill="#7cc566" stroke={INK} strokeWidth={5} /><circle r={12} fill="#f2e6c0" stroke={INK} strokeWidth={3} /></g>; })}</g>;
const Tears: React.FC<{ x: number; y: number; s: number; t: number }> = ({ x, y, s, t }) => <g>{[-1, 1].map((d, i) => { const k = (t * 0.9 + i * 0.5) % 1; return <path key={i} transform={`translate(${x + d * 62 * s},${y + 20 * s + k * 120 * s}) scale(${s * 0.8})`} d="M0 -22 C8 -6 14 2 14 9 C14 18 7 22 0 22 C-7 22 -14 18 -14 9 C-14 2 -8 -6 0 -22 Z" fill="#8ad0f4" stroke={INK} strokeWidth={5} opacity={1 - k * 0.7} />; })}</g>;
const Bottle: React.FC<{ k: number }> = ({ k }) => <g transform="rotate(28) translate(0,-40)">
  {k > 0 && Array.from({ length: 16 }, (_, i) => { const a = -Math.PI / 2 + (i - 7.5) * 0.09; const r = 60 + ((k * 700 + i * 47) % 420); return <circle key={i} cx={Math.cos(a) * r * 0.5} cy={-120 + Math.sin(a) * r} r={10 + (i % 3) * 6} fill="#fff6dc" stroke={INK} strokeWidth={3} opacity={ip(k, [0, 0.1, 1.6, 2.2], [0, 1, 1, 0.5])} />; })}
  <path d="M-24 90 L-24 -6 C-24 -30 -10 -40 -9 -62 L-9 -112 L9 -112 L9 -62 C10 -40 24 -30 24 -6 L24 90 Z" fill="#2f6a3a" stroke={INK} strokeWidth={6} />
  <rect x={-11} y={-124} width={22} height={28} fill="#e8c24a" stroke={INK} strokeWidth={4} />
  <rect x={-22} y={8} width={44} height={36} fill="#f2e6c0" stroke={INK} strokeWidth={4} />
</g>;
const Binocs: React.FC = () => <g transform="translate(70,-4)"><rect x={-74} y={-22} width={148} height={44} rx={16} fill="#2a2a30" stroke={INK} strokeWidth={6} /><circle cx={-42} r={20} fill="#5a7aa8" stroke={INK} strokeWidth={5} /><circle cx={42} r={20} fill="#5a7aa8" stroke={INK} strokeWidth={5} /></g>;
const Rain: React.FC<{ t: number; w: number; h: number; n?: number }> = ({ t, w, h, n = 80 }) => { const r = rnd(3); const drops = Array.from({ length: n }, () => ({ x: r() * (w + 120) - 60, y0: r() * 2000, sp: 2400 + r() * 1400, l: 40 + r() * 70, a: 0.08 + r() * 0.16 }));
  return <svg width={w} height={h} style={{ position: "absolute", pointerEvents: "none" }}>{drops.map((d, i) => { const y = ((d.y0 + t * d.sp) % (h + 180)) - 100; return <line key={i} x1={d.x} y1={y} x2={d.x - d.l * 0.18} y2={y + d.l} stroke="#d8e4f4" strokeWidth={1.8} opacity={d.a} strokeLinecap="round" />; })}</svg>; };
const Poster: React.FC = () => { const m = React.useMemo(() => { const c = document.createElement("canvas"); c.width = 512; c.height = 700; const x = c.getContext("2d")!;
  x.fillStyle = "#e8dfc6"; x.fillRect(0, 0, 512, 700); x.fillStyle = "#1b1726"; x.textAlign = "center"; x.font = "bold 70px Georgia"; x.fillText("BANK", 256, 110); x.fillText("ROBBED!", 256, 190);
  x.fillStyle = "#8a1a1a"; x.font = "bold 96px Georgia"; x.fillText("$10,000", 256, 330); x.fillStyle = "#1b1726"; x.font = "38px Georgia"; x.fillText("STOLEN IN A", 256, 420); x.fillText("BROWN SUITCASE", 256, 470);
  x.fillRect(60, 520, 392, 8); x.font = "italic 34px Georgia"; x.fillText("Police Dept.", 256, 600);
  const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshStandardMaterial({ map: tx, roughness: 0.9, emissive: new THREE.Color("#ffffff"), emissiveMap: tx, emissiveIntensity: 0.25 }); }, []);
  return <mesh material={m} position={[-7.18, 1.75, -4.6]} rotation={[0, Math.PI / 2, 0.03]}><planeGeometry args={[0.9, 1.23]} /></mesh>; };

// ======================= SHOTS =======================
// A · 0 → 15.6 · rainy street: suitcase in a puddle → Tommy walks in → his shoes → kids in the window → he finds and opens it
const tzA = (t: number) => (t < 11 ? -13.25 + 1.3 * t : 1.05 + 0.5 * Math.sin(Math.min(1, (t - 11) / 0.6) * Math.PI / 2));
const TOM_X = -0.45;
const crA = (t: number) => Math.max(0, ip(t, [12.05, 12.2, 12.7], [0, -0.06, 1]));
const lidA = (t: number) => ip(t, [12.95, 13.5], [0, 1], Easing.out(Easing.back(1.4)));
const glowA = (t: number) => ip(t, [13.0, 13.6], [0, 1], eo);
const lidPoint = (t: number) => { const a = lidA(t) * 1.9; return V(0, 0.2 + Math.sin(a) * 0.42 + 0.06, -0.21 + Math.cos(a) * 0.42).applyAxisAngle(V(0, 1, 0), -0.35).add(CASE_P); };
const KIDS = [{ lk: KID1, z: -2.15, e: [[8.4, "sad"], [9.3, "happy"], [10.0, "sad"]] }, { lk: KID2, z: -2.6, e: [[8.4, "nervous"], [9.0, "sad"], [9.8, "happy"]] }, { lk: KID3, z: -3.05, e: [[8.4, "sad"], [9.6, "nervous"], [10.3, "happy"]] }] as const;
const SHOT_A: Shot = {
  a: 0, b: 15.6, set: "street", rain: true,
  keys: [
    [0.0, [1.7, 0.45, 4.5], [0.5, 0.14, 1.9], 34], [2.3, [2.3, 0.6, 3.7], [0.5, 0.18, 1.9], 34], [4.2, [1.2, 1.3, 4.6], [-0.3, 1.0, -4], 38],
    [5.7, [0.6, 1.55, 0.2], [-0.45, 1.15, -5.8], 32], [7.0, [0.5, 1.35, -1.0], [-0.45, 1.0, -4.15], 36], [7.9, [0.25, 0.32, -1.5], [-0.45, 0.2, -3.0], 40],
    [8.6, [0.6, 0.4, -0.5], [-0.45, 0.25, -2.1], 40], [9.5, [1.6, 1.4, 0.6], [7.2, 1.45, -2.6], 32], [10.4, [2.0, 1.3, 0.9], [7.2, 1.35, -2.6], 28],
    [11.4, [2.1, 1.3, 5.0], [-0.2, 0.95, 0.9], 42], [12.7, [1.6, 0.95, 4.0], [0.0, 0.62, 1.7], 40], [14.0, [1.9, 1.1, 4.7], [0.0, 0.62, 1.7], 40], [15.6, [1.7, 1.15, 4.4], [-0.1, 0.75, 1.6], 37],
  ],
  acts: (t, f) => {
    const z = tzA(t), walking = t < 11.55, ph = (z + 13.5) * 4.4, cr = crA(t), reach = ip(t, [12.35, 12.85], [0, 1]);
    const tom: Act = { lk: TOMMY, at: V(TOM_X, 0, z), emo: emoAt(t, [[0, "nervous"], [6.3, "sad"], [7.7, "nervous"], [8.9, "sad"], [10.1, "nervous"], [11.1, "shock"], [11.6, "nervous"], [12.95, "shock"], [13.6, "greedy"], [14.5, "shock"], [14.9, "greedy"]]),
      walk: walking ? ph : undefined, crouch: cr, lean: walking ? Math.sin(ph) * 1.5 : ip(t, [11.6, 12.6], [0, 10]), tilt: ip(t, [11.1, 11.4], [0, 9]) - ip(t, [13.3, 13.7], [0, 6]),
      blink: walking && blinkAt(f, 1), wL: reach > 0 ? lidPoint(t) : undefined, wLk: reach, dR: cr > 0.3 ? [150, 560 - 250 * cr * 0.2, -40] : undefined, bri: 0.66 + glowA(t) * 0.12 };
    const kids: Act[] = KIDS.map((k, i) => ({ lk: k.lk, at: V(7.45, 0.62, k.z), h: 0.95, emo: emoAt(t, k.e as any), arms: (i === 0 ? "wave" : i === 1 ? "clasp" : "face") as Arms, armsB: "down" as Arms, am: i === 0 ? 0.5 + 0.5 * Math.sin(t * 6) : 0.3 + 0.3 * Math.sin(t * 2 + i), lean: Math.sin(t * 1.7 + i) * 3, blink: blinkAt(f, 5 + i), bri: 0.92 }));
    return [tom, ...kids];
  },
  extra: (t, T) => <Suitcase T={T} open={lidA(t)} glow={glowA(t)} />,
  dof: (t) => { const tom = V(TOM_X, 1.0, tzA(t)); return t < 4.0 ? lerpV(CASE_P, tom, ip(t, [3.4, 4.0], [0, 1])) : t < 9.0 ? tom : t < 11.0 ? lerpV(V(HOME.x, 1.3, HOME.z), tom, ip(t, [10.4, 11.0], [0, 1])) : lerpV(tom, V(TOM_X, 0.8, 1.55), ip(t, [12.0, 12.5], [0, 1])); },
  over: (t, P) => { const z = tzA(t); const [hx, hy, s] = headOf(P, V(TOM_X, 0, z), 1.68, crA(t)); const g = glowA(t); const [fx, fy] = P.scr(V(TOM_X, 0, z)); const ph = (z + 13.5) * 4.4;
    return <>
      {t > 7.3 && t < 9.0 && [0, 1].map((side) => { const k = ((ph / Math.PI + side) % 2) / 2; return <g key={side} opacity={ip(k, [0, 0.1, 0.5], [0, 0.9, 0])}>{Array.from({ length: 7 }, (_, i) => { const a = Math.PI + (i / 6) * Math.PI; const r = (40 + k * 260) * s; return <circle key={i} cx={fx + (side ? 50 : -60) * s + Math.cos(a) * r} cy={fy + Math.sin(a) * r * 0.55} r={7 * s * 2.2} fill="#cfe0f4" />; })}</g>; })}
      {g > 0 && <ellipse cx={hx} cy={hy} rx={370 * s} ry={330 * s} fill="url(#gold2)" opacity={g} style={{ mixBlendMode: "screen" }} />}
      <Title text="1925" k={pop(t, W(8))} o={hold(t, W(8), W(15))} y={330} size={190} color="#ffe2a0" />
      <Title text="$10,000" k={pop(t, W(36))} o={hold(t, W(36), 15.6)} y={330} size={180} color="#a8f08a" />
    </>; },
};

// B · 15.6 → 18.7 · ending 1: he carries the case to the police station door
const pathB = (t: number) => { const k = ip(t, [15.75, 18.25], [0, 1], Easing.linear); const x = -2.6 + (-6.0 + 2.6) * k, z = -0.3 + (-1.5 + 0.3) * k; return V(x, ip(-x, [3.3, 3.6], [0, 0.24]), z); };
const SHOT_B: Shot = {
  a: 15.6, b: 18.7, set: "street", rain: true,
  keys: [[15.6, [-3.0, 1.35, -4.8], [-1.8, 1.0, 0.2], 36], [17.0, [-3.5, 1.4, -4.6], [-3.9, 1.1, -0.8], 38], [18.7, [-3.7, 1.6, -4.5], [-6.3, 1.9, -1.8], 42]],
  acts: (t, f) => { const p = pathB(t); const walking = t > 15.75 && t < 18.25; const ph = (p.x + 2.6) * -4.4 * 1.05;
    return [{ lk: TOMMY, at: p, emo: emoAt(t, [[15.6, "happy"], [16.6, "smug"], [17.5, "happy"], [18.1, "nervous"]]), walk: walking ? ph : undefined, lean: walking ? Math.sin(ph) * 1.5 : Math.sin(t * 1.6) * 2, blink: blinkAt(f, 2),
      prop: <g transform="translate(0,-10) scale(1.5)"><SuitcaseProp /></g>, arms: walking ? "down" : "hold", armsB: "down", am: walking ? 0 : 0.5 }]; },
  dof: (t) => pathB(t).clone().setY(1.1),
  over: (t) => <><Title text="ENDING 1" k={pop(t, W(39))} o={hold(t, W(39), W(43))} y={330} size={170} color="#ffd34a" /><Title text="HONEST" k={pop(t, W(42))} o={hold(t, W(42), 18.5)} y={330} size={130} color="#bff0ff" /></>,
};

// C · 18.7 → 25.3 · banker's office at night: shock → "An honest man? I need you." → handshake
const BK0 = V(1.95, 0, -1.7), BK1 = V(0.95, 0, -0.62), TM0 = V(-0.6, 0, -0.55), TM1 = V(0.0, 0, -0.55);
const bkAt = (t: number) => lerpV(BK0, BK1, ip(t, [23.6, 24.2], [0, 1]));
const tmAt = (t: number) => lerpV(TM0, TM1, ip(t, [23.8, 24.2], [0, 1]));
const SHAKE = (t: number) => V(0.47, 1.0 + (t > 24.3 ? Math.sin(t * 14) * 0.04 : 0), -0.6);
const SHOT_C: Shot = {
  a: 18.7, b: 25.3, set: "office",
  keys: [[18.7, [0.3, 1.5, 3.3], [0.6, 1.0, -1.4], 42], [20.6, [1.2, 1.45, 1.7], [1.7, 1.25, -1.6], 38], [22.3, [0.9, 1.4, 1.9], [1.4, 1.2, -1.4], 36], [23.5, [0.7, 1.5, 3.7], [0.8, 1.1, -1.0], 42], [25.3, [0.5, 1.4, 2.9], [0.47, 1.05, -0.6], 40]],
  acts: (t, f) => { const shk = ip(t, [24.0, 24.35], [0, 1]);
    const bk: Act = { lk: BANKER, at: bkAt(t), emo: emoAt(t, [[18.7, "smug"], [19.4, "nervous"], [20.0, "shock"], [21.4, "happy"], [22.3, "laugh"], [23.0, "happy"], [24.3, "laugh"]]),
      arms: t < 21.7 ? "hip" : t < 23.0 ? "give" : "point", armsB: t < 20.6 ? "face" : undefined, am: ip(t, [20.0, 20.4, 21.2, 21.5], [0, 1, 1, 0]), talk: talkAt(t, [[21.7, 22.6], [23.0, 23.8]]),
      walk: t > 23.6 && t < 24.2 ? t * 7 : undefined, lean: Math.sin(t * 1.5) * 2.5 + (t > 20.0 && t < 21.4 ? -6 : 0), blink: blinkAt(f, 3), wR: shk > 0 ? SHAKE(t) : undefined, wRk: shk };
    const tm: Act = { lk: TOMMY, at: tmAt(t), emo: emoAt(t, [[18.7, "nervous"], [19.5, "happy"], [20.7, "nervous"], [21.7, "shock"], [22.4, "happy"], [23.0, "shock"], [23.6, "happy"], [24.3, "laugh"]]),
      arms: "clasp", armsB: "down", am: Math.max(0, Math.sin(t * 1.3)) * 0.4, walk: t > 23.8 && t < 24.2 ? t * 7 : undefined, lean: Math.sin(t * 1.7 + 1) * 2, tilt: t > 21.7 && t < 22.4 ? 6 : 0, blink: blinkAt(f, 4), wL: shk > 0 ? SHAKE(t) : undefined, wLk: shk };
    return [bk, tm]; },
  extra: (t, T) => <Suitcase T={T} open={1} glow={0.8} p={V(0.6, 0.775, -1.35)} ry={0.12} />,
  dof: (t) => lerpV(V(1.95, 1.3, -1.7), V(0.45, 1.1, -0.6), ip(t, [23.2, 23.8], [0, 1])),
  over: (t, P) => { const [x, y] = P.scr(SHAKE(t)); const k = ip(t, [24.3, 24.6, 25.1], [0, 1, 0]); return k > 0 ? <g opacity={k}>{Array.from({ length: 6 }, (_, i) => { const a = i * 1.05 + t; return <path key={i} transform={`translate(${x + Math.cos(a) * 120},${y + Math.sin(a) * 90}) scale(${0.8 + k * 0.4})`} d="M0 -26 L7 -7 L26 0 L7 7 L0 26 L-7 7 L-26 0 L-7 -7 Z" fill="#ffe27a" stroke={INK} strokeWidth={4} />; })}</g> : null; },
};

// D · 25.3 → 27.9 · ten years later: Tommy runs the bank (same office, daylight, money on the desk)
const SHOT_D: Shot = {
  a: 25.3, b: 27.9, set: "day",
  keys: [[25.3, [0.2, 1.5, 3.4], [1.3, 1.2, -1.6], 40], [27.9, [1.2, 1.4, 2.3], [1.8, 1.2, -1.7], 36]],
  acts: (t, f) => [
    { lk: TOMMY_RICH, at: V(2.05, 0, -1.75), emo: emoAt(t, [[25.3, "smug"], [26.0, "happy"], [26.6, "laugh"], [27.3, "smug"]]), arms: "hip", armsB: "wave", am: ip(t, [26.5, 26.8], [0, 0.8]) * (0.7 + 0.3 * Math.sin(t * 7)), lean: Math.sin(t * 1.6) * 3, blink: blinkAt(f, 6) },
    { lk: D1, at: V(1.0, 0, -0.7), emo: emoAt(t, [[25.3, "happy"], [26.3, "nervous"], [27.0, "happy"]]), arms: "give", prop: <g transform="translate(10,0) scale(1.2)"><PaperProp text="BANK" /></g>, lean: 8 + Math.sin(t * 2) * 3, blink: blinkAt(f, 7) },
  ],
  dof: () => V(2.05, 1.3, -1.75),
  over: (t) => <Title text="10 YEARS LATER" k={pop(t, W(69))} o={hold(t, W(69), 27.8)} y={330} size={120} color="#ffe9b0" />,
};

// E · 27.9 → 37.8 · ending 2: keeps the money → new suit → new car → champagne … then the camera finds who is watching
const TE = V(0.55, 0, 1.0);
const SHOT_E: Shot = {
  a: 27.9, b: 37.8, set: "street", rain: true, car: true,
  keys: [[27.9, [0.2, 1.4, 5.0], [0.6, 1.0, 1.0], 38], [30.2, [-0.4, 1.3, 4.0], [0.6, 1.05, 1.0], 36], [31.3, [-0.9, 1.25, 4.6], [1.6, 0.95, -0.2], 44], [32.6, [-0.2, 1.3, 3.8], [0.7, 1.25, 1.0], 36],
    [34.0, [-0.9, 1.5, 3.0], [-5.0, 1.6, -4.4], 40], [35.8, [-2.6, 1.6, -1.6], [-6.2, 1.5, -5.4], 34], [37.8, [-3.7, 1.6, -2.9], [-6.2, 1.55, -5.6], 30]],
  acts: (t, f) => { const suit = t >= W(82); const pk = t - 32.05;
    const tom: Act = { lk: suit ? TOMMY_FLASH : TOMMY, at: TE, emo: emoAt(t, [[27.9, "nervous"], [28.5, "greedy"], [29.0, "smug"], [29.6, "greedy"], [30.2, "smug"], [30.9, "happy"], [31.5, "laugh"], [32.0, "laugh"], [32.6, "happy"], [33.0, "laugh"], [34.0, "happy"], [35.0, "laugh"]]),
      arms: !suit ? "hold" : t < 30.9 ? "hip" : t < 31.9 ? "hip" : "up", armsB: t >= 31.9 ? "hip" : undefined, am: t >= 31.9 ? 0.35 + 0.15 * Math.sin(t * 5) : 0,
      prop: !suit ? <g transform="translate(60,10) scale(1.5)"><SuitcaseProp /></g> : undefined,
      propL: t >= 31.9 ? <Bottle k={Math.max(0, pk)} /> : undefined,
      wL: t >= 30.9 && t < 31.9 ? V(1.55, 0.95, 0.85) : undefined, wLk: ip(t, [30.9, 31.2, 31.7, 31.9], [0, 1, 1, 0]),
      lean: Math.sin(t * 1.8) * 3 + (t > 31.0 && t < 31.9 ? 5 : 0), tilt: !suit ? 5 : 0, blink: blinkAt(f, 8), bri: 0.7 };
    const det: Act = { lk: DETECTIVE, at: V(-6.15, 0.24, -5.85), emo: emoAt(t, [[33.4, "smug"], [34.5, "angry"], [35.6, "smug"], [36.2, "angry"], [37.0, "smug"]]), arms: t < 35.5 ? "hip" : "face", prop: t >= 35.5 ? <Binocs /> : undefined, lean: Math.sin(t * 1.4) * 2, blink: blinkAt(f, 9), bri: 0.62 };
    const cop: Act = { lk: POLICE, at: V(-6.5, 0.24, -7.4), emo: emoAt(t, [[33.4, "angry"], [35.0, "smug"], [36.5, "angry"]]), arms: "fists", armsB: "hip", am: 0.5 + 0.5 * Math.sin(t * 1.3), lean: Math.sin(t * 1.2 + 2) * 2, blink: blinkAt(f, 10), bri: 0.55 };
    return [tom, det, cop]; },
  extra: () => <><Poster /><pointLight position={[2.0, 1.0, 2.2]} intensity={5} distance={6} decay={1.6} color="#ffe2a8" /><pointLight position={[-5.6, 2.6, -4.6]} intensity={3} distance={4} decay={1.6} color="#ffd8a0" /></>,
  dof: (t) => t < 33.6 ? V(0.55, 1.1, 1.0) : lerpV(V(0.55, 1.1, 1.0), V(-6.15, 1.5, -5.85), ip(t, [33.6, 34.6], [0, 1])),
  over: (t, P) => { const [x, y, s] = headOf(P, TE); return <>
    <Puff x={x} y={y + 380 * s} s={s * 0.8} k={ip(t, [W(82) - 0.1, W(82) + 0.35], [0, 1], Easing.linear)} />
    <Title text="ENDING 2" k={pop(t, W(76))} o={hold(t, W(76), W(80))} y={330} size={170} color="#ff6a5a" />
    <Title text="NEW SUIT" k={pop(t, W(82))} o={hold(t, W(82), W(84))} y={330} size={130} color="#ffd34a" />
    <Title text="NEW CAR" k={pop(t, W(84))} o={hold(t, W(84), W(86))} y={330} size={130} color="#ffd34a" />
    <Title text="CHAMPAGNE!" k={pop(t, W(86))} o={hold(t, W(86), W(89))} y={330} size={130} color="#ffd34a" />
  </>; },
};

// F · 37.8 → 40.0 · one week later: police knock on his door, Tommy opens
const knock = (t: number) => [38.8, 39.0, 39.2].reduce((m, a) => Math.max(m, ip(t, [a - 0.08, a, a + 0.1], [0, 1, 0])), 0);
const SHOT_F: Shot = {
  a: 37.8, b: 40.0, set: "street", rain: true,
  keys: [[37.8, [3.3, 1.5, -5.0], [6.8, 1.4, -8.8], 40], [40.0, [4.2, 1.45, -6.1], [6.9, 1.35, -8.9], 34]],
  acts: (t, f) => [
    { lk: POLICE, at: V(6.25, 0.24, -8.05), emo: emoAt(t, [[37.8, "angry"], [38.6, "smug"], [39.4, "angry"]]), arms: "hip", wL: V(7.13 - knock(t) * 0.08, 1.5, -8.45), wLk: ip(t, [38.4, 38.7], [0, 1]), lean: 4 + Math.sin(t * 1.5) * 2, blink: blinkAt(f, 11), bri: 0.68 },
    { lk: POLICE, at: V(5.6, 0.24, -9.55), emo: emoAt(t, [[37.8, "smug"], [39.0, "angry"]]), arms: "fists", lean: Math.sin(t * 1.3) * 2, blink: blinkAt(f, 12), bri: 0.62 },
    { lk: TOMMY_FLASH, at: V(6.95, 0.24, -8.9), emo: emoAt(t, [[39.4, "shock"], [39.8, "nervous"]]), arms: "face", armsB: "down", am: ip(t, [39.7, 40.0], [0, 1]), op: ip(t, [39.4, 39.6], [0, 1]), bri: 0.7, blink: false },
  ],
  dof: () => V(6.6, 1.4, -8.6),
  over: (t) => <Title text="1 WEEK LATER" k={pop(t, W(104))} o={hold(t, W(104), W(108))} y={330} size={120} color="#ffe9b0" />,
};

// G · 40.0 → 43.0 · prison
const TG = V(0, 0, 1.05);
const SHOT_G: Shot = {
  a: 40.0, b: 43.0, set: "prison", bars: true,
  keys: [[40.0, [0.6, 1.5, 4.2], [0, 1.2, 0.6], 40], [43.0, [0.2, 1.35, 3.0], [0, 1.25, 1.0], 34]],
  acts: (t, f) => [{ lk: TOMMY_JAIL, at: TG, emo: emoAt(t, [[40.0, "sad"], [40.6, "shock"], [41.3, "sad"], [41.7, "nervous"], [42.3, "sad"]]), wL: V(0.2, 1.3, 1.6), wR: V(-0.2, 1.3, 1.6), lean: Math.sin(t * 1.1) * 2, tilt: 4 + Math.sin(t * 0.9) * 3, blink: blinkAt(f, 13) }],
  dof: () => V(0, 1.4, 1.1),
  over: (t, P) => { const [x, y, s] = headOf(P, TG); return <><Bills t={t} a={W(113)} x={540} y={300} />{t > 41.2 && <Tears x={x} y={y} s={s} t={t} />}</>; },
};

// H · 43.0 → end · split: ending 1 (bank, gold) vs ending 2 (prison, blue)
const SPLIT_TOP: Shot = { a: 43.0, b: END, set: "day", keys: [[43.0, [0.7, 1.45, 1.7], [1.8, 1.25, -1.7], 34], [END, [1.0, 1.4, 1.4], [1.9, 1.2, -1.7], 30]],
  acts: (t, f) => [{ lk: TOMMY_RICH, at: V(2.05, 0, -1.75), emo: emoAt(t, [[43, "happy"], [44, "laugh"], [45, "smug"], [46, "happy"], [47, "laugh"]]), arms: "hip", armsB: "wave", am: 0.4 + 0.3 * Math.sin(t * 5), lean: Math.sin(t * 1.6) * 3, blink: blinkAt(f, 14) }], dof: () => V(2.05, 1.3, -1.75) };
const SPLIT_BOT: Shot = { a: 43.0, b: END, set: "prison", bars: true, keys: [[43.0, [0.25, 1.35, 3.1], [0, 1.25, 1.0], 36], [END, [0.1, 1.3, 2.8], [0, 1.25, 1.0], 33]],
  acts: (t, f) => [{ lk: TOMMY_JAIL, at: TG, emo: emoAt(t, [[43, "sad"], [44, "nervous"], [45, "sad"], [46.2, "shock"], [47, "sad"]]), wL: V(0.2, 1.3, 1.6), wR: V(-0.2, 1.3, 1.6), tilt: 4 + Math.sin(t) * 3, lean: Math.sin(t * 1.1) * 2, blink: blinkAt(f, 15) }], dof: () => V(0, 1.4, 1.1) };
const SHOTS = [SHOT_A, SHOT_B, SHOT_C, SHOT_D, SHOT_E, SHOT_F, SHOT_G];
const CUTS = [15.6, 18.7, 25.3, 27.9, 37.8, 40.0, 43.0];
const WHOOSH = [18.7, 27.9, 40.0, 43.0];

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; shot: Shot; t: number; f: number; w: number; h: number; top?: number }> = ({ T, shot, t, f, w, h, top = 0 }) => {
  const S = SETS[shot.set]; const { pos, tgt, fov } = camAt(shot.keys, t); const P = mkProj(pos, tgt, fov, w, h);
  const acts = shot.acts(t, f).map((A) => ({ A, d: P.depth(A.at) })).filter((x) => x.d > 0.4).sort((x, y) => y.d - x.d);
  return <div style={{ position: "absolute", left: 0, top, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2 }} camera={{ fov: 40, near: 0.05, far: 500 }}>
      <color attach="background" args={[S.bg]} />
      {S.fog && <fog attach="fog" args={S.fog} />}
      <EnvSet hdr={T.hdr} k={S.env} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      <hemisphereLight args={S.hemi} />
      <directionalLight position={[-8, 18, -6]} intensity={S.sun[0]} color={S.sun[1]} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} />
      {shot.set === "street" ? <Street T={T} t={t} car={shot.car} /> : shot.set === "prison" ? <Prison T={T} /> : <Office T={T} day={shot.set === "day"} money={shot.set === "day"} />}
      {shot.extra?.(t, T)}
      {acts.map(({ A }, i) => { const k = (A.h ?? 1.68) / 1.68; return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.012, A.at.z]} scale={[0.42 * k, 0.3 * k, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.45 * (A.op ?? 1)} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.5} intensity={1.2} distanceFalloff={0.6} />
        <Bloom intensity={0.55} luminanceThreshold={0.82} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={-0.02} contrast={0.1} />
        <DepthOfField target={shot.dof(t)} worldFocusRange={1.8} bokehScale={4} />
        <Noise opacity={0.025} />
        <Vignette eskil={false} offset={0.22} darkness={0.55} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs><radialGradient id="gold"><stop offset="0" stopColor="#ffcf60" stopOpacity={0.55} /><stop offset="1" stopColor="#ffcf60" stopOpacity={0} /></radialGradient></defs>
      {acts.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} bri={S.bri} sat={S.sat} />)}
    </svg>
    {shot.bars && <ThreeCanvas width={w} height={h} gl={{ antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.2 }} camera={{ fov: 40, near: 0.05, far: 500 }} style={{ position: "absolute", left: 0, top: 0 }}>
      <EnvSet hdr={T.hdr} k={0.3} /><Cam pos={pos} tgt={tgt} fov={fov} /><ambientLight intensity={0.25} color="#8aa0d8" /><spotLight position={[0.6, 2.9, -1.9]} angle={0.8} intensity={18} distance={8} decay={1.5} color="#a8c4ff" /><pointLight position={[0.5, 2.2, 3.5]} intensity={3} distance={6} color="#4a5a8a" /><Bars />
    </ThreeCanvas>}
    {shot.over && <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}><defs><radialGradient id="gold2"><stop offset="0" stopColor="#ffcf60" stopOpacity={0.55} /><stop offset="1" stopColor="#ffcf60" stopOpacity={0} /></radialGradient></defs>{shot.over(t, P, f)}</svg>}
    {shot.rain && <Rain t={t} w={w} h={h} />}
  </div>;
};

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1540 }}><div style={{ fontFamily: "CapFont", fontSize: 92, color: "#fff", WebkitTextStroke: "11px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/[.,…?!]+$/, "").toLowerCase()}</div></AbsoluteFill>; };

const SplitOver: React.FC<{ t: number }> = ({ t }) => { const sk = pop(t, W(122)); const ck = pop(t, W(129)); const qk = pop(t, W(124));
  return <svg width={1080} height={1920} style={{ position: "absolute" }}>
    <rect x={0} y={952} width={1080} height={16} fill="#ffd34a" stroke={INK} strokeWidth={5} />
    {[[0, "#ffd34a", "1"], [960, "#ff6a5a", "2"]].map(([y, c, n]) => <g key={n as string} transform={`translate(120,${(y as number) + 130}) scale(${pop(t, 43.05 + (n === "2" ? 0.2 : 0))})`}><circle r={78} fill={c as string} stroke={INK} strokeWidth={12} /><text y={34} fontSize={100} fontFamily="CapFont" textAnchor="middle" fill={INK}>{n}</text></g>)}
    {sk > 0 && t < W(124) && <g transform={`translate(540,960) scale(${sk * 2.2})`}><g transform="translate(0,-50)"><SuitcaseProp /></g></g>}
    {t >= W(124) && t < W(129) && <Title text="1 OR 2 ?" k={qk} y={1010} size={170} color="#ffffff" />}
    {t >= W(129) && <Title text="COMMENT 1 OR 2" k={ck * (1 + 0.04 * Math.sin(t * 8))} y={1000} size={112} color="#ffd34a" />}
  </svg>; };

export const Ep9: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures();
  // places blend into each other (crossfade ±XF s), no hard cuts (remark 58)
  const XF = 0.4;
  const segs: { a: number; b: number; node: () => React.ReactNode }[] = [
    ...SHOTS.map((sh) => ({ a: sh.a, b: sh.b, node: () => <View T={T!} shot={sh} t={t} f={f} w={1080} h={1920} /> })),
    { a: 43.0, b: END + 1, node: () => <><View T={T!} shot={SPLIT_TOP} t={t} f={f} w={1080} h={960} top={0} /><View T={T!} shot={SPLIT_BOT} t={t} f={f} w={1080} h={960} top={960} /><SplitOver t={t} /></> },
  ];
  const vis = segs.filter((g) => t >= g.a - XF && t < g.b + XF);
  return <AbsoluteFill style={{ background: "#05070c" }}>
    {T && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}>{g.node()}</AbsoluteFill>)}
    <AbsoluteFill style={{ background: "#000", opacity: ip(t, [0, 0.3], [0.6, 0]) + ip(t, [END - 0.4, END], [0, 1]) }} />
    <Caption t={t} />
    <Audio src={staticFile("ep9/voice.wav")} />
    <Audio src={staticFile("ep9/bed.wav")} volume={0.9} />
    <Sequence from={0} durationInFrames={Math.round(18.7 * FPS)}><Audio src={staticFile("ep9/rain.wav")} loop volume={0.18} /></Sequence>
    <Sequence from={Math.round(27.9 * FPS)} durationInFrames={Math.round(12.1 * FPS)}><Audio src={staticFile("ep9/rain.wav")} loop volume={0.15} /></Sequence>
    {WHOOSH.map((c, i) => <Sequence key={i} from={Math.round(c * FPS) - 8} durationInFrames={40}><Audio src={staticFile("ep9/sfx_whoosh.wav")} volume={0.09} /></Sequence>)}
    <Sequence from={Math.round(32.05 * FPS)} durationInFrames={60}><Audio src={staticFile("ep9/sfx_pop.wav")} volume={0.25} /></Sequence>
    {[38.8, 39.0, 39.2].map((a, i) => <Sequence key={i} from={Math.round(a * FPS)} durationInFrames={30}><Audio src={staticFile("ep9/sfx_punch.wav")} volume={0.22} /></Sequence>)}
  </AbsoluteFill>;
};
