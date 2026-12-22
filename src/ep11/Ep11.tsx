// Ep11 «In This Town, Your Number Is on Your Forehead» — approved hybrid style (remarks 57/58): textured 3D sets + drawn people,
// one smooth camera per place, crossfades between places. Everyone has a glowing number (days left) on the forehead.
// Remark 71: mirror scene and the hugs must be careful and creative — we look OUT of the mirror (fog, wipe, glass streaks),
// hugs = arms really wrapped (one arm behind the back, one over the shoulders), heads leaning together, golden days flowing between foreheads.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast, HueSaturation } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK, D1, D2, D3, D4, D5, POLICE, POISSON } from "../ep7/Draw2D";
import { EnvSet, Tex, V } from "../ep9/Sets9";
import { Town } from "../ep10/Sets10";
import { Bathroom, Kitchen, School, GranRoom, DuskDome, BATH, KITCH, SCHOOL, GRAN } from "./Sets11";
import WJ from "../../public/ep11/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
const WE = (i: number) => WORDS[i].e;
export const EP11_FRAMES = Math.round(((WJ as any).dur + 1.0) * FPS);
const END = EP11_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][], k = 1) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 * k : 0;
const fmt = (n: number) => Math.round(n).toLocaleString("en-US");

// ---------------- textures ----------------
const FILES = ["cobblestone_floor_04", "red_brick_03", "rough_wood", "concrete_floor_02", "plastered_wall_04", "dark_wooden_planks", "wood_floor", "leather"];
const useTextures11 = () => {
  const [tex, setTex] = React.useState<Tex | null>(null); const [h] = React.useState(() => delayRender("textures11"));
  React.useEffect(() => { const L = new THREE.TextureLoader(); const out: Tex = {}; const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep10/tex/day.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [h]);
  return tex;
};

// ---------------- cast (original) ----------------
const MILO: Look = { coat: "#3fb6a8", shade: "#31998d", deco: "btns", trim: "#ffe08a", hat: "hair", hatCol: "#4a2a18" };
const GRANDPA: Look = { coat: "#8a6a4a", shade: "#735638", deco: "btns", trim: "#e8d6a8", hat: "none", hatCol: "#000", stache: true };
const MOM: Look = { coat: "#e07aa0", shade: "#c66488", deco: "none", hat: "hair", hatCol: "#6a3a22" };
const DOC: Look = { coat: "#f4f6f8", shade: "#d6dde4", deco: "tie", tie: "#3a8ae0", hat: "hair", hatCol: "#5a5a60" };
const TEACH: Look = { ...D4, coat: "#d8a03a", shade: "#bc8a2c", trim: "#7a3fa8" };
const OLD: Look = { coat: "#7a7f70", shade: "#666b5c", deco: "btns", trim: "#d8ccb0", hat: "bowler", hatCol: "#3a3a3a", stache: true };
const MH = 1.25, GH = 1.55;
const browCol = (n: number, red = 0) => red > 0.5 ? "#ff6a6a" : n >= 10000 ? "#8ff4ff" : n >= 1000 ? "#b4ffb0" : n >= 100 ? "#ffd34a" : "#ff8a5a";

// ---------------- actors ----------------
type Act = { lk: Look; at: V3; h?: number; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wL?: V3; wLk?: number; wR?: V3; wRk?: number; noArmL?: boolean; noArmR?: boolean; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number; brow?: string; browC?: string; browK?: number; glasses?: boolean; z?: number };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 900); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
};
const headW = (A: Act) => A.at.clone().add(V(0, (676 * (A.h ?? 1.6)) / 786, 0));
const browW = (A: Act) => A.at.clone().add(V(0, ((866 - 34) * (A.h ?? 1.6)) / 786, 0));
const place = (A: Act, P: Proj) => { const [fx, fy] = P.scr(A.at); return { fx, fy, s: ((A.h ?? 1.6) * P.ppm(A.at)) / 786 }; };
const headScr = (A: Act, P: Proj): [number, number, number] => { const { fx, fy, s } = place(A, P); return [fx, fy - 676 * s, s]; };
const browScr = (A: Act, P: Proj): [number, number, number] => { const { fx, fy, s } = place(A, P); return [fx, fy - 832 * s, s]; };
const ActorSvg: React.FC<{ A: Act; P: Proj }> = ({ A, P }) => {
  const { fx, fy, s } = place(A, P); const sg = A.flip ? -1 : 1;
  const arms = A.arms ?? "down"; const b = A.armsB ? HANDS[arms].map((v, i) => v + (HANDS[A.armsB!][i] - v) * (A.am ?? 0)) : HANDS[arms];
  const toD = (w: V3, shx: number) => { const [hx, hy] = P.scr(w); let dx = 211 + (sg * (hx - fx)) / s, dy = (hy - fy) / s + 866; const ex = dx - shx, ey = dy - 330, L = Math.hypot(ex, ey); if (L > 380) { dx = shx + (ex / L) * 380; dy = 330 + (ey / L) * 380; } return [dx, dy]; };
  let handL: number[] | undefined, handR: number[] | undefined;
  if (A.wL && (A.wLk ?? 1) > 0) { const [dx, dy] = toD(A.wL, 292); const k = A.wLk ?? 1; handL = [b[3] + (dx - b[3]) * k, b[4] + (dy - b[4]) * k, 30 + 20 * k]; }
  if (A.wR && (A.wRk ?? 1) > 0) { const [dx, dy] = toD(A.wR, 128); const k = A.wRk ?? 1; handR = [b[0] + (dx - b[0]) * k, b[1] + (dy - b[1]) * k, -30 - 20 * k]; }
  return <g style={{ filter: `brightness(${A.bri ?? 1})` }} opacity={A.op ?? 1}>
    <Char lk={A.lk} vol emo={A.emo} arms={arms} armsB={A.armsB} am={A.am} x={fx} y={fy} s={s} walk={A.walk} lean={A.lean} tilt={A.tilt} talk={A.talk} blink={A.blink} flip={A.flip} handL={handL} handR={handR} prop={A.prop} propL={A.propL} brow={A.brow} browCol={A.browC} browK={A.browK} glasses={A.glasses} noArmL={A.noArmL} noArmR={A.noArmR} />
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
const off = (O: V3, K: Key[]): Key[] => K.map(([t, p, g, f]) => [t, [O.x + p[0], O.y + p[1], O.z + p[2]], [O.x + g[0], O.y + g[1], O.z + g[2]], f]);

type SetName = "town" | "bath" | "kitchen" | "school" | "dusk" | "gran";
type Shot = { a: number; b: number; set: SetName; keys: Key[]; cam?: (t: number) => CamS; acts: (t: number, f: number) => Act[]; under?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; over?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; dof: (t: number) => V3; fx?: (t: number) => { night?: number; sepia?: number } };

// ---------------- drawn effects ----------------
const Title: React.FC<{ text: string; k: number; o?: number; x?: number; y?: number; size?: number; color?: string; rot?: number }> = ({ text, k, o = 1, x = 540, y = 330, size = 150, color = "#ffe9b0", rot = 0 }) => k <= 0 || o <= 0 ? null : <text x={x} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`rotate(${rot} ${x} ${y}) translate(${x},${y}) scale(${k}) translate(${-x},${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b: number) => ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]);
const Heart: React.FC<{ x: number; y: number; s: number; o?: number }> = ({ x, y, s, o = 1 }) => <path opacity={o} transform={`translate(${x},${y}) scale(${s})`} d="M0 18 C-30 -4 -26 -30 -8 -30 C0 -30 0 -22 0 -18 C0 -22 0 -30 8 -30 C26 -30 30 -4 0 18 Z" fill="#ff5a7a" stroke={INK} strokeWidth={5} />;
const Spark: React.FC<{ x: number; y: number; r: number; o?: number; c?: string }> = ({ x, y, r, o = 1, c = "#ffe27a" }) => <path opacity={o} transform={`translate(${x},${y})`} d={`M0 ${-r} L${r * 0.28} ${-r * 0.28} L${r} 0 L${r * 0.28} ${r * 0.28} L0 ${r} L${-r * 0.28} ${r * 0.28} L${-r} 0 L${-r * 0.28} ${-r * 0.28} Z`} fill={c} style={{ filter: `drop-shadow(0 0 ${r * 0.6}px ${c})` }} />;
// big "number badge" that pops off a forehead (for reveals)
const Badge: React.FC<{ x: number; y: number; text: string; k: number; col: string; size?: number; arrow?: "down" | "up" }> = ({ x, y, text, k, col, size = 110, arrow }) => k <= 0 ? null : <g transform={`translate(${x},${y}) scale(${k})`}>
  <text y={size * 0.36} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={col} stroke={INK} strokeWidth={size * 0.15} paintOrder="stroke" style={{ filter: `drop-shadow(0 0 14px ${col})` }}>{text}</text>
  {arrow && <path transform={`translate(${text.length * size * 0.33 + 30},0) ${arrow === "up" ? "rotate(180)" : ""}`} d="M-26 -30 L26 -30 L26 0 L44 0 L0 40 L-44 0 L-26 0 Z" fill={arrow === "up" ? "#7ff0a8" : "#ff5a5a"} stroke={INK} strokeWidth={8} />}
</g>;
const Tear: React.FC<{ x: number; y: number; s: number; k: number }> = ({ x, y, s, k }) => <path opacity={1 - k * 0.6} transform={`translate(${x},${y + k * 120 * s}) scale(${s})`} d="M0 -16 C8 -4 12 4 12 10 C12 18 6 22 0 22 C-6 22 -12 18 -12 10 C-12 4 -8 -4 0 -16 Z" fill="#7ac8ff" stroke={INK} strokeWidth={4} />;
// props drawn in the hand
const Toothbrush: React.FC = () => <g transform="rotate(-80)"><rect x={-8} y={-110} width={16} height={130} rx={8} fill="#3ac0a0" stroke={INK} strokeWidth={5} /><rect x={-12} y={-150} width={24} height={44} rx={5} fill="#ffffff" stroke={INK} strokeWidth={5} /><path d="M-10 -146 L10 -146 M-10 -134 L10 -134 M-10 -122 L10 -122" stroke="#7ad0ff" strokeWidth={4} /></g>;
const HandMirror: React.FC<{ flash?: number }> = ({ flash = 0 }) => <g transform="rotate(-20)"><rect x={-9} y={-10} width={18} height={80} rx={8} fill="#e86a8a" stroke={INK} strokeWidth={5} /><ellipse cx={0} cy={-60} rx={52} ry={60} fill="#e86a8a" stroke={INK} strokeWidth={6} /><ellipse cx={0} cy={-60} rx={40} ry={48} fill="#cfeaff" stroke={INK} strokeWidth={3} /><path d="M-22 -86 L4 -100 M-26 -70 L-4 -82" stroke="#fff" strokeWidth={6} opacity={0.8 + flash * 0.2} /></g>;
const Cane: React.FC = () => <g><path d="M0 -6 L6 250" stroke="#6a4028" strokeWidth={13} /><path d="M0 -6 C-4 -46 -50 -46 -50 -14" stroke="#6a4028" strokeWidth={13} fill="none" /></g>;
const Stetho: React.FC = () => <g><path d="M0 0 C-30 -40 -60 -90 -40 -160" stroke="#3a3a44" strokeWidth={8} fill="none" /><circle cx={0} cy={0} r={22} fill="#cfd6de" stroke={INK} strokeWidth={6} /><circle cx={0} cy={0} r={10} fill="#8a96a2" stroke="none" /></g>;

// odometer-like number change with a red flash
const roll = (t: number, a: number, from: number, to: number, d = 0.6) => from + (to - from) * ip(t, [a, a + d], [0, 1], Easing.out(Easing.cubic));
const flash = (t: number, a: number, d = 0.9) => t > a && t < a + d ? 1 - (t - a) / d : 0;

// ======================= SHOTS =======================
// S1 · 0 → 8.6 · cold open on a glowing forehead number, pull back: a whole sunny street of numbers
type P0 = { lk: Look; at: V3; seed: number; h?: number; n: number; g?: boolean };
const idle = (p: P0, t: number, f: number, emo: Emo, o: Partial<Act> = {}): Act => ({ lk: p.lk, at: p.at, h: p.h, emo, lean: Math.sin(t * 1.5 + p.seed) * 3, blink: blinkAt(f, p.seed), arms: "down", brow: fmt(p.n), browC: browCol(p.n), glasses: p.g, ...o });
const HOOK: P0 = { lk: D3, at: V(0.3, 0, -20.2), seed: 1, n: 18250 };
const STREET: P0[] = [{ lk: D1, at: V(-2.0, 0, -24.0), seed: 2, n: 9125 }, { lk: D5, at: V(2.5, 0, -25.5), seed: 3, n: 14600 }, { lk: POLICE, at: V(-3.4, 0.24, -27.5), seed: 4, n: 11000 }, { lk: D2, at: V(3.8, 0.24, -22.6), seed: 5, n: 7300 }];
const PRAM = V(1.55, 0, -17.6), MAMA: P0 = { lk: D4, at: V(1.6, 0, -18.3), seed: 6, h: 1.55, n: 12400 }, OLDM: P0 = { lk: OLD, at: V(-0.45, 0, -16.9), seed: 7, h: 1.5, n: 12, g: true };
const SHOT_TOWN: Shot & { baby: (t: number, P: Proj) => React.ReactNode } = {
  a: 0, b: 8.6, set: "town",
  keys: [[0, [0.3, 1.5, -18.1], [0.3, 1.5, -20.2], 32], [1.2, [0.35, 1.5, -17.9], [0.3, 1.46, -20.2], 34], [3.3, [0.9, 1.7, -14.2], [0.3, 1.3, -21], 46], [5.0, [1.5, 1.45, -15.2], [1.5, 0.95, -17.7], 42], [6.4, [0.9, 1.4, -14.6], [0.2, 1.05, -17.3], 42], [8.6, [0.3, 1.35, -14.4], [-0.2, 1.05, -17.0], 40]],
  acts: (t, f) => {
    const walk = (p: P0, i: number, dz: number) => ({ ...p, at: p.at.clone().add(V(0, 0, ((t * 0.6 + i) % 4) * dz - 2 * dz)) });
    return [
      idle(HOOK, t, f, emoAt(t, [[0, "smug"], [0.8, "happy"], [1.6, "laugh"], [2.6, "happy"], [3.6, "smug"], [5.2, "happy"]]), { arms: "hip", armsB: "wave", am: ip(t, [1.4, 1.9, 2.8, 3.2], [0, 1, 1, 0]), talk: 0 }),
      ...STREET.map((p, i) => idle(i < 2 ? walk(p, i, i ? 0.5 : -0.5) : p, t, f, emoAt(t, [[0, (["happy", "smug", "nervous", "laugh"] as Emo[])[i]], [3 + i * 0.4, (["laugh", "happy", "smug", "happy"] as Emo[])[i]], [6 + i * 0.3, "happy"]]), { walk: i < 2 ? t * 6 + i : undefined, arms: i === 2 ? "hip" : "down" })),
      idle(MAMA, t, f, emoAt(t, [[0, "happy"], [4.9, "laugh"], [6.0, "happy"]]), { arms: "hold", wL: PRAM.clone().add(V(0.16, 0.97, -0.47)), wR: PRAM.clone().add(V(-0.16, 0.97, -0.47)) }),
      idle(OLDM, t, f, emoAt(t, [[0, "smug"], [6.5, "nervous"], [7.4, "sad"], [8.0, "happy"]]), { arms: "down", prop: <Cane />, lean: -5 + Math.sin(t * 1.2) * 2, browC: "#ff8a5a" }),
    ]; },
  baby: (t: number, P: Proj) => { const [x, y] = P.scr(PRAM.clone().add(V(0, 0.82, 0))); const s = P.ppm(PRAM) / 786 * 1.6; const k = ip(t, [W(18), W(18) + 0.3], [0, 1]);
    return <g transform={`translate(${x},${y}) scale(${s})`}>
      <ellipse cx={0} cy={-40} rx={110} ry={100} fill="#fff" stroke={INK} strokeWidth={8} /><path d="M-120 -40 C-120 -170 120 -170 120 -40" fill="#ffc8d8" stroke={INK} strokeWidth={8} />
      <g transform={`translate(0,-205) scale(${1 + 0.2 * flash(t, W(20), 0.6)})`}><rect x={-112} y={-30} width={224} height={60} rx={28} fill="#1b1726" stroke="#8ff4ff" strokeWidth={5} style={{ filter: "drop-shadow(0 0 10px #8ff4ff)" }} /><text y={17} fontSize={46} fontFamily="CapFont" textAnchor="middle" fill="#8ff4ff" style={{ filter: "drop-shadow(0 0 5px #8ff4ff)" }}>30,000</text></g>
      <path d="M-40 -22 Q-30 -32 -20 -22 M20 -22 Q30 -32 40 -22" stroke={INK} strokeWidth={7} fill="none" /><path d={`M-24 6 Q0 ${30 + 10 * Math.sin(t * 6)} 24 6`} stroke={INK} strokeWidth={7} fill="#c04a5a" />
      <circle cx={-70} cy={-4} r={14} fill="#ff9aaa" stroke="none" opacity={0.6} /><circle cx={70} cy={-4} r={14} fill="#ff9aaa" stroke="none" opacity={0.6} />
      {k > 0 && [0, 1, 2].map((i) => <Spark key={i} x={Math.cos(t * 3 + i * 2) * 150} y={-150 + Math.sin(t * 3 + i * 2) * 40} r={18} o={k} />)}
    </g>; },
  dof: (t) => t < 2.2 ? browW(idle(HOOK, t, 0, "happy")) : t < 6.0 ? V(1.5, 1.0, -17.7) : V(-0.45, 1.2, -16.9),
  over: (t, P, f, A) => { const [hx, hy, hs] = browScr(A[0], P); const [ox, oy, os] = browScr(A[A.length - 1], P);
    return <>
      {SHOT_TOWN.baby(t, P)}
      <Title text="DAYS LEFT" k={pop(t, W(14))} o={hold(t, W(14), 5.0)} size={130} color="#8ff4ff" />
      {t < 3.4 && <path d={`M${hx - 40 * hs} ${hy + 60 * hs} L${hx - 10 * hs} ${hy + 30 * hs}`} stroke="#ffd34a" strokeWidth={0} />}
      <Badge x={540} y={330} text="30,000" k={pop(t, W(20)) * (t < W(22) - 0.1 ? 1 : 0)} col="#8ff4ff" size={120} />
      <Badge x={Math.min(900, ox + 230 * os)} y={oy - 30 * os} text="12" k={pop(t, W(26)) * hold(t, W(26), 8.6)} col="#ff8a5a" size={110} arrow="down" />
      {t > W(22) && <Title text="OLD PEOPLE..." k={pop(t, W(22))} o={hold(t, W(22), W(26) + 0.1)} size={100} color="#ffd34a" />}
    </>; },
};

// S2 · 8.6 → 23.0 · bathroom, seen from INSIDE the mirror: brush teeth, steam, wipe → 25,000 → night → 24,000
const MP = BATH.clone().add(V(0, 0, 0.5));
const miloN = (t: number) => { let n = 25550; n = roll(t, W(44) + 0.15, n, 25000, 0.9); n = roll(t, W(53) + 0.15, n, 24000, 0.9);
  for (const [a, k] of HUGS) n -= Math.floor(ip(t, [a, a + 1.8], [0, k], Easing.linear)); return n; };
const HUG1 = 44.15, HUG2 = W(129) + 0.15;
const HUGS: [number, number][] = [[HUG1 + 0.3, 7], [HUG2 + 0.3, 6]];
const granN = (t: number) => 1553 + (24000 - miloN(t));
const fogK = (t: number) => ip(t, [12.9, 13.9], [0, 1]) * (1 - ip(t, [W(43) - 0.2, W(44) + 0.1], [0, 1])) + ip(t, [19.6, 20.4], [0, 0.85]) * (1 - ip(t, [W(52), W(53) + 0.05], [0, 1]));
const wipeK = (t: number) => ip(t, [W(43) - 0.3, W(44) + 0.1], [0, 1]) + ip(t, [W(52) - 0.2, W(53) + 0.05], [0, 1]);
const nightK = (t: number) => ip(t, [19.4, 19.9, 20.5, 20.95], [0, 1, 1, 0]);
const SHOT_BATH: Shot = {
  a: 8.6, b: 23.0, set: "bath", fx: (t) => ({ night: nightK(t) }),
  keys: off(BATH, [[8.6, [0.12, 1.22, 1.48], [0.0, 1.06, 0], 54], [12.0, [0.05, 1.18, 1.48], [0.0, 1.07, 0], 50], [W(43), [0.0, 1.16, 1.48], [0.0, 1.1, 0], 46], [W(44) + 0.4, [0.0, 1.16, 1.48], [0.0, 1.13, 0], 46], [18.5, [0.03, 1.16, 1.48], [0.0, 1.1, 0], 44], [21.0, [0.0, 1.16, 1.48], [0, 1.1, 0], 46], [23.0, [0.0, 1.16, 1.48], [0, 1.13, 0], 46]]),
  acts: (t, f) => {
    const brushing = t < 12.9; const wiping = (t > W(43) - 0.3 && t < W(44) + 0.05) || (t > W(52) - 0.25 && t < W(53));
    const mouth = MP.clone().add(V(-0.03 + 0.04 * Math.sin(t * 16), 0.985, 0.12));
    const wipeP = MP.clone().add(V(0.12 + 0.16 * Math.cos(t * 11), 1.05 + 0.1 * Math.sin(t * 11), 0.85));
    const n = miloN(t); const red = flash(t, W(44) + 0.1, 1.6) + flash(t, W(53) + 0.1, 1.6);
    const scream = t > W(53) && t < W(53) + 1.4;
    return [{ lk: MILO, at: MP.clone().add(V(0, 0, wiping ? 0.12 : t > W(44) && t < W(44) + 1.2 ? 0.1 : 0)), h: MH, blink: blinkAt(f, 3), lean: Math.sin(t * 1.4) * 2.5, brow: fmt(n), browC: browCol(n, red), browK: 1 + 0.12 * red,
      emo: emoAt(t, [[8.6, "happy"], [9.6, "laugh"], [10.6, "happy"], [11.4, "smug"], [12.2, "laugh"], [12.9, "nervous"], [13.8, "smug"], [W(43), "nervous"], [W(44) + 0.15, "shock"], [17.0, "nervous"], [W(47), "shock"], [18.6, "sad"], [W(50), "shock"], [19.9, "sad"], [20.4, "nervous"], [W(52), "nervous"], [W(53) + 0.15, "shock"], [22.4, "sad"]]),
      arms: scream ? "face" : t > W(44) + 1.6 && t < W(47) ? "face" : brushing || wiping ? "face" : "down", armsB: brushing || wiping ? "down" : t > W(47) && t < 19.4 ? "fists" : undefined, am: brushing || wiping ? 1 : t > W(47) && t < 19.4 ? 0.6 + 0.3 * Math.sin(t * 7) : 0,
      wR: brushing ? mouth : wiping ? wipeP : undefined, wRk: brushing ? 1 : wiping ? ip(t, [W(43) - 0.3, W(43)], [0, 1]) + ip(t, [W(52) - 0.25, W(52)], [0, 1]) : 0,
      prop: brushing ? <Toothbrush /> : undefined, tilt: Math.sin(t * 1.1) * 4 + (scream ? Math.sin(t * 30) * 3 : 0) }]; },
  dof: () => MP.clone().add(V(0, 1.0, 0)),
  over: (t, P, f, A) => { const [bx, by, bs] = browScr(A[0], P); const [hx, hy, hs] = headScr(A[0], P); const fog = fogK(t);
    const hand = A[0].wR ? P.scr(A[0].wR) : [540, 900]; const wk = wipeK(t) % 1.0001;
    const foam = t < 12.9; const steam = ip(t, [12.6, 13.4, W(43) - 0.2, W(44)], [0, 1, 1, 0]);
    return <>
      <defs><mask id="wipe"><rect width={1080} height={1920} fill="white" /><ellipse cx={hx} cy={hy + 20 * hs} rx={260 * Math.min(1, wk * 1.3)} ry={300 * Math.min(1, wk * 1.3)} fill="black" style={{ filter: "blur(30px)" }} /><circle cx={hand[0]} cy={hand[1]} r={110 * (wk > 0 && wk < 1 ? 1 : 0)} fill="black" style={{ filter: "blur(16px)" }} /></mask>
        <radialGradient id="fogG" cx="0.5" cy="0.45" r="0.7"><stop offset="0" stopColor="#ffffff" stopOpacity="0.78" /><stop offset="1" stopColor="#eef4f8" stopOpacity="0.92" /></radialGradient></defs>
      {foam && [0, 1, 2, 3].map((i) => <circle key={i} cx={hx + (Math.sin(t * 9 + i * 1.7) * 26 - 10) * hs} cy={hy + (58 + (i % 2) * 8) * hs} r={(9 + (i % 3) * 4) * hs} fill="#ffffff" stroke="#cfe0ee" strokeWidth={2} />)}
      {steam > 0 && Array.from({ length: 6 }, (_, i) => { const k = ((t * 0.35 + i / 6) % 1); return <ellipse key={i} cx={200 + i * 150 + Math.sin(t + i) * 40} cy={1700 - k * 1400} rx={160} ry={110} fill="#ffffff" opacity={steam * 0.18 * Math.sin(k * Math.PI)} style={{ filter: "blur(20px)" }} />; })}
      {fog > 0.01 && <rect width={1080} height={1920} fill="url(#fogG)" opacity={fog} mask="url(#wipe)" />}
      {fog > 0.3 && wk < 0.05 && <text x={540} y={760} fontSize={60} fontFamily="CapFont" textAnchor="middle" fill="#c8d8e4" opacity={(fog - 0.3) * 0.6}>:)</text>}
      {/* night time-lapse: dark blue + moon in the window */}
      {nightK(t) > 0 && <><rect width={1080} height={1920} fill="#0c1640" opacity={nightK(t) * 0.55} /><circle cx={760} cy={420} r={50} fill="#fff6d0" opacity={nightK(t)} style={{ filter: "drop-shadow(0 0 30px #fff6d0)" }} />
        {Array.from({ length: 14 }, (_, i) => <circle key={i} cx={(i * 211) % 1080} cy={150 + ((i * 97) % 500)} r={4} fill="#fff" opacity={nightK(t) * (0.5 + 0.5 * Math.sin(t * 6 + i))} />)}</>}
      <Title text="PLENTY OF TIME" k={pop(t, W(33))} o={hold(t, W(33), 12.9)} size={96} color="#8ff4ff" y={1330} />
      <Badge x={540} y={1330} text="-550" k={pop(t, W(48)) * hold(t, W(48), 19.3)} col="#ff5a5a" size={150} arrow="down" />
      <Title text="OVERNIGHT?!" k={pop(t, W(50))} o={hold(t, W(50), 20.6)} size={110} color="#ffffff" y={1330} />
      <Title text="NEXT MORNING" k={pop(t, W(51))} o={hold(t, W(51), W(53))} size={100} color="#ffd34a" y={1330} />
      <Badge x={540} y={1330} text="-1,000" k={pop(t, W(54)) * hold(t, W(54), 23)} col="#ff5a5a" size={140} arrow="down" />
      {/* the mirror itself: glass streaks + rounded frame + soft inner shadow (we are inside it) */}
      <path d="M-80 520 L520 -80 L600 -80 L-80 600 Z" fill="#ffffff" opacity={0.07} /><path d="M380 1990 L1160 1210 L1160 1260 L430 1990 Z" fill="#ffffff" opacity={0.06} />
      <rect x={14} y={14} width={1052} height={1892} rx={70} fill="none" stroke="#000" strokeOpacity={0.25} strokeWidth={60} style={{ filter: "blur(16px)" }} />
      <path fillRule="evenodd" d="M0 0 H1080 V1920 H0 Z M44 104 Q44 44 104 44 H976 Q1036 44 1036 104 V1816 Q1036 1876 976 1876 H104 Q44 1876 44 1816 Z" fill="#f4f0e6" stroke={INK} strokeWidth={8} />
      <rect x={44} y={44} width={992} height={1832} rx={60} fill="none" stroke="#c8b898" strokeWidth={6} />
    </>; },
};

// S3 · 23.0 → 27.5 · kitchen: mom cries, the doctor listens, scratches his head: "perfectly healthy"
const KM = KITCH.clone().add(V(0.02, 0, 0.4)), MOMP = KITCH.clone().add(V(-0.5, 0, 0.2)), DOCP = KITCH.clone().add(V(0.55, 0, 0.12));
const SHOT_KITCH: Shot = {
  a: 23.0, b: 27.5, set: "kitchen",
  keys: off(KITCH, [[23.0, [-0.3, 1.35, 3.9], [-0.15, 1.0, 0], 42], [24.3, [-0.1, 1.3, 3.6], [0.0, 1.0, 0], 42], [25.6, [0.2, 1.35, 3.5], [0.2, 1.05, 0], 42], [27.5, [0.1, 1.28, 3.2], [0.1, 1.05, 0], 40]]),
  acts: (t, f) => { const chest = KM.clone().add(V(0.02, 0.62, 0.08)); const scratch = t > W(60) - 0.1 && t < 26.0; const n = miloN(t);
    return [
      { lk: MOM, at: MOMP, h: 1.5, blink: blinkAt(f, 4), emo: emoAt(t, [[23.0, "sad"], [24.0, "nervous"], [24.6, "sad"], [25.5, "shock"], [26.3, "nervous"], [W(66), "happy"]]), arms: t < 25.4 ? "face" : "clasp", lean: Math.sin(t * 8) * (t < 25 ? 2.5 : 0.8), tilt: t < 25 ? 6 : 0, brow: "12,400", browC: browCol(12400) },
      { lk: MILO, at: KM, h: MH, blink: blinkAt(f, 5), emo: emoAt(t, [[23.0, "sad"], [23.9, "nervous"], [24.5, "shock"], [25.3, "nervous"], [26.2, "sad"], [W(66), "shock"]]), arms: "down", lean: Math.sin(t * 1.4) * 2, brow: fmt(n), browC: browCol(n) },
      { lk: DOC, at: DOCP, h: 1.65, glasses: true, blink: blinkAt(f, 6), emo: emoAt(t, [[23.0, "smug"], [W(58), "nervous"], [25.0, "shock"], [25.6, "nervous"], [W(63), "smug"], [W(65), "happy"]]),
        talk: talkAt(t, [[W(63), WE(66)]]), arms: scratch ? "face" : "hip", wL: t < W(60) ? chest : undefined, wLk: ip(t, [23.4, 23.9], [0, 1]), propL: t < W(60) ? <Stetho /> : undefined,
        wR: scratch ? DOCP.clone().add(V(-0.08 + 0.03 * Math.sin(t * 22), 1.58, 0.05)) : undefined, wRk: scratch ? ip(t, [W(60) - 0.1, W(60) + 0.2], [0, 1]) : 0, lean: -4 + Math.sin(t * 1.3) * 2, brow: "9,800", browC: browCol(9800) },
    ]; },
  dof: () => KM.clone().add(V(0, 1.0, 0)),
  over: (t, P, f, A) => { const [mx, my, ms] = headScr(A[0], P); const crying = t < 25.4;
    return <>
      {crying && [0, 1, 2, 3].map((i) => <Tear key={i} x={mx + (i % 2 ? 62 : -62) * ms} y={my + 30 * ms} s={ms * 1.2} k={((t * 1.6 + i * 0.5) % 1)} />)}
      {t > W(60) && t < 26.0 && [0, 1, 2].map((i) => { const [dx, dy, ds] = headScr(A[2], P); return <text key={i} x={dx + (i - 1) * 70 * ds} y={dy - (170 + i * 20) * ds - ((t * 60) % 30)} fontSize={80 * ds} fontFamily="CapFont" fill="#ffd34a" stroke={INK} strokeWidth={8 * ds} paintOrder="stroke" textAnchor="middle">?</text>; })}
      <Title text="PERFECTLY HEALTHY" k={pop(t, W(65))} o={hold(t, W(65), 27.5)} size={92} color="#7ff0a8" y={420} />
    </>; },
};

// S4 · 27.5 → 31.9 · school: Milo at the blackboard checks his number in a hand mirror — it never drops here
const SM = SCHOOL.clone().add(V(-0.25, 0, -2.15)), TEA = SCHOOL.clone().add(V(0.85, 0, -2.05));
const SHOT_SCHOOL: Shot = {
  a: 27.5, b: 31.9, set: "school",
  keys: off(SCHOOL, [[27.5, [0.6, 1.35, 1.2], [0.2, 1.2, -2.4], 46], [29.4, [0.1, 1.15, 0.3], [-0.1, 1.08, -2.3], 40], [31.9, [-0.3, 1.1, -0.2], [-0.25, 1.05, -2.3], 36]]),
  acts: (t, f) => { const n = miloN(t); const look = t > 28.0;
    return [
      { lk: TEACH, at: TEA, h: 1.6, glasses: true, blink: blinkAt(f, 7), emo: emoAt(t, [[27.5, "smug"], [28.6, "happy"], [29.8, "nervous"], [30.6, "smug"], [31.3, "happy"]]), arms: "point", armsB: "hip", am: ip(t, [29.0, 29.5], [0, 1]), lean: Math.sin(t * 1.2) * 3, brow: "10,950", browC: browCol(10950), talk: talkAt(t, [[27.6, 28.6]], 0.6) },
      { lk: MILO, at: SM, h: MH, blink: blinkAt(f, 8), emo: emoAt(t, [[27.5, "nervous"], [28.4, "shock"], [29.0, "nervous"], [W(74), "happy"], [30.9, "smug"], [31.4, "happy"]]), arms: look ? "hold" : "down", armsB: "fists", am: t > W(74) ? 0.5 : 0, propL: look ? <HandMirror flash={Math.sin(t * 5)} /> : undefined, lean: Math.sin(t * 1.6) * 2, tilt: look ? -6 : 0, brow: fmt(n), browC: browCol(n) },
    ]; },
  dof: () => SM.clone().add(V(0, 1.0, 0)),
  over: (t, P, f, A) => { const [bx, by, bs] = browScr(A[1], P); const k = pop(t, W(74));
    return <>
      <Title text="WATCHING..." k={pop(t, W(70))} o={hold(t, W(70), W(74))} size={110} color="#ffffff" y={420} />
      {k > 0 && <g transform={`translate(${bx + 260 * bs},${by - 40 * bs}) scale(${k})`}><circle r={56} fill="#5ad87a" stroke={INK} strokeWidth={9} /><path d="M-26 0 L-6 22 L28 -20" stroke={INK} strokeWidth={12} fill="none" /></g>}
      <Title text="SCHOOL: -0" k={pop(t, W(77))} o={hold(t, W(77), 31.9)} size={100} color="#7ff0a8" y={420} />
    </>; },
};

// S5 · 31.9 → 35.8 · dusk street: home (no drop) → walks next door → Grandpa's house: the number turns red and pulses
const HOME_D = V(6.6, 0.24, -26.6), GRAN_D = V(6.6, 0.24, -35.2);
const walkZ = (t: number) => ip(t, [32.6, 34.6], [HOME_D.z, GRAN_D.z], Easing.inOut(Easing.quad));
const SHOT_DUSK: Shot = {
  a: 31.9, b: 35.8, set: "dusk", cam: (t) => { const z = walkZ(t); const k = ip(t, [31.9, 35.8], [0, 1]); return { pos: V(4.4 + 0.5 * k, 1.05, z - 3.4 + 1.2 * k), tgt: V(6.75, 1.45 - 0.2 * k, z + 0.4), fov: 48 - 6 * k }; },
  keys: [[31.9, [3.3, 1.2, -28.4], [6.6, 0.95, -26.9], 36], [33.6, [3.3, 1.25, -31.6], [6.6, 0.95, -30.6], 38], [35.8, [3.6, 1.2, -36.4], [6.7, 1.0, -35.2], 36]],
  acts: (t, f) => { const n = miloN(t); const atG = t > W(85) - 0.2; const walking = t > 32.6 && t < 34.6;
    return [{ lk: MILO, at: V(HOME_D.x, 0.24, walkZ(t)), h: MH, blink: blinkAt(f, 9), walk: walking ? t * 8 : undefined, flip: false, emo: emoAt(t, [[31.9, "happy"], [W(80), "smug"], [32.9, "happy"], [W(81), "nervous"], [34.0, "happy"], [W(85), "shock"], [35.3, "nervous"]]),
      arms: atG ? "face" : "down", am: 0, lean: walking ? 4 : Math.sin(t * 1.5) * 2, brow: fmt(n), browC: atG ? (Math.sin(t * 14) > 0 ? "#ff5a5a" : "#ffb0a0") : browCol(n), browK: atG ? 1.15 + 0.1 * Math.sin(t * 14) : 1 }]; },
  dof: (t) => V(HOME_D.x, 1.0, walkZ(t)),
  over: (t, P, f, A) => { const [bx, by, bs] = browScr(A[0], P); const g = t > W(85) - 0.2;
    return <>
      <Title text="HOME: -0" k={pop(t, W(79))} o={hold(t, W(79), 33.2)} size={100} color="#7ff0a8" y={420} />
      <Title text="EVERY EVENING..." k={pop(t, W(82))} o={hold(t, W(82), W(85) - 0.1)} size={92} color="#ffd34a" y={420} />
      {g && <><Title text="GRANDPA'S HOUSE" k={pop(t, W(85))} o={hold(t, W(85), 35.8)} size={88} color="#ffb070" y={420} />
        {[0, 1, 2].map((i) => { const k = ((t - W(85)) * 1.4 + i / 3) % 1; return <text key={i} x={bx + 150 * bs} y={by - k * 160 * bs} fontSize={56 * bs} fontFamily="CapFont" fill="#ff5a5a" stroke={INK} strokeWidth={7 * bs} paintOrder="stroke" opacity={1 - k}>-1</text>; })}</>}
    </>; },
};

// S6 · 35.8 → 54.9 · Grandpa's room: memory of "3", Milo stares, 1,553, the hug, the talk, the second hug
const GP = GRAN.clone().add(V(0.95, 0, -0.85));
const MSTART = GRAN.clone().add(V(-0.25, 0, -0.4)), MHUG = GRAN.clone().add(V(0.37, 0, -0.85));
const hugK = (t: number) => Math.max(ip(t, [HUG1, HUG1 + 0.45], [0, 1], eo) * (1 - ip(t, [W(112) - 0.2, W(112) + 0.2], [0, 0.55])), ip(t, [HUG2, HUG2 + 0.4], [0, 1], eo));
const miloPos = (t: number) => MSTART.clone().lerp(MHUG, ip(t, [43.3, HUG1 + 0.2], [0, 1], Easing.inOut(Easing.quad)));
const memK = (t: number) => ip(t, [W(88) - 0.15, W(88) + 0.25, 38.35, 38.65], [0, 1, 1, 0]);
const granActs = (t: number, f: number, alone = false): Act[] => {
  const mp = alone ? MSTART : miloPos(t); const hk = alone ? 0 : hugK(t); const gn = alone ? 3 : granN(t); const mn = miloN(t);
  const glow = alone ? 0 : ip(t, [HUG1 + 0.3, HUG1 + 0.6], [0, 1]) * (1 - ip(t, [46.6, 47.0], [0, 1])) + ip(t, [HUG2 + 0.3, HUG2 + 0.6], [0, 1]);
  const mem = alone ? 0 : memK(t);
  const mFar = mp.clone().add(V(-0.16, 0.84, 0.0)); const gBelly = GP.clone().add(V(-0.03, 0.6, 0.0)), gBelly2 = GP.clone().add(V(0.01, 0.64, 0.0));
  const grandpa: Act = { lk: GRANDPA, at: GP, h: GH, glasses: true, blink: blinkAt(f, 11), z: 0.0,
    emo: alone ? emoAt(t, [[0, "sad"], [56.5, "nervous"], [57.6, "sad"]]) : emoAt(t, [[35.8, "happy"], [36.5, "laugh"], [W(88), "sad"], [38.5, "happy"], [W(98), "smug"], [41.3, "happy"], [42.6, "laugh"], [43.4, "happy"], [HUG1 + 0.3, "laugh"], [45.4, "happy"], [W(112), "nervous"], [W(116), "nervous"], [49.4, "happy"], [W(119), "laugh"], [51.0, "happy"], [52.2, "laugh"], [HUG2, "happy"], [54.2, "laugh"]]),
    talk: alone ? 0 : talkAt(t, [[W(116), WE(116)], [W(119), WE(124)]]), arms: hk > 0.05 ? "down" : alone ? "down" : "hip", armsB: alone ? undefined : t < 36.9 ? "wave" : undefined, am: ip(t, [35.9, 36.2, 36.7, 36.9], [0, 1, 1, 0]),
    prop: hk > 0.05 ? undefined : <Cane />, noArmR: hk > 0.05, wL: gBelly2, wLk: hk,
    lean: -hk * 5 + Math.sin(t * 1.2) * 2, tilt: -hk * 9, brow: fmt(mem > 0.5 ? 3 : gn), browC: mem > 0.5 ? "#ff5a5a" : glow > 0 ? "#ffe27a" : browCol(gn), browK: 1 + 0.12 * glow + 0.06 * flash(t, W(102), 1.0) };
  const milo: Act = { lk: MILO, at: mp, h: MH, blink: blinkAt(f, 12), z: -0.3, walk: !alone && t > 43.3 && t < HUG1 + 0.15 ? t * 8 : undefined,
    emo: emoAt(t, [[35.8, "happy"], [36.6, "nervous"], [W(94), "shock"], [39.3, "nervous"], [W(98), "shock"], [41.0, "nervous"], [W(103), "shock"], [42.4, "happy"], [43.2, "laugh"], [HUG1 + 0.3, "happy"], [45.2, "laugh"], [W(112), "nervous"], [47.0, "shock"], [W(116), "nervous"], [49.3, "sad"], [W(122), "nervous"], [W(125), "happy"], [52.4, "laugh"], [W(127), "happy"], [HUG2, "laugh"], [54.3, "happy"]]),
    talk: alone ? 0 : talkAt(t, [[W(112), WE(113)]], 0.4) + talkAt(t, [[W(127), WE(128)]]), arms: "down", lean: hk * 5 + Math.sin(t * 1.4) * 2, tilt: hk * 9,
    wR: gBelly, wRk: hk, noArmL: hk > 0.05, brow: fmt(mn), browC: glow > 0 ? "#ffe27a" : browCol(mn), browK: 1 + 0.15 * glow };
  return alone ? [grandpa] : [milo, grandpa];
};
const goldFlow = (t: number, P: Proj, A: Act[], k: number) => { if (k <= 0 || A.length < 2) return null; const [mx, my, ms] = browScr(A[0], P); const [gx, gy, gs] = browScr(A[1], P);
  return <g>{Array.from({ length: 10 }, (_, i) => { const u = ((t * 0.9 + i / 10) % 1); const x = mx + (gx - mx) * u; const y = my + (gy - my) * u - Math.sin(u * Math.PI) * 140 * ms; return <Spark key={i} x={x} y={y} r={(10 + (i % 3) * 5) * ms * 2} o={k * Math.sin(u * Math.PI)} />; })}
    {Array.from({ length: 3 }, (_, i) => { const u = ((t * 0.7 + i / 3) % 1); return <text key={`p${i}`} x={gx + 60 * gs} y={gy - u * 150 * gs} fontSize={60 * gs} fontFamily="CapFont" fill="#ffe27a" stroke={INK} strokeWidth={7 * gs} paintOrder="stroke" opacity={k * (1 - u)}>+1</text>; })}</g>; };
// hug arms drawn as separate layers so they wrap correctly:
//  · Milo's inner arm goes BEHIND Grandpa's back (layer under both bodies) — only the hand peeks out at Grandpa's far side
//  · Grandpa's inner arm goes OVER Milo's shoulders (layer above both bodies) — classic arm-around-the-shoulders
const armOf = (A: Act, P: Proj, sh: number, tgt: V3, k: number, bulge: number) => { const { fx, fy, s } = place(A, P); const L = ((A.lean ?? 0) * Math.PI) / 180;
  const dx = sh - 211, dy = 330 - 530; const sx = fx + s * (dx * Math.cos(L) - dy * Math.sin(L)), sy = fy + s * (530 - 866 + dx * Math.sin(L) + dy * Math.cos(L));
  const [tx, ty] = P.scr(tgt); const hx = sx + (tx - sx) * k, hy = sy + 120 * s * (1 - k) + (ty - sy) * k; const mx = (sx + hx) / 2, my = (sy + hy) / 2 + bulge * s;
  return <g><path d={`M${sx} ${sy} Q${mx} ${my} ${hx} ${hy}`} stroke={INK} strokeWidth={10 * s} fill="none" strokeLinecap="round" /><circle cx={hx} cy={hy} r={13 * s} fill={INK} /></g>; };
const hugUnder = (t: number, P: Proj, A: Act[], hk: number) => hk <= 0.05 || A.length < 2 ? null : armOf(A[0], P, 292, GP.clone().add(V(0.12, 0.66, 0)), hk, 40);
const hugOver = (t: number, P: Proj, A: Act[], hk: number) => hk <= 0.05 || A.length < 2 ? null : armOf(A[1], P, 128, A[0].at.clone().add(V(-0.13, 0.7, 0)), hk, 70);
const SHOT_GRAN: Shot = {
  a: 35.8, b: 54.9, set: "gran", fx: (t) => ({ sepia: memK(t) }),
  keys: off(GRAN, [[35.8, [0.2, 1.5, 2.6], [0.6, 1.15, -1.0], 46], [37.4, [0.5, 1.4, 1.6], [0.85, 1.25, -0.9], 40], [38.6, [0.0, 1.2, 1.0], [-0.25, 1.1, -0.4], 42], [39.6, [0.0, 1.2, 0.9], [-0.25, 1.1, -0.4], 40],
    [40.4, [0.85, 1.42, 0.75], [0.95, 1.47, -0.85], 42], [42.0, [0.9, 1.44, 0.6], [0.95, 1.49, -0.85], 40], [43.4, [0.55, 1.35, 1.7], [0.6, 1.1, -0.7], 44], [45.5, [0.6, 1.25, 1.3], [0.7, 1.05, -0.85], 40],
    [W(112), [0.35, 1.15, 1.6], [0.55, 1.0, -0.85], 42], [W(116), [1.0, 1.3, 1.6], [0.8, 1.15, -0.85], 40], [W(122), [0.4, 1.15, 1.6], [0.6, 1.02, -0.85], 40], [HUG2, [0.7, 1.25, 1.6], [0.72, 1.05, -0.85], 42], [54.9, [0.72, 1.2, 1.25], [0.72, 1.06, -0.85], 38]]),
  acts: (t, f) => granActs(t, f), under: (t, P, f, A) => hugUnder(t, P, A, hugK(t)),
  dof: (t) => t > 38.4 && t < 39.8 ? MSTART.clone().add(V(0, 1.0, 0)) : t > 39.8 && t < 43.2 ? GP.clone().add(V(0, 1.3, 0)) : GRAN.clone().add(V(0.7, 1.05, -0.85)),
  over: (t, P, f, A) => { const [gx, gy, gs] = browScr(A[1], P); const k1 = pop(t, W(102)); const hk = hugK(t);
    const glow = ip(t, [HUG1 + 0.3, HUG1 + 0.6], [0, 1]) * (1 - ip(t, [46.6, 47.0], [0, 1])) + ip(t, [HUG2 + 0.3, HUG2 + 0.6], [0, 1]);
    return <>
      {hugOver(t, P, A, hk)}
      {goldFlow(t, P, A, glow)}
      {memK(t) > 0 && <g opacity={memK(t)}><rect width={1080} height={1920} fill="#5a3a1a" opacity={0.22} /><text x={540} y={420} fontSize={90} fontFamily="CapFont" textAnchor="middle" fill="#f4e2c0" stroke={INK} strokeWidth={14} paintOrder="stroke">BEFORE</text></g>}
      
      {t > W(103) + 0.3 && <g opacity={hold(t, W(103) + 0.3, 43.6)}><text x={540} y={1330} fontSize={78} fontFamily="CapFont" textAnchor="middle" fill="#ffffff" stroke={INK} strokeWidth={13} paintOrder="stroke">3 + 1,550 = 1,553</text></g>}
      {hk > 0.6 && t > HUG2 && [0, 1, 2].map((i) => { const u = ((t * 0.6 + i / 3) % 1); return <Heart key={i} x={gx + (i - 1) * 150 * gs - 120 * gs} y={gy - (120 + u * 260) * gs} s={gs * 1.6} o={1 - u} />; })}
      <Title text="EVERY HUG" k={pop(t, W(108))} o={hold(t, W(108), 46.3)} size={110} color="#ffe27a" y={1330} />
      <Title text="A MIRACLE" k={pop(t, W(124))} o={hold(t, W(124), W(125) + 0.4)} size={110} color="#ffe27a" y={1330} />
    </>; },
};

// S7 · 54.9 → end · split: YES (hug, golden days) vs NO (Grandpa alone with his "3")
const SPLIT_TOP: Shot = { a: 54.9, b: END, set: "gran", keys: off(GRAN, [[54.9, [0.72, 1.18, 1.15], [0.72, 1.05, -0.85], 38], [END, [0.72, 1.15, 0.95], [0.72, 1.05, -0.85], 34]]),
  acts: (t, f) => granActs(t, f), under: (t, P, f, A) => hugUnder(t, P, A, hugK(t)), dof: () => GRAN.clone().add(V(0.72, 1.05, -0.85)), over: (t, P, f, A) => <>{hugOver(t, P, A, hugK(t))}{goldFlow(t, P, A, 1)}</> };
const SPLIT_BOT: Shot = { a: 54.9, b: END, set: "gran", keys: off(GRAN, [[54.9, [0.6, 1.35, 1.5], [0.9, 1.15, -0.85], 38], [END, [0.75, 1.35, 1.2], [0.95, 1.2, -0.85], 34]]),
  acts: (t, f) => granActs(t, f, true), dof: () => GP.clone().add(V(0, 1.2, 0)), fx: () => ({ sepia: 0.35 }) };

const SHOTS = [SHOT_TOWN, SHOT_BATH, SHOT_KITCH, SHOT_SCHOOL, SHOT_DUSK, SHOT_GRAN];
const CUTS = [8.6, 23.0, 27.5, 31.9, 35.8, 54.9];

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; shot: Shot; t: number; f: number; w: number; h: number; top?: number }> = ({ T, shot, t, f, w, h, top = 0 }) => {
  const { pos, tgt, fov } = shot.cam ? shot.cam(t) : camAt(shot.keys, t); const P = mkProj(pos, tgt, fov, w, h);
  const acts = shot.acts(t, f); const fx = shot.fx?.(t) ?? {};
  const drawn = acts.filter((A) => P.depth(headW(A)) > 0.3).map((A) => ({ A, d: P.depth(A.at) + (A.z ?? 0) })).sort((x, y) => y.d - x.d);
  const S = shot.set; const day = S === "town"; const dusk = S === "dusk"; const inside = !day && !dusk;
  return <div style={{ position: "absolute", left: 0, top, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: S === "gran" ? 1.0 : 1.05 }} camera={{ fov: 40, near: 0.05, far: 900 }}>
      {day && <primitive attach="background" object={T.hdr} />}
      {dusk && <DuskDome />}
      {(day || dusk) && <fog attach="fog" args={[dusk ? "#c08aa0" : "#cfe0f2", 40, 200]} />}
      <EnvSet hdr={T.hdr} k={S === "gran" ? 0.18 : dusk ? 0.3 : inside ? 0.45 : 0.75} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      {day && <><hemisphereLight args={["#eaf4ff", "#8a7a60", 0.9]} /><directionalLight position={[-14, 30, 10]} intensity={2.6} color="#fff2dc" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-bias={-0.0004} target-position={[0, 0, -20]} /></>}
      {dusk && <><hemisphereLight args={["#a89ad8", "#6a4a4a", 1.1]} /><directionalLight position={[-6, 5, -60]} intensity={2.2} color="#ff9a5a" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-bias={-0.0004} target-position={[5, 0, -30]} />
        {[-26.6, -35.2].map((z) => <pointLight key={z} position={[6.4, 2.6, z]} intensity={3} color="#ffb060" distance={6} decay={1.5} />)}</>}
      {S === "bath" && <><hemisphereLight args={["#f4f8ff", "#c8b8a0", 0.6 * (1 - 0.6 * (fx.night ?? 0))]} /><directionalLight position={[BATH.x + 0.6, 2.6, -3]} intensity={1.6 * (1 - (fx.night ?? 0))} color="#fff0d0" castShadow shadow-mapSize={[1024, 1024]} target-position={[BATH.x, 0.8, 0.5]} /></>}
      {S === "kitchen" && <><hemisphereLight args={["#fff6e8", "#c8a888", 0.7]} /><directionalLight position={[KITCH.x + 0.6, 2.5, -4]} intensity={1.4} color="#fff0d0" castShadow target-position={[KITCH.x, 0.8, 0.3]} /></>}
      {S === "school" && <><hemisphereLight args={["#f4fbff", "#c8b898", 0.8]} /><directionalLight position={[SCHOOL.x + 3, 3, -4]} intensity={1.3} color="#fff4e0" castShadow target-position={[SCHOOL.x, 0.8, -2]} /></>}
      {S === "gran" && <hemisphereLight args={["#ffd8a8", "#4a2a1a", 0.35]} />}
      {day && <Town T={T} plain />}
      {dusk && <Town T={T} plain dusk />}
      {S === "bath" && <Bathroom T={T} night={fx.night ?? 0} />}
      {S === "kitchen" && <Kitchen T={T} />}
      {S === "school" && <School T={T} />}
      {S === "gran" && <GranRoom T={T} t={t} />}
      {day && <Pram />}
      {drawn.map(({ A }, i) => { const k = (A.h ?? 1.6) / 1.6; return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.012, A.at.z]} scale={[0.4 * k, 0.28 * k, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.3 * (A.op ?? 1)} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.5} intensity={1.0} distanceFalloff={0.6} />
        <Bloom intensity={S === "gran" ? 0.55 : 0.35} luminanceThreshold={0.85} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={0.0} contrast={0.08} />
        <HueSaturation saturation={(fx.sepia ?? 0) * -0.7 + 0.08} />
        <DepthOfField target={shot.dof(t)} worldFocusRange={inside ? 0.9 : 2.4} bokehScale={inside ? 2.6 : 3.2} />
        <Noise opacity={0.02} />
        <Vignette eskil={false} offset={0.25} darkness={S === "gran" ? 0.55 : 0.4} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      {shot.under?.(t, P, f, acts)}
      {drawn.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} />)}
      {(fx.sepia ?? 0) > 0 && <rect width={w} height={h} fill="#8a5a2a" opacity={(fx.sepia ?? 0) * 0.18} />}
      {shot.over?.(t, P, f, acts)}
    </svg>
  </div>;
};

// baby pram on the street (3D), the baby's face is drawn on top
const Pram: React.FC = () => { const M = React.useMemo(() => ({ body: new THREE.MeshStandardMaterial({ color: "#ff9ab8", roughness: 0.5 }), hood: new THREE.MeshStandardMaterial({ color: "#f46a98", roughness: 0.6, side: THREE.DoubleSide }), metal: new THREE.MeshStandardMaterial({ color: "#d8dde2", metalness: 0.9, roughness: 0.25 }), tyre: new THREE.MeshStandardMaterial({ color: "#222", roughness: 0.8 }) }), []);
  return <group position={PRAM.toArray()}>
    <mesh material={M.body} position={[0, 0.6, 0]} scale={[0.24, 0.2, 0.38]} castShadow><sphereGeometry args={[1, 28, 16, 0, Math.PI * 2, Math.PI / 2 - 0.25, Math.PI / 2 + 0.25]} /></mesh>
    <mesh material={M.body} position={[0, 0.64, 0]} rotation={[-Math.PI / 2, 0, 0]} scale={[0.24, 0.38, 1]}><torusGeometry args={[1, 0.08, 10, 40]} /></mesh>
    <mesh material={M.hood} position={[0, 0.66, -0.22]} rotation={[-0.25, 0, 0]} scale={[0.25, 0.26, 0.22]}><sphereGeometry args={[1, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
    {[[-0.2, -0.24], [0.2, -0.24], [-0.2, 0.24], [0.2, 0.24]].map(([x, z], i) => <group key={i} position={[x, 0.13, z]} rotation={[0, Math.PI / 2, 0]}>
      <mesh material={M.tyre} castShadow><torusGeometry args={[0.11, 0.025, 8, 24]} /></mesh>
      {[0, 1, 2].map((k) => <mesh key={k} material={M.metal} rotation={[0, 0, (k * Math.PI) / 3]}><boxGeometry args={[0.2, 0.008, 0.008]} /></mesh>)}</group>)}
    {[-0.2, 0.2].map((x) => <mesh key={x} material={M.metal} position={[x, 0.32, 0]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.01, 0.01, 0.5, 6]} /></mesh>)}
    <mesh material={M.metal} position={[0, 0.8, -0.38]} rotation={[0.5, 0, 0]}><cylinderGeometry args={[0.014, 0.014, 0.4, 8]} /></mesh>
    <mesh material={M.metal} position={[0, 0.97, -0.47]} rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.02, 0.02, 0.44, 8]} /></mesh>
  </group>; };

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const CAPW = WORDS.reduce((o: { w: string; s: number; e: number }[], w) => { if (/^,\d/.test(w.w) && o.length) { const p = o[o.length - 1]; o[o.length - 1] = { ...p, w: p.w + w.w, e: w.e }; } else o.push(w); return o; }, []);
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = CAPW.findIndex((w, k) => t >= w.s && t < (CAPW[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = CAPW[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1540 }}><div style={{ fontFamily: "CapFont", fontSize: 92, color: "#fff", WebkitTextStroke: "11px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/^["]+|[.,…?!"]+$/g, "").toLowerCase()}</div></AbsoluteFill>; };

const SplitOver: React.FC<{ t: number }> = ({ t }) => { const qk = pop(t, W(134)); const ck = pop(t, W(143));
  return <svg width={1080} height={1920} style={{ position: "absolute" }}>
    <rect x={0} y={952} width={1080} height={16} fill="#ffd34a" stroke={INK} strokeWidth={5} />
    {[[0, "#5ad87a", "YES"], [960, "#ff6a5a", "NO"]].map(([y, c, n]) => <g key={n as string} transform={`translate(150,${(y as number) + 130}) scale(${pop(t, 54.95 + (n === "NO" ? 0.2 : 0))})`}><rect x={-120} y={-62} width={240} height={124} rx={30} fill={c as string} stroke={INK} strokeWidth={12} /><text y={34} fontSize={92} fontFamily="CapFont" textAnchor="middle" fill={INK}>{n}</text></g>)}
    {t < W(143) && <Title text="WOULD YOU?" k={qk} y={1000} size={130} color="#ffffff" />}
    {t >= W(143) && <Title text="COMMENT YES OR NO" k={ck * (1 + 0.04 * Math.sin(t * 8))} y={1000} size={84} color="#ffd34a" />}
  </svg>; };

export const Ep11: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures11();
  const XF = 0.4; // crossfade between places (remark 58)
  const segs: { a: number; b: number; node: () => React.ReactNode }[] = [
    ...SHOTS.map((sh) => ({ a: sh.a, b: sh.b, node: () => <View T={T!} shot={sh} t={t} f={f} w={1080} h={1920} /> })),
    { a: 54.9, b: END + 1, node: () => <><View T={T!} shot={SPLIT_TOP} t={t} f={f} w={1080} h={960} top={0} /><View T={T!} shot={SPLIT_BOT} t={t} f={f} w={1080} h={960} top={960} /><SplitOver t={t} /></> },
  ];
  const vis = segs.filter((g) => t >= g.a - XF && t < g.b + XF);
  const S = (a: number, src: string, vol: number, d = 60) => <Sequence key={`${src}${a}`} from={Math.max(0, Math.round(a * FPS))} durationInFrames={d}><Audio src={staticFile(`ep11/${src}.wav`)} volume={vol} /></Sequence>;
  return <AbsoluteFill style={{ background: "#1a1410" }}>
    {T && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}>{g.node()}</AbsoluteFill>)}
    <AbsoluteFill style={{ background: "#000", opacity: ip(t, [0, 0.3], [0.5, 0]) + ip(t, [END - 0.4, END], [0, 1]) }} />
    <Caption t={t} />
    <Audio src={staticFile("ep11/voice.wav")} />
    <Audio src={staticFile("ep11/bed.wav")} volume={0.9} />
    {CUTS.map((c) => S(c - 0.13, "sfx_whoosh", 0.08, 40))}
    {S(W(44) + 0.1, "sfx_drop", 0.16, 70)}{S(W(53) + 0.1, "sfx_drop", 0.18, 70)}{S(W(102), "sfx_chime", 0.14, 90)}
    {S(W(20), "sfx_chime", 0.07, 90)}{S(HUG1 + 0.3, "sfx_sparkle", 0.12, 150)}{S(HUG2 + 0.3, "sfx_sparkle", 0.12, 150)}
    {S(13.0, "sfx_steam", 0.07, 100)}{S(W(43) - 0.2, "sfx_squeak", 0.09, 60)}{S(W(52) - 0.2, "sfx_squeak", 0.08, 60)}
  </AbsoluteFill>;
};
