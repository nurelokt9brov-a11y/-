// Ep7 full short "He Sold the Eiffel Tower…": 60 fps, a new shot every 0.5–1 s (remark 41).
// Captions run at an estimated 0.4 s/word until the author's voice arrives; then only WORDS timings change.
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, Easing, useCurrentFrame, staticFile, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Cam, Env } from "../ep3/three/Scene2";
import { EffectComposer, N8AO, DepthOfField, Vignette, Noise, HueSaturation, BrightnessContrast } from "@react-three/postprocessing";
import { Tower, Paris, Cafe, Hotel, tex } from "./Sets7";
import { Drawn, DLook, DPose, HULL_THIN, INK } from "./Drawn";
import { std } from "../ep3/three/Scene2";

export const FPS7 = 60;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = Easing.inOut(Easing.sin)) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ---------- script & timing ----------
const LINES = [
  "In 1925, a man sold the Eiffel Tower. And the buyer said thank you.",
  "Victor Lustig read in the paper that the tower was rusting, and Paris could barely afford to paint it.",
  "So he printed fake government letters, called himself an official, and invited six scrap dealers to a fancy hotel.",
  "Top secret, he said. The tower is being sold for scrap. Tell no one.",
  "One dealer, André Poisson, wanted it badly. Lustig even made him pay a bribe… to buy a fake tower.",
  "Then Lustig took the suitcase of cash and left for Vienna.",
  "Poisson was too embarrassed to tell the police.",
  "So a month later, Lustig came back… and tried to sell it again.",
  "This time the buyer called the police. Lustig escaped to America, where he scammed Al Capone.",
  "The tower is still standing. Want to buy it?",
];
const WORDS: { w: string; s: number; e: number }[] = (() => { const o: { w: string; s: number; e: number }[] = []; let t = 0.15; LINES.forEach((l, li) => { for (const w of l.split(" ")) { o.push({ w, s: t, e: t + 0.4 }); t += 0.4; } t += li % 2 ? 0.25 : 0.1; }); return o; })();
const W = (i: number) => WORDS[Math.min(i, WORDS.length - 1)].s;
export const EP7_FULL_SECONDS = Math.ceil((WORDS[WORDS.length - 1].e + 1.2) * 10) / 10;
export const EP7_FULL_FRAMES = Math.round(EP7_FULL_SECONDS * FPS7);

// ---------- cast ----------
const LUSTIG: DLook = { coat: "#6f7480", trim: "#d9d4c4", hat: "top", hatColor: "#1d1a24", stache: true, tie: "#8e1f2a", height: 1.04 };
const POISSON: DLook = { coat: "#9a6a3e", hat: "bowler", hatColor: "#4a3222", buttons: true, trim: "#e8c56a", width: 1.12, height: 0.95 };
const DEALERS: DLook[] = [
  { coat: "#3f8a4f", hat: "bowler", hatColor: "#2a2a2a", buttons: true, trim: "#e8e1d0" },
  { coat: "#b8323c", hat: "none", tie: "#1d1a24", stache: true },
  { coat: "#3a6fd0", hat: "bowler", hatColor: "#5a3420", tie: "#f2b630" },
  { coat: "#7a3fa8", hat: "none", buttons: true, trim: "#f2b630", width: 1.1 },
  { coat: "#e07a2f", hat: "bowler", hatColor: "#3a2618", tie: "#2f56c4" },
];
const POLICE: DLook = { coat: "#1f3a8a", hat: "bowler", hatColor: "#14204a", buttons: true, trim: "#f2c230", stache: true };
const GANGSTER: DLook = { coat: "#2b2b33", hat: "bowler", hatColor: "#121216", tie: "#e8e1d0", width: 1.15, height: 1.02 };

// ---------- props ----------
const plane = new THREE.PlaneGeometry(1, 1);
const Paper: React.FC<{ text?: string; s?: number }> = ({ text = "SALE", s = 1 }) => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(256, 340, (x) => { x.fillStyle = "#fbf4e2"; x.fillRect(0, 0, 256, 340); x.fillStyle = INK; x.font = `bold ${text.length > 8 ? 30 : 40}px serif`; x.textAlign = "center"; x.fillText(text, 128, 70); for (let i = 0; i < 7; i++) x.fillRect(30, 110 + i * 26, 196 - (i % 3) * 30, 6); x.fillStyle = "#b8323c"; x.beginPath(); x.arc(190, 300, 22, 0, 7); x.fill(); }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), [text]);
  return <mesh geometry={plane} material={m} scale={[0.21 * s, 0.28 * s, 1]} position={[0, -0.12 * s, 0.03]} />;
};
const Newspaper: React.FC = () => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(512, 360, (x) => { x.fillStyle = "#f1ead6"; x.fillRect(0, 0, 512, 360); x.fillStyle = INK; x.font = "bold 46px serif"; x.textAlign = "center"; x.fillText("LE JOURNAL", 256, 56); x.font = "bold 34px serif"; x.fillText("TOWER RUSTING!", 256, 110); x.strokeStyle = "#8a4520"; x.lineWidth = 10; x.beginPath(); x.moveTo(200, 330); x.lineTo(256, 140); x.lineTo(312, 330); x.stroke(); x.fillStyle = "#b8642c"; for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(220 + (i * 37) % 80, 180 + (i * 53) % 140, 7, 0, 7); x.fill(); } for (let i = 0; i < 8; i++) { x.fillStyle = INK; x.fillRect(20, 140 + i * 24, 150, 6); x.fillRect(342, 140 + i * 24, 150, 6); } }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), []);
  return <group><mesh geometry={plane} material={m} scale={[0.62, 0.44, 1]} /><mesh geometry={plane} material={HULL_THIN} scale={[0.64, 0.46, 1]} position={[0, 0, -0.003]} /></group>;
};
const Suitcase: React.FC = () => { const M = useMemo(() => ({ b: std({ color: "#7a4a26", roughness: 0.6 }), m: std({ color: "#d9a640", metalness: 0.8, roughness: 0.3 }) }), []);
  return <group position={[0, -0.16, 0.02]}><mesh material={M.b} castShadow><boxGeometry args={[0.36, 0.26, 0.1]} /></mesh><mesh material={HULL_THIN}><boxGeometry args={[0.37, 0.27, 0.11]} /></mesh><mesh material={M.m} position={[0, 0.15, 0]}><torusGeometry args={[0.05, 0.012, 6, 16, Math.PI]} /></mesh>{[-0.12, 0.12].map((x) => <mesh key={x} material={M.m} position={[x, 0.08, 0.053]}><boxGeometry args={[0.04, 0.03, 0.01]} /></mesh>)}</group>; };
const Cash: React.FC = () => { const M = useMemo(() => ({ g: std({ color: "#6fbf5a", roughness: 0.8 }), band: std({ color: "#f2e6c0", roughness: 0.8 }) }), []);
  return <group position={[0, -0.05, 0.04]}>{[0, 1, 2].map((i) => <group key={i} position={[0, i * 0.03, 0]}><mesh material={M.g}><boxGeometry args={[0.16, 0.028, 0.08]} /></mesh><mesh material={M.band}><boxGeometry args={[0.03, 0.03, 0.082]} /></mesh></group>)}</group>; };

// ---------- poses ----------
const walk = (t: number, sp = 6, amp = 0.35): DPose => { const p = Math.sin(t * sp); return { lHip: p * amp, rHip: -p * amp, lKn: Math.max(0, -p) * amp * 1.4, rKn: Math.max(0, p) * amp * 1.4, lSh: [-p * amp * 0.9, 0.12], rSh: [p * amp * 0.9, -0.12], y: -Math.abs(Math.cos(t * sp)) * 0.02 * amp / 0.35 }; };
const talk = (t: number, a: number, b: number) => (t > a && t < b ? 0.25 + 0.35 * Math.abs(Math.sin((t - a) * 14)) : 0);
const SIT: DPose = { lHip: 1.5, rHip: 1.5, lKn: 1.5, rKn: 1.5, y: -0.43 };

// ---------- shots ----------
type Ctx = { t: number; lt: number; d: number; blink: (k: number) => number };
type Shot = { w: number; scene: "paris" | "cafe" | "hotel"; cam: [number[], number[], number]; actors: (c: Ctx) => React.ReactNode; move?: number[] };
const A = (look: DLook, p: number[], ry: number, pose: DPose, extra: { rHand?: React.ReactNode; lHand?: React.ReactNode; key?: string } = {}) => <Drawn key={extra.key ?? `${look.coat}${p.join()}`} look={look} position={p as any} rotationY={ry} pose={pose} rHand={extra.rHand} lHand={extra.lHand} />;
// shared stagings
const handshake = (c: Ctx, bow = 0, poissonFace: DPose["face"] = "happy") => <>
  {A(LUSTIG, [-0.42, 0, 0.4], 0.55, { face: "sly", blink: c.blink(1), rSh: [1.2, -0.05], rEl: 0.25, lSh: [0.1, 0.3], headY: 0.2 }, { rHand: <group rotation={[1.2, 0, 0]}><Paper text="SOLD" /></group> })}
  {A(POISSON, [0.45, 0, 0.35], -0.55, { face: poissonFace, blink: c.blink(2), lean: bow * 0.35, headX: bow * 0.2, lSh: [1.15, 0.05], lEl: 0.3, rSh: [0.2, -0.3], mouth: talk(c.t, W(11), W(14)) })}
</>;
const strollers = (c: Ctx) => [[DEALERS[1], -2.6, -7, 0.55], [DEALERS[2], 2.4, -11, -0.5], [DEALERS[4], -1.2, -15, 0.45], [DEALERS[0], 3.2, -4, -0.4]].map(([lk, x0, z, v]: any, i) => A(lk, [x0 + v * c.t, 0, z], Math.sign(v) * Math.PI / 2, { face: "smirk", blink: c.blink(9 + i), ...walk(c.t + i) }, { key: `w${i}` }));
const cafeLustig = (c: Ctx, lower: number, face: DPose["face"] = "smirk") => { const sh0 = 1.4 - lower * 0.6; return A(LUSTIG, [-0.3, 0, 0.35], 0.25, { ...SIT, face, blink: c.blink(3), rSh: [sh0, -0.12], lSh: [sh0, 0.12], rEl: 0.5, lEl: 0.5, look: lower * 0.8, headY: lower * 0.25 }, { rHand: <group rotation={[0.5, 0, 0]}><group rotation={[0, 0, 0.12]}><group rotation={[sh0, 0, 0]}><group position={[0.33, 0.06, 0.06]} rotation={[0.1 - lower * 0.4, 0, 0]}><Newspaper /></group></group></group></group> }); };
const table = (c: Ctx, o: { lean?: number; lustig?: DPose; lHand?: React.ReactNode; rHand?: React.ReactNode; faces?: DPose["face"][]; poisson?: DPose; pHand?: React.ReactNode } = {}) => { const lean = o.lean ?? 0; return <>
  {A(LUSTIG, [0, 0, -2.15], 0, { face: "sly", blink: c.blink(4), lSh: [0.9, 0.3], lEl: 0.6, ...o.lustig }, { lHand: o.lHand, rHand: o.rHand })}
  {[POISSON, ...DEALERS].map((lk, i) => { const side = i % 2 ? 1 : -1, n = Math.floor(i / 2); return A(lk, [side * 1.0, 0, -1.2 + n * 1.0], -side * Math.PI / 2, { face: o.faces?.[i] ?? (i === 0 ? "greedy" : "smirk"), blink: c.blink(5 + i), lean: lean * 0.38, headX: lean * 0.1, lSh: [0.5, 0.3], rSh: [0.5, -0.3], lEl: 0.8, rEl: 0.8, ...(i === 0 ? o.poisson : {}) }, { key: `d${i}`, rHand: i === 0 ? o.pHand : undefined }); })}
</>; };
const L = { // Lustig standing in Paris, near the handshake spot
  p: [-0.42, 0, 0.4],
};
const SHOTS: Shot[] = [
  // line 1
  { w: 0, scene: "paris", cam: [[10, 60, -22], [0, 56, -35], 42], move: [-4, -6, 6], actors: (c) => handshake(c) },
  { w: 2, scene: "paris", cam: [[-0.1, 1.5, 1.6], [-0.42, 1.45, 0.4], 34], actors: (c) => handshake(c) },
  { w: 4, scene: "paris", cam: [[-0.55, 1.0, 1.2], [-0.62, 0.95, 0.62], 30], actors: (c) => handshake(c) },
  { w: 6, scene: "paris", cam: [[3, 0.6, 6], [0, 30, -35], 50], move: [0, 0.4, -1], actors: (c) => handshake(c) },
  { w: 8, scene: "paris", cam: [[0.0, 1.35, 1.5], [0.45, 1.35, 0.35], 34], actors: (c) => handshake(c) },
  { w: 11, scene: "paris", cam: [[0.4, 1.55, 3.4], [0, 1.15, 0.3], 42], actors: (c) => handshake(c, ip(c.t, [W(11), W(11) + 0.3], [0, 1], eo)) },
  // line 2
  { w: 14, scene: "cafe", cam: [[1.05, 1.35, 3.5], [-0.22, 0.95, 0.35], 40], actors: (c) => cafeLustig(c, 0) },
  { w: 17, scene: "cafe", cam: [[0.0, 1.25, 2.0], [-0.1, 1.15, 0.85], 34], actors: (c) => cafeLustig(c, 0) },
  { w: 20, scene: "paris", cam: [[2.5, 14, -20], [0, 12, -35], 38], move: [0, 1.5, 2], actors: () => null },
  { w: 24, scene: "paris", cam: [[0, 2.2, 8], [0, 6, -35], 55], move: [0, 0, -2], actors: (c) => strollers(c) },
  { w: 27, scene: "cafe", cam: [[0.35, 1.45, 1.9], [-0.25, 1.4, 0.4], 30], actors: (c) => cafeLustig(c, 0.12, "nervous") },
  { w: 31, scene: "cafe", cam: [[0.45, 1.3, 2.4], [-0.25, 1.25, 0.35], 32], actors: (c) => cafeLustig(c, ip(c.t, [W(31), W(31) + 0.35], [0, 1], eo), "sly") },
  // line 3
  { w: 33, scene: "cafe", cam: [[0.3, 1.0, 1.8], [-0.2, 0.95, 0.5], 34], actors: (c) => A(LUSTIG, [-0.3, 0, 0.35], 0.25, { ...SIT, face: "sly", blink: c.blink(3), rSh: [1.0, -0.1], rEl: 0.5, lSh: [1.0, 0.1], lEl: 0.5 }, { rHand: <group rotation={[1.4, 0, 0.2]}><Paper text="OFFICIAL" /></group> }) },
  { w: 38, scene: "cafe", cam: [[-0.25, 1.0, 1.25], [-0.42, 0.85, 0.8], 26], actors: (c) => A(LUSTIG, [-0.3, 0, 0.35], 0.25, { ...SIT, face: "sly", blink: c.blink(3), rSh: [1.0, -0.1], rEl: 0.5, lSh: [1.0, 0.1], lEl: 0.5 }, { rHand: <group rotation={[1.4, 0, 0.2]}><Paper text="OFFICIAL" /></group> }) },
  { w: 40, scene: "hotel", cam: [[0.1, 1.6, -0.2], [0, 1.45, -2.15], 34], actors: (c) => table(c, { lustig: { face: "smirk", headX: -0.12, mouth: talk(c.t, W(40), W(44)) } }) },
  { w: 44, scene: "hotel", cam: [[2.2, 1.6, 1.8], [0, 1.2, -0.7], 44], move: [-1.2, 0, 0], actors: (c) => table(c, { faces: ["greedy", "shock", "smirk", "nervous", "happy", "smirk"] }) },
  { w: 48, scene: "hotel", cam: [[0.2, 2.5, 5.2], [0, 1.6, -0.9], 48], move: [0, -0.4, -1], actors: (c) => table(c) },
  // line 4
  { w: 52, scene: "hotel", cam: [[0.05, 1.55, -0.6], [0, 1.45, -2.15], 30], actors: (c) => table(c, { lustig: { face: "sly", rSh: [1.3, -0.2], rEl: 1.6, mouth: talk(c.t, W(52), W(56)) }, lHand: <group rotation={[1.3, 0, 0]}><Paper text="TOP SECRET" /></group> }) },
  { w: 56, scene: "hotel", cam: [[0.2, 2.3, 4.2], [0, 1.1, -0.9], 46], actors: (c) => table(c, { lean: ip(c.t, [W(56), W(56) + 0.3], [0, 1], eo), lustig: { mouth: talk(c.t, W(56), W(60)) } }) },
  { w: 60, scene: "hotel", cam: [[-0.2, 1.5, 0.5], [-1.0, 1.4, -0.2], 32], actors: (c) => table(c, { lean: 1, faces: ["greedy", "shock", "shock", "shock", "shock", "shock"] }) },
  { w: 63, scene: "hotel", cam: [[0.05, 1.55, -0.7], [0, 1.45, -2.15], 28], actors: (c) => table(c, { lean: 1, lustig: { face: "sly", rSh: [1.9, -0.05], rEl: 1.9, mouth: 0 } }) },
  // line 5
  { w: 66, scene: "hotel", cam: [[0.2, 1.4, -0.4], [-1.0, 1.35, -1.2], 30], actors: (c) => table(c, { lean: 0.5, poisson: { face: "greedy", mouth: talk(c.t, W(66), W(70)) } }) },
  { w: 71, scene: "hotel", cam: [[0.0, 1.3, -0.6], [-0.9, 1.3, -1.2], 24], actors: (c) => table(c, { lean: 0.5, poisson: { face: "greedy", lean: 0.6, headX: 0.15 } }) },
  // line 6
  { w: 73, scene: "hotel", cam: [[0.25, 1.5, -0.7], [0, 1.35, -2.15], 30], actors: (c) => table(c, { lustig: { face: "sly", rSh: [1.3, -0.25], rEl: 0.3 } }) },
  { w: 79, scene: "hotel", cam: [[-0.3, 1.2, -1.3], [-0.5, 0.95, -1.8], 30], actors: (c) => table(c, { lustig: { face: "sly", rSh: [1.3, -0.25], rEl: 0.3 }, poisson: { face: "nervous", rSh: [1.1, -0.1], rEl: 0.2 }, pHand: <Cash /> }) },
  { w: 80, scene: "paris", cam: [[6, 1.0, -5], [0, 28, -35], 52], move: [-2, 0.5, 0], actors: () => null },
  // line 7
  { w: 85, scene: "paris", cam: [[0.6, 1.3, 1.9], [-0.42, 1.0, 0.4], 36], actors: (c) => A(LUSTIG, L.p, 0.55, { face: "happy", blink: c.blink(1), rSh: [0.15, -0.15], rEl: 0.1 }, { rHand: <Suitcase /> }) },
  { w: 92, scene: "paris", cam: [[0.3, 1.4, 3.5], [0.3, 1.0, -2], 44], actors: (c) => <>{strollers(c)}{A(LUSTIG, [0.3, 0, 0.6 - (c.t - W(92)) * 1.1], Math.PI, { face: "happy", blink: c.blink(1), ...walk(c.t, 7, 0.4) }, { rHand: <Suitcase /> })}</> },
  // line 8
  { w: 96, scene: "hotel", cam: [[0.3, 1.4, 0.3], [-1.0, 1.3, -1.2], 30], actors: (c) => table(c, { poisson: { face: "nervous", headX: 0.25, lSh: [0.2, 0.3], rSh: [0.2, -0.3] } }) },
  { w: 101, scene: "hotel", cam: [[-0.2, 1.3, -0.5], [-1.0, 1.25, -1.2], 26], actors: (c) => table(c, { poisson: { face: "nervous", headX: 0.35, headZ: 0.1, lSh: [1.6, 0.2], lEl: 2.0, rSh: [1.6, -0.2], rEl: 2.0 } }) },
  // line 9
  { w: 104, scene: "paris", cam: [[-4, 3, 12], [0, 40, -35], 46], move: [2, 0.5, -2], actors: (c) => strollers(c) },
  { w: 109, scene: "paris", cam: [[0.1, 1.4, 1.4], [0, 1.2, -2], 40], actors: (c) => A(LUSTIG, [0, 0, -3 + (c.t - W(109)) * 1.2], 0, { face: "sly", blink: c.blink(1), ...walk(c.t, 7, 0.35) }, { rHand: <Suitcase /> }) },
  { w: 112, scene: "paris", cam: [[-0.1, 1.45, 1.5], [-0.42, 1.35, 0.4], 32], actors: (c) => A(LUSTIG, L.p, 0.3, { face: "sly", blink: c.blink(1), rSh: [1.25, -0.05], rEl: 0.3, mouth: talk(c.t, W(113), W(117)) }, { rHand: <group rotation={[1.25, 0, 0]}><Paper text="SALE" /></group> }) },
  // line 10
  { w: 117, scene: "paris", cam: [[0.0, 1.35, 1.4], [0.45, 1.3, 0.35], 32], actors: (c) => A(DEALERS[2], [0.45, 0, 0.35], -0.4, { face: "shock", blink: 0, lSh: [0.3, 0.6], rSh: [0.3, -0.6] }) },
  { w: 122, scene: "paris", cam: [[0.6, 1.4, 2.0], [1.2, 1.3, 0.2], 34], actors: (c) => A(POLICE, [1.2, 0, 0.2], -0.5, { face: "shock", blink: c.blink(7), rSh: [2.7, -0.1], rEl: 0.2, mouth: 0.8 }) },
  // line 11
  { w: 124, scene: "paris", cam: [[1.8, 1.0, 2.5], [0, 0.9, -1], 50], actors: (c) => <>{A(LUSTIG, [-0.5 + (c.t - W(124)) * 3.2, 0, -0.6], Math.PI / 2, { face: "shock", blink: 0, lean: 0.25, ...walk(c.t, 14, 0.7) }, { rHand: <Suitcase /> })}{A(POLICE, [-2.4 + (c.t - W(124)) * 3.0, 0, -0.9], Math.PI / 2, { face: "shock", lean: 0.2, ...walk(c.t + 1, 14, 0.7), rSh: [2.6, -0.1], mouth: 0.7 })}</> },
  { w: 130, scene: "hotel", cam: [[0.25, 1.5, -0.5], [0, 1.4, -2.15], 32], actors: (c) => A(GANGSTER, [0, 0, -2.15], 0, { face: ip(c.t, [W(130), W(132)], [0, 1]) > 0.5 ? "shock" : "smirk", blink: c.blink(6), lSh: [0.2, 0.35], rSh: [0.2, -0.35] }) },
  // line 12
  { w: 133, scene: "paris", cam: [[0, 1.0, 10], [0, 30, -35], 50], move: [0, 1.5, -2], actors: (c) => strollers(c) },
  { w: 138, scene: "paris", cam: [[-0.2, 1.5, 1.45], [-0.42, 1.38, 0.4], 30], actors: (c) => A(LUSTIG, L.p, 0.25, { face: "sly", blink: c.blink(1), rSh: [1.3, -0.05], rEl: 0.25, mouth: talk(c.t, W(138), W(142)), headY: 0.1 }, { rHand: <group rotation={[1.3, 0, 0]}><Paper text="SALE" /></group> }) },
];
// Split every shot into cuts of ≤ 0.95 s with a new angle each time (remark 41).
const VAR: [number, number][] = [[1, 0], [0.8, 0.22], [0.9, -0.24], [0.74, -0.1]];
const CUTS = (() => { const o: { s: Shot; a: number; b: number; v: number }[] = [];
  SHOTS.forEach((s, i) => { const a = i === 0 ? 0 : W(s.w); const b = i + 1 < SHOTS.length ? W(SHOTS[i + 1].w) : EP7_FULL_SECONDS; const n = Math.max(1, Math.ceil((b - a) / 0.95)); for (let k = 0; k < n; k++) o.push({ s, a: a + (b - a) * k / n, b: a + (b - a) * (k + 1) / n, v: (s.move ? 0 : k % VAR.length) }); });
  return o; })();

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const f = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const c = WORDS.find((w) => t >= w.s && t < w.e); if (!c) return null; const k = ip(t, [c.s, c.s + 0.08], [0.85, 1], eo); return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}><div style={{ fontFamily: "CapFont", fontSize: 104, color: "#fff", WebkitTextStroke: "13px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 0 rgba(0,0,0,0.35)", transform: `scale(${k})` }}>{c.w.replace(/[.,…?]+$/, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep7Full: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS7;
  const cut = CUTS.find((c) => t >= c.a && t < c.b) ?? CUTS[CUTS.length - 1];
  const blink = (k: number) => ((Math.floor(t * 30) + k * 41) % 97 < 4 ? 1 : 0);
  const ctx: Ctx = { t, lt: t - cut.a, d: cut.b - cut.a, blink };
  const [p0, g0, fov0] = cut.s.cam; const [sc, rot] = VAR[cut.v];
  const tg = V(g0[0], g0[1] > 0.8 && g0[1] < 1.7 ? Math.max(g0[1] + 0.12, 1.35) : g0[1], g0[2]); const off = V(p0[0], p0[1], p0[2]).sub(tg).multiplyScalar(sc).applyAxisAngle(V(0, 1, 0), rot);
  const u = (t - cut.a) / (cut.b - cut.a);
  // continuous motion inside every cut: slow push-in (or the shot's own move), never frozen (remark 30)
  const mv = cut.s.move ? V(cut.s.move[0], cut.s.move[1], cut.s.move[2]).multiplyScalar(Math.max(0, t - (cut.s.w === 0 ? 0 : W(cut.s.w))) * 0.5) : V(0, 0, 0);
  off.multiplyScalar(1 - 0.08 * u); if (off.length() < 1.85) off.setLength(1.85);
  const pos = tg.clone().add(off).add(mv);
  const fov = fov0 * (1 - 0.04 * u) * (1 - 0.06 * ip(t - cut.a, [0, 0.12], [1, 0], eo));
  const out = cut.s.scene !== "hotel";
  const world = cut.s.scene === "paris" ? <><Paris t={t} /><Tower /></> : cut.s.scene === "cafe" ? <Cafe /> : <Hotel />;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 0.92 }} camera={{ fov: 40, near: 0.05, far: 900 }}>
        <color attach="background" args={[out ? "#a8dcff" : "#2a1410"]} />
        {out && <fog attach="fog" args={["#a9d4fb", 70, 520]} />}
        <Env />
        <Cam pos={pos} tgt={tg} fov={fov} />
        <hemisphereLight args={out ? ["#cfe8ff", "#9a8a5a", 1.35] : ["#ffe6c0", "#7a4428", 1.15]} />
        <directionalLight position={out ? [-12, 22, 14] : [-3, 6, 5]} intensity={out ? 2.2 : 1.7} color={out ? "#fff0d0" : "#ffd9a8"} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} shadow-camera-far={80} shadow-bias={-0.0004} shadow-normalBias={0.02} />
        {world}
        {cut.s.actors(ctx)}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.6} intensity={1.1} distanceFalloff={0.8} />
          <HueSaturation saturation={0.28} />
          <BrightnessContrast brightness={-0.03} contrast={0.12} />
          <DepthOfField target={tg} worldFocusRange={2.2} bokehScale={3.5} />
          <Noise opacity={0.025} />
          <Vignette eskil={false} offset={0.3} darkness={0.3} />
        </EffectComposer>
      </ThreeCanvas>
      <Caption t={t} />
    </AbsoluteFill>
  );
};
