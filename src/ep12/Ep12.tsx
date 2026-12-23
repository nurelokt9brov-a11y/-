// Ep12 «He Filled His Castle Walls With Honey» — skill shorts-game-look: big 3D game-like world, game cameras
// (drone, low hero angle, over-shoulder follow, top-down strategy with HUD, POV from the wall, replay angle, follow-cam with the swarm),
// drawn people (remark 45), always moving camera, perfect loop: the last line and last framing lead into the first.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast, HueSaturation } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK } from "../ep7/Draw2D";
import { EnvSet, Tex, V } from "../ep9/Sets9";
import { useSprites, Sprites } from "./Sprites12";
import { World, Sky, Bees, ArmyState, onLadder, ladderPose, LADDER_X, HIVE_X, HIVE_Z, OUT_N, WALL_H, HALF } from "./Sets12";
import WJ from "../../public/ep12/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
const WE = (i: number) => WORDS[i].e;
export const EP12_FRAMES = Math.round(((WJ as any).dur + 0.7) * FPS);
const END = EP12_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][], k = 1) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 * k : 0;

const FILES = ["cobblestone_floor_04", "castle_wall_slates", "rough_wood", "dark_wooden_planks", "plastered_wall_04"];
const useTextures12 = () => {
  const [tex, setTex] = React.useState<Tex | null>(null); const [h] = React.useState(() => delayRender("textures12"));
  React.useEffect(() => { const L = new THREE.TextureLoader(); const out: Tex = {}; const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep10/tex/day.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [h]);
  return tex;
};

// ---------------- cast (original) ----------------
const HERO: Look = { coat: "#5aa04a", shade: "#4a8a3c", deco: "btns", trim: "#e8c56a", hat: "hair", hatCol: "#7a4220" };
const CAPT: Look = { coat: "#2f5db4", shade: "#264c96", deco: "btns", trim: "#f2c230", hat: "plume", hatCol: "#b8c0cc", stache: true };
const GUARD: Look = { coat: "#2f5db4", shade: "#264c96", deco: "none", hat: "helmet", hatCol: "#aab2bc" };
const KNIGHT: Look = { coat: "#9aa2ac", shade: "#7e868f", deco: "tie", tie: "#c8323c", hat: "helmet", hatCol: "#c4cad2" };
const GRANNY: Look = { coat: "#c86a8a", shade: "#ac5674", deco: "btns", trim: "#fff0c8", hat: "hair", hatCol: "#d8d8dc" };
const HH = 1.5, CH = 1.7, KH = 1.7;
// ---------------- actors ----------------
type Act = { lk: Look; at: V3; h?: number; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wL?: V3; wLk?: number; wR?: V3; wRk?: number; noArmL?: boolean; noArmR?: boolean; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number; brow?: string; browC?: string; browK?: number; glasses?: boolean; z?: number };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number; q: THREE.Quaternion };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 900); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, q: cam.quaternion.clone(), depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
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


// ---------------- drawn effects ----------------
const Title: React.FC<{ text: string; k: number; o?: number; x?: number; y?: number; size?: number; color?: string; rot?: number }> = ({ text, k, o = 1, x = 540, y = 330, size = 150, color = "#ffe9b0", rot = 0 }) => k <= 0 || o <= 0 ? null : <text x={x} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`rotate(${rot} ${x} ${y}) translate(${x},${y}) scale(${k}) translate(${-x},${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b: number) => ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]);
const Heart: React.FC<{ x: number; y: number; s: number; o?: number }> = ({ x, y, s, o = 1 }) => <path opacity={o} transform={`translate(${x},${y}) scale(${s})`} d="M0 18 C-30 -4 -26 -30 -8 -30 C0 -30 0 -22 0 -18 C0 -22 0 -30 8 -30 C26 -30 30 -4 0 18 Z" fill="#ff5a7a" stroke={INK} strokeWidth={5} />;
const Spark: React.FC<{ x: number; y: number; r: number; o?: number; c?: string }> = ({ x, y, r, o = 1, c = "#ffe27a" }) => <path opacity={o} transform={`translate(${x},${y})`} d={`M0 ${-r} L${r * 0.28} ${-r * 0.28} L${r} 0 L${r * 0.28} ${r * 0.28} L0 ${r} L${-r * 0.28} ${r * 0.28} L${-r} 0 L${-r * 0.28} ${-r * 0.28} Z`} fill={c} style={{ filter: `drop-shadow(0 0 ${r * 0.6}px ${c})` }} />;
const Tear: React.FC<{ x: number; y: number; s: number; k: number }> = ({ x, y, s, k }) => <path opacity={1 - k * 0.6} transform={`translate(${x},${y + k * 120 * s}) scale(${s})`} d="M0 -16 C8 -4 12 4 12 10 C12 18 6 22 0 22 C-6 22 -12 18 -12 10 C-12 4 -8 -4 0 -16 Z" fill="#7ac8ff" stroke={INK} strokeWidth={4} />;

// odometer-like number change with a red flash
const roll = (t: number, a: number, from: number, to: number, d = 0.6) => from + (to - from) * ip(t, [a, a + d], [0, 1], Easing.out(Easing.cubic));
const flash = (t: number, a: number, d = 0.9) => t > a && t < a + d ? 1 - (t - a) / d : 0;

type Shot = { a: number; b: number; keys: Key[]; cam?: (t: number) => CamS; acts: (t: number, f: number) => Act[]; under?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; over?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; dof: (t: number) => V3; range?: number; bees?: (t: number) => { k: number; out: number; from: V3; to: V3 } | null };

// ---------------- world state over time ----------------
const T_RISE = W(90), T_HOT = W(105), T_FLEE = W(149) + 0.1;
const sunK = (t: number) => ip(t, [T_RISE - 0.4, T_RISE + 0.6], [0, 1]) * (1 - ip(t, [T_HOT, T_HOT + 1.2], [0, 1]));
const hotK = (t: number) => ip(t, [T_HOT, T_HOT + 1.2], [0, 1]) * (1 - ip(t, [W(149), W(162)], [0, 0.7]));
const sunDir = (t: number) => { const k = sunK(t), h = hotK(t); const day = V(0.45, 0.7, -0.55), rise = V(0.6, 0.1, -0.8), noon = V(0.2, 0.95, -0.25); return day.clone().lerp(rise, k).lerp(noon, h).normalize(); };
const armyAt = (t: number): ArmyState => ({ t, front: ip(t, [0, T_RISE, W(95) - 0.3], [-64, -30, -19.5], Easing.linear), atWall: ip(t, [W(94), W(95)], [0, 1]), flee: ip(t, [T_FLEE, T_FLEE + 3.8], [0, 1], Easing.in(Easing.quad)), panic: ip(t, [W(137), W(145)], [0, 1]) });
const world = (t: number) => ({
  honeyCrack: ip(t, [W(35) - 0.2, 15.2], [0, 1]), honeyBridge: ip(t, [W(64) - 0.4, W(64) + 0.5], [0, 1]), honeyGate: ip(t, [W(67) - 0.3, W(67) + 0.6], [0, 1]),
  honeyLadder: ip(t, [W(72) - 0.2, W(72) + 0.4], [0, 1]), melt: ip(t, [W(109), W(112) + 0.3], [0, 1]), hives: ip(t, [W(80) - 0.2, W(89)], [0, 1], Easing.linear),
  hiveShake: ip(t, [W(131), W(131) + 0.3, W(134) + 0.3, W(134) + 0.8], [0, 1, 1, 0]), raise: ip(t, [W(95) - 0.1, W(96) + 0.35], [0, 1], Easing.out(Easing.back(1.2))),
  jars: 1 - ip(t, [8.4, 18.8], [0, 0.75]), emptyJars: t > W(162) - 1 ? 1 : 0, army: armyAt(t) });

// ---------------- props ----------------
const Jar: React.FC<{ tilt?: number; honey?: boolean; s?: number }> = ({ tilt = 0, honey = true, s = 1 }) => <g transform={`rotate(${tilt}) scale(${s})`}>
  <path d="M-46 -20 C-62 30 -50 80 0 84 C50 80 62 30 46 -20 Z" fill="#c4703e" stroke={INK} strokeWidth={7} />
  <path d="M26 -10 C40 30 36 64 10 76 C44 66 52 30 40 -14 Z" fill="#a0522c" stroke="none" />
  <rect x={-30} y={-44} width={60} height={26} rx={8} fill="#a0522c" stroke={INK} strokeWidth={7} />
  {honey && <path d="M-26 -38 C-14 -30 14 -30 26 -38 L22 -22 C10 -16 -10 -16 -22 -22 Z" fill="#f2a21c" stroke={INK} strokeWidth={4} />}
  <path d="M-40 20 C-20 28 20 28 40 20" stroke="#f4c890" strokeWidth={6} fill="none" opacity={0.7} /></g>;
const Arrow: React.FC<{ r?: number }> = ({ r = -70 }) => <g transform={`rotate(${r})`}><path d="M0 0 L0 -190" stroke="#8a5a30" strokeWidth={9} /><path d="M-16 -186 L0 -224 L16 -186 Z" fill="#c8ccd4" stroke={INK} strokeWidth={5} /><path d="M-14 10 L0 -16 L14 10 M-14 26 L0 0 L14 26" stroke="#e8e0d0" strokeWidth={6} fill="none" /></g>;
const Stone: React.FC = () => <ellipse cx={0} cy={0} rx={34} ry={18} fill="#7a7a84" stroke={INK} strokeWidth={6} />;
const Sword: React.FC = () => <g transform="rotate(-150)"><path d="M0 0 L0 -170" stroke="#d8dde2" strokeWidth={16} /><path d="M-30 0 L30 0" stroke="#c8a030" strokeWidth={12} /><path d="M0 6 L0 40" stroke="#5a3a22" strokeWidth={12} /></g>;
const Skep: React.FC<{ s?: number }> = ({ s = 1 }) => <g transform={`scale(${s})`}>{[0, 1, 2, 3].map((j) => <ellipse key={j} cx={0} cy={-j * 30} rx={70 - j * 14} ry={22} fill={j % 2 ? "#b8862e" : "#d8a84a"} stroke={INK} strokeWidth={6} />)}<circle cx={0} cy={-8} r={12} fill={INK} /></g>;
// a drawn bee (for close shots)
const Bee: React.FC<{ x: number; y: number; s: number; t: number; o?: number }> = ({ x, y, s, t, o = 1 }) => <g opacity={o} transform={`translate(${x},${y}) scale(${s})`}>
  <ellipse cx={-6} cy={-22} rx={20} ry={12} fill="#ffffff" opacity={0.75} stroke={INK} strokeWidth={4} transform={`rotate(${-30 + Math.sin(t * 80) * 25} -6 -10)`} />
  <ellipse cx={8} cy={-22} rx={20} ry={12} fill="#ffffff" opacity={0.75} stroke={INK} strokeWidth={4} transform={`rotate(${30 - Math.sin(t * 80) * 25} 8 -10)`} />
  <ellipse cx={0} cy={0} rx={30} ry={20} fill="#ffc21a" stroke={INK} strokeWidth={5} /><path d="M-8 -18 L-8 18 M8 -18 L8 18" stroke={INK} strokeWidth={8} /><circle cx={24} cy={-4} r={4} fill={INK} /></g>;
const beeCloud = (t: number, cx: number, cy: number, R: number, n: number, s: number, o = 1) => Array.from({ length: n }, (_, i) => { const a = t * (1.6 + (i % 5) * 0.3) + i * 2.4; return <Bee key={i} x={cx + Math.cos(a) * R * (0.4 + ((i * 37) % 10) / 16)} y={cy + Math.sin(a * 1.3) * R * 0.6} s={s * (0.7 + (i % 3) * 0.2)} t={t + i} o={o} />; });
const Stream: React.FC<{ a: [number, number]; b: [number, number]; w: number; t: number; o?: number }> = ({ a, b, w, t, o = 1 }) => { const mx = (a[0] + b[0]) / 2 + Math.sin(t * 9) * 6, my = (a[1] + b[1]) / 2;
  return <g opacity={o}><path d={`M${a[0]} ${a[1]} Q${mx + w * 2} ${my} ${b[0]} ${b[1]}`} stroke="#f2a21c" strokeWidth={w} fill="none" strokeLinecap="round" style={{ filter: "drop-shadow(0 0 6px #ffcf5a)" }} />
    <path d={`M${a[0]} ${a[1]} Q${mx + w * 2} ${my} ${b[0]} ${b[1]}`} stroke="#ffe7a0" strokeWidth={w * 0.3} fill="none" strokeLinecap="round" opacity={0.8} />
    <ellipse cx={b[0]} cy={b[1]} rx={w * 1.6} ry={w * 0.6} fill="#f2a21c" stroke={INK} strokeWidth={3} /></g>; };
// game HUD bits
const Hud: React.FC<{ x: number; y: number; label: string; k: number; col?: string; t: number }> = ({ x, y, label, k, col = "#ffd34a", t }) => k <= 0 ? null : <g transform={`translate(${x},${y})`} opacity={Math.min(1, k * 2)}>
  <ellipse rx={70 * k * (1 + 0.08 * Math.sin(t * 6))} ry={30 * k} fill="none" stroke={col} strokeWidth={6} style={{ filter: `drop-shadow(0 0 8px ${col})` }} />
  <path d="M0 -40 L0 -120" stroke={col} strokeWidth={5} /><g transform={`translate(0,-150) scale(${k})`}><rect x={-label.length * 22 - 26} y={-38} width={label.length * 44 + 52} height={72} rx={16} fill="#17131c" stroke={col} strokeWidth={5} /><text y={20} fontSize={52} fontFamily="CapFont" textAnchor="middle" fill={col}>{label}</text></g></g>;

// ======================= SHOTS =======================
// positions on the north wall-walk (top of the wall is y = 6, wall z ∈ [-12.8, -11.2])
const WALK_Y = WALL_H;
const HERO_POUR = V(6.2, WALK_Y, -11.75), CAPT_P = V(5.0, WALK_Y, -11.7);
const POUR_TGT = V(6.2, WALK_Y + 0.25, -12.75);
const heroPour = (t: number, f: number, o: Partial<Act> = {}): Act => ({ lk: HERO, at: HERO_POUR, h: HH, blink: blinkAt(f, 1), emo: "smug", arms: "hold", wR: POUR_TGT.clone().add(V(0.12, 0.55, 0.25)), wRk: 1, prop: <Jar tilt={-115 + Math.sin(t * 3) * 6} />, lean: -6 + Math.sin(t * 2) * 2, tilt: -4, ...o });
const pourOver = (t: number, P: Proj, A: Act, o = 1) => { if (!A.wR) return null; const [hx, hy] = P.scr(A.wR); const s = P.ppm(A.at) / 786 * 1.5; const b = P.scr(POUR_TGT); return <Stream a={[hx - 60 * s, hy - 20 * s]} b={b} w={Math.max(4, Math.min(26, P.ppm(A.at) * 0.018))} t={t} o={o} />; };

// S1 · 0 → W(20) · hook: low close on him pouring honey between the merlons → crane up over the wall → drone over the valley: 300 knights
const SHOT_HOOK: Shot = {
  a: 0, b: W(20) + 0.1,
  keys: [[0, [7.45, 6.55, -10.35], [6.2, 6.95, -12.25], 50], [1.7, [7.9, 7.0, -10.0], [6.1, 6.85, -12.4], 52], [W(7) + 0.4, [7.2, 9.5, -9.6], [0.5, 4.5, -30], 56],
    [4.3, [1.0, 15.5, -17.0], [0, 1.0, -54], 50], [5.7, [-4.0, 10.0, -60.0], [0, 3.0, -16], 48], [W(20) + 0.1, [-6.0, 8.0, -78.0], [0, 4.0, -12], 46]],
  acts: (t, f) => [heroPour(t, f, { emo: emoAt(t, [[0, "smug"], [0.9, "happy"], [1.6, "smug"], [2.4, "greedy"], [3.6, "smug"]]) })],
  dof: (t) => t < 2.2 ? HERO_POUR.clone().add(V(0, 1.2, 0)) : V(0, 1, armyAt(t).front - 4), range: 0,
  over: (t, P, f, A) => <>{t < 3.0 && pourOver(t, P, A[0])}
    <Title text="300 KNIGHTS" k={pop(t, W(11))} o={hold(t, W(11), W(20))} size={120} color="#ffffff" y={420} /></>,
};

// S2 · W(20) → W(35)-0.2 · courtyard: guards sharpen arrows; he carries jar after jar up the stairs (over-shoulder follow cam)
const G1 = V(5.6, 0, -6.6), G2 = V(3.9, 0, -5.4);
const stairY = (x: number) => x > 8.55 ? 0 : Math.min(6, (Math.floor((8.55 - x) / 0.5) + 1) * 0.5);
const heroClimb = (t: number) => { const k = ip(t, [W(26) - 0.2, W(35) - 0.3], [0, 1], Easing.linear); const x = 9.4 - 6.0 * k; const z = x > 8.8 ? -9.2 - (9.4 - x) * 2.25 : -10.55;
  return V(x, stairY(x), z); };
const SHOT_YARD: Shot = {
  a: W(20) + 0.1, b: W(35) - 0.2,
  cam: (t) => { const h = heroClimb(t); const k = ip(t, [W(26) - 0.3, W(26) + 0.9], [0, 1]);
    const wide = { pos: V(3.6, 1.9, -2.0), tgt: V(5.9, 1.15, -7.4) }; const fol = { pos: h.clone().add(V(1.3, 1.7, 3.0)), tgt: h.clone().add(V(-1.4, 0.9, -0.8)) };
    return { pos: wide.pos.clone().lerp(fol.pos, k), tgt: wide.tgt.clone().lerp(fol.tgt, k), fov: 50 - 4 * k }; },
  keys: [[0, [0, 0, 0], [0, 0, -1], 50]],
  acts: (t, f) => { const h = heroClimb(t); const walking = t > W(26) - 0.2 && t < W(35) - 0.3;
    const sharp = (p: V3, seed: number): Act => { const g = Math.sin(t * 9 + seed); return { lk: GUARD, at: p, h: CH, blink: blinkAt(f, seed), emo: emoAt(t, [[0, seed % 2 ? "smug" : "angry"], [W(23) + seed * 0.2, "angry"], [9.5 + seed * 0.3, "smug"]]), arms: "hold", flip: seed % 2 === 0,
      wR: p.clone().add(V(-0.25 + g * 0.08, 0.85 + g * 0.03, 0.15)), wL: p.clone().add(V(0.2, 0.8, 0.15)), prop: <Arrow r={-60 + g * 8} />, propL: <Stone />, lean: 6 + g * 2 }; };
    return [sharp(G1, 2), sharp(G2, 3),
      { lk: HERO, at: h, h: HH, blink: blinkAt(f, 4), walk: walking ? t * 9 : undefined, emo: emoAt(t, [[0, "happy"], [W(26), "smug"], [W(29), "greedy"], [W(31), "happy"], [11.4, "smug"]]), arms: "hold", prop: <Jar s={1.05} />, propL: <Jar s={0.9} />, lean: walking ? 7 : 0, flip: true }]; },
  dof: (t) => t < W(25) ? G1.clone().add(V(0, 1.0, 0)) : heroClimb(t).add(V(0, 1.0, 0)),
  over: (t, P) => <><Title text="JAR AFTER JAR" k={pop(t, W(29))} o={hold(t, W(29), W(35) - 0.2)} size={104} color="#ffd34a" y={420} /></>,
};

// S2b · → W(43) · outside the wall: honey runs into every crack (grows along the joints), he pours from the top
const SHOT_CRACKS: Shot = {
  a: W(35) - 0.2, b: W(43),
  keys: [[W(35) - 0.2, [7.4, 3.2, -17.6], [5.6, 4.0, -12.8], 52], [14.0, [6.8, 4.6, -17.0], [5.8, 5.0, -12.8], 48], [W(43), [6.6, 6.0, -16.3], [6.1, 6.3, -12.8], 46]],
  acts: (t, f) => [heroPour(t, f, { emo: emoAt(t, [[0, "happy"], [13.8, "smug"], [14.6, "laugh"]]) })],
  dof: () => V(5.8, 4.6, -12.8), range: 3,
  over: (t, P, f, A) => <>{pourOver(t, P, A[0])}</>,
};

// S3 · W(43) → W(55) · on the wall-walk: the captain stares — "are we fighting them, or making breakfast?"
const SHOT_CAPT: Shot = {
  a: W(43), b: W(55),
  keys: [[W(43), [5.2, 7.5, -5.6], [5.6, 6.95, -11.75], 44], [W(48), [5.5, 7.4, -6.0], [5.6, 7.0, -11.75], 40], [W(55), [5.8, 7.3, -6.4], [5.65, 7.0, -11.75], 36]],
  acts: (t, f) => [
    { lk: CAPT, at: CAPT_P, h: CH, blink: blinkAt(f, 5), emo: emoAt(t, [[0, "shock"], [W(45), "nervous"], [W(48), "angry"], [W(53), "shock"], [18.4, "angry"]]), talk: talkAt(t, [[W(48), WE(54)]]), arms: "hip", armsB: "point", am: ip(t, [W(50), W(50) + 0.2, 18.5, 18.8], [0, 1, 1, 0]), lean: Math.sin(t * 1.4) * 3, prop: <Sword /> },
    { lk: HERO, at: HERO_POUR.clone().add(V(0.1, 0, 0)), h: HH, blink: blinkAt(f, 6), emo: emoAt(t, [[0, "happy"], [W(45), "nervous"], [16.9, "smug"], [W(52), "happy"], [W(54), "laugh"]]), arms: "hold", prop: <Jar />, lean: Math.sin(t * 1.7) * 3, flip: true }],
  dof: () => V(5.6, 7.0, -11.75), range: 1.4,
};

// S4 · W(55) → W(90) · "but it gets weirder": top-down strategy view with HUD: honey on bridge, gate, ladders; hives by the moat
const SHOT_MAP: Shot = {
  a: W(55), b: W(90),
  keys: [[W(55), [2.0, 13.0, -6.0], [0.5, 3.5, -16.0], 52], [20.3, [9.0, 30.0, -4.0], [0.0, 0.0, -15.5], 44], [W(76), [-2.0, 32.0, -3.0], [0.0, 0.0, -15.5], 42], [W(90), [-9.0, 28.0, -8.0], [0.0, 0.0, -17.0], 44]],
  acts: () => [],
  dof: () => V(0, 0, -15), range: 30,
  over: (t, P) => { const p = (v: V3) => P.scr(v);
    const marks: [V3, string, number][] = [[V(0, 0.3, -15.6), "BRIDGE", W(64) - 0.2], [V(0, 1.6, OUT_N - 0.7), "GATE", W(67) - 0.2], [V(-4.5, 0.3, -15.0), "LADDERS", W(72) - 0.2], [V(0, 0.6, HIVE_Z), "BEEHIVES", W(80) - 0.1]];
    return <>
      <Title text="BUT IT GETS WEIRDER" k={pop(t, W(55))} o={hold(t, W(55), W(59) + 0.2)} size={84} color="#ffffff" y={420} />
      {marks.map(([v, l, a], i) => { const [x, y] = p(v); const k = ip(t, [a, a + 0.25], [0, 1], Easing.out(Easing.back(2))) * (1 - ip(t, [a + 2.0, a + 2.4], [0, 1])); return <Hud key={l} x={x} y={y} label={l} k={k} t={t} col={i === 3 ? "#7ff0a8" : "#ffd34a"} />; })}
      <g transform="translate(60,150)"><rect width={360} height={96} rx={20} fill="#17131c" opacity={0.85} stroke="#ffd34a" strokeWidth={5} /><g transform="translate(58,56) scale(0.55)"><Jar /></g>
        <rect x={110} y={34} width={220} height={30} rx={14} fill="#3a3040" /><rect x={110} y={34} width={220 * world(t).jars} height={30} rx={14} fill="#f2a21c" /></g>
    </>; },
};

// S5 · W(90) → W(100) · sunrise: low behind the marching army, the castle against the rising sun; ladders swing up
const SHOT_RISE: Shot = {
  a: W(90), b: W(100) - 0.05,
  keys: [[W(90), [-16.5, 2.0, -36.0], [-2.0, 4.0, -13.0], 48], [W(95), [-15.5, 2.4, -32.0], [-2.5, 3.8, -13.5], 46], [W(100), [-14.5, 3.0, -28.5], [-3.0, 3.6, -14.0], 42]],
  acts: (t, f) => [-12.6, -11.4, -12.9].map((x, i) => { const z = armyAt(t).front - 6 - i * 3.2; return { lk: KNIGHT, at: V(x, 0, z), h: KH, blink: blinkAt(f, 7 + i), walk: t * 8 + i, emo: emoAt(t, [[0, "angry"], [29.4 + i * 0.3, "smug"], [W(95), "angry"]]), arms: "down", armsB: "fists", am: 0.6, flip: i === 1, prop: <Sword /> }; }),
  dof: () => V(0, 3.0, -14), range: 6,
  over: (t) => <><Title text="SUNRISE" k={pop(t, W(91))} o={hold(t, W(91), W(94))} size={110} color="#ffcf8a" y={420} /><Title text="LADDERS UP!" k={pop(t, W(95))} o={hold(t, W(95), W(100))} size={104} color="#ffffff" y={420} /></>,
};

// S6 · W(100) → W(105) · POV from the wall looking straight down: knights climb toward us — the honey "does nothing"
const SHOT_POV: Shot = {
  a: W(100) - 0.05, b: W(105),
  keys: [[W(100) - 0.05, [-4.8, 7.7, -12.2], [-4.8, 1.0, -16.6], 62], [W(105), [-4.7, 7.5, -12.3], [-4.75, 2.2, -16.2], 58]],
  acts: (t, f) => [[-3.6, 0.62, 0], [-6.0, 0.5, 1.1]].map(([x, u0, ph], i) => { const u = u0 + (t - W(100)) * 0.05; const p = onLadder(x, u).add(V(0, 0, -0.35));
    return { lk: KNIGHT, at: p, h: KH, blink: blinkAt(f, 9 + i), emo: emoAt(t, [[0, "angry"], [W(102) + i * 0.2, "smug"], [32.2, "greedy"]]), arms: "up", armsB: "fists", am: 0.5 + 0.5 * Math.sin(t * 7 + ph), lean: Math.sin(t * 7 + ph) * 4 }; }),
  dof: () => onLadder(-4.8, 0.6), range: 4,
  over: (t) => <Title text="NOTHING?" k={pop(t, W(103))} o={hold(t, W(103), W(105))} size={120} color="#ffd34a" y={420} />,
};

// S7 · W(105) → W(127) · the sun gets hot: honey melts and shines; gloves stick to the stones; a boot stays on the ladder
const K1X = -3.6, K2X = -6.0;
const k2slide = (t: number) => ip(t, [W(124) - 0.1, W(130) + 0.1], [0, 1], Easing.in(Easing.quad));
const hotActs = (t: number, f: number): Act[] => { const stuck = t > W(113); const pull = stuck ? Math.sin(t * 6) : 0;
  const k1 = onLadder(K1X, 0.62).add(V(0, 0, -0.3)); const s2 = k2slide(t); const k2 = onLadder(K2X, 0.55 - 0.55 * s2).add(V(0, 0, -0.3));
  return [
    { lk: KNIGHT, at: k1, h: KH, blink: blinkAt(f, 11), emo: emoAt(t, [[0, "smug"], [W(109), "nervous"], [W(113) + 0.2, "shock"], [36.9, "angry"], [37.4, "shock"]]), arms: "up", wL: V(K1X + 0.5, k1.y + 1.55, OUT_N - 0.02), wLk: stuck ? 1 : 0, wR: V(K1X - 0.45, k1.y + 1.5, OUT_N - 0.02), wRk: stuck ? 1 : 0, lean: stuck ? -8 + pull * 6 : 0, tilt: pull * 5 },
    { lk: KNIGHT, at: k2, h: KH, blink: blinkAt(f, 12), emo: emoAt(t, [[0, "angry"], [W(118), "nervous"], [W(124), "shock"]]), arms: s2 > 0 ? "up" : "fists", armsB: "up", am: s2 > 0 ? 0 : 0.5 + 0.5 * Math.sin(t * 7), lean: s2 * 10 * Math.sin(t * 12), tilt: s2 * 8 }]; };
const BOOT = (t: number) => onLadder(K2X, 0.55).add(V(0.1, 0.05, -0.32));
const Boot: React.FC<{ s: number }> = ({ s }) => <g transform={`scale(${s})`}><path d="M-30 -70 L20 -70 L22 -10 C60 -8 74 6 70 22 L-34 22 Z" fill="#6a4a30" stroke={INK} strokeWidth={7} /><path d="M-30 -50 L22 -50" stroke="#c8a030" strokeWidth={6} /></g>;
const SHOT_HOT: Shot = {
  a: W(105), b: W(127) - 0.15,
  keys: [[W(105), [-0.6, 3.4, -20.5], [-3.4, 4.8, -13.6], 50], [W(109), [-1.2, 4.2, -19.6], [-3.5, 5.2, -13.4], 46], [W(113), [-1.9, 5.4, -18.2], [-3.6, 6.1, -13.2], 42], [36.9, [-1.8, 5.5, -18.0], [-3.6, 6.2, -13.1], 40],
    [W(118), [-3.6, 4.4, -19.8], [-6.0, 4.4, -13.8], 46], [W(127) - 0.15, [-4.0, 3.6, -20.4], [-6.0, 3.4, -14.2], 48]],
  acts: hotActs, dof: (t) => t < W(118) ? onLadder(K1X, 0.7) : onLadder(K2X, 0.5), range: 3,
  over: (t, P, f, A) => { const h = hotK(t); const [bx, by] = P.scr(BOOT(t)); const bs = P.ppm(BOOT(t)) / 786 * 1.7;
    return <>
      {h > 0 && <g opacity={h}><circle cx={860} cy={250} r={150} fill="#fff6c8" opacity={0.55} style={{ filter: "blur(40px)" }} /><circle cx={860} cy={250} r={60} fill="#ffffff" opacity={0.9} style={{ filter: "blur(8px)" }} />
        {[0.35, 0.6, 0.85].map((u, i) => <circle key={i} cx={860 - u * 700} cy={250 + u * 1200} r={30 + i * 26} fill="#ffd890" opacity={0.18} />)}
        <rect width={1080} height={1920} fill="#ffb040" opacity={0.08} /></g>}
      <Title text="HOT!" k={pop(t, W(109))} o={hold(t, W(109), W(113))} size={140} color="#ff9a3a" y={420} />
      <Title text="STUCK!" k={pop(t, W(114))} o={hold(t, W(114), W(118) - 0.1)} size={130} color="#ffd34a" y={420} />
      {t > W(119) && <g transform={`translate(${bx},${by})`}><Boot s={bs} /></g>}
      {t > W(119) && <Title text="BOOT" k={pop(t, W(119))} o={hold(t, W(119), W(124))} size={110} color="#ffffff" y={420} />}
    </>; },
};
// S7b · W(127) → W(131) · REPLAY angle: side view, he slides down without the boot
const SHOT_REPLAY: Shot = {
  a: W(127) - 0.15, b: W(131),
  keys: [[W(127) - 0.15, [-7.4, 2.6, -19.6], [-6.0, 2.4, -15.0], 46], [W(131), [-7.2, 1.9, -19.9], [-6.0, 1.5, -15.3], 48]],
  acts: (t, f) => [hotActs(t, f)[1]], dof: () => onLadder(K2X, 0.3), range: 3,
  over: (t, P) => { const [bx, by] = P.scr(BOOT(t)); const bs = P.ppm(BOOT(t)) / 786 * 1.7;
    return <><g transform={`translate(${bx},${by})`}><Boot s={bs} /></g>
      <g transform="translate(70,150)"><rect width={300} height={84} rx={14} fill="#c8323c" stroke={INK} strokeWidth={6} /><circle cx={46} cy={42} r={16} fill="#fff" opacity={Math.sin(t * 10) > 0 ? 1 : 0.3} /><text x={180} y={62} fontSize={56} fontFamily="CapFont" textAnchor="middle" fill="#fff">REPLAY</text></g></>; },
};

// S8 · W(131) → T_FLEE · the bees wake up: hives shake, burst, the camera flies WITH the swarm into the army
const SWARM_FROM = V(0, 0.4, HIVE_Z), SWARM_TO = V(0, 0.6, -24);
const beeK = (t: number) => ip(t, [W(134), W(149)], [0, 1], Easing.inOut(Easing.quad));
const SHOT_BEES: Shot = {
  a: W(131), b: T_FLEE,
  cam: (t) => { const k = beeK(t); const c = SWARM_FROM.clone().lerp(SWARM_TO, k); const pre = ip(t, [W(131), W(134)], [0, 1]);
    const start = { pos: V(5.2, 0.9, -20.2), tgt: V(3.0, 0.8, HIVE_Z) };
    const fly = { pos: c.clone().add(V(1.6, 1.8, 3.2 - 1.2 * k)), tgt: c.clone().add(V(-0.4, 1.0, -6)) };
    const u = ip(t, [W(134), W(134) + 1.2], [0, 1]);
    return { pos: start.pos.clone().lerp(fly.pos, u), tgt: start.tgt.clone().lerp(fly.tgt, u), fov: 50 + 6 * u - 4 * pre * (1 - u) }; },
  keys: [[0, [0, 0, 0], [0, 0, -1], 50]],
  bees: (t) => ({ k: beeK(t), out: ip(t, [W(134) - 0.1, W(137) + 0.3], [0, 1]), from: SWARM_FROM, to: SWARM_TO }),
  acts: (t, f) => t < W(140) ? [] : [[-1.5, -21.8], [1.6, -22.6], [-3.4, -23.4], [3.4, -24.2]].map(([x, z], i) => ({ lk: KNIGHT, at: V(x, 0, z), h: KH, blink: false, emo: (["shock", "nervous", "shock", "sad"] as Emo[])[(i + Math.floor(t * 3)) % 4], arms: "up", armsB: "face", am: 0.5 + 0.5 * Math.sin(t * 11 + i), lean: Math.sin(t * 14 + i) * 9, tilt: Math.sin(t * 10 + i) * 8, walk: t * 14 + i })),
  dof: (t) => SWARM_FROM.clone().lerp(SWARM_TO, beeK(t)).add(V(0, 1, -3)), range: 5,
  over: (t, P, f, A) => { const out = ip(t, [W(134) - 0.1, W(137) + 0.3], [0, 1]);
    return <>{out > 0 && beeCloud(t, 540 + Math.sin(t * 2) * 80, 900, 380, Math.round(10 * out), 1.4, out)}
      {A.map((a, i) => { const [hx, hy, hs] = headScr(a, P); return beeCloud(t + i, hx, hy - 40 * hs, 150 * hs * 3, 4, hs * 3, 1); })}
      <Title text="THOUSANDS" k={pop(t, W(137))} o={hold(t, W(137), W(140))} size={120} color="#ffc21a" y={420} /></>; },
};

// S9 · T_FLEE → W(162) · drone over the gatehouse: the whole army runs back down the valley, the swarm chasing them
const SHOT_FLEE: Shot = {
  a: T_FLEE, b: W(162),
  keys: [[T_FLEE, [2.0, 11.0, -10.0], [0.0, 1.0, -34.0], 52], [48.4, [1.0, 15.0, -13.0], [0.0, 0.0, -48.0], 50], [W(162), [-1.5, 19.0, -16.0], [0.0, 0.0, -66.0], 48]],
  bees: (t) => { const c = V(0, 0.8, armyAt(t).front - 4 - armyAt(t).flee * 36); return { k: 1, out: 1, from: c, to: c }; },
  acts: () => [], dof: (t) => V(0, 0, armyAt(t).front - 10 - armyAt(t).flee * 30), range: 30,
  over: (t) => <><Title text="RUN!" k={pop(t, W(151))} o={hold(t, W(151), W(160))} size={150} color="#ffffff" y={420} /></>,
};

// S10 · W(162) → END · the wall-walk again: empty jars, "how did you know?" — "my grandma kept bees" (memory bubble)
// → the camera returns to the hook framing while he pours again: the last frame leads straight into the first (loop)
const SHOT_END: Shot = {
  a: W(162), b: END + 1,
  keys: [[W(162), [3.8, 8.2, -5.8], [5.4, 6.7, -11.9], 46], [W(169), [5.3, 7.5, -6.0], [5.6, 7.0, -11.75], 40], [W(176), [5.6, 7.4, -6.4], [5.7, 7.1, -11.75], 38],
    [W(180) + 0.2, [6.8, 6.8, -10.0], [6.1, 7.0, -12.0], 46], [END - 0.25, [7.45, 6.55, -10.35], [6.2, 6.95, -12.25], 50], [END + 1, [7.45, 6.55, -10.35], [6.2, 6.95, -12.25], 50]],
  acts: (t, f) => { const back = t > W(180); const capt: Act = { lk: CAPT, at: CAPT_P.clone().add(V(-ip(t, [W(180), W(182)], [0, 0.8]), 0, 0)), h: CH, blink: blinkAt(f, 13), emo: emoAt(t, [[0, "shock"], [W(166), "nervous"], [W(169), "shock"], [W(173), "nervous"], [W(177), "laugh"], [W(180), "happy"]]), talk: talkAt(t, [[W(169), WE(172)]]), arms: "hip", armsB: "face", am: ip(t, [W(169), W(169) + 0.2, W(172), W(172) + 0.2], [0, 1, 1, 0]), lean: Math.sin(t * 1.4) * 3 };
    if (back) return [capt, heroPour(t, f, { emo: emoAt(t, [[0, "smug"], [W(186), "happy"], [W(189), "smug"]]), wRk: ip(t, [W(180), W(182)], [0, 1]) })];
    return [capt, { lk: HERO, at: HERO_POUR.clone().add(V(0.1, 0, 0)), h: HH, blink: blinkAt(f, 14), emo: emoAt(t, [[0, "happy"], [W(165), "smug"], [W(173), "happy"], [W(174), "smug"], [W(176), "happy"], [W(178), "laugh"]]), talk: talkAt(t, [[W(176), WE(179)]]), arms: "hip", armsB: "wave", am: ip(t, [W(164), W(164) + 0.3, W(168), W(168) + 0.3], [0, 1, 1, 0]), lean: Math.sin(t * 1.6) * 3, flip: true }]; },
  dof: (t) => t < W(180) ? V(5.6, 7.0, -11.75) : HERO_POUR.clone().add(V(0, 1.2, 0)), range: 0.9,
  over: (t, P, f, A) => { const mem = ip(t, [W(176) - 0.1, W(176) + 0.3, W(180) - 0.1, W(180) + 0.2], [0, 1, 1, 0]); const hero = A[1]; const [hx, hy, hs] = headScr(hero, P);
    return <>
      {t > W(180) + 0.4 && pourOver(t, P, hero, ip(t, [W(180) + 0.4, W(182)], [0, 1]))}
      {mem > 0 && <g opacity={mem} transform={`translate(${Math.max(330, hx - 330 * hs)},${Math.max(600, hy - 380 * hs)}) scale(${mem})`}>
        {[[250, 380, 22], [300, 330, 32]].map(([x, y, r], i) => <circle key={i} cx={x * hs} cy={y * hs} r={r * hs} fill="#fff8e8" stroke={INK} strokeWidth={6} />)}
        <ellipse cx={0} cy={0} rx={330 * hs} ry={250 * hs} fill="#fff8e8" stroke={INK} strokeWidth={8} />
        <g transform={`translate(${-60 * hs},${215 * hs}) scale(${hs * 0.5})`}><Char lk={GRANNY} vol emo="happy" arms="hold" x={0} y={0} s={1} glasses blink={blinkAt(f, 20)} /></g>
        <g transform={`translate(${150 * hs},${150 * hs})`}><Skep s={hs * 1.2} /></g>
        {beeCloud(t, 120 * hs, -40 * hs, 130 * hs, 5, hs * 1.3)}
        <text x={0} y={-195 * hs} fontSize={52 * hs} fontFamily="CapFont" textAnchor="middle" fill="#c86a8a" stroke={INK} strokeWidth={0}>GRANDMA</text></g>}
      <Title text="HOW?!" k={pop(t, W(169))} o={hold(t, W(169), W(173))} size={130} color="#ffffff" y={420} />
    </>; },
};

const SHOTS = [SHOT_HOOK, SHOT_YARD, SHOT_CRACKS, SHOT_CAPT, SHOT_MAP, SHOT_RISE, SHOT_POV, SHOT_HOT, SHOT_REPLAY, SHOT_BEES, SHOT_FLEE, SHOT_END];
const CUTS = SHOTS.slice(1).map((s) => s.a);

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; sp: Sprites; shot: Shot; t: number; f: number; w: number; h: number }> = ({ T, sp, shot, t, f, w, h }) => {
  const { pos, tgt, fov } = shot.cam ? shot.cam(t) : camAt(shot.keys, t); const P = mkProj(pos, tgt, fov, w, h);
  const acts = shot.acts(t, f); const S = world(t); const sd = sunDir(t); const k = sunK(t), hot = hotK(t);
  const drawn = acts.filter((A) => P.depth(headW(A)) > 0.3).map((A) => ({ A, d: P.depth(A.at) + (A.z ?? 0) })).sort((x, y) => y.d - x.d);
  const sunCol = new THREE.Color("#fff2dc").lerp(new THREE.Color("#ff9a50"), k).lerp(new THREE.Color("#fff6d8"), hot);
  const fogCol = new THREE.Color("#cfe2f4").lerp(new THREE.Color("#f0b49a"), k).lerp(new THREE.Color("#f4ead0"), hot * 0.6);
  const bz = shot.bees?.(t);
  return <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.0 + 0.12 * hot - 0.05 * k }} camera={{ fov: 40, near: 0.05, far: 1200 }}>
      <Sky k={k} hot={hot} sun={sd} />
      <fog attach="fog" args={[`#${fogCol.getHexString()}`, 60, 330]} />
      <EnvSet hdr={T.hdr} k={0.6} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      <hemisphereLight args={[k > 0.5 ? "#f0c8c0" : "#e4f0ff", "#6a7a40", 0.85 - 0.25 * k]} />
      <directionalLight position={[sd.x * 80, sd.y * 80, sd.z * 80 - 15]} intensity={2.7 - 0.6 * k + 0.6 * hot} color={`#${sunCol.getHexString()}`} castShadow shadow-mapSize={[4096, 4096]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={220} shadow-bias={-0.0004} target-position={[0, 0, -15]} />
      <directionalLight position={[-20, 25, 60]} intensity={0.7} color="#dfe8ff" />
      <World T={T} sp={sp} cam={pos} t={t} {...S} />
      {bz && <Bees t={t} k={bz.k} out={bz.out} from={bz.from} to={bz.to} sp={sp} camQ={P.q} />}
      {drawn.map(({ A }, i) => { const kk = (A.h ?? 1.6) / 1.6; return A.at.y > 0.5 && Math.abs(A.at.y - WALK_Y) > 0.1 ? null : <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.02, A.at.z]} scale={[0.4 * kk, 0.28 * kk, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.3} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.8} intensity={1.2} distanceFalloff={0.6} />
        <Bloom intensity={0.45 + 0.35 * hot} luminanceThreshold={0.85} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={0.0} contrast={0.1} />
        <HueSaturation saturation={0.16} />
        <DepthOfField target={shot.dof(t)} worldFocusRange={shot.range ?? 2} bokehScale={shot.range && shot.range > 10 ? 1.2 : 3.0} />
        <Noise opacity={0.02} />
        <Vignette eskil={false} offset={0.25} darkness={0.42} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      {shot.under?.(t, P, f, acts)}
      {drawn.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} />)}
      {shot.over?.(t, P, f, acts)}
    </svg>
  </div>;
};

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}><div style={{ fontFamily: "CapFont", fontSize: 96, color: "#fff", WebkitTextStroke: "12px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/^["]+|[.,…?!"]+$/g, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep12: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures12(); const SP = useSprites();
  const XF = 0.3;
  const vis = SHOTS.filter((g) => t >= g.a - XF && t < g.b + XF);
  const S = (a: number, src: string, vol: number, d = 60) => <Sequence key={`${src}${a}`} from={Math.max(0, Math.round(a * FPS))} durationInFrames={d}><Audio src={staticFile(`ep12/${src}.wav`)} volume={vol} /></Sequence>;
  return <AbsoluteFill style={{ background: "#1a1410" }}>
    {T && SP && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}><View T={T} sp={SP} shot={g} t={t} f={f} w={1080} h={1920} /></AbsoluteFill>)}
    <Caption t={t} />
    <Audio src={staticFile("ep12/voice.wav")} />
    <Audio src={staticFile("ep12/bed.wav")} volume={0.9} />
    {CUTS.map((c) => S(c - 0.12, "sfx_whoosh", 0.1, 40))}
    {S(W(11), "sfx_horn", 0.18, 150)}{S(W(95), "sfx_clank", 0.2, 80)}{S(W(113), "sfx_stick", 0.2, 60)}{S(W(124), "sfx_slide", 0.2, 90)}
    {S(W(131), "sfx_buzz", 0.22, Math.round((T_FLEE + 3.5 - W(131)) * FPS))}{S(W(109), "sfx_sizzle", 0.1, 150)}{S(W(55), "sfx_ding", 0.14, 60)}
  </AbsoluteFill>;
};
