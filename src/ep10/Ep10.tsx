// Ep10 «In This Town, Every Lie Makes You Taller» — same approved hybrid style as Ep9 (remark 57/58):
// sunny textured 3D town + cloud sea, drawn characters projected into the world, one smooth camera per place, crossfades between places.
// Lies make the whole body bigger (author picked uniform growth), truths shrink it back.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { EffectComposer, N8AO, Bloom, DepthOfField, Vignette, Noise, BrightnessContrast } from "@react-three/postprocessing";
import { Cam } from "../ep3/three/Scene2";
import { Char, Look, Emo, Arms, HANDS, INK, D1, D2, D3, D4, D5, POLICE, POISSON, BOSS } from "../ep7/Draw2D";
import { EnvSet, Tex, V } from "../ep9/Sets9";
import { useTextures10, Town, Clouds, START_Z, FINISH_Z } from "./Sets10";
import WJ from "../../public/ep10/words.json";

const FPS = 60;
const WORDS = (WJ as any).words as { w: string; s: number; e: number }[];
const W = (i: number) => WORDS[i].s;
export const EP10_FRAMES = Math.round(((WJ as any).dur + 1.0) * FPS);
const END = EP10_FRAMES / FPS;
type V3 = THREE.Vector3;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const lerpV = (a: V3, b: V3, k: number) => a.clone().lerp(b, Math.max(0, Math.min(1, k)));
const emoAt = (t: number, s: [number, Emo][]): Emo => { let e = s[0][1]; for (const [a, x] of s) if (t >= a) e = x; return e; };
const blinkAt = (f: number, seed: number) => (f + seed * 37) % 190 < 7;
const talkAt = (t: number, spans: [number, number][]) => spans.some(([a, b]) => t >= a && t < b) ? Math.abs(Math.sin(t * 17)) * 0.8 : 0;

// ---------------- cast (original) ----------------
const BENNY: Look = { coat: "#e8962e", shade: "#c97e22", deco: "btns", trim: "#fff2c8", hat: "cap", hatCol: "#2f6ad0" };
const MOM: Look = { coat: "#d0608e", shade: "#b44e78", deco: "none", hat: "hair", hatCol: "#7a4a2a" };
const MAYOR: Look = { ...BOSS, tie: "#e0303a", hat: "top", stache: true };
const BH = 1.45; // Benny is the short guy

// Benny's legs over the whole film: lies stretch (with a springy overshoot), truths shrink in steps
const grow = (t: number, a: number, from: number, to: number, d = 0.45) => ip(t, [a, a + d], [from, to], Easing.out(Easing.back(1.8)));
const SHRINK: [number, number][] = [[W(128), 44], [W(130), 30], [W(132), 19], [W(135), 10], [W(136), 4.5], [W(137), 1]];
const kB = (t: number) => {
  if (t < 13.0) return 61;
  if (t < 30.7) return t < W(58) ? 1 : t < W(65) ? grow(t, W(58), 1, 1.8) : t < W(71) ? grow(t, W(65), 1.8, 3.4) : grow(t, W(71), 3.4, 14, 0.6);
  if (t < 38.9) return ip(t, [34.6, 36.8], [14, 61], Easing.inOut(Easing.cubic));
  let k = 61; for (const [a, v] of SHRINK) if (t > a) k = ip(t, [a, a + 0.55], [k, v], Easing.inOut(Easing.cubic)); return k;
};
const wobB = (t: number) => [W(58), W(65), W(71), 34.6, ...SHRINK.map((s) => s[0])].reduce((m, a) => m + (t > a ? 70 * Math.sin((t - a) * 26) * Math.exp(-(t - a) * 4.5) : 0), 0);
const gOf = (k: number) => (786 + 346 * (k - 1)) / 786; // lie size k → the whole body grows uniformly (author's choice 1)
const headH = (k: number, h: number) => (676 * h * gOf(k)) / 786; // head centre above the feet (m)
const G61 = gOf(61);

// ---------------- actors ----------------
type Act = { lk: Look; at: V3; h?: number; legs?: number; wob?: number; ah?: boolean; emo: Emo; arms?: Arms; armsB?: Arms; am?: number; walk?: number; lean?: number; tilt?: number; talk?: number; blink?: boolean; flip?: boolean;
  wL?: V3; wLk?: number; wR?: V3; wRk?: number; prop?: React.ReactNode; propL?: React.ReactNode; bri?: number; op?: number; shoes?: "holes" | "shine" };
type Proj = { scr: (p: V3) => [number, number]; depth: (p: V3) => number; ppm: (p: V3) => number; w: number; h: number; camY: number };
const mkProj = (pos: V3, tgt: V3, fov: number, w: number, h: number): Proj => {
  const cam = new THREE.PerspectiveCamera(fov, w / h, 0.05, 900); cam.position.copy(pos); cam.up.set(0, 1, 0); cam.lookAt(tgt); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  const depth = (p: V3) => -p.clone().applyMatrix4(cam.matrixWorldInverse).z;
  return { w, h, camY: pos.y, depth, scr: (p) => { const v = p.clone().project(cam); return [(v.x + 1) * w / 2, (1 - v.y) * h / 2]; }, ppm: (p) => (h / 2) / Math.tan((fov * Math.PI) / 360) / depth(p) };
};
const headW = (A: Act) => A.at.clone().add(V(0, headH(A.legs ?? 1, A.h ?? 1.6), 0));
// screen placement: feet-anchored (normal people) or head-anchored (giants, so the face stays the right size near the camera)
const place = (A: Act, P: Proj) => { const g = gOf(A.legs ?? 1); const h = (A.h ?? 1.6) * g; const LX = 0;
  const H = headW(A); const byHead = A.ah && (P.depth(A.at) < 0.3 || P.depth(H) < P.depth(A.at)); // giants: anchor at whichever end is nearer the camera
  if (byHead) { const s = (h * P.ppm(H)) / 786; const [hx, hy] = P.scr(H); return { fx: hx, fy: hy + 676 * s, s, LX }; }
  const [fx, fy] = P.scr(A.at); return { fx, fy, s: (h * P.ppm(A.at)) / 786, LX }; };
const headScr = (A: Act, P: Proj): [number, number, number] => { const { fx, fy, s, LX } = place(A, P); return [fx, fy - (676 + LX) * s, s]; };
const visible = (A: Act, P: Proj) => Math.max(P.depth(headW(A)), P.depth(A.at)) > 0.4;
const ActorSvg: React.FC<{ A: Act; P: Proj; bri: number }> = ({ A, P, bri }) => {
  const { fx, fy, s, LX } = place(A, P); const sg = A.flip ? -1 : 1;
  const arms = A.arms ?? "down"; const b = A.armsB ? HANDS[arms].map((v, i) => v + (HANDS[A.armsB!][i] - v) * (A.am ?? 0)) : HANDS[arms];
  const toD = (w: V3, shx: number) => { const [hx, hy] = P.scr(w); let dx = 211 + (sg * (hx - fx)) / s, dy = (hy - fy) / s + 866 + LX; const ex = dx - shx, ey = dy - 330, L = Math.hypot(ex, ey); if (L > 360) { dx = shx + (ex / L) * 360; dy = 330 + (ey / L) * 360; } return [dx, dy]; };
  let handL: number[] | undefined, handR: number[] | undefined;
  if (A.wL && (A.wLk ?? 1) > 0) { const [dx, dy] = toD(A.wL, 292); const k = A.wLk ?? 1; handL = [b[3] + (dx - b[3]) * k, b[4] + (dy - b[4]) * k, 30]; }
  if (A.wR && (A.wRk ?? 1) > 0) { const [dx, dy] = toD(A.wR, 128); const k = A.wRk ?? 1; handR = [b[0] + (dx - b[0]) * k, b[1] + (dy - b[1]) * k, -30]; }
  return <g style={{ filter: `brightness(${A.bri ?? bri})` }} opacity={A.op ?? 1}>
    <Char lk={A.lk} vol emo={A.emo} arms={arms} armsB={A.armsB} am={A.am} x={fx} y={fy} s={s} walk={A.walk} lean={A.lean} tilt={A.tilt} talk={A.talk} blink={A.blink} flip={A.flip} handL={handL} handR={handR} prop={A.prop} propL={A.propL} shoes={A.shoes} legs={1} legWob={A.wob} />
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
const rel = (H: V3, K: [number, number[], number[], number][], c = 1): Key[] => K.map(([t, p, g, f]) => [t, [H.x + p[0] * c, H.y + p[1] * c, H.z + p[2] * c], [H.x + g[0] * c, H.y + g[1] * c, H.z + g[2] * c], f]);

type Shot = { a: number; b: number; sky?: boolean; keys?: Key[]; cam?: (t: number) => CamS; acts: (t: number, f: number) => Act[]; over?: (t: number, P: Proj, f: number, acts: Act[]) => React.ReactNode; dof: (t: number) => V3; snap?: (t: number) => number };

// ---------------- drawn effects ----------------
const Title: React.FC<{ text: string; k: number; o?: number; x?: number; y?: number; size?: number; color?: string }> = ({ text, k, o = 1, x = 540, y = 330, size = 150, color = "#ffe9b0" }) => k <= 0 || o <= 0 ? null : <text x={x} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" opacity={o} transform={`translate(${x},${y}) scale(${k}) translate(${-x},${-y})`}>{text}</text>;
const pop = (t: number, a: number) => ip(t, [a, a + 0.16, a + 0.26], [0, 1.12, 1], Easing.out(Easing.quad));
const hold = (t: number, a: number, b: number) => ip(t, [a, a + 0.12, b - 0.25, b], [0, 1, 1, 0]);
const Bird: React.FC<{ x: number; y: number; s: number; t: number; ph?: number; col?: string; sit?: boolean; beak?: boolean; flip?: boolean }> = ({ x, y, s, t, ph = 0, col = "#5ab4f0", sit, beak, flip }) => {
  const wa = sit ? -10 + Math.sin(t * 3 + ph) * 6 : Math.sin(t * 16 + ph) * 40;
  return <g transform={`translate(${x},${y}) scale(${(flip ? -1 : 1) * s},${s})`} stroke={INK} strokeWidth={5} strokeLinejoin="round">
    <path d="M-38 4 L-66 -10 L-62 14 Z" fill={col} />
    <ellipse cx={0} cy={6} rx={40} ry={27} fill={col} />
    <ellipse cx={-4} cy={16} rx={24} ry={13} fill="#fff6dc" stroke="none" />
    <circle cx={30} cy={-16} r={21} fill={col} />
    <circle cx={37} cy={-20} r={5} fill={INK} stroke="none" />
    <path d={beak ? "M48 -18 L68 -24 L50 -12 L66 -4 L48 -8 Z" : "M48 -18 L70 -12 L48 -6 Z"} fill="#f2a830" />
    <path d={`M-8 0 Q-20 ${-30 - wa} -44 ${-24 - wa * 1.2} Q-24 -6 -8 8 Z`} fill={col} transform={`rotate(${-wa * 0.3} -8 4)`} />
    {sit && <path d="M-6 32 L-8 44 M10 32 L12 44" strokeWidth={4} />}
  </g>;
};
const Note: React.FC<{ x: number; y: number; s: number; k: number }> = ({ x, y, s, k }) => k <= 0 || k >= 1 ? null : <g transform={`translate(${x + k * 60 * s},${y - k * 140 * s}) scale(${s})`} opacity={1 - k}><path d="M0 0 L0 -50 L26 -58 L26 -10" stroke={INK} strokeWidth={6} fill="none" /><ellipse cx={-8} cy={2} rx={12} ry={9} fill={INK} /><ellipse cx={18} cy={-6} rx={12} ry={9} fill={INK} /></g>;
const Heart: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => <path transform={`translate(${x},${y}) scale(${s})`} d="M0 18 C-30 -4 -26 -30 -8 -30 C0 -30 0 -22 0 -18 C0 -22 0 -30 8 -30 C26 -30 30 -4 0 18 Z" fill="#ff5a7a" stroke={INK} strokeWidth={5} />;
const Measure: React.FC<{ x: number; y0: number; y1: number; label: string; k: number }> = ({ x, y0, y1, label, k }) => k <= 0 ? null : <g opacity={k}>
  <path d={`M${x} ${y0} L${x} ${y1} M${x - 22} ${y0} L${x + 22} ${y0} M${x - 22} ${y1} L${x + 22} ${y1}`} stroke="#ffd34a" strokeWidth={9} strokeLinecap="round" />
  <path d={`M${x} ${y0} L${x} ${y1}`} stroke={INK} strokeWidth={3} strokeDasharray="10 10" />
  <text x={x + 34} y={(y0 + y1) / 2 + 22} fontSize={66} fontFamily="CapFont" fill="#ffd34a" stroke={INK} strokeWidth={12} paintOrder="stroke" transform={`translate(${x + 34},${(y0 + y1) / 2}) scale(${0.6 + 0.4 * k}) translate(${-x - 34},${-(y0 + y1) / 2})`}>{label}</text>
</g>;
// puffs drawn over the legs where they pass through the cloud sea (y ≈ 35 m)
const CloudCollar: React.FC<{ A: Act; P: Proj; t: number }> = ({ A, P, t }) => { const { fx, fy, s } = place(A, P); const h = (A.h ?? 1.6) * gOf(A.legs ?? 1); const y = fy - (21.5 * 786 / h) * s; if (y < -200 || y > P.h + 200) return null;
  return <g>{Array.from({ length: 9 }, (_, i) => { const a = i / 8 - 0.5; return <ellipse key={i} cx={fx + a * 900 * s + Math.sin(t * 0.6 + i) * 20 * s} cy={y + Math.cos(i * 2.1) * 60 * s} rx={(170 + (i % 3) * 60) * s} ry={(80 + (i % 2) * 30) * s} fill={i % 2 ? "#ffffff" : "#eef3fa"} stroke="#c8d8ec" strokeWidth={4} />; })}</g>; };

const CloudBank: React.FC<{ A: Act; P: Proj; t: number }> = ({ A, P, t }) => { if (P.camY < 23 || (A.legs ?? 1) < 20) return null;
  const { fy, s } = place(A, P); const h = (A.h ?? 1.6) * gOf(A.legs ?? 1); const y0 = fy - (22 * 786 / h) * s; if (y0 > P.h + 50) return null;
  const n = 11; return <g>
    <rect x={0} y={y0 + 60} width={P.w} height={Math.max(0, P.h - y0)} fill="#eef3f9" />
    {Array.from({ length: n }, (_, i) => { const x = (i / (n - 1)) * (P.w + 200) - 100 + Math.sin(t * 0.4 + i) * 14; const r = 150 + ((i * 53) % 90); return <g key={i}>
      <ellipse cx={x} cy={y0 + 70 + (i % 3) * 18} rx={r * 1.25} ry={r * 0.62} fill="#d9e3ef" />
      <ellipse cx={x - 10} cy={y0 + 52 + (i % 3) * 18} rx={r * 1.18} ry={r * 0.56} fill="#ffffff" />
      <ellipse cx={x - 40} cy={y0 + 30 + (i % 3) * 18} rx={r * 0.5} ry={r * 0.3} fill="#ffffff" opacity={0.9} /></g>; })}
  </g>; };

// ---------------- people ----------------
type P0 = { lk: Look; at: V3; seed: number; h?: number };
const idle = (p: P0, t: number, f: number, emo: Emo, o: Partial<Act> = {}): Act => ({ lk: p.lk, at: p.at, h: p.h, emo, lean: Math.sin(t * 1.5 + p.seed) * 3, blink: blinkAt(f, p.seed), arms: "down", ...o });
const cheer = (t: number, a: number, seed: number) => (t > a ? Math.abs(Math.sin((t - a) * 7 + seed)) : 0);
const HF = V(1.6, 0, -35.2);             // Benny's spot by his home door
const MOMP = V(6.0, 0.24, -35.7);
const HSKY = HF.clone().add(V(0, headH(61, BH), 0));
const benny = (t: number, f: number, at: V3, o: Partial<Act> = {}): Act => { const k = kB(t); return { lk: BENNY, shoes: "holes", at, h: BH, legs: k, wob: wobB(t), ah: k > 20, emo: "smug", blink: blinkAt(f, 1), lean: Math.sin(t * 1.6) * 2.5, ...o }; };
const birdsAround = (t: number, A: Act, P: Proj, n = 3) => { const [hx, hy, s] = headScr(A, P); return Array.from({ length: n }, (_, i) => { const a = t * (0.7 + i * 0.15) + i * 2.1; return <Bird key={i} x={hx + Math.cos(a) * (420 + i * 90) * s} y={hy - 260 * s + Math.sin(a) * 160 * s} s={s * (0.55 + (i % 2) * 0.15)} t={t} ph={i * 1.7} col={["#5ab4f0", "#f2c230", "#e86a5a"][i % 3]} flip={Math.sin(a) > 0} />; }); };

// ======================= SHOTS =======================
// S1 · 0 → 4.5 · cold open: Benny's head above the clouds
const SKY_A: Shot = {
  a: 0, b: 4.5, sky: true,
  keys: rel(HSKY, [[0, [0.3, 0.1, 3.0], [0, 0.05, 0], 36], [2.4, [1.2, 0.5, 4.6], [0, -0.2, 0], 40], [4.5, [1.9, 0.9, 6.6], [0, -0.9, 0], 44]], G61),
  acts: (t, f) => [benny(t, f, HF, { emo: emoAt(t, [[0, "sad"], [0.9, "nervous"], [1.7, "shock"], [2.5, "sad"], [3.3, "nervous"], [3.9, "sad"]]), tilt: Math.sin(t * 1.1) * 5, arms: "down", armsB: "face", am: ip(t, [1.6, 2.0, 2.7, 3.1], [0, 0.6, 0.6, 0]) })],
  dof: () => HSKY,
  over: (t, P, f, A) => <>{birdsAround(t, A[0], P)}</>,
};

// S2 · 4.5 → 13.9 · the town and its rule: a small lie = one inch, a big lie = a whole floor; nobody lies
const LIAR: P0 = { lk: D2, at: V(-1.6, 0, -21.2), seed: 2 };
const LADY: P0 = { lk: D4, at: V(6.0, 0.24, -19.0), seed: 3, h: 1.55 };
const TOWNS: P0[] = [{ lk: D1, at: V(-4.4, 0.24, -25.0), seed: 4 }, { lk: D5, at: V(-3.0, 0, -18.4), seed: 5 }, { lk: POLICE, at: V(4.4, 0.24, -27.5), seed: 6 }, { lk: POISSON, at: V(1.4, 0, -26.0), seed: 7 }];
const kLiar = (t: number) => grow(t, W(24), 1, 1.09, 0.4);
const kLady = (t: number) => grow(t, W(29), 1, 4.2, 0.55);
const SHOT_TOWN: Shot = {
  a: 4.5, b: 13.9,
  keys: [[4.5, [1.6, 2.6, -11.6], [-0.8, 1.3, -21], 44], [6.9, [0.4, 1.7, -16.4], [-1.6, 1.25, -21.2], 36], [8.8, [0.1, 1.6, -17.1], [-1.5, 1.3, -21.2], 34], [9.7, [1.6, 2.0, -14.4], [5.2, 2.2, -19], 40], [11.3, [2.2, 2.8, -13.6], [5.6, 2.9, -19], 44], [13.9, [-0.2, 1.9, -17.4], [0.4, 1.45, -24], 46]],
  acts: (t, f) => { const shh = t > W(32) ? ip(t, [W(32), W(33)], [0, 1]) : 0;
    const liar = idle(LIAR, t, f, emoAt(t, [[4.5, "happy"], [5.6, "smug"], [6.6, "greedy"], [W(24), "shock"], [8.9, "laugh"], [10.3, "shock"], [11.7, "nervous"], [12.8, "sad"]]),
      { legs: kLiar(t), wob: t > W(24) ? 40 * Math.sin((t - W(24)) * 26) * Math.exp(-(t - W(24)) * 5) : 0, talk: talkAt(t, [[6.6, 7.9]]), arms: t < W(32) ? "hip" : "shh", armsB: t < W(32) ? "point" : undefined, am: ip(t, [6.6, 7.0, 7.8, 8.1], [0, 1, 1, 0]) });
    const lady = idle(LADY, t, f, emoAt(t, [[4.5, "happy"], [6.0, "nervous"], [8.2, "smug"], [W(29), "shock"], [11.0, "laugh"], [11.9, "nervous"], [13.0, "shock"]]),
      { legs: kLady(t), wob: t > W(29) ? 60 * Math.sin((t - W(29)) * 22) * Math.exp(-(t - W(29)) * 4) : 0, talk: talkAt(t, [[9.0, 10.0]]), arms: t < W(32) ? "clasp" : "shh", armsB: t < W(32) ? "wave" : undefined, am: t > W(29) && t < W(32) ? 0.5 + 0.5 * Math.sin(t * 6) : 0 });
    const town = TOWNS.map((p, i) => { const walkZ = i === 3 ? ip(t, [4.5, 11.0], [-30.5, -25.5], Easing.linear) : null;
      return idle(walkZ !== null ? { ...p, at: V(p.at.x, 0, walkZ) } : p, t, f, emoAt(t, [[4.5, (["happy", "smug", "nervous", "happy"] as Emo[])[i]], [W(24), "shock"], [8.9 + i * 0.2, "laugh"], [W(29), "shock"], [11.0 + i * 0.15, "happy"], [W(33), "nervous"], [12.9 + i * 0.2, "smug"]]),
        { walk: walkZ !== null && t < 11 ? t * 7 : undefined, arms: shh > 0 ? "shh" : i === 2 ? "hip" : "down", armsB: shh > 0 ? undefined : "fists", am: t > W(24) && t < W(32) ? cheer(t, W(24), i) * 0.4 : 0 }); });
    return [liar, lady, ...town]; },
  dof: (t) => t < 9.3 ? V(-1.6, 1.4, -21.2) : t < 11.6 ? V(5.8, 2.8, -19) : V(0.5, 1.3, -23),
  over: (t, P, f, A) => { const [lx, ly, ls] = headScr(A[0], P); const [dx, dy, ds] = headScr(A[1], P); const [fx2, fy2] = P.scr(A[1].at);
    return <>
      <Measure x={lx + 230 * ls} y0={ly - 130 * ls} y1={ly - 160 * ls} label="+1 INCH" k={hold(t, W(24), 9.2)} />
      <Measure x={dx + 260 * ds} y0={fy2 - 60} y1={dy - 120 * ds} label="+1 FLOOR" k={hold(t, W(30), 11.6)} />
      {t > W(32) && t < 13.9 && A.slice(2).map((a, i) => { const [x, y, s] = headScr(a, P); return <text key={i} x={x + 150 * s} y={y - 110 * s} fontSize={90 * s} fontFamily="CapFont" fill="#fff" stroke={INK} strokeWidth={10 * s} paintOrder="stroke" opacity={hold(t, W(33) + i * 0.1, 13.8)}>shh</text>; })}
      <Title text="EVERY LIE = TALLER" k={pop(t, W(16))} o={hold(t, W(16), 7.0)} size={96} color="#ffd34a" />
    </>; },
};

// S3+S4 · 13.9 → 30.7 · Benny at the start line: boasts → legs stretch (×3)
const RUN: P0[] = [{ lk: D1, at: V(-0.4, 0, START_Z), seed: 8 }, { lk: D3, at: V(1.6, 0, START_Z), seed: 9 }, { lk: D5, at: V(-1.3, 0, START_Z + 0.5), seed: 10 }];
const SPECT: P0[] = [{ lk: POLICE, at: V(-1.9, 0, 8.2), seed: 30 }, { lk: D2, at: V(-0.6, 0, 9.0), seed: 31 }, { lk: D4, at: V(0.5, 0, 8.4), seed: 32, h: 1.55 }, { lk: POISSON, at: V(1.7, 0, 9.2), seed: 33 }, { lk: D1, at: V(2.7, 0, 8.0), seed: 34 }, { lk: MOM, at: V(-3.0, 0, 9.4), seed: 35, h: 1.5 }, { lk: D3, at: V(3.6, 0, 9.6), seed: 36 }];
const CROWD: P0[] = [{ lk: POISSON, at: V(-4.5, 0.24, 2.6), seed: 11 }, { lk: D2, at: V(-4.6, 0.24, -0.6), seed: 12 }, { lk: D4, at: V(4.5, 0.24, 1.4), seed: 13, h: 1.55 }, { lk: POLICE, at: V(4.7, 0.24, -1.6), seed: 14 }];
const MAYOR_P: P0 = { lk: MAYOR, at: V(3.9, 0.24, 4.9), seed: 15, h: 1.7 };
const BSTART = V(0.6, 0, START_Z);
const SHOT_RACE: Shot = {
  a: 13.9, b: 30.7,
  keys: [[13.9, [0.9, 1.3, -2.6], [0.6, 0.95, 4], 40], [15.4, [0.75, 1.1, 0.9], [0.6, 0.92, 4], 34], [17.6, [-0.6, 1.7, -1.6], [0.1, 1.1, 4.5], 44], [20.5, [1.15, 1.2, 1.3], [0.6, 1.0, 4], 36],
    [22.7, [1.8, 1.6, -0.5], [0.6, 1.6, 4], 42], [25.2, [2.4, 2.1, -1.6], [0.7, 2.1, 4], 44], [26.8, [3.0, 2.8, -2.8], [0.8, 2.8, 4], 46], [28.1, [3.4, 2.8, -3.2], [1.6, 2.6, 4.2], 46], [29.5, [3.3, 3.4, -4.4], [0.7, 5.2, 4], 64], [30.7, [3.2, 3.6, -4.8], [0.7, 5.4, 4], 66]],
  acts: (t, f) => {
    const b = benny(t, f, BSTART, { emo: emoAt(t, [[13.9, "smug"], [14.8, "happy"], [W(39), "smug"], [16.6, "greedy"], [17.6, "smug"], [18.9, "laugh"], [20.6, "smug"], [W(58), "shock"], [22.9, "nervous"], [23.6, "smug"], [24.9, "laugh"], [W(65), "shock"], [26.6, "greedy"], [27.2, "smug"], [W(71), "shock"], [29.2, "laugh"]]),
      talk: talkAt(t, [[18.94, 20.7], [23.68, 24.95], [26.92, 28.15]]), arms: t < 16.6 ? "up" : t < 18.9 ? "fists" : t < 22 ? "hip" : t < 26.9 ? "hip" : t < 28.2 ? "point" : "up", armsB: t < 16.6 ? "hip" : t >= 28.2 ? "hip" : undefined, am: t < 16.6 ? 0.5 + 0.5 * Math.sin(t * 5) : t >= 28.2 ? 0.4 + 0.3 * Math.sin(t * 6) : 0 });
    const shock = (a: number) => t > a && t < a + 0.9;
    const runners = RUN.map((p, i) => idle(p, t, f, emoAt(t, [[13.9, (["smug", "happy", "nervous"] as Emo[])[i]], [19.6 + i * 0.2, "smug"], [W(58), "shock"], [23.2 + i * 0.2, "nervous"], [W(65), "shock"], [26.9 + i * 0.2, "angry"], [W(71), "shock"], [29.5 + i * 0.2, "sad"]]),
      { arms: t < 18.9 ? (i === 1 ? "up" : "fists") : "hip", armsB: t < 18.9 ? "hip" : "face", am: t < 18.9 ? 0.5 + 0.5 * Math.sin(t * 4 + i) : shock(W(58)) || shock(W(65)) || t > W(71) ? 1 : 0, lean: Math.sin(t * 1.4 + i) * 3 + (t > W(71) ? -8 : 0) }));
    const crowd = CROWD.map((p, i) => idle(p, t, f, emoAt(t, [[13.9, (["happy", "laugh", "happy", "smug"] as Emo[])[i]], [W(58), "shock"], [23.0 + i * 0.15, "laugh"], [W(65), "shock"], [26.7, "nervous"], [W(71), "shock"], [29.6 + i * 0.1, "nervous"]]),
      { arms: "fists", armsB: "up", am: t < 21.8 ? cheer(t, 13.9, i) * 0.6 : shock(W(58)) || shock(W(65)) || t > W(71) ? 0 : 0.3, ...(t > W(58) ? { arms: "face" as Arms, armsB: "down" as Arms, am: ip(t, [W(58), W(58) + 0.3, W(58) + 1.2, W(58) + 1.6], [0, 1, 1, 0.5]) } : {}) }));
    const mayor = idle(MAYOR_P, t, f, emoAt(t, [[13.9, "smug"], [17.0, "happy"], [W(67), "shock"], [27.6, "angry"], [W(71), "shock"], [29.4, "angry"]]), { arms: t < W(67) ? "hip" : "fists", armsB: "point", am: t > 27.6 ? 0.5 + 0.5 * Math.sin(t * 8) : 0 });
    const spect = SPECT.map((p, i) => idle(p, t, f, emoAt(t, [[13.9, (["happy", "laugh", "smug", "happy"] as Emo[])[i % 4]], [W(58), 'shock'], [23.4 + i * 0.1, 'laugh'], [W(65), 'shock'], [26.8 + i * 0.1, 'nervous'], [W(71), 'shock'], [29.8, 'laugh']]),
      { arms: 'up', armsB: 'fists', am: cheer(t, 13.9 + i * 0.13, i), lean: Math.sin(t * 2.2 + i) * 4 }));
    return [b, ...runners, ...crowd, mayor, ...spect]; },
  dof: (t) => headW(benny(t, 0, BSTART)).setY(Math.min(6, headH(kB(t), BH))),
  over: (t, P, f, A) => { const [hx, hy, s] = headScr(A[0], P);
    return <>
      <Title text="BENNY" k={pop(t, W(39))} o={hold(t, W(39), 16.6)} size={150} color="#ffb84a" />
      <Title text="TOWN RACE" k={pop(t, W(45))} o={hold(t, W(45), 18.8)} size={120} color="#ffd34a" />
      <Title text="STRETCH!" k={pop(t, W(59))} o={hold(t, W(59), 23.5)} size={140} color="#7ff0a8" />
      <Title text="STRETCH!!" k={pop(t, W(65))} o={hold(t, W(65), 26.9)} size={140} color="#7ff0a8" />
      <Title text="STRETCH!!!" k={pop(t, W(71))} o={hold(t, W(71), 30.5)} size={140} color="#7ff0a8" />
      {t > 18.9 && t < 21 && <text x={540} y={1300} textAnchor="middle" fontSize={70} fontFamily="CapFont" fill="#ffffff" stroke={INK} strokeWidth={12} paintOrder="stroke" opacity={hold(t, 18.95, 20.9)}>NEVER LOST!</text>}
      {t > 26.9 && t < 28.6 && <text x={540} y={1300} fontSize={64} fontFamily="CapFont" fill="#ffffff" stroke={INK} strokeWidth={12} paintOrder="stroke" textAnchor="middle" opacity={hold(t, 26.95, 28.5)}>MY DAD = MAYOR?!</text>}
    </>; },
};

// S5 · 30.7 → 34.0 · one giant step over the whole track, ribbon snaps
const stepK = (t: number) => ip(t, [W(74), 32.75], [0, 1], Easing.inOut(Easing.quad));
const bWin = (t: number) => V(0.6, 0, START_Z + (FINISH_Z - 1.2 - START_Z) * stepK(t));
const SNAP_T = 32.45;
const FIN: P0[] = [{ lk: D2, at: V(-4.4, 0.24, -9.2), seed: 16 }, { lk: D4, at: V(4.4, 0.24, -8.8), seed: 17, h: 1.55 }, { lk: POISSON, at: V(-3.6, 0.24, -11), seed: 18 }, { lk: MAYOR, at: V(3.6, 0.24, -11.2), seed: 19, h: 1.7 }];
const SHOT_WIN: Shot = {
  a: 30.7, b: 34.0, snap: (t) => t - SNAP_T,
  keys: [[30.7, [-1.8, 3.2, -15.5], [0.6, 6.0, 0.5], 62], [32.6, [-1.6, 3.4, -14.5], [0.6, 6.2, -3.5], 62], [34.0, [-1.4, 3.4, -14.0], [0.6, 6.2, -5.5], 60]],
  acts: (t, f) => { const k = stepK(t); const stepping = k > 0 && k < 1;
    return [benny(t, f, bWin(t), { emo: emoAt(t, [[30.7, "laugh"], [31.5, "greedy"], [32.8, "laugh"], [33.5, "smug"]]), walk: stepping ? -Math.PI / 2 + k * Math.PI : undefined, arms: t > 32.8 ? "up" : "hip", armsB: t > 32.8 ? "hip" : undefined, am: t > 32.8 ? 0.4 + 0.3 * Math.sin(t * 7) : 0 }),
      ...RUN.map((p, i) => idle(p, t, f, emoAt(t, [[30.7, "shock"], [32.0 + i * 0.2, "sad"], [33.2, "angry"]]), { arms: "face", lean: -6 })),
      ...FIN.map((p, i) => idle(p, t, f, emoAt(t, [[30.7, "shock"], [32.5 + i * 0.1, "laugh"], [33.4, "happy"]]), { arms: i === 3 ? "fists" : "up", armsB: "fists", am: t > 32.5 ? cheer(t, 32.5, i) : 1 }))]; },
  dof: () => V(0.6, 5, -4),
  over: (t) => <Title text="WINNER!" k={pop(t, W(81))} o={hold(t, W(81), 33.95)} size={160} color="#ffd34a" />,
};

// S6 · 34.0 → 38.9 · the crowd cheers below… the camera climbs his legs up into the clouds
const BWIN = V(0.6, 0, FINISH_Z - 1.2);
const CHEER: P0[] = [{ lk: D1, at: V(-1.25, 0, -11.2), seed: 20 }, { lk: D3, at: V(1.35, 0, -11.0), seed: 21 }, { lk: D4, at: V(-0.35, 0, -12.3), seed: 22, h: 1.55 }, { lk: POISSON, at: V(0.75, 0, -13.6), seed: 23 }, { lk: D5, at: V(-1.5, 0, -14.2), seed: 24 }];
const SHOT_CLIMB: Shot = {
  a: 34.0, b: 38.9,
  keys: [[34.0, [0.2, 1.6, -19.8], [0.3, 1.3, -10.5], 44], [35.2, [0.4, 2.4, -20.5], [0.6, 5.5, -9], 52], [36.6, [0.6, 14, -40], [0.6, 24, -7.2], 56], [38.0, [1.4, 32, -76], [0.6, 34, -7.2], 44], [38.9, [1.8, 34.5, -82], [0.6, 34.2, -7.2], 40]],
  acts: (t, f) => [benny(t, f, BWIN, { emo: emoAt(t, [[34.0, "laugh"], [35.0, "happy"], [36.3, "nervous"], [37.1, "shock"], [37.8, "sad"], [38.4, "nervous"]]), arms: t < 36 ? "up" : "face", armsB: "down", am: t < 36 ? 0.3 + 0.3 * Math.sin(t * 6) : ip(t, [37.0, 37.5], [0, 0.6]), tilt: t > 37 ? Math.sin(t * 1.3) * 7 : 0 }),
    ...CHEER.map((p, i) => idle(p, t, f, emoAt(t, [[34.0, i % 2 ? "laugh" : "happy"], [34.6 + i * 0.1, "laugh"], [35.6, "happy"], [36.2 + i * 0.1, "shock"]]), { arms: "up", armsB: "fists", am: cheer(t, 34.0, i), lean: Math.sin(t * 3 + i) * 5 }))],
  dof: (t) => t < 35 ? V(0.2, 1.3, -12.2) : headW(benny(t, 0, BWIN)),
  over: (t, P, f, A) => <>{t > 37.4 && birdsAround(t, A[0], P, 2)}</>,
};

// S7 · 38.9 → 42.2 · home: he can't fit through his door, mom can only hug his leg
const legPt = (y: number) => V(5.25, y, -35.3);
const SHOT_HOME: Shot = {
  a: 38.9, b: 42.2,
  keys: [[38.9, [-2.5, 3.6, -21.5], [4.2, 2.4, -35.4], 52], [40.6, [-0.6, 2.2, -25.5], [4.8, 1.1, -35.4], 44], [42.2, [-1.0, 3.0, -25.0], [4.2, 4.2, -35.4], 50]],
  acts: (t, f) => { const hug = ip(t, [W(104) - 0.3, W(104) + 0.1], [0, 1]);
    return [benny(t, f, HF, { emo: "sad", arms: "down" }),
      { lk: MOM, at: MOMP, h: 1.5, emo: emoAt(t, [[38.9, "happy"], [39.6, "nervous"], [40.3, "sad"], [41.3, "happy"], [41.9, "sad"]]), arms: "down", armsB: "face", am: ip(t, [39.6, 40.0, 40.6, 40.9], [0, 1, 1, 0]), wL: legPt(0.45), wR: legPt(0.3), wLk: hug, wRk: hug, lean: -4 + Math.sin(t * 1.5) * 2 + hug * -6, blink: blinkAt(f, 25), tilt: hug * 8 }]; },
  dof: () => V(5.8, 1.2, -35.4),
  over: (t, P, f, A) => { const [mx, my, ms] = headScr(A[1], P); const k = ip(t, [W(104), W(104) + 0.4], [0, 1]);
    return <>{k > 0 && [0, 1].map((i) => <Heart key={i} x={mx + (i ? 140 : -120) * ms} y={my - (120 + ((t * 60 + i * 50) % 90)) * ms} s={ms * 1.4} />)}
      <text x={540} y={420} fontSize={84} fontFamily="CapFont" fill="#ffffff" stroke={INK} strokeWidth={14} paintOrder="stroke" textAnchor="middle" opacity={hold(t, W(98), 40.6)}>TOO TALL</text></>; },
};

// S8 · 42.2 → 50.4 · up in the clouds: only birds talk to him… he tells the truth
const SHOT_SKY: Shot = {
  a: 42.2, b: 50.4, sky: true,
  keys: rel(HSKY, [[42.2, [1.5, 0.35, 4.6], [0.3, 0.1, 0], 42], [44.4, [0.6, 0.2, 3.4], [0, 0.05, 0], 38], [47.2, [0.2, 0.05, 2.6], [0, 0, 0], 36], [50.4, [-0.8, 0.5, 3.6], [0, -0.3, 0], 40]], G61),
  acts: (t, f) => [benny(t, f, HF, { emo: emoAt(t, [[42.2, "sad"], [42.9, "happy"], [43.5, "sad"], [44.5, "nervous"], [45.5, "sad"], [46.6, "nervous"], [47.6, "sad"], [48.1, "nervous"], [49.5, "sad"], [50.0, "happy"]]),
    talk: talkAt(t, [[48.12, 49.9]]), arms: t < 46.6 ? "down" : "clasp", armsB: t > 47.6 ? "face" : undefined, am: ip(t, [47.6, 48.0], [0, 0.5]), tilt: Math.sin(t * 0.9) * 5 + (t < 43.8 ? 6 : 0) })],
  dof: () => HSKY,
  over: (t, P, f, A) => { const [hx, hy, s] = headScr(A[0], P); const sing = t > W(108) - 0.2 && t < 44.4;
    return <>{birdsAround(t, A[0], P, 2)}
      {t < 44.6 && <Bird x={hx + 40 * s} y={hy - 175 * s} s={s * 0.75} t={t} sit beak={sing && Math.sin(t * 14) > 0} col="#f2c230" />}
      {sing && [0, 1, 2].map((i) => <Note key={i} x={hx + 110 * s} y={hy - 210 * s} s={s * 0.8} k={((t - W(108)) * 1.4 + i * 0.33) % 1} />)}
      <Title text="THE TRUTH" k={pop(t, W(122))} o={hold(t, W(122), 48.1)} size={130} color="#bff0ff" />
      {t > 48.1 && <Title text="I LIED." k={pop(t, W(124))} o={hold(t, W(124), 50.3)} size={130} color="#ffffff" />}
    </>; },
};

// S9 · 50.4 → 56.4 · every truth makes him shorter: the camera rides his head down through the clouds to his mom
const camShrink = (t: number): CamS => { const g = gOf(kB(t)); const H = bHome(t).add(V(0, headH(kB(t), BH), 0)); const ride = { pos: H.clone().add(V(-0.7 * g, 0.35 * g, 4.0 * g)), tgt: H.clone().add(V(0, -0.35 * g, 0)), fov: 42 };
  const end = camAt([[54.3, [3.6, 1.45, -30.6], [5.75, 1.05, -35.3], 42], [56.4, [3.9, 1.35, -31.2], [5.75, 1.0, -35.35], 38]], t); const k = ip(t, [54.0, 55.0], [0, 1]);
  return { pos: lerpV(ride.pos, end.pos, k), tgt: lerpV(ride.tgt, end.tgt, k), fov: ride.fov + (end.fov - ride.fov) * k }; };
const bHome = (t: number) => lerpV(HF, V(5.35, 0.24, -35.1), ip(t, [W(128), W(137) + 0.4], [0, 1]));
const SHOT_SHRINK: Shot = {
  a: 50.4, b: 56.4, cam: camShrink,
  acts: (t, f) => { const hug = ip(t, [W(140), W(140) + 0.3], [0, 1]); const mid = V(5.8, 1.0, -35.4);
    return [benny(t, f, bHome(t), { emo: emoAt(t, [[50.4, "nervous"], [W(130), "shock"], [51.7, "happy"], [W(132), "shock"], [52.6, "laugh"], [W(135), "shock"], [53.2, "happy"], [W(137), "laugh"], [55.0, "happy"], [55.6, "laugh"]]), arms: "up", armsB: "hip", am: 0.5 + 0.3 * Math.sin(t * 5), wL: mid, wR: mid, wLk: hug, wRk: hug, }),
      { lk: MOM, at: MOMP, h: 1.5, emo: emoAt(t, [[50.4, "sad"], [53.4, "shock"], [54.4, "happy"], [55.1, "laugh"]]), arms: "up", armsB: "down", am: ip(t, [53.6, 54.2], [1, 0.3]), wL: mid, wR: mid, wLk: hug, wRk: hug, lean: Math.sin(t * 1.5) * 2, blink: blinkAt(f, 26) }]; },
  dof: (t) => t < 54 ? bHome(t).add(V(0, headH(kB(t), BH), 0)) : V(5.6, 1.1, -35.3),
  over: (t, P, f, A) => { const [hx, hy, s] = headScr(A[0], P); const k = ip(t, [W(140), W(140) + 0.3], [0, 1]);
    return <>
      {SHRINK.slice(0, 5).map(([a], i) => { const o = ip(t, [a, a + 0.1, a + 0.6, a + 0.8], [0, 1, 1, 0]); return o > 0 ? <text key={i} x={540} y={1330} textAnchor="middle" fontSize={84} fontFamily="CapFont" fill="#7ff0a8" stroke={INK} strokeWidth={13} paintOrder="stroke" opacity={o}>TRUTH = SHORTER</text> : null; })}
      {k > 0 && [0, 1, 2].map((i) => <Heart key={i} x={hx + (i - 1) * 160 * s + 80 * s} y={hy - (150 + ((t * 70 + i * 40) % 110)) * s} s={s * 1.5} />)}
      <Title text="HOME" k={pop(t, W(140))} o={hold(t, W(140), 56.3)} size={150} color="#ffd34a" />
    </>; },
};

// S10 · 56.4 → end · split: YES (home with mom) vs NO (alone in the clouds)
const SPLIT_TOP: Shot = { a: 56.4, b: END, keys: [[56.4, [3.9, 1.4, -31.4], [5.75, 1.05, -35.35], 36], [END, [4.2, 1.35, -31.8], [5.75, 1.05, -35.35], 33]],
  acts: (t, f) => { const mid = V(5.8, 1.0, -35.4); return [{ ...benny(t, f, V(5.35, 0.24, -35.1)), legs: 1, wob: 0, ah: false, emo: emoAt(t, [[56.4, "laugh"], [57.4, "happy"], [58.4, "laugh"], [59.4, "happy"]]), arms: "up", wL: mid, wR: mid },
    { lk: MOM, at: MOMP, h: 1.5, emo: emoAt(t, [[56.4, "happy"], [57.8, "laugh"], [59.0, "happy"]]), arms: "up", wL: mid, wR: mid, lean: Math.sin(t * 1.5) * 2, blink: blinkAt(f, 27) }]; },
  dof: () => V(5.8, 1.1, -35.4), over: (t, P, f, A) => { const [hx, hy, s] = headScr(A[0], P); return <>{[0, 1].map((i) => <Heart key={i} x={hx + (i ? 220 : 40) * s} y={hy - (160 + ((t * 70 + i * 50) % 110)) * s} s={s * 1.5} />)}</>; } };
const SPLIT_BOT: Shot = { a: 56.4, b: END, sky: true, keys: rel(HSKY, [[56.4, [0.6, 0.25, 2.7], [0, -0.05, 0], 40], [END, [0.35, 0.2, 2.4], [0, -0.05, 0], 38]], G61),
  acts: (t, f) => [{ ...benny(t, f, HF), legs: 61, wob: 0, ah: true, emo: emoAt(t, [[56.4, "sad"], [57.6, "nervous"], [58.6, "sad"]]), tilt: 6 + Math.sin(t) * 3 }],
  dof: () => HSKY, over: (t, P, f, A) => <>{birdsAround(t, A[0], P, 2)}</> };

const SHOTS = [SKY_A, SHOT_TOWN, SHOT_RACE, SHOT_WIN, SHOT_CLIMB, SHOT_HOME, SHOT_SKY, SHOT_SHRINK];
const WHOOSH = [4.5, 13.9, 38.9, 42.2, 56.4];

// ---------------- one 3D view with its drawn actors ----------------
const View: React.FC<{ T: Tex; shot: Shot; t: number; f: number; w: number; h: number; top?: number }> = ({ T, shot, t, f, w, h, top = 0 }) => {
  const { pos, tgt, fov } = shot.cam ? shot.cam(t) : camAt(shot.keys!, t); const P = mkProj(pos, tgt, fov, w, h);
  const acts = shot.acts(t, f);
  const drawn = acts.filter((A) => visible(A, P)).map((A) => ({ A, d: P.depth(A.at) })).sort((x, y) => y.d - x.d);
  return <div style={{ position: "absolute", left: 0, top, width: w, height: h, overflow: "hidden" }}>
    <ThreeCanvas width={w} height={h} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.05 }} camera={{ fov: 40, near: 0.05, far: 900 }}>
      <primitive attach="background" object={T.hdr} />
      <fog attach="fog" args={["#cfe0f2", 60, 260]} />
      <EnvSet hdr={T.hdr} k={0.75} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      <hemisphereLight args={["#eaf4ff", "#8a7a60", 0.9]} />
      <directionalLight position={[-14, 30, 10]} intensity={2.6} color="#fff2dc" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-bias={-0.0004} target-position={[pos.x * 0.5, 0, Math.max(-40, Math.min(5, pos.z - 8))]} />
      <Town T={T} snap={shot.snap ? shot.snap(t) : t > SNAP_T && t > 30.7 ? 9 : -1} />
      <Clouds />
      {drawn.map(({ A }, i) => { const k = ((A.h ?? 1.6) * gOf(A.legs ?? 1)) / 1.6; return <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[A.at.x, A.at.y + 0.012, A.at.z]} scale={[0.4 * k, 0.28 * k, 1]}><circleGeometry args={[1, 32]} /><meshBasicMaterial color="#000" transparent opacity={0.32 * (A.op ?? 1)} depthWrite={false} /></mesh>; })}
      <EffectComposer multisampling={4}>
        <N8AO aoRadius={0.5} intensity={1.0} distanceFalloff={0.6} />
        <Bloom intensity={0.35} luminanceThreshold={0.88} luminanceSmoothing={0.2} mipmapBlur />
        <BrightnessContrast brightness={0.0} contrast={0.08} />
        <DepthOfField target={shot.dof(t)} worldFocusRange={shot.sky ? 6 : 2.4} bokehScale={shot.sky ? 2 : 3.2} />
        <Noise opacity={0.02} />
        <Vignette eskil={false} offset={0.25} darkness={0.4} />
      </EffectComposer>
    </ThreeCanvas>
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ position: "absolute", left: 0, top: 0 }}>
      {drawn.map(({ A }, i) => <ActorSvg key={i} A={A} P={P} bri={1.0} />)}
      {drawn.map(({ A }, i) => <CloudBank key={`cb${i}`} A={A} P={P} t={t} />)}
      {shot.over?.(t, P, f, acts)}
    </svg>
  </div>;
};

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1540 }}><div style={{ fontFamily: "CapFont", fontSize: 92, color: "#fff", WebkitTextStroke: "11px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/[.,…?!]+$/, "").toLowerCase()}</div></AbsoluteFill>; };

const SplitOver: React.FC<{ t: number }> = ({ t }) => { const qk = pop(t, W(142)); const ck = pop(t, W(147));
  return <svg width={1080} height={1920} style={{ position: "absolute" }}>
    <rect x={0} y={952} width={1080} height={16} fill="#ffd34a" stroke={INK} strokeWidth={5} />
    {[[0, "#5ad87a", "YES"], [960, "#ff6a5a", "NO"]].map(([y, c, n]) => <g key={n as string} transform={`translate(150,${(y as number) + (n === "NO" ? 200 : 130)}) scale(${pop(t, 56.45 + (n === "NO" ? 0.2 : 0))})`}><rect x={-120} y={-62} width={240} height={124} rx={30} fill={c as string} stroke={INK} strokeWidth={12} /><text y={34} fontSize={92} fontFamily="CapFont" textAnchor="middle" fill={INK}>{n}</text></g>)}
    {t < W(147) && <Title text="WOULD YOU?" k={qk} y={1000} size={130} color="#ffffff" />}
    {t >= W(147) && <Title text="COMMENT YES OR NO" k={ck * (1 + 0.04 * Math.sin(t * 8))} y={1000} size={96} color="#ffd34a" />}
  </svg>; };

export const Ep10: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS; const T = useTextures10();
  const XF = 0.4; // places blend into each other (remark 58)
  const segs: { a: number; b: number; node: () => React.ReactNode }[] = [
    ...SHOTS.map((sh) => ({ a: sh.a, b: sh.b, node: () => <View T={T!} shot={sh} t={t} f={f} w={1080} h={1920} /> })),
    { a: 56.4, b: END + 1, node: () => <><View T={T!} shot={SPLIT_TOP} t={t} f={f} w={1080} h={960} top={0} /><View T={T!} shot={SPLIT_BOT} t={t} f={f} w={1080} h={960} top={960} /><SplitOver t={t} /></> },
  ];
  const vis = segs.filter((g) => t >= g.a - XF && t < g.b + XF);
  const S = (a: number, src: string, vol: number, d = 60) => <Sequence key={`${src}${a}`} from={Math.max(0, Math.round(a * FPS))} durationInFrames={d}><Audio src={staticFile(`ep10/${src}.wav`)} volume={vol} /></Sequence>;
  return <AbsoluteFill style={{ background: "#cfe0f2" }}>
    {T && vis.map((g, i) => <AbsoluteFill key={g.a} style={{ opacity: i === 0 ? 1 : ip(t, [g.a - XF, g.a + XF], [0, 1]) }}>{g.node()}</AbsoluteFill>)}
    <AbsoluteFill style={{ background: "#000", opacity: ip(t, [0, 0.3], [0.5, 0]) + ip(t, [END - 0.4, END], [0, 1]) }} />
    <Caption t={t} />
    <Audio src={staticFile("ep10/voice.wav")} />
    <Audio src={staticFile("ep10/bed.wav")} volume={0.9} />
    {WHOOSH.map((c) => S(c - 0.13, "sfx_whoosh", 0.08, 40))}
    {S(W(24), "sfx_boing", 0.08)}{S(W(29), "sfx_boing", 0.14)}{S(W(58), "sfx_boing", 0.14)}{S(W(65), "sfx_boing", 0.15)}{S(W(71), "sfx_boing", 0.17)}{S(34.6, "sfx_boing", 0.1)}
    {SHRINK.map(([a]) => S(a, "sfx_shrink", 0.1))}
    {S(32.0, "sfx_cheer", 0.12, 120)}{S(34.0, "sfx_cheer", 0.1, 120)}
    {S(0.8, "sfx_tweet", 0.07)}{S(W(108), "sfx_tweet", 0.1)}{S(43.3, "sfx_tweet", 0.08)}{S(57.5, "sfx_tweet", 0.06)}
    {S(SNAP_T, "sfx_pop", 0.18)}
  </AbsoluteFill>;
};
