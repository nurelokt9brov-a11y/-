// Ep13 «He Built a Lighthouse That Pulls Ships IN» — skill shorts-game-look: big 3D sea world, game cameras (drone, chase cam,
// spyglass POV, button prompt, replay angle, underwater reveal, counters), drawn people (remarks 45/75), perfect loop (last framing = first).
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { RGBELoader } from "three/examples/jsm/loaders/RGBELoader.js";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast, HueSaturation } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK } from "../ep7/Draw2D";
import { EnvSet, Tex, V } from "../ep9/Sets9";
import { Net, FlipRock, Spray, FLIP_I, REEF, Sea, Sky13, Lighthouse, Beam, Ship, ShipPose, Island, Reef, Coast, Stairs, stairPos, leverWorld, useCrew, Crew, CrewOnDeck, waveH, LAMP, NET_C, LH_A, LH_B, STAIR_O, STAIR_STEP, PIRATE_B } from "./Sets13";
import WJ from "../../public/ep13/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
export const EP13_FRAMES = Math.round(((WJ as any).dur + 0.7) * FPS);
const END = EP13_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][]) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 : 0;

const FILES = ["castle_wall_slates", "rough_wood", "dark_wooden_planks", "plastered_wall_04", "red_brick_03", "concrete_floor_02", "wood_floor"];
const useTextures13 = () => {
  const [tex, setTex] = React.useState<Tex | null>(null); const [h] = React.useState(() => delayRender("textures13"));
  React.useEffect(() => { const L = new THREE.TextureLoader(); const out: Tex = {}; const jobs: Promise<unknown>[] = [];
    for (const n of FILES) for (const m of ["diff", "nor_gl", "rough"]) jobs.push(L.loadAsync(staticFile(`ep9/tex/${n}_${m}.jpg`)).then((t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (m === "diff") t.colorSpace = THREE.SRGBColorSpace; out[`${n}_${m}`] = t; }).catch(() => undefined));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep9/tex/night.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdr = t; }));
    jobs.push(new RGBELoader().loadAsync(staticFile("ep10/tex/day.hdr")).then((t) => { t.mapping = THREE.EquirectangularReflectionMapping; out.hdrDay = t; }));
    Promise.all(jobs).then(() => { setTex(out); continueRender(h); }).catch((e) => { console.error(e); continueRender(h); }); }, [h]);
  return tex;
};

// ---------------- cast (original) ----------------
const KEEPER: Look = { coat: "#2f5f9a", shade: "#264e80", deco: "btns", trim: "#f2c230", hat: "souwester", hatCol: "#f5c431" };
const KEEPER_CAPT: Look = { ...KEEPER, hat: "tricorn", hatCol: "#1d1c22" };
const PCAPT: Look = { coat: "#7a2030", shade: "#621a28", deco: "btns", trim: "#d8a830", hat: "tricorn", hatCol: "#1d1c22", stache: true };
const FISH1: Look = { coat: "#4a7a5a", shade: "#3c6649", deco: "btns", trim: "#e8e1d0", hat: "cap", hatCol: "#2a3a4a" };
const FISH2: Look = { coat: "#b8703a", shade: "#9c5e30", deco: "none", hat: "hair", hatCol: "#4a3020", stache: true };
const LADY: Look = { coat: "#c86a8a", shade: "#ac5674", deco: "btns", trim: "#fff0c8", hat: "hair", hatCol: "#7a4220" };
const WET: Look[] = [{ coat: "#3a3a48", shade: "#2c2c38", deco: "btns", trim: "#d8a830", hat: "bandana", hatCol: "#c8323c" }, PIRATE_B, { coat: "#6a3a28", shade: "#563020", deco: "none", hat: "bandana", hatCol: "#1d1c22" }, PCAPT];

// ---------------- actors (drawn, projected into the 3D camera) ----------------
type Act = { lk: Look; at: V3; h?: number; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wR?: V3; wRk?: number; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number; z?: number; drip?: boolean };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number; q: THREE.Quaternion };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 2000); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, q: cam.quaternion.clone(), depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
};
const headW = (A: Act) => A.at.clone().add(V(0, (676 * (A.h ?? 1.6)) / 786, 0));
const place = (A: Act, P: Proj) => { const [fx, fy] = P.scr(A.at); return { fx, fy, s: ((A.h ?? 1.6) * P.ppm(A.at)) / 786 }; };
const ActorSvg: React.FC<{ A: Act; P: Proj; t: number }> = ({ A, P, t }) => {
  const { fx, fy, s } = place(A, P); const sg = A.flip ? -1 : 1;
  const arms = A.arms ?? "down"; const b = A.armsB ? HANDS[arms].map((v, i) => v + (HANDS[A.armsB!][i] - v) * (A.am ?? 0)) : HANDS[arms];
  let handR: number[] | undefined;
  if (A.wR && (A.wRk ?? 1) > 0) { const [hx, hy] = P.scr(A.wR); let dx = 211 + (sg * (hx - fx)) / s, dy = (hy - fy) / s + 866; const ex = dx - 128, ey = dy - 330, L = Math.hypot(ex, ey); if (L > 380) { dx = 128 + (ex / L) * 380; dy = 330 + (ey / L) * 380; }
    const k = A.wRk ?? 1; handR = [b[0] + (dx - b[0]) * k, b[1] + (dy - b[1]) * k, -30 - 20 * k]; }
  return <g style={{ filter: `brightness(${A.bri ?? 1})` }} opacity={A.op ?? 1}>
    <ellipse cx={fx} cy={fy + 4 * s} rx={120 * s} ry={26 * s} fill="#000" opacity={0.32} />
    <Char lk={A.lk} vol emo={A.emo} arms={arms} armsB={A.armsB} am={A.am} x={fx} y={fy} s={s} walk={A.walk} lean={A.lean} tilt={A.tilt} talk={A.talk} blink={A.blink} flip={A.flip} handR={handR} prop={A.prop} propL={A.propL} />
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

// ---------------- drawn effects / game HUD ----------------
const Title: React.FC<{ text: string; k: number; o?: number; x?: number; y?: number; size?: number; color?: string; rot?: number }> = ({ text, k, o = 1, x = 540, y = 330, size = 150, color = "#ffe9b0", rot = 0 }) => k <= 0 || o <= 0 ? null : <text x={x} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`rotate(${rot} ${x} ${y}) translate(${x},${y}) scale(${k}) translate(${-x},${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b0: number) => { const b = Math.max(b0, a + 0.45); return ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]); };
const roll = (t: number, a: number, from: number, to: number, d = 0.6) => from + (to - from) * ip(t, [a, a + d], [0, 1], Easing.out(Easing.cubic));
const Tag: React.FC<{ x: number; y: number; label: string; k: number; col?: string; t: number; ring?: number }> = ({ x, y, label, k, col = "#ffd34a", t, ring = 70 }) => k <= 0 ? null : <g transform={`translate(${x},${y})`} opacity={Math.min(1, k * 2)}>
  <ellipse rx={ring * k * (1 + 0.08 * Math.sin(t * 6))} ry={ring * 0.42 * k} fill="none" stroke={col} strokeWidth={6} style={{ filter: `drop-shadow(0 0 8px ${col})` }} />
  <path d="M0 -40 L0 -120" stroke={col} strokeWidth={5} /><g transform={`translate(0,-150) scale(${k})`}><rect x={-label.length * 20 - 26} y={-38} width={label.length * 40 + 52} height={72} rx={16} fill="#17131c" stroke={col} strokeWidth={5} /><text y={18} fontSize={48} fontFamily="CapFont" textAnchor="middle" fill={col}>{label}</text></g></g>;
const Splash: React.FC<{ x: number; y: number; s: number; k: number }> = ({ x, y, s, k }) => k <= 0 || k >= 1 ? null : <g transform={`translate(${x},${y}) scale(${s})`} opacity={1 - k}>
  {Array.from({ length: 16 }, (_, i) => { const a = -Math.PI * (0.1 + 0.8 * (i / 15)); const d = 60 + 260 * k * (0.6 + ((i * 37) % 10) / 25); const g = 300 * k * k; return <circle key={i} cx={Math.cos(a) * d} cy={Math.sin(a) * d + g} r={(16 + (i % 4) * 6) * (1 - k * 0.5)} fill="#e8f6ff" stroke={INK} strokeWidth={4} />; })}
  <ellipse cx={0} cy={0} rx={150 + 200 * k} ry={40 + 40 * k} fill="#ffffff" opacity={0.7} /></g>;
const Spyglass: React.FC = () => <g transform="rotate(-20)"><rect x={-10} y={-150} width={34} height={150} rx={6} fill="#c89a40" stroke={INK} strokeWidth={6} /><rect x={-14} y={-200} width={42} height={60} rx={6} fill="#a87a28" stroke={INK} strokeWidth={6} /></g>;
const Replay: React.FC<{ t: number }> = ({ t }) => <g transform="translate(70,150)"><rect width={300} height={84} rx={14} fill="#c8323c" stroke={INK} strokeWidth={6} /><circle cx={46} cy={42} r={16} fill="#fff" opacity={Math.sin(t * 10) > 0 ? 1 : 0.3} /><text x={180} y={62} fontSize={56} fontFamily="CapFont" textAnchor="middle" fill="#fff">REPLAY</text></g>;
const Counter: React.FC<{ label: string; n: number; k: number; icon?: string }> = ({ label, n, k, icon = "⛵" }) => k <= 0 ? null : <g transform={`translate(540,250) scale(${k})`}><rect x={-300} y={-80} width={600} height={140} rx={28} fill="#17131c" opacity={0.85} stroke="#ffd34a" strokeWidth={7} />
  <text x={-250} y={22} fontSize={84} fontFamily="CapFont" fill="#ffd34a">{icon}</text><text x={40} y={28} fontSize={86} fontFamily="CapFont" textAnchor="middle" fill="#fff">{label} {Math.round(n)}</text></g>;

type Mode = "out" | "dusk" | "in";
type Shot = { a: number; b: number; keys?: Key[]; cam?: (t: number) => CamS; mode?: Mode; tw?: (t: number) => number; acts: (t: number, f: number) => Act[]; over?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; dof: (t: number) => V3; range?: number; shake?: number; crewBri?: number };

// ======================= WORLD STATE OVER TIME =======================
const T_PIR = W(54), T_PULL = W(87), T_GREEN = W(91), T_SPIN = W(94), T_RISE = W(146);
const dawnK = (t: number) => ip(t, [T_RISE - 0.3, T_RISE + 2.2], [0, 1]) * (1 - ip(t, [W(172) - 0.2, W(176)], [0, 1]));
const whirlK = (t: number) => t < W(16) + 0.4 ? 1 : t < 32 ? 0 : t < T_RISE ? ip(t, [T_SPIN, T_SPIN + 1.0], [0, 1]) : t < W(172) ? ip(t, [T_RISE, T_RISE + 1.8], [1, 0.12]) : ip(t, [W(172), END], [0.12, 1]);
const greenK = (t: number) => t < W(16) + 0.4 ? 1 : t < 18 ? ip(t, [W(33) - 0.2, W(33) + 0.2], [0, 1]) : t < 31 ? 0 : ip(t, [T_GREEN - 0.2, T_GREEN + 0.2], [0, 1]);

// ---- ships ----
const FORM: [number, number][] = [[-34, -124], [-6, -112], [8, -114], [-20, -118], [-10, -134], [-24, -138], [22, -120], [2, -140], [-38, -150], [30, -146], [16, -142], [-6, -160]];
const SLOT: [number, number, number][] = [[-26, -44, 0.5], [-3, -42, 0.05], [9, -41, -0.55], [-15, -47, 0.9], [-10, -52, -0.45], [-19, -54, 0.35], [22, -45, -0.6], [2, -56, 0.1], [-31, -59, 0.7], [28, -57, -0.8], [14, -59, -0.2], [-5, -65, 0.25]];
const CAP: [number, number][] = [[42.5, 46], [W(96) - 0.9, W(108)], [W(109) - 2.6, W(117)], [38.0, W(123)], [38.2, W(123)], [38.4, W(123) + 0.06], [42.8, 46.5], [43, 47], [43.5, 47.5], [44, 48], [44.5, 48.5], [45, 49]];
const floatPose = (x: number, z: number, yaw: number, t: number, wh: number, extraP = 0, extraR = 0): ShipPose => {
  const fx = Math.sin(yaw), fz = Math.cos(yaw); const hf = waveH(x + fx * 5, z + fz * 5, t, wh), hb = waveH(x - fx * 5, z - fz * 5, t, wh), hl = waveH(x + fz * 2, z - fx * 2, t, wh), hr = waveH(x - fz * 2, z + fx * 2, t, wh);
  return { pos: V(x, (hf + hb + hl + hr) / 4 - 0.15, z), yaw, pitch: -Math.atan((hf - hb) / 10) + extraP, roll: Math.atan((hl - hr) / 4) * 0.8 + extraR, flap: 0 }; };
const kick = (dt: number, a: number) => dt < 0 ? 0 : a * Math.exp(-dt * 2.4) * Math.sin(dt * 9);
type ShipState = { pose: ShipPose; stage: "form" | "slide" | "parked" };
const shipAt = (i: number, t: number): ShipState => {
  const wh = whirlK(t); const [fx, fz] = FORM[i]; const [sx, sz, syaw] = SLOT[i]; const [ts, ta] = CAP[i];
  if (t < W(16) + 0.4 || t >= ta) { const dt = t < W(16) + 0.4 ? 9 : t - ta; return { pose: floatPose(sx, sz, syaw, t, wh * 0.6, kick(dt, -0.22), kick(dt - 0.05, 0.16)), stage: "parked" }; }
  const zf = (tt: number) => fz + 3.2 * Math.max(0, tt - T_PIR) - 1.2 * Math.max(0, tt - T_GREEN);
  if (t < ts) return { pose: floatPose(fx, zf(t), 0, t, wh), stage: "form" };
  const u = (t - ts) / (ta - ts); const e = u * u * (1.6 - 0.6 * u);
  const p0 = V(fx, 0, zf(ts)), p1 = V(sx, 0, sz); const d = p1.clone().sub(p0); const side = V(d.z, 0, -d.x).normalize().multiplyScalar(Math.sin(Math.PI * e) * 7 * (i % 2 ? 1 : -1));
  const p = p0.clone().lerp(p1, e).add(side);
  const turn = i === 2 ? -1.2 * Math.sin(Math.PI * Math.min(1, u * 1.3)) : 0;
  const yaw = syaw * e + 0.7 * Math.sin(Math.PI * e) * (i % 2 ? 1 : -1) + turn;
  return { pose: floatPose(p.x, p.z, yaw, t, wh, 0, -0.12 * Math.sin(Math.PI * e)), stage: "slide" };
};
// the "next" ship (hook + ending): being pulled in tonight
const ship13 = (u: number, t: number): ShipPose => floatPose(-11 + 0.4 * Math.sin(u * 0.6), -84 + 3.4 * u, 0.12 * Math.sin(u * 0.9) + 0.05, t, 1, 0, 0.06 * Math.sin(u * 1.6));
const shipLocal = (s: ShipPose, v: V3) => v.clone().applyEuler(new THREE.Euler(s.pitch, s.yaw, s.roll, "YXZ")).add(s.pos);

const netLift = (t: number) => t < W(16) + 0.4 ? 0 : ip(t, [W(135) - 0.2, W(138) + 0.5, W(143), W(146)], [0, 1.0, 1.0, 0.88]) * (1 - ip(t, [W(172), END - 0.3], [0, 1]));
const flipK = (t: number) => t < 30 ? 0 : ip(t, [W(131) + 0.1, W(133) + 0.4], [0, 1], Easing.inOut(Easing.cubic)) * (1 - ip(t, [W(172), END - 0.3], [0, 1]));
const NET_Z0 = -47;
const ROCK_P = V(REEF[FLIP_I][0], 0.8, REEF[FLIP_I][2]);
// ---- his beam ----
const beamDir = (t: number) => { const g = greenK(t); const a = t * 1.3; const rot = V(Math.cos(a), -0.05, Math.sin(a));
  let tgt: V3; if (t < W(16) + 0.4 || t > W(172)) { const s = ship13(t < 10 ? t : t - END, t).pos; tgt = s.clone().sub(LAMP).normalize(); } else tgt = V(Math.sin(0.12 * Math.sin(t * 0.7)) - 0.05, -0.09, -1).normalize();
  return rot.lerp(tgt, g).normalize(); };
const beamCol = (t: number) => `#${new THREE.Color("#fff2cc").lerp(new THREE.Color("#33ff66"), greenK(t)).getHexString()}`;

// ======================= SHOTS =======================
const K_GAL = V(-1.65, 16, 0.1);                         // keeper on the gallery (west side)
const C0: Key = [0, [-0.9, 17.3, 3.6], [-8, 12.5, -40], 44]; // first framing = last framing (loop)
const keeperGal = (t: number, f: number, e: [number, Emo][], o: Partial<Act> = {}): Act => ({ lk: KEEPER, at: K_GAL, h: 1.6, emo: emoAt(t, e), arms: "point", lean: Math.sin(t * 1.5) * 2, blink: blinkAt(f, 1), bri: 0.8, ...o });

// S1 · 0 → W(16) · hook: keeper on the gallery, green beam drags a pirate ship toward the rocks
const SHOT_HOOK: Shot = {
  a: 0, b: W(16),
  keys: [C0, [1.8, [-1.1, 17.5, 3.2], [-8, 12, -40], 42], [3.3, [-6, 11, -46], [-11, 2, -74], 46], [W(16) + 0.3, [-19, 7, -78], [-11, 2.5, -68], 44]],
  acts: (t, f) => t < 2.6 ? [keeperGal(t, f, [[0, "smug"], [1.0, "greedy"], [2.0, "smug"]], { talk: 0 })] : [],
  dof: (t) => t < 1.8 ? K_GAL.clone().add(V(0, 1.2, 0)) : ship13(t, t).pos, range: 0,
  over: (t) => <Title text="PULLS SHIPS IN" k={pop(t, W(5))} o={hold(t, W(5), W(16))} size={110} color="#7dff9a" y={430} />,
};
// S2 · W(16) → W(40) · coast drone: other lighthouses warn (white), his turns green and whispers "closer"
const LH_A_POS = LH_A.clone().add(V(0, 1.8, 0)), LAMP_A = LH_A_POS.clone().add(V(0, LAMP.y * 0.8, 0));
const SHOT_COAST: Shot = {
  a: W(16), b: W(40),
  keys: [[W(16) - 0.3, [-62, 18, -36], [-95, 11, -70], 50], [W(25) + 0.4, [-66, 15, -40], [-93, 10, -68], 46], [W(28) + 0.1, [-52, 15, -24], [-12, 12, -4], 46], [W(40) + 0.3, [-18, 18.6, -9], [0, 16.5, 0], 40]],
  acts: () => [], dof: (t) => t < W(28) ? LAMP_A : LAMP, range: 0,
  over: (t, P) => { const [ax, ay] = P.scr(LAMP_A); const [hx, hy] = P.scr(LAMP);
    return <>{t < W(28) + 0.2 && <Tag x={ax} y={ay} label="⚠ DANGER" k={pop(t, W(25))} col="#ff5a4a" t={t} ring={50} />}
      {t < W(28) + 0.2 && <Title text="TURN BACK" k={pop(t, W(26))} o={hold(t, W(26), W(28) + 0.2)} size={96} color="#ffffff" y={1560} />}
      {t > W(30) && <Tag x={hx} y={hy} label="HIS" k={pop(t, W(30))} col="#7dff9a" t={t} ring={50} />}
      <text x={540} y={560} fontSize={130} fontFamily="CapFont" fontStyle="italic" textAnchor="middle" fill="#7dff9a" stroke={INK} strokeWidth={14} paintOrder="stroke" opacity={hold(t, W(39) - 0.05, W(40) + 0.3) * (0.75 + 0.25 * Math.sin(t * 9))} letterSpacing={18}>closer…</text></>; },
};
// S3 · W(40) → W(54) · harbor at dusk: people laugh at his lighthouse
const V1 = V(60.42, 1.5, 33.9), V2 = V(59.2, 1.5, 32.75), V3p = V(60.58, 1.5, 32.6);
const SHOT_HARBOR: Shot = {
  a: W(40), b: W(54), mode: "dusk",
  keys: [[W(40) - 0.3, [64.6, 2.9, 35.4], [10, 4.5, 7], 42], [W(54) + 0.3, [65.2, 3.0, 35.7], [10, 4.5, 7], 39]],
  acts: (t, f) => [
    { lk: FISH1, at: V1, h: 1.65, emo: emoAt(t, [[0, "laugh"], [W(47), "smug"], [W(52), "laugh"]]), arms: "point", tilt: Math.sin(t * 14) * 4, lean: Math.sin(t * 7) * 3, blink: blinkAt(f, 2), talk: talkAt(t, [[W(47), W(52)]]) },
    { lk: FISH2, at: V2, h: 1.6, emo: emoAt(t, [[0, "happy"], [W(44), "laugh"]]), arms: "clasp", tilt: Math.sin(t * 12 + 1) * 5, blink: blinkAt(f, 3) },
    { lk: LADY, at: V3p, h: 1.5, emo: emoAt(t, [[0, "laugh"], [W(52), "smug"], [W(53), "laugh"]]), arms: "face", tilt: -Math.sin(t * 13) * 4, blink: blinkAt(f, 4) }],
  dof: () => V1.clone().add(V(0, 1, 0)), range: 3,
  over: (t) => <><Title text="HA HA HA" k={pop(t, W(44))} o={hold(t, W(44), W(47))} size={110} color="#ffffff" y={430} rot={-6} />
    <Title text="GENIUS." k={pop(t, W(52))} o={hold(t, W(52), W(54) + 0.3)} size={130} color="#ffe27a" y={430} rot={4} /></>,
};
// S4 · W(54) → W(64) · drone over 12 pirate ships (counter)
const SHOT_FLEET: Shot = {
  a: W(54), b: W(64),
  keys: [[W(54) - 0.3, [-60, 28, -196], [-4, 0, -124], 46], [W(60) + 0.4, [-34, 22, -170], [-4, 0, -120], 44], [W(64) + 0.3, [-18, 9, -112], [-6, 3, -96], 48]],
  acts: () => [], dof: () => V(-4, 2, -118), range: 0,
  over: (t) => <><Counter label="SHIPS:" n={roll(t, W(60), 0, 12)} k={pop(t, W(60))} icon="☠" />
    <Title text="BLACK SAILS" k={pop(t, W(62))} o={hold(t, W(62), W(64))} size={96} color="#ffffff" y={1560} /></>,
};
// S5 · W(64) → W(70) · on the lead ship: captain, cannons loaded
const capt = (t: number) => shipLocal(shipAt(1, t).pose, V(0.7, 1.25, 4.4));
const SHOT_CANNON: Shot = {
  a: W(64), b: W(69) - 0.1,
  cam: (t) => { const s = shipAt(1, t).pose; const k = ip(t, [W(64), W(69)], [0, 1]); return { pos: shipLocal(s, V(3.0 - 0.4 * k, 4.3 + 0.2 * k, 8.8 - 0.4 * k)), tgt: shipLocal(s, V(0.6, 2.1, 4.2)), fov: 46 }; },
  acts: (t, f) => [{ lk: PCAPT, at: capt(t), h: 1.65, emo: emoAt(t, [[0, "greedy"], [W(66), "laugh"], [W(68), "angry"]]), arms: "hold", prop: <Spyglass />, lean: Math.sin(t * 2) * 3, blink: blinkAt(f, 5), talk: talkAt(t, [[W(66) - 0.1, W(68)]]) }],
  dof: (t) => capt(t).add(V(0, 1.2, 0)), range: 2.5,
  over: (t, P) => { const c = shipLocal(shipAt(1, t).pose, V(2.3, 0.85, 3.5)); const [x, y] = P.scr(c); return <Tag x={x} y={y} label="LOADED" k={pop(t, W(65))} col="#ff8a3a" t={t} ring={60} />; },
};
// S6 · W(69) → W(74) · spyglass POV to the tiny island
const SHOT_SPY: Shot = {
  a: W(69) - 0.1, b: W(74),
  cam: (t) => { const s = shipAt(1, t).pose; return { pos: shipLocal(s, V(1.1, 3.7, 6.6)), tgt: V(0, 9 + Math.sin(t * 2) * 0.6, 0), fov: ip(t, [W(69), W(72)], [14, 7]) }; },
  acts: () => [], dof: () => LAMP, range: 0,
  over: (t) => <><path d="M0 0 H1080 V1920 H0 Z M540 640 m-430 0 a430 430 0 1 0 860 0 a430 430 0 1 0 -860 0 Z" fill="#05070c" fillRule="evenodd" />
    <circle cx={540} cy={640} r={430} fill="none" stroke="#c89a40" strokeWidth={26} /><path d="M540 260 V1020 M160 640 H920" stroke="#ffffff" strokeWidth={3} opacity={0.5} />
    <Title text="TINY ISLAND" k={pop(t, W(72))} o={hold(t, W(72), W(74) + 0.3)} size={100} color="#ffffff" y={1250} /></>,
};
// S7 · W(74) → W(77) · he doesn't run
const SHOT_CALM: Shot = {
  a: W(74), b: W(77) - 0.05,
  keys: [[W(74) - 0.3, [-4.1, 17.3, 2.6], [-0.8, 16.85, -1.0], 42], [W(77), [-3.8, 17.25, 2.3], [-0.8, 16.85, -1.0], 39]],
  acts: (t, f) => [keeperGal(t, f, [[0, "smug"], [W(75) + 0.2, "happy"]], { arms: "hip", lk: KEEPER })],
  dof: () => K_GAL.clone().add(V(0, 1.2, 0)), range: 2,
};
// S8 · W(77) → W(81) · climbs 200 steps (spiral stairs, counter)
const climbI = (t: number) => ip(t, [W(77) - 0.2, W(81) + 0.3], [4, 62], Easing.linear);
const SHOT_STAIRS: Shot = {
  a: W(77) - 0.05, b: W(81), mode: "in",
  cam: (t) => { const i = climbI(t); const a = i * STAIR_STEP - 0.75; const p = stairPos(i); return { pos: V(STAIR_O.x + Math.cos(a) * 0.95, p.y + 1.6, STAIR_O.z + Math.sin(a) * 0.95), tgt: p.clone().add(V(0, 0.9, 0)), fov: 64 }; },
  acts: (t, f) => [{ lk: KEEPER, at: stairPos(climbI(t)), h: 1.6, emo: emoAt(t, [[0, "angry"], [W(79), "nervous"], [W(80), "angry"]]), arms: "fists", walk: t * 11, lean: 8, blink: blinkAt(f, 1) }],
  dof: (t) => stairPos(climbI(t)).add(V(0, 1, 0)), range: 2,
  over: (t) => <Counter label="STEPS:" n={ip(t, [W(77), W(79) + 0.2], [0, 200], Easing.out(Easing.quad))} k={pop(t, W(77))} icon="🪜" />,
};
// S9 · W(81) → W(88) · grabs the rusty lever and pulls (button prompt)
const LEVER_K = (t: number) => ip(t, [T_PULL - 0.08, T_PULL + 0.3], [0, 1], Easing.in(Easing.quad));
const K_LEV = V(1.62, 16, 0.42);
const SHOT_LEVER: Shot = {
  a: W(81), b: W(88), shake: 1,
  keys: [[W(81) - 0.3, [4.6, 17.7, 2.6], [1.2, 16.9, -0.3], 40], [W(87), [4.2, 17.5, 2.2], [1.2, 16.9, -0.3], 36], [W(88) + 0.3, [4.4, 17.4, 2.0], [1.0, 16.9, -0.4], 38]],
  acts: (t, f) => [{ lk: KEEPER, at: K_LEV, h: 1.6, emo: emoAt(t, [[0, "smug"], [W(84), "greedy"], [T_PULL - 0.1, "angry"], [T_PULL + 0.35, "happy"]]), arms: "hold", wR: leverWorld(LEVER_K(t)).add(V(0, 0.02, 0)), wRk: ip(t, [W(82), W(82) + 0.3], [0, 1]), lean: -6 * LEVER_K(t), tilt: -5 * LEVER_K(t), blink: blinkAt(f, 1), bri: 0.82 }],
  dof: () => K_LEV.clone().add(V(0, 1.1, 0)), range: 2.5,
  over: (t, P) => { const [lx, ly] = P.scr(leverWorld(0)); const k = pop(t, W(84)) * (1 - ip(t, [T_PULL, T_PULL + 0.2], [0, 1]));
    return <>{k > 0 && <g transform={`translate(${lx - 60},${ly - 260}) scale(${k * (1 + 0.06 * Math.sin(t * 12))})`}><rect x={-62} y={-62} width={124} height={124} rx={24} fill="#f2efe8" stroke={INK} strokeWidth={8} /><text y={30} fontSize={90} fontFamily="CapFont" textAnchor="middle" fill={INK}>E</text>
      <text x={90} y={24} fontSize={70} fontFamily="CapFont" fill="#fff" stroke={INK} strokeWidth={10} paintOrder="stroke">PULL</text></g>}
      <Title text="CLUNK!" k={pop(t, T_PULL + 0.15)} o={hold(t, T_PULL + 0.15, W(88) + 0.3)} size={120} color="#ffd34a" y={420} rot={-5} /></>; },
};
// S10 · W(88) → W(96) · light turns green, the sea starts spinning
const SHOT_GREEN: Shot = {
  a: W(88), b: W(96),
  keys: [[W(88) - 0.3, [7, 27, 15], [-2, 4, -60], 50], [W(92), [5, 23, 8], [-2, 3, -55], 50], [W(96) + 0.3, [8, 30, -6], [-3, 0, -55], 50]],
  acts: () => [], dof: () => V(-2, 2, -60), range: 0,
  over: (t) => <><Title text="GREEN" k={pop(t, T_GREEN)} o={hold(t, T_GREEN, W(93))} size={150} color="#7dff9a" y={430} />
    <Title text="SPINNING" k={pop(t, W(95))} o={hold(t, W(95), W(96) + 0.3)} size={120} color="#ffffff" y={430} rot={Math.sin(t * 6) * 8} /></>,
};
// S11 · W(96) → W(108) · chase cam: the first ship slides like it's on ice
const SHOT_SLIDE: Shot = {
  a: W(96), b: W(108) - 0.05, crewBri: 0.9,
  cam: (t) => { const s = shipAt(1, Math.min(t, W(108) - 0.05)).pose; return { pos: s.pos.clone().add(V(14, 11, -22)), tgt: s.pos.clone().add(V(0, 2.5, 4)), fov: 50 }; },
  acts: () => [], dof: (t) => shipAt(1, t).pose.pos.clone().add(V(0, 2, 0)), range: 6,
  over: (t) => <Title text="LIKE ICE!" k={pop(t, W(104))} o={hold(t, W(104), W(108) + 0.2)} size={120} color="#bfe8ff" y={430} rot={-4} />,
};
// S12 · W(108) → W(118) · CRUNCH · second ship tries to turn · CRUNCH
const bowW = (i: number, t: number) => shipLocal(shipAt(i, t).pose, V(0, 1.2, 8.2));
const SHOT_CRUNCH: Shot = {
  a: W(108) - 0.05, b: W(118), shake: 1, crewBri: 0.9,
  keys: [[W(108) - 0.05, [6, 6, -19], [-3, 2.4, -38], 46], [W(109), [7, 6.2, -19.5], [0, 2.4, -38], 46], [W(115), [10, 6.4, -20], [8, 2.6, -40], 44], [W(118) + 0.3, [11, 6.6, -20.5], [8, 2.2, -39], 42]],
  acts: (t, f) => { const s = shipAt(2, t).pose; return [{ lk: PIRATE_B, at: shipLocal(s, V(0, 3.36, -5.4)), h: 1.6, emo: emoAt(t, [[0, "nervous"], [W(115), "shock"], [W(117) + 0.2, "sad"]]), arms: t < W(115) ? "fists" : "up", tilt: Math.sin(t * 10) * 10, lean: -10 * Math.sin(t * 3), blink: blinkAt(f, 6), bri: 0.85 }]; },
  dof: (t) => t < W(109) ? bowW(1, t) : bowW(2, t), range: 6,
  over: (t, P) => { const b1 = P.scr(bowW(1, W(108))), b2 = P.scr(bowW(2, W(117)));
    void b1; void b2; return <>
      <Title text="CRUNCH!" k={pop(t, W(108))} o={hold(t, W(108), W(109) + 0.3)} size={170} color="#ffffff" y={440} rot={-7} />
      <Title text="TOO LATE" k={pop(t, W(115))} o={hold(t, W(115), W(117))} size={110} color="#ffe27a" y={440} />
      <Title text="CRUNCH!" k={pop(t, W(117))} o={hold(t, W(117), W(118) + 0.3)} size={170} color="#ffffff" y={440} rot={6} /></>; },
};
// S13 · W(118) → W(127) · REPLAY (slow): ships 3, 4 and 5 crash into each other
const tw345 = (t: number) => W(123) + (t - W(123)) * 0.55;
const SHOT_REPLAY: Shot = {
  a: W(118), b: W(127), tw: tw345, shake: 1, crewBri: 0.9,
  keys: [[W(118) - 0.3, [-23, 6.5, -29], [-14, 2, -50], 44], [W(127) + 0.3, [-21, 5.5, -31], [-14, 2, -50], 40]],
  acts: () => [], dof: () => V(-14, 2, -50), range: 8,
  over: (t, P) => { const c = P.scr(V(-14, 1.5, -50));
    void c; return <><Replay t={t} />
      <Title text="3" k={pop(t, W(119))} o={hold(t, W(119), W(123))} size={150} color="#ffffff" x={300} y={440} />
      <Title text="4" k={pop(t, W(120))} o={hold(t, W(120), W(123))} size={150} color="#ffffff" x={540} y={440} />
      <Title text="5" k={pop(t, W(122))} o={hold(t, W(122), W(123))} size={150} color="#ffffff" x={780} y={440} />
      <Title text="CRUNCH ×3" k={pop(t, W(123))} o={hold(t, W(123), W(127) + 0.3)} size={140} color="#ffd34a" y={440} rot={-4} /></>; },
};
// S14 · W(127) → W(146) · but it gets weirder: a "rock" flips — it's hollow with a float inside; a giant net rises with the ships in it
const SHOT_WEIRD: Shot = {
  a: W(127), b: W(146), crewBri: 0.9,
  keys: [[W(127) - 0.3, [ROCK_P.x + 9, 5.5, ROCK_P.z + 10], [ROCK_P.x, 1.0, ROCK_P.z - 4], 46], [W(131), [ROCK_P.x + 7.5, 4.6, ROCK_P.z + 8.5], [ROCK_P.x, 1.2, ROCK_P.z - 2], 44], [W(134), [ROCK_P.x + 6.5, 4.4, ROCK_P.z + 7.5], [ROCK_P.x, 1.6, ROCK_P.z], 40],
    [W(135) + 0.2, [ROCK_P.x + 7, 6, ROCK_P.z + 8], [-2, 0.5, -40], 48], [W(139), [16, 15, -12], [-4, 0, -46], 50], [W(146) + 0.3, [20, 21, -19], [-4, 0, -48], 50]],
  acts: () => [], dof: (t) => t < W(135) ? ROCK_P : V(-3, 0, -45), range: 0,
  over: (t, P) => { const r = P.scr(ROCK_P.clone().add(V(0, 1.2, 0))), n = P.scr(V(0, 1.4, NET_Z0 + 26)), s1 = P.scr(shipLocal(shipAt(1, t).pose, V(0, 2.4, 0))), s2 = P.scr(shipLocal(shipAt(2, t).pose, V(0, 2.4, 0)));
    return <><Title text="BUT IT GETS" k={pop(t, W(127))} o={hold(t, W(127), W(131))} size={110} color="#ffffff" y={380} />
      <Title text="WEIRDER" k={pop(t, W(130))} o={hold(t, W(130), W(131) + 0.3)} size={150} color="#ff7ad0" y={540} rot={-4} />
      {t > W(133) && t < W(135) + 0.2 && <Tag x={r[0]} y={r[1]} label="NOT ROCKS" k={pop(t, W(133))} col="#ff7ad0" t={t} />}
      {t > W(137) && t < W(140) && <Tag x={n[0]} y={n[1]} label="GIANT NET" k={pop(t, W(137))} col="#ffd34a" t={t} ring={110} />}
      {t > W(143) && <><Tag x={s1[0]} y={s1[1]} label="HULL 100%" k={pop(t, W(143))} col="#7dff9a" t={t} /><Tag x={s2[0]} y={s2[1]} label="HULL 100%" k={pop(t, W(144))} col="#7dff9a" t={t} /></>}</>; },
};
// S15 · W(146) → W(155) · sunrise drone: he owns 12 pirate ships
const SHOT_RISE: Shot = {
  a: W(146), b: W(155),
  keys: [[W(146) - 0.3, [42, 30, 18], [-2, 2, -38], 48], [W(155) + 0.3, [34, 22, -74], [-4, 2, -40], 46]],
  acts: () => [], dof: () => V(-2, 2, -45), range: 0,
  over: (t) => <><Counter label="FLEET:" n={roll(t, W(150), 0, 12, 0.9)} k={pop(t, W(149))} icon="⛵" />
    <Title text="+ CANNONS" k={pop(t, W(154))} o={hold(t, W(154), W(155) + 0.3)} size={100} color="#ffd34a" y={1560} /></>,
};
// S16 · W(155) → W(161) · the pirates: wet, angry, alive — 0 hurt
const WETP = [V(-1.35, 2.87, -4.1), V(-0.45, 2.87, -4.35), V(0.45, 2.87, -4.3), V(1.35, 2.87, -4.05)];
const SHOT_WET: Shot = {
  a: W(155), b: W(161),
  keys: [[W(155) - 0.3, [0.3, 4.4, -10.4], [0, 3.6, -3.5], 48], [W(161) + 0.3, [-0.3, 4.3, -9.6], [0, 3.6, -3.5], 46]],
  acts: (t, f) => WETP.map((p, i) => ({ lk: WET[i], at: p, h: i === 3 ? 1.65 : 1.55, emo: emoAt(t + i * 0.3, [[0, (["sad", "angry", "nervous", "angry"] as Emo[])[i]], [W(158), (["happy", "smug", "happy", "sad"] as Emo[])[i]]]), arms: (["clasp", "fists", "down", "hip"] as Arms[])[i], drip: true, tilt: Math.sin(t * 3 + i) * 4, blink: blinkAt(f, 7 + i) })),
  dof: () => V(0, 3.8, -4.2), range: 3,
  over: (t) => <><Title text="0 HURT" k={pop(t, W(156))} o={hold(t, W(156), W(161) + 0.3)} size={150} color="#7dff9a" y={430} />
    <g transform={`translate(540,560) scale(${pop(t, W(157))})`}><circle r={60} fill="#3fcf6a" stroke={INK} strokeWidth={8} /><path d="M-28 2 L-8 22 L30 -20" stroke="#fff" strokeWidth={16} fill="none" strokeLinecap="round" /></g></>,
};
// S17 · W(161) → W(173) · he never wanted to sink ships — he wanted a fleet (keeper on the lead ship, takes the captain's hat)
const kOnShip = (t: number) => shipLocal(shipAt(1, t).pose, V(0, 1.25, 3.4));
const SHOT_FLEET2: Shot = {
  a: W(161), b: W(173) - 0.1,
  cam: (t) => { const s = shipAt(1, t).pose; const k = ip(t, [W(161), W(173)], [0, 1]); return { pos: shipLocal(s, V(1.6 - 0.4 * k, 2.6 + 0.2 * k, 7.8 - 0.6 * k)), tgt: shipLocal(s, V(0, 2.3, 3.4)), fov: 46 }; },
  acts: (t, f) => [{ lk: t < W(169) ? KEEPER : KEEPER_CAPT, at: kOnShip(t), h: 1.6, emo: emoAt(t, [[0, "smug"], [W(164), "happy"], [W(168), "greedy"], [W(171), "laugh"]]), arms: t < W(168) ? "hip" : t < W(169) + 0.3 ? "up" : "point", blink: blinkAt(f, 1), lean: Math.sin(t * 2) * 3, bri: 1 }],
  dof: (t) => kOnShip(t).add(V(0, 1.2, 0)), range: 2.5,
  over: (t, P) => { const hp = P.scr(kOnShip(t).add(V(0, 1.75, 0))); const k = ip(t, [W(169) - 0.4, W(169)], [0, 1]);
    return <>{t < W(169) && t > W(169) - 0.45 && <g transform={`translate(${hp[0]},${hp[1] - 260 * (1 - k)}) scale(0.9)`}><path d="M-110 30 C-70 0 -40 -60 0 -60 C40 -60 70 0 110 30 C60 18 -60 18 -110 30 Z" fill="#1d1c22" stroke={INK} strokeWidth={8} /></g>}
      <Title text="A FLEET." k={pop(t, W(171))} o={hold(t, W(171), W(173) + 0.3)} size={150} color="#ffd34a" y={430} /></>; },
};
// S18 · W(173) → END · tonight: night falls, back to the gallery — the light turns green again (= first frame)
const SHOT_NIGHT: Shot = {
  a: W(173) - 0.1, b: END + 0.5,
  keys: [[W(173) - 0.1, [-14, 24, 12], [-3, 14, -12], 50], [W(176), [-4, 19.5, 7], [-10, 11, -30], 50], [END, C0[1], C0[2], C0[3]]],
  acts: (t, f) => t > W(176) - 0.3 ? [keeperGal(t - END, f, [[-9, "smug"]])] : [],
  dof: () => K_GAL.clone().add(V(0, 1.2, 0)), range: 0,
  over: (t) => <Title text="AGAIN" k={pop(t, W(176))} o={hold(t, W(176), END - 0.15)} size={130} color="#7dff9a" y={430} />,
};
const SHOTS = [SHOT_HOOK, SHOT_COAST, SHOT_HARBOR, SHOT_FLEET, SHOT_CANNON, SHOT_SPY, SHOT_CALM, SHOT_STAIRS, SHOT_LEVER, SHOT_GREEN, SHOT_SLIDE, SHOT_CRUNCH, SHOT_REPLAY, SHOT_WEIRD, SHOT_RISE, SHOT_WET, SHOT_FLEET2, SHOT_NIGHT];
const CUTS = SHOTS.slice(1).map((s) => s.a);
const KICKS = [T_PULL + 0.25, W(108), W(117), W(123)];

// ---------------- light / atmosphere for a moment ----------------
const C = (a: string, b: string, k: number) => `#${new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString()}`;
const MOON = V(-0.35, 0.42, -0.84).normalize(), SUN = V(0.82, 0.12, 0.35).normalize(), SUN_W = V(-0.8, 0.1, -0.55).normalize();
const envAt = (t: number, mode: Mode, under: boolean) => {
  const d = mode === "dusk" ? 0.62 : dawnK(t); const sun = mode === "dusk" ? SUN_W : SUN;
  return { d, sun, lDir: MOON.clone().lerp(sun, d).normalize(), lCol: C("#b8c8ff", "#ffb47a", d), lI: 3.0 + 0.2 * d, hemiS: C("#6a80b8", "#ffd8c0", d), hemiG: C("#2a3040", "#3a4048", d), hemiI: 1.7 - 0.4 * d,
    fog: under ? "#0d5560" : C("#121c32", "#e8a888", d), fogN: under ? 1 : 60, fogF: under ? 48 : 560, deep: C("#02101a", "#0a2a3c", d), shallow: C("#0b3646", "#2a6a78", d), hor: C("#1a2848", "#f0a070", d), zen: C("#050a18", "#5878b0", d),
    bri: under ? 1 : 0.9 + 0.1 * d, expo: 1.22 - 0.15 * d };
};

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; crew: Crew; shot: Shot; t: number; f: number; w: number; h: number }> = ({ T, crew, shot, t: t0, f, w, h }) => {
  const t = shot.tw ? shot.tw(t0) : t0;
  let { pos, tgt, fov } = shot.cam ? shot.cam(t0) : camAt(shot.keys!, t0);
  if (shot.shake) { const s = KICKS.reduce((a, k) => a + (t0 > k ? 0.35 * Math.exp(-(t0 - k) * 5) : 0), 0); pos = pos.clone().add(V(Math.sin(t0 * 61) * s, Math.sin(t0 * 47 + 1) * s, 0)); }
  const P = mkProj(pos, tgt, fov, w, h); const mode = shot.mode ?? "out"; const inside = mode === "in"; const under = !inside && pos.y < waveH(pos.x, pos.z, t, whirlK(t)) - 0.05;
  const E = envAt(t, mode, under);
  const acts = shot.acts(t0, f).map((A) => ({ ...A, bri: inside ? (A.bri ?? 1) : (A.bri ?? E.bri) }));
  const drawn = acts.filter((A) => P.depth(headW(A)) > 0.3).map((A) => ({ A, d: P.depth(A.at) + (A.z ?? 0) })).sort((x, y) => y.d - x.d);
  const g = greenK(t); const bd = beamDir(t); const bc = beamCol(t); const on = (1 - 0.75 * E.d) * (0.9 + 0.4 * g);
  const fleetOn = t < W(16) + 0.4 || t > T_PIR - 0.6; const s13 = t < W(16) + 0.4 ? ship13(t, t) : t > W(173) - 0.5 ? ship13(t - END, t) : null;
  const ships = fleetOn ? Array.from({ length: 12 }, (_, i) => shipAt(i, t)) : [];
  const panicAll = t > T_SPIN; const yawTo = (p: V3) => Math.atan2(pos.x - p.x, pos.z - p.z);
  return <div style={{ position: "absolute", left: 0, top: 0, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: E.expo }} camera={{ fov: 40, near: 0.05, far: 2400 }}>
      {!inside && !under && <Sky13 dawn={E.d} sun={E.sun} moon={MOON} t={t} />}
      {(under || inside) && <color attach="background" args={[inside ? "#2a2018" : E.fog]} />}
      <fog attach="fog" args={[inside ? "#2a2018" : E.fog, inside ? 6 : E.fogN, inside ? 40 : E.fogF]} />
      <EnvSet hdr={E.d > 0.5 ? T.hdrDay : T.hdr} k={inside ? 0.25 : 0.25 + 0.35 * E.d} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      <hemisphereLight args={[inside ? "#ffd8a0" : E.hemiS, inside ? "#302010" : E.hemiG, inside ? 0.5 : E.hemiI + (under ? 0.8 : 0)]} />
      <directionalLight position={[E.lDir.x * 120 + pos.x, E.lDir.y * 120, E.lDir.z * 120 + pos.z]} intensity={inside ? 0 : E.lI} color={E.lCol} castShadow shadow-mapSize={[4096, 4096]} shadow-camera-left={-50} shadow-camera-right={50} shadow-camera-top={50} shadow-camera-bottom={-50} shadow-camera-far={300} shadow-bias={-0.0004} target-position={[pos.x, 0, pos.z]} />
      {!inside && <>
        <pointLight position={LAMP} intensity={on * (2 + 4 * g * (1 - E.d))} distance={0} decay={1} color={bc} />
        <spotLight position={LAMP} target-position={LAMP.clone().add(bd.clone().multiplyScalar(60))} angle={0.14} penumbra={0.7} intensity={on * 30} distance={0} decay={1} color={bc} />
        <Sea t={t} whirl={whirlK(t)} cam={pos} deep={E.deep} shallow={E.shallow} hor={E.hor} zen={E.zen} lDir={E.lDir} lCol={E.lCol} beamDir={bd} beamCol={bc} beamK={on} glow={on * (0.3 + 0.5 * g)} />
        <Island T={T} />
        <Lighthouse T={T} col={bc} on={on} lever={t > 25 && t < 40 ? LEVER_K(t) : 1} />
        <Beam from={LAMP} dir={bd} col={bc} k={on * (1 - 0.6 * E.d) * (under ? 0 : 1)} />
        <Lighthouse T={T} col="#fff2cc" on={1 - E.d} pos={LH_A_POS} scale={0.8} detail={false} />
        <Beam from={LAMP_A} dir={V(Math.cos(t * 1.1 + 2), -0.05, Math.sin(t * 1.1 + 2))} col="#fff2cc" k={(1 - E.d) * 0.9} len={120} r={7} />
        <Lighthouse T={T} col="#fff2cc" on={1 - E.d} pos={LH_B} scale={0.8} detail={false} />
        <Beam from={LH_B.clone().add(V(0, LAMP.y * 0.8, 0))} dir={V(Math.cos(t * 0.9 + 4), -0.05, Math.sin(t * 0.9 + 4))} col="#fff2cc" k={(1 - E.d) * 0.9} len={120} r={7} />
        <Reef T={T} t={t} /><FlipRock T={T} k={flipK(t)} t={t} /><Net lift={netLift(t)} t={t} />
        {t > W(108) - 0.1 && t < W(108) + 2.5 && <Spray at={bowW(1, W(108))} t0={W(108)} t={t} />}
        {t > W(117) - 0.1 && t < W(117) + 2.5 && <Spray at={bowW(2, W(117))} t0={W(117)} t={t} />}
        {t > W(123) - 0.1 && t < W(123) + 2.5 && <Spray at={V(-14, 1, -50)} t0={W(123)} t={t} size={1.3} />}
        <Coast T={T} dusk={1 - E.d} />
        {ships.map((s, i) => <Ship key={i} T={T} s={s.pose} t={t} crew={(shot === SHOT_CANNON || shot === SHOT_SPY) && i === 1 ? null : s.stage !== "parked" || (t > W(108) && t < T_RISE) ? <CrewOnDeck crew={crew} panic={panicAll} seed={i} camYawLocal={yawTo(s.pose.pos) - s.pose.yaw} t={t} bri={(shot.crewBri ?? 0.8) * E.bri / 0.8} /> : null} />)}
        {s13 && <Ship T={T} s={s13} t={t} crew={<CrewOnDeck crew={crew} panic seed={5} camYawLocal={yawTo(s13.pos) - s13.yaw} t={t} bri={0.85} />} />}
        {under && Array.from({ length: 7 }, (_, i) => <Beam key={i} from={V(pos.x - 14 + i * 4.5, 0.5, pos.z - 12 - (i % 3) * 5)} dir={V(0.15, -1, -0.1)} col="#7fe8ff" k={0.35} len={14} r={1.4} />)}
      </>}
      {inside && <Stairs T={T} />}
      {drawn.map(({ A }, i) => { const kk = (A.h ?? 1.6) / 1.6; return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.06, A.at.z]} scale={[0.4 * kk, 0.28 * kk, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.45} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.8} intensity={0.8} distanceFalloff={0.6} />
        <Bloom intensity={0.75 - 0.3 * E.d} luminanceThreshold={0.8} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={0.02} contrast={0.1} />
        <HueSaturation saturation={0.18} />
        <DepthOfField target={shot.dof(t0)} worldFocusRange={shot.range || 60} bokehScale={shot.range ? 2.6 : 0.8} />
        <Noise opacity={0.02} />
        <Vignette eskil={false} offset={0.25} darkness={0.45} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      {drawn.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} t={t0} />)}
      {shot.over?.(t0, P, f, acts)}
    </svg>
  </div>;
};

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}><div style={{ fontFamily: "CapFont", fontSize: 96, color: "#fff", WebkitTextStroke: "12px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/^["]+|[.,…?!"]+$/g, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep13: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures13(); const crew = useCrew();
  const XF = 0.3;
  const vis = SHOTS.filter((g) => t >= g.a - XF && t < g.b + XF);
  const S = (a: number, src: string, vol: number, d = 60) => <Sequence key={`${src}${a}`} from={Math.max(0, Math.round(a * FPS))} durationInFrames={d}><Audio src={staticFile(`ep13/${src}.wav`)} volume={vol} /></Sequence>;
  return <AbsoluteFill style={{ background: "#0a0e18" }}>
    {T && crew && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}><View T={T} crew={crew} shot={g} t={t} f={f} w={1080} h={1920} /></AbsoluteFill>)}
    <Caption t={t} />
    <Audio src={staticFile("ep13/voice.wav")} />
    <Audio src={staticFile("ep13/bed.wav")} volume={0.9} />
    {CUTS.map((c) => S(c - 0.12, "sfx_whoosh", 0.1, 40))}
    {S(W(44), "sfx_laugh", 0.16, 150)}{S(W(60), "sfx_horn", 0.16, 150)}{S(T_PULL, "sfx_clank", 0.22, 80)}{S(T_GREEN, "sfx_hum", 0.16, 150)}{S(T_SPIN, "sfx_whirl", 0.2, Math.round((T_RISE - T_SPIN) * FPS))}
    {S(W(108), "sfx_crunch", 0.26, 120)}{S(W(117), "sfx_crunch", 0.26, 120)}{S(W(123), "sfx_crunch", 0.3, 120)}{S(W(131) + 0.3, "sfx_bubbles", 0.18, 240)}{S(W(146), "sfx_gulls", 0.14, 360)}{S(W(156), "sfx_ding", 0.14, 60)}{S(W(176), "sfx_hum", 0.16, 100)}
  </AbsoluteFill>;
};
