// Ep14 «He Sold His Village's Only Bridge… On Purpose» — skill shorts-game-look: big 3D river valley, game cameras (drone, tracking,
// low bridge pass, slow-mo throw, timelapse night, reveal drone over 300 rafts), counters/tags, drawn people (remarks 45/75/77),
// loop: the last handshake (on a raft) frames like the first one (on the bridge).
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast, HueSaturation } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK, PaperProp } from "../ep7/Draw2D";
import { EnvSet, Tex, V } from "../ep9/Sets9";
import { Army, ArmyState, armyPos } from "../ep12/Sets12";
import { useSprites, Sprites, KNIGHT_A, KNIGHT_B, KNIGHT_C } from "../ep12/Sprites12";
import { Sky14, River, Terrain, Bridge, Village, Camp, Flames, Rafts, raftWater, raftPose, useCards, Cards, Card, groundH, gp, riverZ, BR, BANK_Y, YARD, PILE_P, SQUARE, PEN, CAMP, PLANK_N, plankZ, GoatSvg } from "./Sets14";
import WJ from "../../public/ep14/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
export const EP14_FRAMES = Math.round(((WJ as any).dur + 0.7) * FPS);
const END = EP14_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][]) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 : 0;

const FILES = ["castle_wall_slates", "rough_wood", "dark_wooden_planks", "plastered_wall_04", "red_brick_03"];
const useTextures14 = () => {
  const [tex, setTex] = React.useState<Tex | null>(null); const [h] = React.useState(() => delayRender("textures14"));
  React.useEffect(() => { const L = new THREE.TextureLoader(); const out: Tex = {}; const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep9/tex/night.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep10/tex/day.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdrDay = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [h]);
  return tex;
};

// ---------------- cast (original) ----------------
const HERO: Look = { coat: "#3f7a8a", shade: "#33646f", deco: "btns", trim: "#f2d27a", hat: "cap", hatCol: "#8a5a2a" };
const GEN: Look = { coat: "#6a1e2a", shade: "#561822", deco: "btns", trim: "#e8b830", hat: "plume", hatCol: "#b8bec6", stache: true };
const GRANNY: Look = { coat: "#8a5a9a", shade: "#744a82", deco: "btns", trim: "#f2e2b0", hat: "hair", hatCol: "#d8d8d8" };
const SMITH: Look = { coat: "#4a4048", shade: "#3a3238", deco: "none", hat: "none", hatCol: "#000", stache: true, w: 1.15 };
const V1: Look = { coat: "#4a7a5a", shade: "#3c6649", deco: "btns", trim: "#e8e1d0", hat: "cap", hatCol: "#6a4a2a" };
const V2: Look = { coat: "#c86a8a", shade: "#ac5674", deco: "btns", trim: "#fff0c8", hat: "hair", hatCol: "#7a4220" };
const V3L: Look = { coat: "#b8703a", shade: "#9c5e30", deco: "none", hat: "hair", hatCol: "#4a3020", stache: true };
const V4: Look = { coat: "#5a6aa8", shade: "#4a588c", deco: "tie", tie: "#e8c040", hat: "bowler", hatCol: "#3a2a1c" };
const SOLD: Look[] = [KNIGHT_A, KNIGHT_B, KNIGHT_C];

// ---------------- drawn props ----------------
const Shoe: React.FC = () => <g><path d="M-60 0 C-60 -30 -40 -44 -20 -40 L10 -34 C30 -30 56 -20 64 0 L64 14 L-60 14 Z" fill="#7a3a24" stroke={INK} strokeWidth={7} strokeLinejoin="round" /><path d="M-60 14 L64 14 L64 24 L-60 24 Z" fill="#3a2418" stroke={INK} strokeWidth={6} /><path d="M-10 -36 L-2 -14 M6 -32 L14 -12" stroke="#f2e2b0" strokeWidth={5} /></g>;
const Hammer: React.FC<{ r?: number }> = ({ r = 0 }) => <g transform={`rotate(${r})`}><path d="M0 30 L0 -120" stroke="#8a6040" strokeWidth={14} strokeLinecap="round" /><rect x={-40} y={-150} width={80} height={40} rx={6} fill="#5a5a62" stroke={INK} strokeWidth={6} /></g>;
const Axe: React.FC = () => <g><path d="M0 40 L0 -200" stroke="#7a5236" strokeWidth={12} strokeLinecap="round" /><path d="M0 -200 C40 -220 70 -190 70 -150 C50 -160 20 -160 0 -150 Z" fill="#c8ccd2" stroke={INK} strokeWidth={6} /></g>;
const Torch: React.FC<{ t: number }> = ({ t }) => <g><path d="M0 40 L0 -170" stroke="#6a4a2a" strokeWidth={14} strokeLinecap="round" /><path d={`M-22 -170 C-30 -210 ${-6 + Math.sin(t * 13) * 8} -250 ${Math.sin(t * 11) * 6} -290 C16 -250 30 -210 22 -170 Z`} fill="#ffb030" stroke={INK} strokeWidth={5} /><path d={`M-10 -172 C-12 -200 ${Math.sin(t * 15) * 5} -220 0 -240 C8 -215 12 -195 10 -172 Z`} fill="#fff2a0" /></g>;
const Bag: React.FC = () => <g><path d="M-50 -10 C-70 40 -60 90 0 92 C60 90 70 40 50 -10 Z" fill="#c8a060" stroke={INK} strokeWidth={7} /><path d="M-30 -14 L30 -14 L20 -36 L-20 -36 Z" fill="#a8804a" stroke={INK} strokeWidth={6} /><text x={0} y={60} fontSize={64} fontFamily="CapFont" textAnchor="middle" fill="#3a2a10">$</text></g>;
const Lantern: React.FC<{ t: number }> = ({ t }) => <g><path d="M0 0 L0 30" stroke={INK} strokeWidth={6} /><rect x={-26} y={30} width={52} height={64} rx={8} fill="#ffd77a" stroke={INK} strokeWidth={6} opacity={0.95} /><circle cx={0} cy={62} r={14 + Math.sin(t * 9) * 2} fill="#fff6c8" /><rect x={-30} y={92} width={60} height={10} fill="#4a3a2a" stroke={INK} strokeWidth={4} /></g>;
const Scroll: React.FC<{ text: string }> = ({ text }) => <PaperProp text={text} s={1.1} r={-6} />;

// ---------------- actors (drawn, projected into the 3D camera) ----------------
type Act = { lk: Look; at: V3; h?: number; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wR?: V3; wRk?: number; wL?: V3; wLk?: number; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number; z?: number; drip?: boolean };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number; q: THREE.Quaternion };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 3000); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, q: cam.quaternion.clone(), depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
};
const headW = (A: Act) => A.at.clone().add(V(0, (676 * (A.h ?? 1.6)) / 786, 0));
const place = (A: Act, P: Proj) => { const [fx, fy] = P.scr(A.at); return { fx, fy, s: ((A.h ?? 1.6) * P.ppm(A.at)) / 786 }; };
const reach = (P: Proj, fx: number, fy: number, s: number, sg: number, w: V3, sh: number, base: number[], k: number, off: number) => {
  const [hx, hy] = P.scr(w); let dx = 211 + (sg * (hx - fx)) / s, dy = (hy - fy) / s + 866; const ex = dx - sh, ey = dy - 330, L = Math.hypot(ex, ey); if (L > 380) { dx = sh + (ex / L) * 380; dy = 330 + (ey / L) * 380; }
  return [base[off] + (dx - base[off]) * k, base[off + 1] + (dy - base[off + 1]) * k, (off ? 30 : -30) + (off ? 20 : -20) * k]; };
const ActorSvg: React.FC<{ A: Act; P: Proj; t: number }> = ({ A, P, t }) => {
  const { fx, fy, s } = place(A, P); const sg = A.flip ? -1 : 1;
  const arms = A.arms ?? "down"; const b = A.armsB ? HANDS[arms].map((v, i) => v + (HANDS[A.armsB!][i] - v) * (A.am ?? 0)) : HANDS[arms];
  const handR = A.wR && (A.wRk ?? 1) > 0 ? reach(P, fx, fy, s, sg, A.wR, 128, b, A.wRk ?? 1, 0) : undefined;
  const handL = A.wL && (A.wLk ?? 1) > 0 ? reach(P, fx, fy, s, sg, A.wL, 292, b, A.wLk ?? 1, 3) : undefined;
  return <g style={{ filter: `brightness(${A.bri ?? 1})` }} opacity={A.op ?? 1}>
    <ellipse cx={fx} cy={fy + 4 * s} rx={120 * s} ry={26 * s} fill="#000" opacity={0.3} />
    <Char lk={A.lk} vol emo={A.emo} arms={arms} armsB={A.armsB} am={A.am} x={fx} y={fy} s={s} walk={A.walk} lean={A.lean} tilt={A.tilt} talk={A.talk} blink={A.blink} flip={A.flip} handR={handR} handL={handL} prop={A.prop} propL={A.propL} />
    {A.drip && [0, 1, 2, 3].map((i) => { const k = ((t * 1.3 + i * 0.27) % 1); return <path key={i} transform={`translate(${fx + (i - 1.5) * 70 * s},${fy - (720 - k * 500) * s}) scale(${s * 1.4})`} opacity={1 - k} d="M0 -16 C8 -4 12 4 12 10 C12 18 6 22 0 22 C-6 22 -12 18 -12 10 C-12 4 -8 -4 0 -16 Z" fill="#7ac8ff" stroke={INK} strokeWidth={4} />; })}
  </g>;
};

// ---------------- camera ----------------
type Key = [number, number[], number[], number];
const herm = (ts: number[], vals: number[][], t: number) => {
  const n = ts.length; if (t <= ts[0]) return vals[0]; if (t >= ts[n - 1]) return vals[n - 1];
  let i = 0; while (t > ts[i + 1]) i++;
  const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h;
  const tan = (j: number) => j === 0 || j === n - 1 ? vals[j].map(() => 0) : vals[j].map((_, c) => (vals[j + 1][c] - vals[j - 1][c]) / (ts[j + 1] - ts[j - 1]));
  const m0 = tan(i), m1 = tan(i + 1); const u2 = u * u, u3 = u2 * u;
  return vals[i].map((p0, c) => (2 * u3 - 3 * u2 + 1) * p0 + (u3 - 2 * u2 + u) * h * m0[c] + (-2 * u3 + 3 * u2) * vals[i + 1][c] + (u3 - u2) * h * m1[c]);
};
type CamS = { pos: V3; tgt: V3; fov: number };
const camAt = (K: Key[], t: number): CamS => { const v = herm(K.map((k) => k[0]), K.map((k) => [...k[1], ...k[2], k[3]]), t); return { pos: V(v[0], v[1], v[2]), tgt: V(v[3], v[4], v[5]), fov: v[6] }; };

// ---------------- HUD ----------------
const Title: React.FC<{ text: string; k: number; o?: number; x?: number; y?: number; size?: number; color?: string; rot?: number }> = ({ text, k, o = 1, x = 540, y = 330, size = 150, color = "#ffe9b0", rot = 0 }) => k <= 0 || o <= 0 ? null : <text x={x} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`rotate(${rot} ${x} ${y}) translate(${x},${y}) scale(${k}) translate(${-x},${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b0: number) => { const b = Math.max(b0, a + 0.45); return ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]); };
const roll = (t: number, a: number, from: number, to: number, d = 0.6) => from + (to - from) * ip(t, [a, a + d], [0, 1], Easing.out(Easing.cubic));
const Tag: React.FC<{ x: number; y: number; label: string; k: number; col?: string; t: number; ring?: number }> = ({ x, y, label, k, col = "#ffd34a", t, ring = 70 }) => k <= 0 ? null : <g transform={`translate(${x},${y})`} opacity={Math.min(1, k * 2)}>
  <ellipse rx={ring * k * (1 + 0.08 * Math.sin(t * 6))} ry={ring * 0.42 * k} fill="none" stroke={col} strokeWidth={6} style={{ filter: `drop-shadow(0 0 8px ${col})` }} />
  <path d="M0 -40 L0 -120" stroke={col} strokeWidth={5} /><g transform={`translate(0,-150) scale(${k})`}><rect x={-label.length * 20 - 26} y={-38} width={label.length * 40 + 52} height={72} rx={16} fill="#17131c" stroke={col} strokeWidth={5} /><text y={18} fontSize={48} fontFamily="CapFont" textAnchor="middle" fill={col}>{label}</text></g></g>;
const Counter: React.FC<{ label: string; n: number; k: number; icon?: string; col?: string }> = ({ label, n, k, icon = "⛵", col = "#ffd34a" }) => k <= 0 ? null : <g transform={`translate(540,250) scale(${k})`}><rect x={-320} y={-80} width={640} height={140} rx={28} fill="#17131c" opacity={0.85} stroke={col} strokeWidth={7} />
  <text x={-268} y={22} fontSize={80} fontFamily="CapFont" fill={col}>{icon}</text><text x={40} y={28} fontSize={82} fontFamily="CapFont" textAnchor="middle" fill="#fff">{label} {Math.round(n)}</text></g>;
const Stamp: React.FC<{ t: number; a: number; text: string; x?: number; y?: number; col?: string }> = ({ t, a, text, x = 540, y = 520, col = "#e0302c" }) => { const k = ip(t, [a, a + 0.12, a + 0.2], [2.4, 0.92, 1], Easing.out(Easing.quad)); const o = ip(t, [a, a + 0.06], [0, 1]); if (t < a) return null;
  return <g transform={`translate(${x},${y}) rotate(-12) scale(${k})`} opacity={o}><rect x={-text.length * 48 - 40} y={-90} width={text.length * 96 + 80} height={170} rx={20} fill="none" stroke={col} strokeWidth={16} /><text y={50} fontSize={150} fontFamily="CapFont" textAnchor="middle" fill={col}>{text}</text></g>; };
const Arrow: React.FC<{ x: number; y: number; k: number; label: string; dir: number; col?: string }> = ({ x, y, k, label, dir, col = "#7dff9a" }) => k <= 0 ? null : <g transform={`translate(${x},${y}) scale(${k})`}>
  <path d={dir > 0 ? "M-70 0 L40 0 L40 -30 L90 15 L40 60 L40 30 L-70 30 Z" : "M70 0 L-40 0 L-40 -30 L-90 15 L-40 60 L-40 30 L70 30 Z"} fill={col} stroke={INK} strokeWidth={7} transform="translate(0,-15)" />
  <text y={-50} fontSize={60} fontFamily="CapFont" textAnchor="middle" fill="#fff" stroke={INK} strokeWidth={10} paintOrder="stroke">{label}</text></g>;
const Clock: React.FC<{ t: number; a: number; k: number }> = ({ t, a, k }) => k <= 0 ? null : <g transform={`translate(540,600) scale(${k})`}><circle r={90} fill="#fff8e0" stroke={INK} strokeWidth={10} />
  <path d={`M0 0 L${Math.sin((t - a) * 9) * 60} ${-Math.cos((t - a) * 9) * 60}`} stroke={INK} strokeWidth={10} strokeLinecap="round" /><path d={`M0 0 L${Math.sin((t - a) * 0.75) * 40} ${-Math.cos((t - a) * 0.75) * 40}`} stroke="#c8323c" strokeWidth={12} strokeLinecap="round" /></g>;
const Slowmo: React.FC = () => <g transform="translate(70,150)"><rect width={330} height={84} rx={14} fill="#2f5db4" stroke={INK} strokeWidth={6} /><text x={165} y={62} fontSize={56} fontFamily="CapFont" textAnchor="middle" fill="#fff">SLOW-MO</text></g>;

type Ph = "day" | "dusk" | "night" | "dawn" | "late";
type Shot = { a: number; b: number; keys?: Key[]; cam?: (t: number) => CamS; ph: Ph; tw?: (t: number) => number; acts: (t: number, f: number) => Act[]; over?: (t: number, P: Proj, f: number) => React.ReactNode; dof: (t: number) => V3; range?: number; shake?: number };

// ======================= WORLD STATE OVER TIME =======================
// bridge planks left (1 = whole bridge); taken apart from the south end, plank by plank, after the sale
const T_SELL = W(61), T_PLANK = W(65);
const bridgeLeft = (t: number) => t < W(16) + 0.3 ? 1 : t < T_PLANK ? 1 : ip(t, [T_PLANK, W(68) + 0.3, W(73)], [1, 0.45, 0], Easing.linear);
const plankLift = (t: number) => { if (t < T_PLANK || t > W(73)) return -1; const left = bridgeLeft(t) * PLANK_N; return 1 - (left - Math.floor(left)); };
const logsK = (t: number) => t < W(16) + 0.3 ? ip(t, [W(11) - 0.2, W(15) + 0.4], [0.25, 1], Easing.linear) : t < W(68) ? 0 : t < W(90) ? ip(t, [W(68), W(73) - 0.1], [0, 1], Easing.linear) : t < W(103) ? ip(t, [W(93), W(103)], [1, 0.55]) : 0;
const raftWork = (t: number) => t < W(93) ? 0 : t < W(103) + 0.3 ? ip(t, [W(93), W(99), W(102) + 0.2], [0.05, 0.7, 1], Easing.linear) : 0;
const emptyK = (t: number) => t > W(103) - 0.3 && t < W(168) ? 1 : 0;
const raftHead = (t: number) => t < W(142) - 0.5 ? -999 : 232 + (t - W(142)) * 3.2;
// army: local coords of the Ep12 army (marches +z) → world via rotation π around y, standing on the south bank
const armyState = (t: number): ArmyState | null => {
  if (t > W(36) - 0.4 && t < W(49) + 0.3) return { front: -ip(t, [W(36) - 0.4, W(49) + 0.3], [112, 98], Easing.linear), flee: 0, atWall: 0, t };
  if (t > W(103) - 0.4 && t < W(113) + 0.3) return { front: -ip(t, [W(103) - 0.4, W(113)], [42, 19.5], Easing.out(Easing.quad)), flee: 0, atWall: ip(t, [W(112), W(113)], [0, 1]), t };
  if (t > W(113) && t < W(132) + 0.3) return { front: -19.5, flee: 0, atWall: 1, t, panic: t > W(117) ? ip(t, [W(117), W(118)], [0, 0.6]) : 0 };
  return null; };
const armyW = (s: ArmyState, i: number) => { const p = armyPos(s, i); return V(-p.x, BANK_Y + p.y, -p.z); };
// people in the village while it is still full
const CROWD: [number, number, number][] = (() => { const o: [number, number, number][] = []; let s = 7; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let i = 0; i < 26; i++) { const a = r() * 6.28, d = 3 + r() * 16; const x = SQUARE.x + Math.cos(a) * d * 1.3, z = SQUARE.z + 4 + Math.sin(a) * d * 0.8; o.push([x, z, i]); } return o; })();
const GOATS: [number, number][] = [[PEN.x - 1.4, PEN.z + 0.6], [PEN.x + 1.0, PEN.z - 0.4], [PEN.x + 0.2, PEN.z + 1.2], [PEN.x - 0.6, PEN.z - 1.1]];

// ======================= SHOTS =======================
const HS = V(0, BR.y + 1.33, 0.02);                    // handshake point (hook)
const H_BR = V(0, BR.y, -0.62), G_BR = V(0, BR.y, 0.62);
const shakeHand = (t: number) => HS.clone().add(V(0, Math.sin(t * 9) * 0.05, 0));
// S1 · 0 → W(11) · hook: handshake on the bridge, SOLD stamp
const SHOT_HOOK: Shot = {
  a: 0, b: W(11), ph: "day",
  keys: [[0, [-5.6, 2.6, 1.6], [0, 2.05, 0.05], 40], [W(8), [-5.0, 2.5, 0.4], [0, 2.1, 0], 38], [W(11) + 0.3, [-4.4, 2.6, -0.6], [0, 2.15, 0], 36]],
  acts: (t, f) => [
    { lk: HERO, at: H_BR, emo: emoAt(t, [[0, "smug"], [W(4), "happy"], [W(8), "smug"]]), arms: "down", wL: shakeHand(t), blink: blinkAt(f, 1), talk: talkAt(t, [[0.1, 0.9]]), lean: 4 },
    { lk: GEN, at: G_BR, h: 1.7, emo: emoAt(t, [[0, "greedy"], [W(4) + 0.3, "laugh"], [W(10), "greedy"]]), arms: "down", wR: shakeHand(t), blink: blinkAt(f, 2), lean: -4 },
  ],
  over: (t, P) => { const g = P.scr(G_BR.clone().add(V(0, 2.1, 0))); return <><Stamp t={t} a={W(1)} text="SOLD" y={430} />
    {t > W(8) && <Tag x={g[0]} y={g[1]} label="THE ENEMY" k={pop(t, W(9))} col="#ff5a5a" t={t} ring={50} />}</>; },
  dof: () => V(0, 2.2, 0), range: 2.5,
};
// S2 · W(11) → W(16) · "for a pile of wood": logs fall on the pile in his yard
const SHOT_PILE: Shot = {
  a: W(11), b: W(16), ph: "day",
  keys: [[W(11) - 0.3, [PILE_P.x + 5.5, 3.2, PILE_P.z + 4.2], [PILE_P.x, 1.6, PILE_P.z], 44], [W(16) + 0.3, [PILE_P.x + 4.2, 2.6, PILE_P.z + 4.8], [PILE_P.x - 0.4, 1.8, PILE_P.z], 40]],
  acts: (t, f) => [{ lk: HERO, at: gp(PILE_P.x + 2.2, PILE_P.z + 1.6), emo: emoAt(t, [[0, "happy"], [W(13), "laugh"], [W(15), "smug"]]), arms: "hip", armsB: "give", am: ip(t, [W(13), W(14)], [0, 1]), blink: blinkAt(f, 1), lean: 3 }],
  over: (t) => <><Title text="FOR A PILE" k={pop(t, W(11))} o={hold(t, W(11), W(16) + 0.2)} size={120} y={360} /><Title text="OF WOOD" k={pop(t, W(13))} o={hold(t, W(13), W(16) + 0.2)} size={150} color="#ffd34a" y={520} rot={-3} /></>,
  dof: () => PILE_P.clone().add(V(0, 1, 0)), range: 6,
};
// S3 · W(16) → W(28) · drone: the village on one side of a wild river
const SHOT_DRONE: Shot = {
  a: W(16), b: W(28), ph: "day",
  keys: [[W(16) - 0.3, [6, 34, -80], [0, 0, -28], 48], [W(23), [5, 30, -72], [0, 0, -20], 48], [W(28) + 0.3, [4, 24, -60], [0, 0, -8], 48]],
  acts: () => [], dof: () => V(0, 0, -20), range: 0,
  over: (t, P) => { const r = P.scr(V(-8, 0.3, 2)), v = P.scr(V(2, 4, -34)); return <>{t > W(19) && t < W(26) && <Tag x={v[0]} y={v[1]} label="HIS VILLAGE" k={pop(t, W(19))} t={t} ring={120} />}
    {t > W(26) && <Tag x={r[0]} y={r[1]} label="WILD RIVER" k={pop(t, W(26))} col="#7ad8ff" t={t} ring={140} />}</>; },
};
// S4 · W(28) → W(36) · one bridge, one way in, one way out (low pass along the water)
const SHOT_BRIDGE: Shot = {
  a: W(28), b: W(36), ph: "day",
  keys: [[W(28) - 0.3, [9, 4.2, -14], [0, 1.4, -3], 48], [W(33), [8.5, 3.6, -1], [0, 1.5, 1], 48], [W(36) + 0.3, [8, 4.0, 11], [0, 1.6, 4], 48]],
  acts: (t, f) => [{ lk: V1, at: V(0.3, BR.y, -6 + (t - W(28)) * 1.4), emo: "happy", walk: t * 9, blink: blinkAt(f, 3), arms: "down" }, { lk: V3L, at: V(-0.4, BR.y, 7 - (t - W(28)) * 1.2), emo: "smug", walk: t * 8, blink: blinkAt(f, 4), arms: "hip" }],
  over: (t, P) => { const n = P.scr(V(0, 2.4, -14)), s = P.scr(V(0, 2.4, 13)); return <><Counter label="BRIDGES:" n={1} k={pop(t, W(28))} icon="🌉" />
    <Arrow x={n[0]} y={n[1] - 80} k={pop(t, W(32))} label="WAY IN" dir={1} />{t > W(35) - 0.1 && <Arrow x={s[0]} y={s[1] - 80} k={pop(t, W(35))} label="WAY OUT" dir={-1} col="#ff7a5a" />}</>; },
  dof: () => V(0, 1.4, 0), range: 30,
};
// S5 · W(36) → W(44) · dusk: an army is coming — 300 soldiers with torches
const SHOT_ARMY: Shot = {
  a: W(36), b: W(44), ph: "dusk",
  keys: [[W(36) - 0.3, [-14, 5.5, 92], [0, 2.4, 112], 46], [W(41), [-9, 3.4, 94], [0, 2.4, 110], 44], [W(44) + 0.3, [-5, 2.4, 94], [0, 2.4, 106], 42]],
  acts: () => [], dof: () => V(0, 2, 100), range: 40,
  over: (t) => <><Counter label="SOLDIERS:" n={roll(t, W(41), 0, 300, 0.9)} k={pop(t, W(41))} icon="⚔" col="#ff6a5a" /><Title text="AN ARMY" k={pop(t, W(38))} o={hold(t, W(38), W(41))} size={150} color="#ffffff" y={520} /></>,
};
// S6 · W(44) → W(49) · torches, axes — two days away
const SOLDIER_C = V(1.8, BANK_Y, 97.0);
const SHOT_AXES: Shot = {
  a: W(44), b: W(49), ph: "dusk",
  cam: (t) => { const d = (t - W(44)) * 0.5; const k = ip(t, [W(44), W(49)], [0, 1]); return { pos: V(SOLDIER_C.x + 0.4 - 0.6 * k, 2.3, SOLDIER_C.z - 4.6 + 0.8 * k - d), tgt: V(SOLDIER_C.x + 0.7, 2.15, SOLDIER_C.z - 0.4 - d), fov: 42 }; },
  acts: (t, f) => [{ lk: KNIGHT_A, at: SOLDIER_C.clone().add(V(0, 0, -(t - W(44)) * 0.5)), emo: emoAt(t, [[0, "angry"], [W(45), "smug"], [W(47), "angry"]]), arms: "hold", walk: t * 8, prop: <Torch t={t} />, propL: <Axe />, blink: blinkAt(f, 5) },
    { lk: KNIGHT_C, at: SOLDIER_C.clone().add(V(1.5, 0, 1.0 - (t - W(44)) * 0.5)), emo: "angry", arms: "hold", walk: t * 8 + 1, prop: <Torch t={t + 1} />, blink: blinkAt(f, 6) }],
  over: (t) => <><Clock t={t} a={W(46)} k={pop(t, W(46))} /><Title text="2 DAYS AWAY" k={pop(t, W(46))} o={hold(t, W(46), W(49) + 0.3)} size={130} color="#ffd34a" y={830} /></>,
  dof: () => SOLDIER_C.clone().add(V(0, 1, 0)), range: 4,
};
// S7 · W(49) → W(61) · so what does he do? walks over the bridge to the enemy camp
const heroWalk = (t: number) => V(0.2, BR.y, ip(t, [W(49), W(61)], [-12, 15.5], Easing.linear));
const SHOT_WALK: Shot = {
  a: W(49), b: W(61), ph: "day",
  cam: (t) => { const h = heroWalk(t); return { pos: V(-5.2 + 0.4 * Math.sin(t * 0.4), 2.9, h.z - 2.2), tgt: V(0.2, 2.1, h.z + 0.3), fov: 42 }; },
  acts: (t, f) => [{ lk: HERO, at: heroWalk(t), emo: emoAt(t, [[0, "smug"], [W(54), "happy"], [W(59), "smug"]]), arms: "hip", walk: t * 9, blink: blinkAt(f, 1), lean: 4, talk: 0 }],
  over: (t) => <><Title text="SO WHAT" k={pop(t, W(49))} o={hold(t, W(49), W(54))} size={140} y={380} /><Title text="DOES HE DO?" k={pop(t, W(51))} o={hold(t, W(51), W(54) + 0.2)} size={130} color="#ffd34a" y={540} />
    {t > W(57) && <Title text="ENEMY CAMP →" k={pop(t, W(58))} o={hold(t, W(58), W(61) + 0.3)} size={100} color="#ff8a6a" y={420} />}</>,
  dof: (t) => heroWalk(t).add(V(0, 1, 0)), range: 6,
};
// S8 · W(61) → W(65) · sells them the bridge (at the camp gate, deal on paper)
const GATE_H = V(-0.7, BANK_Y, 26), GATE_G = V(0.7, BANK_Y, 26.4);
const SHOT_SELL: Shot = {
  a: W(61), b: W(65), ph: "day",
  keys: [[W(61) - 0.3, [-2.6, 2.3, 22.6], [0, 2.1, 26.3], 40], [W(65) + 0.3, [-1.6, 2.2, 23.2], [0, 2.15, 26.3], 36]],
  acts: (t, f) => [{ lk: HERO, at: GATE_H, emo: emoAt(t, [[0, "smug"], [W(63), "happy"]]), arms: "give", prop: undefined, propL: t < W(63) ? <Scroll text="BRIDGE" /> : undefined, blink: blinkAt(f, 1), talk: talkAt(t, [[W(61), W(64)]]), lean: 5 },
    { lk: GEN, at: GATE_G, h: 1.7, emo: emoAt(t, [[0, "greedy"], [W(63), "laugh"]]), arms: "hold", prop: t >= W(63) ? <Scroll text="BRIDGE" /> : undefined, blink: blinkAt(f, 2), lean: -3 },
    { lk: KNIGHT_B, at: V(2.4, BANK_Y, 28.5), emo: "laugh", arms: "hip", blink: blinkAt(f, 7) }, { lk: KNIGHT_A, at: V(-2.6, BANK_Y, 29.5), emo: "smug", arms: "hold", blink: blinkAt(f, 8) }],
  over: (t) => <Stamp t={t} a={W(64)} text="SOLD" y={520} />,
  dof: () => V(0, 2, 26.2), range: 3,
};
// S9 · W(65) → W(68) · plank by plank: soldiers take the bridge apart
const SHOT_PLANKS: Shot = {
  a: W(65), b: W(68), ph: "day",
  keys: [[W(65) - 0.3, [4.6, 3.6, 16.5], [0, 1.6, 7], 46], [W(68) + 0.3, [4.4, 3.6, 10], [0, 1.6, 1], 46]],
  acts: (t, f) => { const front = BR.z0 + bridgeLeft(t) * (BR.z1 - BR.z0);
    return [0, 1, 2].map((i) => ({ lk: SOLD[i], at: V(-0.8 + i * 0.8, BR.y, front - 0.6 - i * 0.6), emo: (["greedy", "laugh", "smug"] as Emo[])[i], arms: "up" as Arms, armsB: "hold" as Arms, am: 0.5 + 0.5 * Math.sin(t * 8 + i * 2), blink: blinkAt(f, 9 + i), lean: Math.sin(t * 8 + i) * 4 })); },
  over: (t) => <><Counter label="PLANKS:" n={Math.round(bridgeLeft(t) * PLANK_N)} k={pop(t, W(65))} icon="🪵" /><Title text="PLANK BY PLANK" k={pop(t, W(66))} o={hold(t, W(66), W(68) + 0.3)} size={110} y={520} /></>,
  dof: (t) => V(0, 1.6, BR.z0 + bridgeLeft(t) * (BR.z1 - BR.z0) - 1), range: 8,
};
// S10 · W(68) → W(73) · they pay him in logs (pile grows; counter)
const SHOT_PAY: Shot = {
  a: W(68), b: W(73), ph: "day",
  keys: [[W(68) - 0.3, [PILE_P.x + 3.8, 2.4, PILE_P.z + 5.6], [PILE_P.x, 1.5, PILE_P.z], 42], [W(73) + 0.3, [PILE_P.x + 5.2, 3.0, PILE_P.z + 5.0], [PILE_P.x + 0.4, 1.7, PILE_P.z], 44]],
  acts: (t, f) => [{ lk: HERO, at: gp(PILE_P.x + 2.4, PILE_P.z + 1.8), emo: emoAt(t, [[0, "greedy"], [W(70), "laugh"], [W(72), "happy"]]), arms: "up", armsB: "hip", am: 0.5 + 0.5 * Math.sin(t * 5), blink: blinkAt(f, 1), lean: Math.sin(t * 5) * 3 }],
  over: (t) => <><Counter label="LOGS:" n={logsK(t) * 21 * 14} k={pop(t, W(69))} icon="🪵" col="#7dff9a" /><Title text="PAID IN LOGS" k={pop(t, W(70))} o={hold(t, W(70), W(73) + 0.2)} size={110} color="#7dff9a" y={480} /></>,
  dof: () => PILE_P.clone().add(V(0, 1, 0)), range: 6,
};
// S11 · W(73) → W(78) · the whole village is furious
const FUR = [V(-12.2, 0, -21.0), V(-11.5, 0, -22.2), V(-12.9, 0, -21.9), V(-11.0, 0, -20.4)];
const H_YARD = V(-13.6, 0, -23.2);
const g0 = (p: V3) => gp(p.x, p.z);
const SHOT_FURY: Shot = {
  a: W(73), b: W(78), ph: "late",
  keys: [[W(73) - 0.3, [-8.8, 2.7, -17.0], [-12.4, 1.8, -22.2], 48], [W(78) + 0.3, [-9.4, 2.4, -17.8], [-12.4, 1.85, -22.2], 44]],
  acts: (t, f) => [{ lk: HERO, at: g0(H_YARD), emo: emoAt(t, [[0, "nervous"], [W(76), "smug"]]), arms: "hip", blink: blinkAt(f, 1) },
    ...[V1, V2, V3L, V4].map((lk, i) => ({ lk, at: g0(FUR[i]), emo: (["angry", "angry", "angry", "shock"] as Emo[])[i], arms: (["fists", "point", "fists", "up"] as Arms[])[i], armsB: "up" as Arms, am: 0.5 + 0.5 * Math.sin(t * 7 + i * 1.7), talk: Math.abs(Math.sin(t * 14 + i)) * 0.8, blink: blinkAt(f, 3 + i), lean: -5 + Math.sin(t * 6 + i) * 3 }))],
  over: (t) => <Title text="FURIOUS!" k={pop(t, W(77))} o={hold(t, W(77), W(78) + 0.3)} size={160} color="#ff5a5a" y={420} rot={-5} />,
  dof: () => V(-11, 2, -22), range: 5,
};
// S12 · W(78) → W(84) · grandma throws a shoe (slow-mo), bonk
const GR = V(-9.0, 0, -20.0);
const shoeK = (t: number) => ip(t, [W(80) - 0.05, W(83) + 0.05], [0, 1], Easing.linear);
const SHOT_SHOE: Shot = {
  a: W(78), b: W(84), ph: "late",
  cam: (t) => { const a = g0(GR).add(V(-0.3, 1.6, 0)), b = g0(H_YARD).add(V(0, 1.6, 0)); const k = ip(t, [W(79), W(83) + 0.1], [0, 1]); const p = a.clone().lerp(b, k); const n = V(-0.57, 0, 0.82); return { pos: p.clone().add(n.multiplyScalar(3.4 + 1.2 * Math.sin(Math.PI * k))).add(V(0, 0.3, 0)), tgt: p, fov: 44 }; },
  acts: (t, f) => [{ lk: GRANNY, at: g0(GR), h: 1.45, emo: emoAt(t, [[0, "angry"], [W(81), "smug"]]), arms: t < W(80) ? "up" : "point", blink: blinkAt(f, 2), lean: t < W(80) ? 6 : -10, prop: t < W(80) ? <Shoe /> : undefined, talk: talkAt(t, [[W(78), W(80)]]) },
    { lk: HERO, at: g0(H_YARD), emo: t < W(83) ? "nervous" : "shock", arms: t < W(83) ? "down" : "face", blink: blinkAt(f, 1), tilt: t > W(83) ? 10 * Math.exp(-(t - W(83)) * 4) * Math.sin((t - W(83)) * 30) : 0 }],
  over: (t, P) => { const k = shoeK(t); const a = g0(GR).add(V(-0.3, 1.9, 0)), b = g0(H_YARD).add(V(0, 1.75, 0)); const p = a.clone().lerp(b, k).add(V(0, Math.sin(Math.PI * k) * 1.1, 0)); const [x, y] = P.scr(p); const s = P.ppm(p) / 380;
    const hp = P.scr(b);
    return <>{t > W(80) && t < W(83) + 0.1 && <g transform={`translate(${x},${y}) rotate(${k * 540}) scale(${s})`}><Shoe /></g>}{t > W(80) && t < W(83) && <Slowmo />}
      {t > W(83) && t < W(84) + 0.3 && <><g transform={`translate(${hp[0]},${hp[1]}) rotate(${(t - W(83)) * 90}) translate(110,0)`}><Shoe /></g><Title text="BONK!" k={pop(t, W(83))} o={hold(t, W(83), W(84) + 0.3)} size={150} color="#ffd34a" x={hp[0]} y={hp[1] - 120} rot={8} /></>}</>; },
  tw: (t) => t < W(80) ? t : t < W(83) ? W(80) + (t - W(80)) * 0.35 : t,
  dof: () => V(-11, 2, -21.5), range: 6,
};
// S13 · W(84) → W(90) · the blacksmith calls him a traitor
const SM = V(-10.6, 0, -20.4);
const SHOT_SMITH: Shot = {
  a: W(84), b: W(90), ph: "late",
  keys: [[W(84) - 0.3, [-8.2, 1.8, -17.2], [-10.6, 2.4, -20.4], 40], [W(90) + 0.3, [-8.8, 1.9, -17.6], [-11.0, 2.3, -20.8], 36]],
  acts: (t, f) => [{ lk: SMITH, at: g0(SM), h: 1.8, emo: emoAt(t, [[0, "angry"], [W(87), "angry"], [W(89), "shock"]]), arms: "point", armsB: "fists", am: ip(t, [W(88), W(89)], [0, 1]), prop: <Hammer r={-20} />, blink: blinkAt(f, 3), talk: talkAt(t, [[W(85), W(90)]]), lean: -6 },
    { lk: V2, at: g0(V(-12.6, 0, -21.6)), emo: "angry", arms: "fists", blink: blinkAt(f, 4), lean: Math.sin(t * 6) * 3 }],
  over: (t, P) => { const s = P.scr(g0(SM).add(V(0, 2.2, 0))); return <>{t > W(88) && <Tag x={s[0] + 160} y={s[1] - 40} label="TRAITOR!" k={pop(t, W(89))} col="#ff5a5a" t={t} ring={0} />}</>; },
  dof: () => g0(SM).add(V(0, 1.4, 0)), range: 3,
};
// S14 · W(90) → W(99) · he doesn't argue — he starts building. All night (lantern, timelapse)
const H_WORK = V(-13.0, 0, -25.6);
const SHOT_NIGHT: Shot = {
  a: W(90), b: W(99), ph: "night",
  keys: [[W(90) - 0.3, [-8.6, 2.6, -21.0], [-13.4, 1.6, -25.8], 44], [W(96), [-9.4, 3.4, -21.6], [-13.6, 1.4, -26.2], 46], [W(99) + 0.3, [-10.2, 4.4, -22.0], [-13.6, 1.2, -26.4], 48]],
  acts: (t, f) => [{ lk: HERO, at: g0(t < W(93) ? H_YARD : H_WORK), emo: emoAt(t, [[0, "smug"], [W(93), "happy"], [W(97), "smug"]]), arms: t < W(93) ? "hip" : "up", armsB: "hold", am: t < W(93) ? 0 : 0.5 + 0.5 * Math.sin(t * 10), prop: t > W(93) ? <Hammer r={-30 + 40 * Math.sin(t * 10)} /> : undefined, propL: <Lantern t={t} />, blink: blinkAt(f, 1), bri: 1.05 }],
  over: (t) => <><Title text="NO ARGUING" k={pop(t, W(91))} o={hold(t, W(91), W(93))} size={120} color="#9ad0ff" y={380} />
    <Title text="ALL NIGHT" k={pop(t, W(97))} o={hold(t, W(97), W(99) + 0.3)} size={140} color="#ffd34a" y={380} /><Clock t={t * 6} a={W(97) * 6} k={pop(t, W(97))} /></>,
  dof: () => g0(H_WORK).add(V(0, 0.8, 0)), range: 6,
};
// S15 · W(99) → W(103) · every log, every rope (close on the raft being tied)
const RAFT_W = V(YARD.x + 0.5, YARD.y + 0.25, YARD.z - 2.2);
const SHOT_ROPE: Shot = {
  a: W(99), b: W(103), ph: "night",
  keys: [[W(99) - 0.3, [-9.4, 4.2, -21.0], [-13.8, 1.0, -26.0], 46], [W(103) + 0.3, [-10.2, 3.6, -20.6], [-14.0, 1.1, -25.6], 44]],
  acts: (t, f) => [{ lk: HERO, at: g0(RAFT_W.clone().add(V(-1.2, 0, 1.5))), emo: emoAt(t, [[0, "happy"], [W(101), "smug"]]), arms: "hold", armsB: "clasp", am: 0.5 + 0.5 * Math.sin(t * 9), blink: blinkAt(f, 1), lean: 8, bri: 1.1 }],
  over: (t) => <><Title text="EVERY LOG" k={pop(t, W(99))} o={hold(t, W(99), W(101))} size={120} y={360} /><Title text="EVERY ROPE" k={pop(t, W(101))} o={hold(t, W(101), W(103) + 0.3)} size={120} color="#ffd34a" y={360} /></>,
  dof: () => RAFT_W.clone().add(V(0, 0.3, 0)), range: 4,
};
// S16 · W(103) → W(113) · sunrise: the army marches to the river
const SHOT_SUNRISE: Shot = {
  a: W(103), b: W(113), ph: "dawn",
  keys: [[W(103) - 0.3, [16, 9, 62], [0, 2, 26], 46], [W(108), [12, 6.5, 50], [0, 2, 16], 44], [W(113) + 0.3, [8, 4.6, 34], [0, 1.6, 6], 44]],
  acts: () => [], dof: () => V(0, 2, 24), range: 0,
  over: (t) => <><Title text="SUNRISE" k={pop(t, W(105))} o={hold(t, W(105), W(108))} size={140} color="#ffc878" y={380} /><Counter label="SOLDIERS:" n={300} k={pop(t, W(108))} icon="⚔" col="#ff6a5a" /></>,
};
// S17 · W(113) → W(118) · …and the bridge is gone
const GEN_BANK = V(0.4, BANK_Y, 18.4);
const SHOT_GONE: Shot = {
  a: W(113), b: W(118), ph: "dawn",
  keys: [[W(113) - 0.3, [-1.6, 2.6, 13.6], [0.4, 2.1, 18.6], 42], [W(116), [-1.2, 2.8, 12.6], [0.4, 2.0, 18.4], 44], [W(118) + 0.3, [2.5, 5.0, -2.0], [0.3, 1.0, 13], 42]],
  acts: (t, f) => [{ lk: GEN, at: GEN_BANK, h: 1.7, emo: emoAt(t, [[0, "smug"], [W(116), "shock"]]), arms: t < W(116) ? "hip" : "face", blink: blinkAt(f, 2), lean: t > W(116) ? -6 : 0 },
    { lk: KNIGHT_B, at: V(2.2, BANK_Y, 19.6), emo: emoAt(t, [[0, "angry"], [W(116) + 0.2, "shock"]]), arms: "hold", blink: blinkAt(f, 5) }],
  over: (t, P) => { const b = P.scr(V(0, 0.6, 9)); return <>{t > W(116) && <Tag x={b[0]} y={b[1]} label="BRIDGE: GONE" k={pop(t, W(117))} col="#ff5a5a" t={t} ring={140} />}</>; },
  dof: (t) => t < W(116) ? GEN_BANK.clone().add(V(0, 1.4, 0)) : V(0, 0.5, 4), range: 8,
};
// S18 · W(118) → W(128) · because they bought it — and took it apart themselves
const SHOT_RECEIPT: Shot = {
  a: W(118), b: W(128), ph: "dawn",
  keys: [[W(118) - 0.3, [-1.0, 2.4, 14.6], [0.6, 2.1, 18.8], 40], [W(122), [-0.4, 2.4, 14.2], [1.0, 2.1, 19.0], 42], [W(128) + 0.3, [0.8, 2.8, 13.6], [1.6, 2.0, 19.4], 46]],
  acts: (t, f) => [{ lk: GEN, at: GEN_BANK, h: 1.7, emo: emoAt(t, [[0, "shock"], [W(120), "sad"], [W(124), "angry"]]), arms: "hold", prop: <Scroll text="SOLD ✓" />, blink: blinkAt(f, 2), lean: Math.sin(t * 3) * 2 },
    ...[0, 1, 2].map((i) => ({ lk: SOLD[i], at: V(2.0 + i * 1.1, BANK_Y, 19.6 + (i % 2) * 0.9), emo: emoAt(t, [[0, "shock"], [W(124), "sad"]]), arms: (t > W(124) ? "face" : "hold") as Arms, blink: blinkAt(f, 5 + i), lean: Math.sin(t * 4 + i) * 2 }))],
  over: (t, P) => { const g = P.scr(GEN_BANK.clone().add(V(-0.4, 1.5, 0))); return <>{t > W(119) && <Tag x={g[0]} y={g[1]} label="RECEIPT" k={pop(t, W(120))} t={t} ring={60} />}
    <Title text="THEY TOOK IT" k={pop(t, W(124))} o={hold(t, W(124), W(128) + 0.2)} size={110} y={360} /><Title text="APART THEMSELVES" k={pop(t, W(126))} o={hold(t, W(126), W(128) + 0.2)} size={100} color="#ffd34a" y={500} /></>; },
  dof: () => GEN_BANK.clone().add(V(0, 1.4, 0)), range: 4,
};
// S19 · W(128) → W(132) · but it gets weirder (the quiet village seen from across the river)
const SHOT_WEIRD: Shot = {
  a: W(128), b: W(132), ph: "dawn",
  keys: [[W(128) - 0.3, [3, 3.4, 20], [0, 3, -30], 44], [W(132) + 0.3, [2, 3.6, 16], [0, 3, -32], 36]],
  acts: (t, f) => [{ lk: KNIGHT_A, at: V(1.6, BANK_Y, 17.8), emo: "nervous", arms: "hold", blink: blinkAt(f, 3), op: 1 }],
  over: (t) => <><Title text="BUT IT GETS" k={pop(t, W(128))} o={hold(t, W(128), W(132) + 0.3)} size={110} color="#ffffff" y={380} /><Title text="WEIRDER" k={pop(t, W(131))} o={hold(t, W(131), W(132) + 0.3)} size={160} color="#ff7ad0" y={550} rot={-4} /></>,
  dof: () => V(0, 3, -28), range: 0,
};
// S20 · W(132) → W(139) · the village is empty: not one person (soldiers swam across — they drip)
const WETS = [V(2.6, 0, -31.4), V(0.4, 0, -30.6), V(5.0, 0, -30.4)];
const SHOT_EMPTY: Shot = {
  a: W(132), b: W(139), ph: "dawn",
  keys: [[W(132) - 0.3, [3.2, 2.6, -25.0], [3.6, 2.2, -36], 44], [W(136), [2.4, 2.8, -26.2], [4.4, 2.2, -37], 42], [W(139) + 0.3, [1.6, 3.2, -27.0], [5.0, 2.0, -38], 44]],
  acts: (t, f) => WETS.map((p, i) => ({ lk: SOLD[i], at: g0(p.clone().add(V(0, 0, -(t - W(132)) * 0.5))), emo: emoAt(t, [[0, "nervous"], [W(135) + i * 0.2, "shock"], [W(137), "sad"]]), arms: (["hold", "face", "hold"] as Arms[])[i], walk: t * 5 + i, drip: true, blink: blinkAt(f, 4 + i), lean: Math.sin(t * 4 + i) * 3 })),
  over: (t) => <><Title text="EMPTY" k={pop(t, W(135))} o={hold(t, W(135), W(136))} size={170} color="#9ad0ff" y={420} /><Counter label="PEOPLE:" n={0} k={pop(t, W(136))} icon="🏠" col="#9ad0ff" /></>,
  dof: () => SQUARE.clone().add(V(0, 1, 2)), range: 10,
};
// S21 · W(139) → W(142) · not one goat (the empty pen; a bell swings)
const SHOT_GOAT: Shot = {
  a: W(139), b: W(142), ph: "dawn",
  keys: [[W(139) - 0.3, [PEN.x - 7.0, 3.6, PEN.z + 7.4], [PEN.x, 0.6, PEN.z], 42], [W(142) + 0.3, [PEN.x - 6.0, 3.0, PEN.z + 6.6], [PEN.x, 0.6, PEN.z], 40]],
  acts: (t, f) => [{ lk: KNIGHT_C, at: gp(PEN.x - 4.6, PEN.z + 1.4), emo: emoAt(t, [[0, "shock"], [W(141), "sad"]]), arms: "face", drip: true, blink: blinkAt(f, 6) }],
  over: (t) => <Counter label="GOATS:" n={0} k={pop(t, W(139))} icon="🐐" col="#9ad0ff" />,
  dof: () => PEN.clone().add(V(0, 0.6, 0)), range: 6,
};
// S22 · W(142) → W(148) · because those logs? 300 rafts (close on a raft, then rise)
const nearRaft = 7;                                         // the raft the camera starts on
const SHOT_RAFT1: Shot = {
  a: W(142), b: W(148), ph: "day",
  cam: (t) => { const p = raftPose(nearRaft, raftHead(t), t); const k = ip(t, [W(144), W(148) + 0.3], [0, 1], Easing.inOut(Easing.cubic));
    return { pos: V(p.x - 6 - 10 * k, 2.2 + 16 * k, p.z + 4.5 + 6 * k), tgt: V(p.x + 2 + 8 * k, 1.0, p.z - 1 * k), fov: 46 + 4 * k }; },
  acts: () => [], dof: (t) => { const p = raftPose(nearRaft, raftHead(t), t); return V(p.x, 1, p.z); }, range: 30,
  over: (t) => <><Title text="THOSE LOGS?" k={pop(t, W(143))} o={hold(t, W(143), W(145))} size={130} y={380} /><Counter label="RAFTS:" n={roll(t, W(145), 0, 300, 0.9)} k={pop(t, W(145))} icon="🛶" col="#7dff9a" /></>,
};
// S23 · W(148) → W(157) · the whole village floating downriver (drone along the column)
const SHOT_RAFT2: Shot = {
  a: W(148), b: W(157), ph: "day",
  cam: (t) => { const hd = raftHead(t); const u = ip(t, [W(148) - 0.3, W(157) + 0.3], [0, 1], Easing.linear); const x = hd - 120 + 70 * u; return { pos: V(x, 30 - 6 * u, riverZ(x) - 34), tgt: V(x + 34, 0, riverZ(x + 34) + 2), fov: 52 }; },
  acts: () => [], dof: () => V(0, 0, 0), range: 0,
  over: (t) => <><Counter label="RAFTS:" n={300} k={1} icon="🛶" col="#7dff9a" /><Title text="ALREADY GONE" k={pop(t, W(153))} o={hold(t, W(153), W(157) + 0.3)} size={110} color="#ffffff" y={520} /></>,
};
// S24 · W(157) → W(164) · to a new valley with better soil
const SHOT_VALLEY: Shot = {
  a: W(157), b: W(164), ph: "day",
  cam: (t) => { const hd = raftHead(t); const u = ip(t, [W(157) - 0.3, W(164) + 0.3], [0, 1]); const x = hd - 34 + 14 * u; return { pos: V(x, 9 + 6 * u, riverZ(x) + 10), tgt: V(x + 70, 2, riverZ(x + 70) - 6), fov: 50 }; },
  acts: () => [], dof: () => V(0, 0, 0), range: 0,
  over: (t, P) => { const hd = raftHead(t); const v = P.scr(V(hd + 70, 5, riverZ(hd + 70) - 30)); return <>{t > W(159) && <Tag x={v[0]} y={v[1]} label="NEW VALLEY" k={pop(t, W(159))} col="#7dff9a" t={t} ring={120} />}
    <Title text="BETTER SOIL" k={pop(t, W(162))} o={hold(t, W(162), W(164) + 0.3)} size={120} color="#7dff9a" y={380} /></>; },
};
// S25 · W(164) → W(168) · the army conquered nothing
const SHOT_NOTHING: Shot = {
  a: W(164), b: W(168), ph: "dawn",
  keys: [[W(164) - 0.3, [SQUARE.x - 4.2, 2.6, SQUARE.z + 5.4], [SQUARE.x, 2.0, SQUARE.z], 42], [W(168) + 0.3, [SQUARE.x - 6.4, 4.6, SQUARE.z + 7.2], [SQUARE.x, 1.6, SQUARE.z], 48]],
  acts: (t, f) => [{ lk: GEN, at: gp(SQUARE.x - 1.6, SQUARE.z + 1.6), h: 1.7, emo: emoAt(t, [[0, "sad"], [W(166), "angry"], [W(167), "sad"]]), arms: t > W(166) ? "fists" : "down", drip: true, blink: blinkAt(f, 2), lean: Math.sin(t * 3) * 2 }],
  over: (t) => <Counter label="CONQUERED:" n={0} k={pop(t, W(166))} icon="🏳" col="#ff6a5a" />,
  dof: () => gp(SQUARE.x - 1.6, SQUARE.z + 1.6, 1.4), range: 6,
};
// S26 · W(168) → END · and now the enemy wants to buy his rafts — handshake on a raft (framed like the hook → loop)
const MOOR = V(258, 0.12, riverZ(258) + 9.2);
const H_RF = MOOR.clone().add(V(0, 0.22, -0.62)), G_RF = MOOR.clone().add(V(0, 0.22, 0.62));
const HS2 = MOOR.clone().add(V(0, 0.22 + 1.33, 0.02));
const SHOT_BUY: Shot = {
  a: W(168), b: END + 0.5, ph: "day",
  keys: [[W(168) - 0.3, [MOOR.x - 6.5, 3.6, MOOR.z + 5.5], [MOOR.x, 1.6, MOOR.z + 0.6], 44], [W(174), [MOOR.x - 4.2, 2.8, MOOR.z + 2.6], [MOOR.x, 1.9, MOOR.z + 0.2], 40], [END, [MOOR.x - 5.6, 2.6 - 1.35 + 0.34, MOOR.z + 1.6], [MOOR.x, 2.05 - 1.35 + 0.34, MOOR.z + 0.05], 40]],
  acts: (t, f) => { const k = ip(t, [W(168), W(172)], [0, 1]); const g = G_RF.clone().add(V(0, 0, 2.6 * (1 - k)));
    return [{ lk: HERO, at: H_RF, emo: emoAt(t, [[0, "smug"], [W(174), "happy"], [W(176), "smug"]]), arms: "down", wL: t > W(173) ? HS2.clone().add(V(0, Math.sin(t * 9) * 0.05, 0)) : undefined, wLk: ip(t, [W(173), W(174)], [0, 1]), blink: blinkAt(f, 1), lean: 4 },
      { lk: GEN, at: g, h: 1.7, emo: emoAt(t, [[0, "greedy"], [W(174), "laugh"], [W(176), "greedy"]]), arms: "down", walk: k < 1 ? t * 10 : undefined, prop: undefined, propL: <Bag />, wR: t > W(173) ? HS2.clone().add(V(0, Math.sin(t * 9) * 0.05, 0)) : undefined, wRk: ip(t, [W(173), W(174)], [0, 1]), blink: blinkAt(f, 2), lean: -4, drip: true }]; },
  over: (t) => <><Title text="NOW THEY WANT" k={pop(t, W(169))} o={hold(t, W(169), W(174))} size={110} y={380} /><Title text="HIS RAFTS" k={pop(t, W(171))} o={hold(t, W(171), W(176))} size={150} color="#7dff9a" y={540} /></>,
  dof: () => HS2.clone(), range: 3,
};
const SHOTS = [SHOT_HOOK, SHOT_PILE, SHOT_DRONE, SHOT_BRIDGE, SHOT_ARMY, SHOT_AXES, SHOT_WALK, SHOT_SELL, SHOT_PLANKS, SHOT_PAY, SHOT_FURY, SHOT_SHOE, SHOT_SMITH, SHOT_NIGHT, SHOT_ROPE,
  SHOT_SUNRISE, SHOT_GONE, SHOT_RECEIPT, SHOT_WEIRD, SHOT_EMPTY, SHOT_GOAT, SHOT_RAFT1, SHOT_RAFT2, SHOT_VALLEY, SHOT_NOTHING, SHOT_BUY];
const CUTS = SHOTS.slice(1).map((s) => s.a);

// ---------------- light for a phase ----------------
type Env = { day: number; warm: number; sun: V3; lDir: V3; lCol: string; lI: number; hemiS: string; hemiG: string; hemiI: number; fog: string; fogN: number; fogF: number; deep: string; shallow: string; hor: string; zen: string; foamL: number; expo: number; hdrDay: boolean; bri: number };
const MOON = V(-0.3, 0.6, -0.5).normalize();
const ENV: Record<Ph, Env> = {
  day: { day: 1, warm: 0.12, sun: V(0.45, 0.72, 0.52).normalize(), lDir: V(0.45, 0.72, 0.52).normalize(), lCol: "#fff2e0", lI: 3.0, hemiS: "#b8d4ff", hemiG: "#5a6a40", hemiI: 1.15, fog: "#cfe0f2", fogN: 90, fogF: 900, deep: "#1d4a54", shallow: "#4a8a82", hor: "#c8dcf0", zen: "#5a8ad0", foamL: 1, expo: 1.0, hdrDay: true, bri: 1 },
  late: { day: 1, warm: 0.45, sun: V(-0.55, 0.35, 0.6).normalize(), lDir: V(-0.55, 0.35, 0.6).normalize(), lCol: "#ffd8a8", lI: 3.0, hemiS: "#b8c8f0", hemiG: "#5a5a40", hemiI: 1.1, fog: "#e0d4c8", fogN: 80, fogF: 800, deep: "#1d4a54", shallow: "#4a8a82", hor: "#f0d0b0", zen: "#6a88c8", foamL: 1, expo: 1.0, hdrDay: true, bri: 1 },
  dusk: { day: 0.75, warm: 0.95, sun: V(0.25, 0.1, 0.96).normalize(), lDir: V(0.25, 0.14, 0.96).normalize(), lCol: "#ff9a5a", lI: 2.6, hemiS: "#9aa8d8", hemiG: "#4a3a30", hemiI: 1.0, fog: "#d8a088", fogN: 60, fogF: 600, deep: "#2a3a4a", shallow: "#6a6a6a", hor: "#f0a070", zen: "#6a78b0", foamL: 0.85, expo: 1.08, hdrDay: true, bri: 0.95 },
  night: { day: 0, warm: 0, sun: V(0, -1, 0), lDir: MOON, lCol: "#8ea4ff", lI: 0.9, hemiS: "#3a4a80", hemiG: "#10141c", hemiI: 0.6, fog: "#1c2846", fogN: 40, fogF: 420, deep: "#0a1a28", shallow: "#1c3a48", hor: "#2a3a5a", zen: "#0a1428", foamL: 0.45, expo: 1.1, hdrDay: false, bri: 0.85 },
  dawn: { day: 0.85, warm: 0.8, sun: V(0.86, 0.16, -0.1).normalize(), lDir: V(0.86, 0.2, -0.1).normalize(), lCol: "#ffb070", lI: 2.8, hemiS: "#c8c0e0", hemiG: "#4a4a38", hemiI: 1.05, fog: "#f0c0a0", fogN: 70, fogF: 700, deep: "#24404a", shallow: "#5a7a78", hor: "#f8b888", zen: "#6a88c0", foamL: 0.95, expo: 1.05, hdrDay: true, bri: 0.97 },
};

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; sp: Sprites; cards: Cards; shot: Shot; t: number; f: number; w: number; h: number }> = ({ T, sp, cards, shot, t: t0, f, w, h }) => {
  const t = shot.tw ? shot.tw(t0) : t0;
  let { pos, tgt, fov } = shot.cam ? shot.cam(t) : camAt(shot.keys!, t0);
  if (shot.shake) { const s = shot.shake * Math.exp(-(t0 - shot.a) * 4); pos = pos.clone().add(V(Math.sin(t0 * 61) * s, Math.sin(t0 * 47 + 1) * s, 0)); }
  const P = mkProj(pos, tgt, fov, w, h); const E = ENV[shot.ph];
  const acts = shot.acts(t, f).map((A) => ({ ...A, bri: (A.bri ?? 1) * E.bri }));
  const drawn = acts.filter((A) => P.depth(headW(A)) > 0.3).map((A) => ({ A, d: P.depth(A.at) + (A.z ?? 0) })).sort((x, y) => y.d - x.d);
  const army = armyState(t); const armyCam = V(-pos.x, pos.y - BANK_Y, -pos.z);
  const empty = emptyK(t); const night = shot.ph === "night" ? 1 : 0; const hd = raftHead(t);
  const torches = army && (shot.ph === "dusk" || shot.ph === "night") ? Array.from({ length: 60 }, (_, i) => armyW(army, i * 5 + 2).add(V(0.25, 2.35, 0))) : [];
  const villagers = empty < 0.5 && (shot === SHOT_DRONE || shot === SHOT_FURY || shot === SHOT_SHOE || shot === SHOT_SMITH || shot === SHOT_PAY || shot === SHOT_PILE);
  const goats = empty < 0.5;
  return <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: E.expo }} camera={{ fov: 40, near: 0.05, far: 3000 }}>
      <Sky14 day={E.day} warm={E.warm} sun={E.sun} moon={MOON} t={t} cam={pos} />
      <fog attach="fog" args={[E.fog, E.fogN, E.fogF]} />
      <EnvSet hdr={E.hdrDay ? T.hdrDay : T.hdr} k={E.hdrDay ? 0.5 : 0.3} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      <hemisphereLight args={[E.hemiS, E.hemiG, E.hemiI]} />
      <directionalLight position={[E.lDir.x * 150 + tgt.x, E.lDir.y * 150 + tgt.y, E.lDir.z * 150 + tgt.z]} intensity={E.lI} color={E.lCol} castShadow shadow-mapSize={[4096, 4096]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={400} shadow-bias={-0.0004} target-position={[tgt.x, tgt.y, tgt.z]} />
      <River t={t} cam={pos} deep={E.deep} shallow={E.shallow} hor={E.hor} zen={E.zen} lDir={E.lDir} lCol={E.lCol} foamL={E.foamL} rafts={hd > -900 ? raftWater(hd, t, pos) : undefined} />
      <Terrain T={T} />
      <Bridge T={T} left={bridgeLeft(t)} t={t} lift={plankLift(t)} />
      <Village T={T} night={night} empty={empty} t={t} logs={logsK(t)} raftWork={raftWork(t)} />
      <Camp T={T} t={t} fire={shot.ph === "dusk" || shot.ph === "night" ? 1 : shot.ph === "dawn" ? 0.5 : 0} />
      {army && <group position={[0, BANK_Y, 0]} rotation={[0, Math.PI, 0]}><Army s={army} sp={sp} cam={armyCam} /></group>}
      <Flames pts={torches} t={t} k={1} size={0.9} />
      {night > 0 && <pointLight position={[H_WORK.x + 0.6, groundH(H_WORK.x, H_WORK.z) + 1.6, H_WORK.z + 0.6]} intensity={7} distance={9} decay={1.8} color="#ffc070" />}
      {night > 0 && <Flames pts={[V(H_WORK.x + 0.6, groundH(H_WORK.x, H_WORK.z) + 1.5, H_WORK.z + 0.6)]} t={t} k={1} size={0.8} />}
      {villagers && CROWD.map(([x, z, i]) => <Card key={i} tex={(shot === SHOT_DRONE ? cards.wave : cards.angry)[i % 6]} p={gp(x, z)} cam={pos} hop={shot === SHOT_DRONE ? 0 : Math.abs(Math.sin(t * 6 + i)) * 0.08} bri={E.bri} />)}
      {goats && GOATS.map(([x, z], i) => <Card key={i} tex={cards.goat[i % 3]} p={gp(x, z)} cam={pos} goat s={0.8} hop={Math.abs(Math.sin(t * 3 + i * 2)) * 0.03} bri={E.bri} />)}
      {hd > -900 && <Rafts T={T} head={hd} t={t} cam={pos} cards={cards} />}
      {shot === SHOT_BUY && <MooredRaft T={T} t={t} />}
      {drawn.map(({ A }, i) => { const kk = (A.h ?? 1.6) / 1.6; return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.04, A.at.z]} scale={[0.4 * kk, 0.28 * kk, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.42} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.8} intensity={0.8} distanceFalloff={0.6} />
        <Bloom intensity={night ? 0.6 : 0.35} luminanceThreshold={0.85} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={0.02} contrast={0.08} />
        <HueSaturation saturation={0.15} />
        <DepthOfField target={shot.dof(t)} worldFocusRange={shot.range || 80} bokehScale={shot.range ? 2.4 : 0.6} />
        <Noise opacity={0.015} />
        <Vignette eskil={false} offset={0.25} darkness={0.4} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      {drawn.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} t={t0} />)}
      {shot.over?.(t0, P, f)}
    </svg>
  </div>;
};
// the raft the last handshake happens on (moored at the south bank of the new valley)
const MooredRaft: React.FC<{ T: Tex; t: number }> = ({ T, t }) => {
  const m = React.useMemo(() => new THREE.MeshStandardMaterial({ color: "#a8805a", roughness: 0.85 }), []);
  return <group position={[MOOR.x, MOOR.y + Math.sin(t * 1.6) * 0.03, MOOR.z]}>
    {Array.from({ length: 9 }, (_, i) => <mesh key={i} material={m} position={[(i - 4) * 0.44, 0, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow receiveShadow><cylinderGeometry args={[0.22, 0.22, 4.4, 12]} /></mesh>)}
    {void T}
  </group>;
};

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}><div style={{ fontFamily: "CapFont", fontSize: 96, color: "#fff", WebkitTextStroke: "12px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/^["]+|[.,…?!"]+$/g, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep14: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures14(); const sp = useSprites(); const cards = useCards();
  const XF = 0.3;
  const vis = SHOTS.filter((g) => t >= g.a - XF && t < g.b + XF);
  const S = (a: number, src: string, vol: number, d = 60) => <Sequence key={`${src}${a}`} from={Math.max(0, Math.round(a * FPS))} durationInFrames={d}><Audio src={staticFile(`ep14/${src}.wav`)} volume={vol} /></Sequence>;
  return <AbsoluteFill style={{ background: "#0a0e18" }}>
    {T && sp && cards && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}><View T={T} sp={sp} cards={cards} shot={g} t={t} f={f} w={1080} h={1920} /></AbsoluteFill>)}
    <Caption t={t} />
    <Audio src={staticFile("ep14/voice.wav")} />
    <Audio src={staticFile("ep14/bed.wav")} volume={0.9} />
    {[W(16), W(36), W(49), W(68), W(73), W(90), W(103), W(128), W(142), W(164)].map((c) => S(c - 0.12, "sfx_whoosh", 0.08, 40))}
    {S(W(1), "sfx_stamp", 0.3, 60)}{S(W(11) + 0.2, "sfx_logs", 0.22, 120)}{S(W(36), "sfx_drums", 0.2, Math.round((W(49) - W(36)) * FPS))}{S(W(64), "sfx_stamp", 0.26, 60)}
    {S(W(65), "sfx_creak", 0.2, 200)}{S(W(68), "sfx_logs", 0.24, 120)}{S(W(73), "sfx_crowd", 0.18, 330)}{S(W(80), "sfx_whoosh", 0.18, 40)}{S(W(83), "sfx_bonk", 0.3, 60)}
    {S(W(93), "sfx_hammer", 0.18, Math.round((W(103) - W(93)) * FPS))}{S(W(103), "sfx_horn", 0.16, 150)}{S(W(117), "sfx_ding", 0.12, 60)}{S(W(142), "sfx_birds", 0.14, 700)}{S(W(145), "sfx_ding", 0.14, 60)}{S(W(174), "sfx_coins", 0.2, 90)}
  </AbsoluteFill>;
};
