// Ep4 one-minute demo: "Fight Night" cold open (no narration; titles + SFX + music).
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import { Billboard } from "@react-three/drei";
import * as THREE from "three";
import "@react-three/fiber";
import { Pose, mixPose } from "../ep3/three/Char2";
import { Char3, HERO3, MIRA3, DAX3, Look3 } from "../ep3/three/Char3";
import { Env, Cam, std, B, rng, smokeTex } from "../ep3/three/Scene2";
import { GymRoom, Crowd } from "../ep3/three/Gym";
import { BigText } from "../ep2/Engine";

export const DEMO_FRAMES = 60 * 30;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const io = Easing.inOut(Easing.sin);
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const WS = 1.45;

// ---------------- layout ----------------
const RZ = 2.2;        // ring centre z
const RH = 0.55;       // ring floor height
const RS = 5.4;        // ring size
const HOLE_X = 0.05;
export const BRICK3: Look3 = { skin: "#a8714c", pants: "#17171f", shirtless: true, hair: "buzz", hairColor: "#141014", shoes: "#111116", browColor: "#141014" };
const MIRA_P: [number, number, number] = [-4.1, 0, 3.6];
const DAX_P: [number, number, number] = [-4.3, 0, 1.6];

// ---------------- beats (seconds) ----------------
const BELL = 11.6;
const JAB1 = 13.0, JAB2 = 14.2, HOOK = 15.5;
const WIND = 19.2, CATCH = 20.45, RELEASE = 26.4;
const HAM_UP = 27.4, SLAM = 30.0;
const GRAB = 32.4, LIFT0 = 35.0, LIFT1 = 37.4;
const TAP = 39.6;
const WIN = 43.4;

// ---------------- poses ----------------
const STAND: Pose = { lSh: [0, 0, 0.1], rSh: [0, 0, -0.1] };
const H_READY: Pose = { ...STAND, y: -0.04, lKn: 0.15, rKn: 0.15, lHip: [-0.12, 0, 0.06], rHip: [-0.08, 0, -0.06], lSh: [-0.15, 0, 0.18], rSh: [-0.15, 0, -0.18], lEl: 0.35, rEl: 0.35 };
const H_LEANB: Pose = { ...H_READY, bend: -0.38, headX: -0.15, y: -0.08, lKn: 0.35, rKn: 0.1 };
const H_LEANS: Pose = { ...H_READY, side: 0.42, headZ: 0.2, y: -0.12, lKn: 0.4, rKn: 0.4 };
const H_DUCK: Pose = { ...H_READY, bend: 0.45, y: -0.42, lKn: 1.1, rKn: 1.1, lHip: [-0.8, 0, 0.1], rHip: [-0.8, 0, -0.1], headX: -0.35, lookY: 0.4 };
const H_CATCH: Pose = { ...H_READY, lSh: [-2.12, 0, 0.12], lEl: 0.08, headX: -0.15, lookY: 0.3 };
const H_BACK: Pose = { ...H_READY, bend: 0.1, y: -0.18, lKn: 0.6, rKn: 0.6, lHip: [-0.5, 0, 0.08], rHip: [-0.5, 0, -0.08] };
const H_GRAB: Pose = { y: -0.5, bend: 0.75, lHip: [-1.2, 0, 0.12], rHip: [-0.3, 0, -0.12], lKn: 1.5, rKn: 0.9, lSh: [-1.05, 0, 0.12], lEl: 0.05, rSh: [-0.3, 0, -0.3], rEl: 0.6, headX: -0.25, lookY: -0.2, strain: 0.2 };
const H_LIFT: Pose = { ...H_READY, lSh: [-1.35, 0, 0.12], lEl: 0.05, headX: 0.05, strain: 0 };
const H_TAP: Pose = { ...H_READY, lSh: [-1.5, 0, 0.1], lEl: 0.05, headX: 0.05 };
const H_WIN: Pose = { ...STAND, lSh: [-2.95, 0, 0.25], lEl: 0.15, rSh: [0, 0, -0.15], headX: -0.2, lookY: 0.3, mouth: 1.0 };

const B_GUARD: Pose = { y: -0.05, bend: 0.1, lKn: 0.25, rKn: 0.25, lHip: [-0.2, 0, 0.08], rHip: [-0.1, 0, -0.08], lSh: [-1.15, 0, 0.35], lEl: 2.0, rSh: [-1.0, 0, -0.35], rEl: 2.1, strain: 0.35, headX: 0.12 };
const B_LAUGH: Pose = { ...STAND, lSh: [-0.1, 0, 0.55], lEl: 1.4, rSh: [-0.1, 0, -0.55], rEl: 1.4, headX: -0.12, mouth: 1.8, lookY: 0.1 };
const B_WALK: Pose = { ...STAND, lSh: [0.15, 0, 0.25], rSh: [-0.15, 0, -0.25], headX: 0.1, strain: 0.3 };
const B_JAB: Pose = { ...B_GUARD, lSh: [-1.62, 0, 0.08], lEl: 0.05, twist: 0.18 };
const B_HOOK0: Pose = { ...B_GUARD, rSh: [-1.35, 0, -1.25], rEl: 0.7, twist: 0.45 };
const B_HOOK1: Pose = { ...B_GUARD, rSh: [-1.5, 0, 0.35], rEl: 1.1, twist: -0.5 };
const B_WIND: Pose = { ...B_GUARD, rSh: [-0.5, 0, -0.5], rEl: 1.9, twist: 0.55, bend: -0.05, strain: 1, mouth: 1 };
const B_BIG: Pose = { ...B_GUARD, rSh: [-1.6, 0, 0.0], rEl: 0.02, twist: -0.3, bend: 0.12, strain: 1, mouth: 1 };
const B_SHOCK: Pose = { ...B_BIG, strain: 0.2, mouth: 1.6, blink: -0.5 };
const B_HUP: Pose = { ...B_GUARD, lSh: [-2.95, 0, 0.12], rSh: [-2.95, 0, -0.12], lEl: 0.35, rEl: 0.35, bend: -0.2, strain: 1, mouth: 1 };
const B_HDOWN: Pose = { ...B_GUARD, lSh: [-0.9, 0, 0.12], rSh: [-0.9, 0, -0.12], lEl: 0.1, rEl: 0.1, bend: 0.7, y: -0.3, lKn: 0.8, rKn: 0.8, lHip: [-0.8, 0, 0.1], rHip: [-0.8, 0, -0.1], strain: 1, mouth: 1 };
const B_FALL: Pose = { lSh: [-2.7, 0, 0.7], rSh: [-2.5, 0, -0.8], lEl: 0.4, rEl: 0.6, mouth: 2.2, blink: -0.6, strain: 0.6, headX: -0.3, lookY: 0.6, lKn: 0.6, rKn: 0.3, lHip: [-0.5, 0, 0.2], rHip: [0.2, 0, -0.2] };
const B_HANG: Pose = { ...B_FALL, lSh: [-2.3, 0, 0.5], rSh: [-2.2, 0, -0.5], mouth: 1.6 };
const B_STUN: Pose = { ...STAND, mouth: 1.6, blink: -0.4, headX: 0.05, lSh: [-0.2, 0, 0.3], rSh: [-0.2, 0, -0.3] };
const B_SIT: Pose = { y: -0.55, lHip: [-1.4, 0, 0.35], rHip: [-1.4, 0, -0.35], lKn: 1.5, rKn: 1.5, lSh: [-0.2, 0, 1.1], rSh: [-0.2, 0, -1.1], lEl: 0.2, rEl: 0.2, headX: 0.25, headZ: 0.25, blink: 0.6, mouth: 1.6 };

const blinkAt = (t: number, k: number) => ((Math.floor(t * 30) + k) % 97 < 4 ? 0.9 : 0);

// hero: x position + pose
const heroX = (t: number) => {
  let x = -1.2;
  x += ip(t, [HAM_UP + 0.6, HAM_UP + 1.0], [0, -0.55], io);
  x += ip(t, [SLAM + 1.7, GRAB - 0.25], [0, 0.35], Easing.out(Easing.quad));
  return x;
};
const heroPose = (t: number): Pose => {
  let p = H_READY;
  // jab 1: lean back, jab 2: lean side, hook: duck
  p = mixPose(p, H_LEANB, ip(t, [JAB1 - 0.1, JAB1 + 0.15], [0, 1]) * ip(t, [JAB1 + 0.7, JAB1 + 1.0], [1, 0]));
  p = mixPose(p, H_LEANS, ip(t, [JAB2 - 0.1, JAB2 + 0.15], [0, 1]) * ip(t, [JAB2 + 0.7, JAB2 + 1.0], [1, 0]));
  p = mixPose(p, H_DUCK, ip(t, [HOOK + 0.1, HOOK + 0.7], [0, 1], io) * ip(t, [HOOK + 2.3, HOOK + 2.9], [1, 0], io));
  p = mixPose(p, H_CATCH, ip(t, [CATCH - 0.35, CATCH], [0, 1], Easing.out(Easing.quad)) * ip(t, [RELEASE, RELEASE + 0.4], [1, 0]));
  p = mixPose(p, H_BACK, ip(t, [HAM_UP + 0.6, HAM_UP + 1.0], [0, 1]) * ip(t, [SLAM + 1.2, SLAM + 1.7], [1, 0]));
  p = mixPose(p, H_GRAB, ip(t, [SLAM + 1.7, GRAB - 0.1], [0, 1], Easing.out(Easing.quad)) * ip(t, [LIFT0, LIFT1], [1, 0], io));
  p = mixPose(p, H_LIFT, ip(t, [LIFT0, LIFT1], [0, 1], io) * ip(t, [LIFT1 + 0.6, TAP - 0.5], [1, 0], io));
  p = mixPose(p, H_TAP, ip(t, [TAP - 0.12, TAP], [0, 1]) * ip(t, [TAP + 1.0, TAP + 1.6], [1, 0]));
  p = mixPose(p, H_WIN, ip(t, [WIN, WIN + 0.5], [0, 1], Easing.out(Easing.back(1.4))));
  return { ...p, blink: (p.blink ?? 0) + blinkAt(t, 0) };
};

const brickX = (t: number) => {
  let x = ip(t, [3.0, 8.0], [2.2, 0.75], io);
  x += ip(t, [WIND, CATCH - 0.1], [0, -0.32], io) * ip(t, [RELEASE, RELEASE + 0.6], [1, 0], io);
  x += ip(t, [HAM_UP, HAM_UP + 1.0], [0, -0.25], io);
  x += ip(t, [SLAM + 0.5, SLAM + 1.5], [0, -0.6], Easing.in(Easing.quad));
  x += ip(t, [LIFT0, LIFT1], [0, -0.35], io);
  x += ip(t, [TAP, TAP + 1.1], [0, 2.0], Easing.out(Easing.cubic));
  return x;
};
const brickY = (t: number) => {
  const fall = ip(t, [SLAM + 0.6, GRAB], [0, -1.2], Easing.in(Easing.quad));
  const lift = ip(t, [LIFT0, LIFT1], [0, 1.2], io);
  return fall + lift;
};
const brickPose = (t: number): Pose => {
  const walk = t < 8.0 ? Math.sin(t * 7) : 0;
  let p: Pose = { ...B_WALK, lHip: [walk * 0.4, 0, 0.05], rHip: [-walk * 0.4, 0, -0.05], lSh: [-walk * 0.3, 0, 0.25], rSh: [walk * 0.3, 0, -0.25] };
  p = mixPose(p, B_LAUGH, ip(t, [8.0, 8.4], [0, 1]) * ip(t, [10.6, 11.2], [1, 0]));
  p = mixPose(p, B_GUARD, ip(t, [10.6, 11.4], [0, 1]));
  p = mixPose(p, B_JAB, ip(t, [JAB1 - 0.08, JAB1 + 0.08], [0, 1]) * ip(t, [JAB1 + 0.35, JAB1 + 0.7], [1, 0]));
  p = mixPose(p, B_JAB, ip(t, [JAB2 - 0.08, JAB2 + 0.08], [0, 1]) * ip(t, [JAB2 + 0.35, JAB2 + 0.7], [1, 0]));
  p = mixPose(p, B_HOOK0, ip(t, [HOOK - 0.35, HOOK], [0, 1]) * ip(t, [HOOK, HOOK + 1.4], [1, 0], io));
  p = mixPose(p, B_HOOK1, ip(t, [HOOK, HOOK + 1.4], [0, 1], io) * ip(t, [HOOK + 2.2, HOOK + 2.8], [1, 0]));
  p = mixPose(p, B_WIND, ip(t, [WIND, WIND + 0.7], [0, 1], io) * ip(t, [CATCH - 0.25, CATCH], [1, 0]));
  p = mixPose(p, B_BIG, ip(t, [CATCH - 0.25, CATCH], [0, 1], Easing.in(Easing.quad)));
  p = mixPose(p, B_SHOCK, ip(t, [CATCH + 2.6, CATCH + 3.2], [0, 1]) * ip(t, [RELEASE, RELEASE + 0.5], [1, 0]));
  p = mixPose(p, B_HUP, ip(t, [HAM_UP, HAM_UP + 1.0], [0, 1], io) * ip(t, [SLAM - 0.15, SLAM], [1, 0]));
  p = mixPose(p, B_HDOWN, ip(t, [SLAM - 0.15, SLAM], [0, 1]) * ip(t, [SLAM + 0.6, SLAM + 1.0], [1, 0]));
  p = mixPose(p, B_FALL, ip(t, [SLAM + 0.6, SLAM + 1.0], [0, 1]) * ip(t, [GRAB, GRAB + 0.6], [1, 0]));
  p = mixPose(p, B_HANG, ip(t, [GRAB, GRAB + 0.6], [0, 1]) * ip(t, [LIFT1, LIFT1 + 0.5], [1, 0]));
  p = mixPose(p, B_STUN, ip(t, [LIFT1, LIFT1 + 0.5], [0, 1]) * ip(t, [TAP + 0.9, TAP + 1.3], [1, 0]));
  p = mixPose(p, B_SIT, ip(t, [TAP + 0.9, TAP + 1.3], [0, 1]));
  return { ...p, blink: (p.blink ?? 0) + blinkAt(t, 40) };
};
const brickRotZ = (t: number) => ip(t, [TAP, TAP + 0.4], [0, -0.25]) * ip(t, [TAP + 0.8, TAP + 1.2], [1, 0]);

// ---------------- ring ----------------
const mk = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const matTex = () => mk(1024, 1024, (x) => {
  x.fillStyle = "#3b4f7a"; x.fillRect(0, 0, 1024, 1024);
  for (let i = 0; i < 4000; i++) { x.fillStyle = `rgba(255,255,255,${Math.random() * 0.04})`; x.fillRect(Math.random() * 1024, Math.random() * 1024, 2, 2); }
  x.strokeStyle = "rgba(255,255,255,0.75)"; x.lineWidth = 10; x.beginPath(); x.arc(512, 512, 190, 0, 7); x.stroke();
  x.fillStyle = "#ffd23f"; x.font = "bold 120px Anton, Impact, sans-serif"; x.textAlign = "center"; x.fillText("FIGHT", 512, 500); x.fillStyle = "#ffffff"; x.fillText("NIGHT", 512, 620);
  x.strokeStyle = "#c8323c"; x.lineWidth = 26; x.strokeRect(14, 14, 996, 996);
});
const apronTex = () => mk(2048, 256, (x) => { x.fillStyle = "#14192a"; x.fillRect(0, 0, 2048, 256); x.fillStyle = "#ffd23f"; x.font = "bold 150px Anton, Impact, sans-serif"; x.textAlign = "center"; x.fillText("CITY UNDER-20  FIGHT NIGHT", 1024, 185); });

const Ropes: React.FC<{ push: number; pushZ: number }> = ({ push, pushZ }) => {
  const h = RS / 2 - 0.15;
  const m = useMemo(() => ({ r: std({ color: "#f2f2f4", roughness: 0.5 }), red: std({ color: "#d22a36", roughness: 0.5 }), blue: std({ color: "#2a5bd2", roughness: 0.5 }) }), []);
  const corners: [number, number][] = [[-h, -h], [h, -h], [h, h], [-h, h]];
  const pb = Math.round(push * 40) / 40, pz = Math.round(pushZ * 20) / 20;
  const tubes = useMemo(() => [0.42, 0.78, 1.14].map((y) => corners.map(([x0, z0], i) => {
    const [x1, z1] = corners[(i + 1) % 4];
    const pts: THREE.Vector3[] = [];
    for (let k = 0; k <= 16; k++) {
      const u = k / 16; let x = x0 + (x1 - x0) * u; const z = z0 + (z1 - z0) * u;
      if (i === 1) { const d = Math.abs(z - pz); x += pb * Math.max(0, 1 - d / 1.8) ** 2 * (y < 1 ? 1 : 0.7); }
      pts.push(new THREE.Vector3(x, y, z));
    }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 32, 0.035, 8, false);
  })), [pb, pz]);
  return (
    <group>
      {tubes.map((row, j) => row.map((g, i) => <mesh key={j + "-" + i} geometry={g} material={j === 1 ? (i % 2 ? m.red : m.blue) : m.r} castShadow />))}
      {corners.map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <mesh material={m.r} position={[0, 0.65, 0]} castShadow><cylinderGeometry args={[0.07, 0.07, 1.3, 12]} /></mesh>
          <B s={[0.24, 1.0, 0.24]} p={[0, 0.75, 0]} m={i === 0 ? m.red : i === 2 ? m.blue : m.r} />
        </group>
      ))}
    </group>
  );
};

const Hole: React.FC<{ t: number }> = ({ t }) => {
  const a = t - SLAM;
  const shards = useMemo(() => { const r = rng(41); return Array.from({ length: 11 }, (_, i) => ({ a: (i / 11) * Math.PI * 2 + r() * 0.3, d: 0.55 + r() * 0.25, w: 0.35 + r() * 0.25, rot: r() * 6 })); }, []);
  const chips = useMemo(() => { const r = rng(5); return Array.from({ length: 36 }, () => ({ a: r() * 6.28, sp: 1 + r() * 2.5, up: 1.5 + r() * 2.5, s: 0.03 + r() * 0.05 })); }, []);
  const puffs = useMemo(() => { const r = rng(9); return Array.from({ length: 22 }, () => ({ a: r() * 6.28, sp: 0.5 + r() * 1.4, s: 0.5 + r() * 0.7 })); }, []);
  const mt = useMemo(() => ({ pit: new THREE.MeshBasicMaterial({ color: "#07050c" }), mat: std({ color: "#3b4f7a", roughness: 0.8 }), chip: std({ color: "#c9c4d6" }), crack: new THREE.MeshBasicMaterial({ color: "#0b0a12" }) }), []);
  const cracks = useMemo(() => { const r = rng(3); return Array.from({ length: 9 }, () => ({ a: r() * 6.28, l: 1.0 + r() * 1.3 })); }, []);
  if (a < 0) return null;
  const open = ip(a, [0, 0.5], [0.15, 1], Easing.out(Easing.cubic));
  return (
    <group position={[HOLE_X, RH + 0.006, RZ]}>
      <mesh rotation={[-Math.PI / 2, 0, 0]} scale={[open, open, 1]} material={mt.pit}><circleGeometry args={[0.62, 28]} /></mesh>
      {cracks.map((c, i) => <mesh key={i} rotation={[-Math.PI / 2, 0, -c.a]} position={[Math.cos(c.a) * (0.55 + c.l * open * 0.5), 0.002, Math.sin(c.a) * (0.55 + c.l * open * 0.5)]} material={mt.crack}><planeGeometry args={[c.l * open, 0.035]} /></mesh>)}
      {shards.map((s, i) => { const tilt = 0.9 * open; return (
        <group key={i} position={[Math.cos(s.a) * s.d * open * 0.9, -0.04 * open, Math.sin(s.a) * s.d * open * 0.9]} rotation={[0, -s.a, 0]}>
          <mesh material={mt.mat} rotation={[0, 0, -tilt]} position={[-0.1, -0.1 * open, 0]} castShadow><boxGeometry args={[0.3, 0.05, s.w]} /></mesh>
        </group>); })}
      {a < 2.5 && chips.map((c, i) => { const y = Math.max(0, c.up * a - 4.9 * a * a); const r = 0.3 + c.sp * a; return <mesh key={"c" + i} material={mt.chip} position={[Math.cos(c.a) * r, y, Math.sin(c.a) * r]} rotation={[a * 9 + i, a * 7, 0]}><dodecahedronGeometry args={[c.s, 0]} /></mesh>; })}
      {a < 3.5 && puffs.map((u, i) => { const e = 1 - Math.exp(-a * 2.5); const r = 0.3 + u.sp * e * 1.6; const op = Math.max(0, 0.75 - a * 0.22); const sz = u.s * (0.6 + e * 1.4);
        return <Billboard key={"p" + i} position={[Math.cos(u.a) * r, 0.15 + e * 0.35, Math.sin(u.a) * r]}><mesh><planeGeometry args={[sz, sz]} /><meshBasicMaterial map={smokeTex ?? undefined} color="#d8d0e6" transparent opacity={op} depthWrite={false} /></mesh></Billboard>; })}
    </group>
  );
};

const Shock: React.FC<{ age: number; at: [number, number, number]; axis?: "x" | "y" }> = ({ age, at, axis = "x" }) => {
  if (age < 0 || age > 1.2) return null;
  return (
    <group position={at} rotation={axis === "x" ? [0, Math.PI / 2, 0] : [-Math.PI / 2, 0, 0]}>
      {[0, 0.1, 0.22].map((d, i) => { const a = age - d; if (a <= 0) return null; const r = 0.15 + a * 3.2; const op = Math.max(0, 0.9 - a * 1.4);
        return <mesh key={i} scale={[r, r, 1]}><ringGeometry args={[0.92, 1, 64]} /><meshBasicMaterial color="#ffffff" transparent opacity={op} depthWrite={false} side={THREE.DoubleSide} /></mesh>; })}
    </group>
  );
};

const Beam: React.FC<{ p: [number, number, number]; tgt: [number, number, number]; color: string; op: number; len?: number; rad?: number }> = ({ p, tgt, color, op, len = 9, rad = 1.6 }) => {
  const q = useMemo(() => { const d = new THREE.Vector3(...tgt).sub(new THREE.Vector3(...p)).normalize(); return new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, -1, 0), d); }, [p.join(), tgt.join()]);
  return (
    <group position={p} quaternion={q}>
      <mesh position={[0, -len / 2, 0]}><coneGeometry args={[rad, len, 32, 1, true]} /><meshBasicMaterial color={color} transparent opacity={op} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} /></mesh>
    </group>
  );
};

// ---------------- shots ----------------
type Shot = { a: number; b: number; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const HX = (t: number) => heroX(t), BX = (t: number) => brickX(t);
const SHOTS: Shot[] = [
  { a: 0, b: 3.4, cam: (u) => ({ pos: V(-6.5 + u * 3.2, 5.2 - u * 2.6, 10.5 - u * 2.8), tgt: V(0, 1.2, RZ), fov: 50 }) },
  { a: 3.4, b: 6.0, cam: (u, t) => ({ pos: V(BX(t) - 2.4, RH + 0.45, RZ + 1.1), tgt: V(BX(t), RH + 1.9, RZ), fov: 48, roll: 0.04 }) },
  { a: 6.0, b: 8.0, cam: (u, t) => ({ pos: V(BX(t) - 4.0, 1.6, RZ + 3.5 - u * 0.4), tgt: V(BX(t) - 0.3, 1.6, RZ), fov: 40 }) },
  { a: 8.0, b: 9.6, cam: (u, t) => ({ pos: V(BX(t) - 2.0 + u * 0.15, RH + 2.45, RZ + 0.7), tgt: V(BX(t), RH + 2.35, RZ), fov: 40, roll: -0.05 }) },
  { a: 9.6, b: 11.4, cam: (u, t) => ({ pos: V(HX(t) + 1.7 - u * 0.2, RH + 1.7, RZ + 0.6), tgt: V(HX(t), RH + 1.6, RZ), fov: 38 }) },
  { a: 11.4, b: 12.6, cam: (u) => ({ pos: V(0, RH + 1.4, RZ + 5.2 - u * 0.6), tgt: V(0, RH + 1.3, RZ), fov: 46 }) },
  { a: 12.6, b: 15.3, cam: (u, t) => { const a = -0.3 + u * 0.9; return { pos: V(Math.sin(a) * 3.4, RH + 1.5, RZ + Math.cos(a) * 3.4), tgt: V(-0.2, RH + 1.4, RZ), fov: 42 }; } },
  { a: 15.3, b: 19.0, cam: (u) => ({ pos: V(-0.3 - u * 0.4, RH + 0.9, RZ + 2.4), tgt: V(-0.3, RH + 1.3, RZ), fov: 40, roll: 0.03 }) },
  { a: 19.0, b: 20.4, cam: (u, t) => ({ pos: V(BX(t) - 2.2, RH + 1.4, RZ - 1.6 + u * 0.2), tgt: V(BX(t), RH + 1.9, RZ), fov: 40 }) },
  { a: 20.4, b: 23.4, cam: (u) => ({ pos: V(-0.05 + u * 0.1, RH + 1.95, RZ + 1.15 - u * 0.1), tgt: V(-0.05, RH + 1.75, RZ - 0.25), fov: 34 }) },
  { a: 23.4, b: 25.0, cam: (u) => ({ pos: V(-2.1, 2.05, 2.6 + u * 0.15), tgt: V(-4.2, 1.35, 2.6), fov: 56 }) },
  { a: 25.0, b: 27.2, cam: (u, t) => ({ pos: V(BX(t) - 1.4, RH + 1.95, RZ + 0.9), tgt: V(BX(t), RH + 2.1, RZ - 0.1), fov: 40 }) },
  { a: 27.2, b: 30.0, cam: (u, t) => ({ pos: V(BX(t) - 0.3, RH + 0.8, RZ + 2.3), tgt: V(BX(t) - 0.6, RH + 2.0, RZ), fov: 56, roll: 0.05 }) },
  { a: 30.0, b: 32.2, cam: (u) => ({ pos: V(-2.4, RH + 2.6, RZ + 3.4), tgt: V(HOLE_X, RH + 0.4, RZ), fov: 46 }) },
  { a: 32.2, b: 35.0, cam: (u) => ({ pos: V(-0.6, RH + 1.9, RZ + 2.4 - u * 0.15), tgt: V(-0.3, RH + 0.5, RZ), fov: 48 }) },
  { a: 35.0, b: 39.2, cam: (u) => ({ pos: V(1.2 - u * 0.3, RH + 1.5, RZ + 2.1), tgt: V(-0.6, RH + 1.3, RZ), fov: 50 }) },
  { a: 39.2, b: 41.6, cam: (u) => ({ pos: V(-2.1, RH + 1.5, RZ + 1.4), tgt: V(0.6, RH + 1.4, RZ), fov: 48 }) },
  { a: 41.6, b: 43.4, cam: (u) => ({ pos: V(1.0, RH + 1.3, RZ + 1.6), tgt: V(2.4, RH + 0.8, RZ), fov: 42 }) },
  { a: 43.4, b: 48.0, cam: (u, t) => ({ pos: V(HX(t) + 1.5 - u * 0.4, RH + 0.6, RZ + 1.8), tgt: V(HX(t), RH + 1.9, RZ), fov: 48, roll: -0.04 }) },
  { a: 48.0, b: 60.1, cam: (u) => ({ pos: V(-2 + u * 2, 3 + u * 6, 8 + u * 8), tgt: V(0, 1.5 + u, RZ - 1), fov: 50 }) },
];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------------- world ----------------
const World: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const sweep = ip(t, [0, 12], [1, 0.25]);
  const cheer = Math.max(ip(t, [BELL - 0.3, BELL], [0, 0.6]) * ip(t, [JAB1, CATCH], [1, 0.4]), ip(t, [WIN, WIN + 0.6], [0, 1]));
  const stunned = ip(t, [CATCH, CATCH + 0.5], [0, 1]) * ip(t, [WIN - 0.3, WIN], [1, 0]);
  const phones = Math.max(ip(t, [0, 1], [0.7, 0.7]) * ip(t, [10, 12], [1, 0.2]), ip(t, [CATCH + 1.5, CATCH + 3], [0, 0.9]));
  const pushB = ip(t, [TAP + 0.6, TAP + 1.1], [0, 0.6], Easing.out(Easing.quad)) * ip(t, [TAP + 1.1, TAP + 2.2], [1, 0.25]);
  const tdax = mixPose({ ...STAND, headX: -0.15, lookY: 0.3 }, { rSh: [-2.6, 0.2, -0.3], rEl: 0.2, lSh: [-2.5, 0, 0.3], lEl: 0.3, mouth: 2.1, blink: -0.5 }, Math.max(ip(t, [CATCH + 0.6, CATCH + 1.0], [0, 1]) * ip(t, [25.5, 26.2], [1, 0]), ip(t, [WIN, WIN + 0.5], [0, 1])));
  const tmira = mixPose({ ...STAND, headX: -0.15, lookY: 0.3 }, { lSh: [-2.1, 0.5, 0.2], lEl: 2.3, rSh: [-2.1, -0.5, -0.2], rEl: 2.3, mouth: 1.7, blink: -0.5, headX: -0.05 }, Math.max(ip(t, [SLAM + 0.4, SLAM + 0.9], [0, 1]) * ip(t, [LIFT1, LIFT1 + 0.6], [1, 0]), ip(t, [CATCH + 0.9, CATCH + 1.3], [0, 1]) * ip(t, [25.5, 26], [1, 0])));
  const mats = useMemo(() => ({ mat: std({ map: matTex(), roughness: 0.75 }), apron: std({ map: apronTex(), roughness: 0.8 }), dark: std({ color: "#0f1220" }), step: std({ color: "#2a2e3e" }) }), []);
  const flash = ip(t, [SLAM, SLAM + 0.05, SLAM + 0.4], [0, 1, 0]) + ip(t, [CATCH, CATCH + 0.04, CATCH + 0.35], [0, 1, 0]);
  return (
    <>
      <color attach="background" args={["#08080d"]} />
      <fog attach="fog" args={["#100d18", 10, 40]} />
      <ambientLight intensity={0.4} color="#c9ccff" />
      <hemisphereLight args={["#aab2ff", "#3a2a20", 0.55]} />
      <spotLight position={[0, 9.5, RZ]} angle={0.55} penumbra={0.6} intensity={220} distance={20} color="#fff3e0" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0015} target-position={[0, RH, RZ]} />
      <spotLight position={[-6, 7, RZ + 6]} angle={0.4} penumbra={0.8} intensity={60} distance={25} color="#ffd9b0" target-position={[0, 1.4, RZ]} />
      <spotLight position={[6, 7, RZ - 5]} angle={0.4} penumbra={0.8} intensity={50} distance={25} color="#8fb0ff" target-position={[0, 1.4, RZ]} />
      <pointLight position={[HOLE_X, RH + 0.3, RZ]} intensity={ip(t, [SLAM, SLAM + 0.3, SLAM + 3], [0, 6, 0])} color="#ff9a4a" distance={5} />
      <pointLight position={[0, RH + 2, RZ]} intensity={flash * 5} color="#ffffff" distance={8} />
      <Beam p={[0, 9.5, RZ]} tgt={[0, RH, RZ]} color="#fff0d8" op={0.06} len={9.2} rad={3.2} />
      {[-1, 1].map((s) => { const a = t * 0.9 * s + s; return <Beam key={s} p={[s * 9, 12, -6]} tgt={[Math.sin(a) * 6, 0, RZ + Math.cos(a) * 3]} color={s > 0 ? "#6f8dff" : "#ff5a8a"} op={0.07 * sweep} len={18} rad={1.4} />; })}
      <group scale={WS}><GymRoom /></group>
      <group scale={WS}><Crowd lookUp={0.25} panic={Math.max(cheer, stunned * 0.3)} phones={phones} t={t} /></group>
      {/* ring */}
      <group position={[0, 0, RZ]}>
        <mesh material={mats.apron} position={[0, RH / 2, RS / 2 + 0.01]}><planeGeometry args={[RS, RH]} /></mesh>
        <B s={[RS, RH - 0.02, RS]} p={[0, (RH - 0.02) / 2, 0]} m={mats.dark} />
        <mesh material={mats.mat} rotation={[-Math.PI / 2, 0, 0]} position={[0, RH, 0]} receiveShadow><planeGeometry args={[RS, RS]} /></mesh>
        <B s={[1.0, 0.25, 0.6]} p={[-RS / 2 - 0.5, 0.125, 1.6]} m={mats.step} />
        <group position={[0, RH, 0]}><Ropes push={pushB} pushZ={0} /></group>
      </group>
      <Hole t={t} />
      <Shock age={t - CATCH} at={[-0.05, RH + 1.72, RZ - 0.25]} />
      <Shock age={t - SLAM} at={[HOLE_X, RH + 0.05, RZ]} axis="y" />
      <Shock age={t - TAP} at={[-0.2, RH + 1.45, RZ - 0.2]} />
      {/* fighters */}
      <Char3 pose={heroPose(t)} look={HERO3} t={f} position={[heroX(t), RH, RZ]} rotationY={Math.PI / 2} />
      <group position={[brickX(t), RH + brickY(t), RZ]} rotation={[0, 0, brickRotZ(t)]}>
        <Char3 pose={brickPose(t)} look={BRICK3} t={f} rotationY={-Math.PI / 2} scale={1.28} />
      </group>
      {/* ringside */}
      <Char3 pose={tdax} look={DAX3} t={f} position={DAX_P} rotationY={1.25} />
      <Char3 pose={tmira} look={MIRA3} t={f} position={MIRA_P} rotationY={1.6} scale={0.9} />
    </>
  );
};

export const Ep4Demo: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30;
  const s = shotAt(t);
  const u = (t - s.a) / (s.b - s.a);
  const c = s.cam(u, t);
  // shake on impacts
  const shk = ip(t, [CATCH, CATCH + 0.5], [0.07, 0]) + ip(t, [SLAM, SLAM + 0.9], [0.14, 0]) + ip(t, [TAP + 0.6, TAP + 1.1], [0.05, 0]) + (t > JAB1 && t < 19 ? 0.006 : 0);
  const pos = c.pos.clone().add(V(Math.sin(f * 2.7) * shk, Math.cos(f * 3.3) * shk, 0));
  // punch-in at each cut
  const fov = c.fov * (1 + 0.06 * Math.exp(-(t - s.a) * 8));
  const flash = ip(t, [SLAM, SLAM + 0.05, SLAM + 0.3], [0, 0.7, 0]) + ip(t, [CATCH, CATCH + 0.04, CATCH + 0.25], [0, 0.6, 0]) + ip(t, [BELL, BELL + 0.04, BELL + 0.3], [0, 0.35, 0]);
  const endFade = ip(t, [57.2, 58.5], [0, 0.85]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.05, far: 120 }}>
        <Env />
        <Cam pos={pos} tgt={c.tgt} fov={fov} roll={c.roll ?? 0} />
        <World t={t} f={f} />
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
          <Bloom intensity={1.0} luminanceThreshold={0.75} luminanceSmoothing={0.2} mipmapBlur />
          <Noise opacity={0.03} />
          <Vignette eskil={false} offset={0.25} darkness={0.7} />
        </EffectComposer>
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <AbsoluteFill style={{ background: "#000", opacity: endFade }} />
      <BigText text="FIGHT NIGHT" at={0.5} size={210} dur={2.6} />
      <BigText text="BRICK  41-0" at={4.0} size={170} color="#ff4b4b" y={260} rot={-3} dur={2.4} />
      <BigText text="ROUND 1" at={BELL + 0.1} size={180} dur={1.3} />
      <BigText text="2 FINGERS" at={CATCH + 0.6} size={190} y={300} dur={2.4} />
      <BigText text="ONE HAND" at={GRAB + 0.8} size={180} y={300} rot={3} dur={2.2} />
      <BigText text="1%" at={TAP + 0.15} size={300} color="#ffe02e" dur={1.8} />
      <BigText text="FULL VIDEO SOON" at={55.0} size={150} y={0} rot={-3} dur={5.0} />
      <Audio src={staticFile("ep4/sfx/demo.wav")} />
      <Audio src={staticFile("ep4/sfx/demo_music.wav")} volume={0.55} />
    </AbsoluteFill>
  );
};
