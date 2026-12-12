import React from "react";
import { AbsoluteFill, Audio, interpolate, Easing, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, KID3, GRANDPA3, MAN3 } from "./three/Char3";
import { Env, Cam, Room } from "./three/Scene2";
import { Hospital, XRay, BoneLab, Lab, HouseNight, Cutaway, Space, Bathroom, Cockpit, Lying, MOM3 } from "./three/Sets2";
import { Captions, BigText, Word } from "../ep2/Engine";
import words from "./words2.json";
import gp from "./grandpa_bones.json";

const LEAD = 0.3;
const SPLIT = 21.3;       // narration audio is split here for grandpa's line
const GP_AT = 21.6;       // grandpa line starts (story seconds)
const SHIFT = 8.0;        // narration after SPLIT is delayed by this much
export const P2_FRAMES = Math.round((61.65 + SHIFT + LEAD + 1.1) * 30);
const A = (a: number) => (a < SPLIT ? a : a + SHIFT); // narration-audio time -> story time

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

type Scene = "hosp" | "xray" | "hosp2" | "window" | "reveal" | "lab" | "house" | "cut" | "gpA" | "gpB" | "space" | "bone" | "gauge" | "night1" | "teeth" | "man" | "breathe" | "jet" | "pj";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const SHOTS: Shot[] = [
  { a: -1, b: 2.6, s: "hosp", cam: (u) => ({ pos: V(1.8 - u * 0.6, 1.7 - u * 0.2, 2.4 - u * 0.8), tgt: V(0, 0.95, 0), fov: 40 }) },
  { a: 2.6, b: 5.0, s: "xray", cam: (u) => ({ pos: V(0.2 - u * 0.2, 0.05, 2.3 - u * 0.4), tgt: V(0, 0, 0), fov: 40 }) },
  { a: 5.0, b: 7.5, s: "hosp2", cam: (u) => ({ pos: V(0.4 + u * 0.4, 1.8, 4.0 - u * 0.3), tgt: V(0.2, 1.4, 0), fov: 44 }) },
  { a: 7.5, b: 9.8, s: "window", cam: (u) => ({ pos: V(-0.2 + u * 0.3, 1.3, 1.4 - u * 0.4), tgt: V(1.4, 1.45, -2.3), fov: 44 }) },
  { a: 9.8, b: 11.9, s: "reveal", cam: (u) => ({ pos: V(0.3, 0.8 + u * 0.1, 2.8 - u * 0.3), tgt: V(1.9, 1.8, 0.7), fov: 42, roll: 0.04 }) },
  { a: 11.9, b: 16.3, s: "lab", cam: (u) => { const an = 0.4 + u * 0.9; return { pos: V(Math.sin(an) * 7, 2.6 - u * 0.6, Math.cos(an) * 7), tgt: V(0.4, 1.5, 0), fov: 44 }; } },
  { a: 16.3, b: 18.9, s: "house", cam: (u) => ({ pos: V(4.5 - u * 1.2, 1.5, 7.5 - u * 0.5), tgt: V(1.2, 1.1, 0), fov: 44 }) },
  { a: 18.9, b: GP_AT, s: "cut", cam: (u) => ({ pos: V(1.2 - u * 0.6, 1.4, 8.6 - u * 0.8), tgt: V(-0.6, -0.9, 0), fov: 46 }) },
  { a: GP_AT, b: 25.4, s: "gpA", cam: (u) => ({ pos: V(-1.75 + u * 0.1, 1.35, -0.55 + u * 0.1), tgt: V(-0.15, 1.95, -0.05), fov: 44 }) },
  { a: 25.4, b: A(22.8), s: "gpB", cam: (u) => ({ pos: V(-2.4 + u * 0.2, 1.5, 2.1 - u * 0.3), tgt: V(-0.65, 1.15, -0.45), fov: 44 }) },
  { a: A(22.8), b: A(26.4), s: "space", cam: (u) => ({ pos: V(0.4 - u * 0.6, 1.2, 5.2 - u * 0.8), tgt: V(0, 0.4, 0), fov: 42 }) },
  { a: A(26.4), b: A(31.6), s: "bone", cam: (u) => { const an = -0.5 + u * 1.0; return { pos: V(Math.sin(an) * 4.6, 2.2, Math.cos(an) * 4.6), tgt: V(0, 1.6, 0), fov: 42 }; } },
  { a: A(31.6), b: A(34.8), s: "gauge", cam: (u) => ({ pos: V(-1.25 - u * 0.05, 2.62, -1.35 - u * 0.2), tgt: V(-1.6, 2.7, -2.36), fov: 34 }) },
  { a: A(34.8), b: A(37.4), s: "night1", cam: (u) => ({ pos: V(-0.6 - u * 0.4, 1.9 - u * 0.2, 0.9 - u * 0.4), tgt: V(-1.8, 0.75, -1.45), fov: 40 }) },
  { a: A(37.4), b: A(41.9), s: "teeth", cam: (u) => ({ pos: V(0.75 - u * 0.1, 1.3, -1.05), tgt: V(0, 1.2, -0.3), fov: 46 }) },
  { a: A(41.9), b: A(48.5), s: "man", cam: (u) => ({ pos: V(2.0 - u * 0.3, 1.7, 3.4 - u * 0.4), tgt: V(0.2, 1.0, -0.6), fov: 46 }) },
  { a: A(48.5), b: A(52.4), s: "breathe", cam: (u) => ({ pos: V(-1.25 - u * 0.15, 1.95 - u * 0.15, -0.35 - u * 0.15), tgt: V(-2.1, 0.8, -1.45), fov: 40 }) },
  { a: A(52.4), b: A(58.5), s: "jet", cam: (u, t) => ({ pos: V(0, 1.95, 2.3 - u * 0.2), tgt: V(0, 1.75, 0), fov: 46, roll: Math.sin(t * 1.3) * 0.25 }) },
  { a: A(58.5), b: 99, s: "pj", cam: (u) => ({ pos: V(0.4 - u * 1.2, 1.8 - u * 0.3, 1.6 - u * 1.2), tgt: V(-1.9, 0.8, -1.45), fov: 42 }) },
];

const kidLook = (age: number) => ({ ...KID3 });
const gpMouth = (t: number) => {
  const i = Math.floor((t - GP_AT) * 30);
  const env = (gp as any).env as number[];
  if (i < 0 || i >= env.length) return 0;
  return env[i] > 0.12 ? 1.5 + env[i] * 0.7 : 0;
};

const BedroomLights: React.FC<{ night?: boolean; purple?: number }> = ({ night = true, purple = 0.4 }) => (
  <>
    <color attach="background" args={[night ? "#0d0a18" : "#cfe0f0"]} />
    <ambientLight intensity={night ? 0.3 : 0.6} color={night ? "#a9a0ff" : "#ffffff"} />
    <hemisphereLight args={[night ? "#8a7dff" : "#ffffff", "#2a1a10", night ? 0.45 : 0.7]} />
    <directionalLight position={[1.3, 3.2, -4]} intensity={night ? 0.9 : 2.2} color={night ? "#9fb4ff" : "#fff6e0"} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} />
    <spotLight position={[0.5, 3.8, 3]} angle={0.7} penumbra={0.8} intensity={night ? 9 : 14} color="#ffffff" distance={14} target-position={[-0.8, 0.8, -1]} />
    <pointLight position={[-1.6, 0.6, -0.6]} intensity={purple} color="#a03cff" distance={5} />
  </>
);

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  const a = t < GP_AT ? t : t - SHIFT;
  if (s === "hosp" || s === "hosp2") return (
    <>
      <color attach="background" args={["#cfe7e4"]} />
      <ambientLight intensity={0.7} /><hemisphereLight args={["#ffffff", "#8fb0a8", 0.6]} />
      <directionalLight position={[3, 5, 3]} intensity={2} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} />
      <Hospital f={f} doctorTalk={s === "hosp2" ? 1 : 0} showPeople={s === "hosp2"} />
    </>
  );
  if (s === "xray") return (<><color attach="background" args={["#05070c"]} /><ambientLight intensity={0.4} /><XRay u={ip(t, [2.6, 3.4], [0, 1], Easing.out(Easing.cubic))} /></>);
  if (s === "window" || s === "reveal") {
    const turn = s === "reveal" ? ip(t, [9.9, 10.5], [0, 1], Easing.inOut(Easing.sin)) : 0;
    return (
      <>
        <BedroomLights night={false} purple={0} />
        <Room v={0} hit={-1} />
        <Char3 pose={{ headX: -0.1, lSh: [-0.6, 0, 0.1], lEl: 0.8, blink: 0 }} look={kidLook(6)} position={[1.3, 0, -1.75]} rotationY={Math.PI - turn * 2.4} scale={0.6} t={f} />
        {s === "window" && <Char3 pose={{ lSh: [-0.9, 0.6, 0.2], rSh: [-0.9, -0.6, -0.2], lEl: 1.6, rEl: 1.6, strain: 0.3 }} look={MOM3} position={[2.7, 0, 0.6]} rotationY={-2.5} scale={0.92} t={f} />}
        {s === "reveal" && <Char3 pose={{ rSh: [-2.5, 0, -0.5 + Math.sin(f * 0.4) * 0.15], rEl: 0.4, headX: 0.1, mouth: 0 }} look={GRANDPA3} position={[2.1, 0, 0.8]} rotationY={-1.1} scale={0.94} t={f} />}
      </>
    );
  }
  if (s === "lab") {
    const red = t > 15.0 ? 1 : 0;
    const spin = t < 15 ? (t - 11.9) * 7 : (15 - 11.9) * 7 + (1 - Math.exp(-(t - 15) * 1.2)) * 4;
    return (<><color attach="background" args={["#0b0e16"]} /><ambientLight intensity={0.35} /><hemisphereLight args={["#7fa8ff", "#101018", 0.4]} /><directionalLight position={[4, 8, 5]} intensity={1.2} castShadow /><Lab spin={spin} red={red} f={f} /></>);
  }
  if (s === "house") return (<><ambientLight intensity={0.25} color="#8090ff" /><hemisphereLight args={["#5060c0", "#101018", 0.4]} /><directionalLight position={[9, 9, -10]} intensity={0.8} color="#b8c8ff" castShadow /><HouseNight cartX={ip(t, [16.3, 18.9], [4.8, 1.6])} f={f} /></>);
  if (s === "cut") return (<><ambientLight intensity={0.35} color="#a9a0ff" /><directionalLight position={[2, 5, 6]} intensity={1.2} castShadow /><Cutaway bolts={Math.floor(ip(t, [19.3, 21.0], [0, 4.99]))} f={f} kid={kidLook(6)} /></>);
  if (s === "gpA" || s === "gpB") {
    const point = ip(t, [GP_AT + 4.7, GP_AT + 5.2], [0, 1]);
    const gpPose: Pose = { bend: 0.22, headX: 0.25, rSh: [-1.0 + Math.sin(f * 0.15) * 0.15 - point * 0.1, 0, -0.25 - point * 0.2], rEl: 0.8 - point * 0.6, lSh: [0, 0, 0.12], mouth: gpMouth(t), lookY: -0.3 };
    return (
      <>
        <BedroomLights night purple={0.5} />
        <Room v={ip(t, [GP_AT + 5.2, GP_AT + 7], [0, 0.011])} hit={-1} />
        <Char3 pose={{ y: -0.62, lHip: [-1.45, 0, 0.12], rHip: [-1.45, 0, -0.12], lKn: 1.5, rKn: 1.5, lSh: [-0.3, 0, 0.15], rSh: [-0.3, 0, -0.15], lEl: 0.6, rEl: 0.6, headX: -0.3, lookY: 0.6, blink: -0.1 }} look={kidLook(6)} position={[-1.2, 0.48, -0.85]} rotationY={0.5} scale={0.6} t={f} />
        <Char3 pose={gpPose} look={GRANDPA3} position={[-0.15, 0, -0.05]} rotationY={-2.1} scale={0.94} t={f} />
      </>
    );
  }
  if (s === "space") return (<><ambientLight intensity={0.15} /><directionalLight position={[6, 4, 5]} intensity={2.4} castShadow /><Space f={f} /></>);
  if (s === "bone") {
    const wy = ip(a, [26.5, 27.4], [6, 3.0], Easing.in(Easing.cubic));
    const thick = ip(a, [26.4, 26.9], [0.8, 0.55]) * 0 + (a < 27.5 ? 0.6 : ip(a, [27.5, 29.2], [0.6, 1.45], Easing.out(Easing.back(1.4))));
    const top = 1.7 + 1.2; // bone top
    return (<><color attach="background" args={["#0b0e16"]} /><ambientLight intensity={0.4} /><spotLight position={[2, 6, 4]} angle={0.5} penumbra={0.7} intensity={40} castShadow target-position={[0, 1.6, 0]} /><pointLight position={[-3, 2, 2]} color="#7fa8ff" intensity={4} /><BoneLab thick={thick} weightY={Math.max(top, wy)} glow={ip(a, [27.5, 28.0, 29.5], [0, 1, 0.3])} /></>);
  }
  if (s === "gauge" || s === "night1" || s === "breathe" || s === "pj") {
    const age = s === "pj" ? 0.8 : s === "breathe" ? 0.72 : 0.62;
    const v = s === "pj" ? 0.09 : s === "breathe" ? 0.05 : 0.011;
    const gulp = s === "breathe" ? (Math.sin(f * 0.42) > 0.2 ? 1.7 : 0.5) : 0;
    const kp: Pose = s === "pj" ? { blink: 1, strain: 0, mouth: 0 } : s === "breathe" ? { blink: -0.15, strain: 1, mouth: gulp, lookY: 0.4 } : { blink: s === "night1" ? 0.4 : 0.95, strain: 0.4 };
    return (
      <>
        <BedroomLights night purple={0.4 + v * 8} />
        <Room v={v} hit={-1} />
        <Lying look={kidLook(8)} pose={kp} scale={age} feet={[-0.6, 0.76 - (s === "night1" ? ip(t, [A(34.8), A(36)], [0, 0.03]) : 0), -1.45]} f={f} />
        <mesh position={[-1.05, 0.73, -1.45]}><boxGeometry args={[1.0, 0.07, 1.25]} /><meshStandardMaterial color="#3f4ab8" roughness={0.95} /></mesh>
        {s === "breathe" && [0, 1, 2].map((i) => { const ph = ((f + i * 23) % 70) / 70; return <mesh key={i} position={[-2.25 - ph * 0.12, 1.05 - ph * 0.15, -1.6 + i * 0.12]}><sphereGeometry args={[0.025, 10, 8]} /><meshStandardMaterial color="#bfe4ff" transparent opacity={0.85 * (1 - ph)} roughness={0} /></mesh>; })}
      </>
    );
  }
  if (s === "teeth") {
    const j = Math.sin(f * 1.7) * 0.06;
    return (<><color attach="background" args={["#dfe9ef"]} /><ambientLight intensity={0.6} /><directionalLight position={[2, 4, 3]} intensity={2} castShadow /><Bathroom />
      <Char3 pose={{ rSh: [-1.85 + j, 0.35, -0.1], rEl: 2.0 + j, lSh: [0, 0, 0.15], strain: 0.9, mouth: 1, bend: 0.05, lKn: 0.15, rKn: 0.15, y: -0.03 }} look={kidLook(7)} position={[0, 0, -0.35]} rotationY={Math.PI - 0.7} scale={0.64} t={f} prop="brush" />
    </>);
  }
  if (s === "man") {
    const walk = ip(a, [41.9, 44.0], [0, 1]);
    const fall = ip(a, [44.4, 45.3], [0, 1], Easing.in(Easing.quad));
    const sw = Math.sin(f * 0.3) * 0.45 * (1 - ip(a, [43.8, 44.0], [0, 1]));
    const mp: Pose = { lHip: [sw, 0, 0.03], rHip: [-sw, 0, -0.03], lKn: Math.abs(sw) * 0.5 + fall * 0.4, rKn: Math.abs(sw) * 0.5 + fall * 0.4, lSh: [-sw * 0.6, 0, 0.12 + fall * 0.6], rSh: [sw * 0.6, 0, -0.12 - fall * 0.6], strain: ip(a, [43.6, 44.3], [0, 1]), blink: fall > 0.3 ? 1 : ip(a, [43.8, 44.4], [0, 0.6]), mouth: a > 43.8 ? 1.7 : 0, headX: -0.2 * fall };
    return (
      <>
        <BedroomLights night purple={0.9} />
        <Room v={0.05} hit={-1} />
        <Char3 pose={{ y: -0.62, lHip: [-1.45, 0, 0.12], rHip: [-1.45, 0, -0.12], lKn: 1.5, rKn: 1.5, headX: 0.05, lookX: 0.7, blink: a > 44.5 ? -0.4 : 0, mouth: a > 44.5 ? 1.6 : 0 }} look={kidLook(7)} position={[-1.3, 0.48, -0.9]} rotationY={0.7} scale={0.68} t={f} />
        <group position={[2.8 - walk * 2.1, 0, 0.5]} rotation={[0, -Math.PI / 2 + 0.2, 0]}>
          <group rotation={[-fall * 1.5, 0, 0]}><Char3 pose={mp} look={MAN3} t={f} /></group>
        </group>
      </>
    );
  }
  if (s === "jet") {
    const sh = Math.sin(f * 2.3) * 0.03;
    return (<><ambientLight intensity={0.8} /><directionalLight position={[3, 6, 4]} intensity={2.2} castShadow /><Cockpit f={f} pose={{ y: -0.6 + sh, lHip: [-1.4, 0, 0.12], rHip: [-1.4, 0, -0.12], lKn: 1.3, rKn: 1.3, lSh: [-0.9, 0, 0.2], rSh: [-0.7, 0, -0.2], lEl: 0.9, rEl: 1.1, strain: 1, headX: 0.15 + sh, blink: 0.4 }} /></>);
  }
  return null;
};

const splitWords = (ws: Word[], lo: number, hi: number) => ws.filter((w) => w.s >= lo && w.s < hi);

export const Ep3Part2: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, 72) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  const heavy = shot.s === "jet" ? 0.03 : shot.s === "man" && t > A(44.4) && t < A(45.6) ? 0.06 * Math.exp(-(t - A(45.3)) * 3) : 0.004;
  pos = pos.clone().add(V(Math.sin(f * 2.9) * heavy + Math.sin(f * 0.13) * 0.02, Math.cos(f * 3.7) * heavy + Math.sin(f * 0.17) * 0.015, 0));
  const all = (words as any).words as Word[];
  const T0 = LEAD;
  const stamp = t > 15.0 && t < 16.3;
  const flash = ip(t, [14.97, 15.0, 15.3], [0, 0.5, 0]) + ip(t, [A(27.45), A(27.5), A(27.8)], [0, 0.4, 0]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.03, far: 150 }}>
        <Env />
        <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
        <World s={shot.s} t={t} f={f} />
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
          <Bloom intensity={0.8} luminanceThreshold={0.85} luminanceSmoothing={0.2} mipmapBlur />
          <Noise opacity={0.035} />
          <Vignette eskil={false} offset={0.25} darkness={0.7} />
        </EffectComposer>
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      {stamp && <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}><div style={{ fontFamily: "Anton, Impact, sans-serif", fontSize: 200, color: "#e0242f", border: "16px solid #e0242f", padding: "0 40px", transform: `rotate(-12deg) scale(${ip(t, [15.0, 15.12], [2, 1])})`, opacity: 0.92, background: "rgba(255,255,255,0.15)" }}>FUNDING CUT</div></AbsoluteFill>}
      <BigText text="2 MONTHS EARLY" at={T0 + 0.5} size={150} dur={2.0} y={-300} />
      <BigText text="PENCIL-THIN" at={T0 + 2.9} size={170} dur={2.0} y={-320} color="#ffffff" />
      <BigText text="ONE FALL = BROKEN HIP" at={T0 + 5.3} size={120} dur={2.1} y={-320} color="#ff3b5c" />
      <BigText text="NO GOING OUTSIDE" at={T0 + 7.8} size={130} dur={1.9} y={-320} />
      <BigText text="GRANDPA ILYA" at={T0 + 10.1} size={150} dur={1.8} y={-320} color="#ffffff" />
      <BigText text="UNDER YOUR BED" at={T0 + 19.4} size={140} dur={2.1} y={-330} color="#c79bff" />
      <BigText text="0 G = BONE LOSS" at={T0 + A(23.2)} size={140} dur={2.6} y={-320} />
      <BigText text="WOLFF'S LAW" at={T0 + A(29.4)} size={180} dur={2.2} y={-320} color="#ffd23f" />
      <BigText text="NIGHT 1 · 1.1 G" at={T0 + A(32.0)} size={140} dur={2.6} y={-330} color="#ffffff" />
      <BigText text="YEAR 1 · 2G" at={T0 + A(37.6)} size={160} dur={2.0} y={-330} />
      <BigText text="YEAR 2 · 5G" at={T0 + A(42.0)} size={160} dur={2.0} y={-330} color="#ff8a3b" />
      <BigText text="YEAR 4 · 9G" at={T0 + A(52.5)} size={170} dur={2.2} y={-330} color="#ff3b5c" />
      <BigText text="8 HOURS." at={T0 + A(58.6)} size={170} dur={1.6} y={-330} color="#ffffff" />
      <BigText text="IN PAJAMAS." at={T0 + A(60.3)} size={170} dur={1.6} y={-160} rot={3} />
      <Captions words={splitWords(all, 0, SPLIT)} offset={T0} />
      <Captions words={(gp as any).words as Word[]} offset={T0 + GP_AT} />
      <Captions words={splitWords(all, SPLIT, 999)} offset={T0 + SHIFT} />
      <Sequence from={Math.round(T0 * 30)} durationInFrames={Math.round(SPLIT * 30)}><Audio src={staticFile("ep3/part2.mp3")} /></Sequence>
      <Sequence from={Math.round((T0 + GP_AT) * 30)}><Audio src={staticFile("ep3/grandpa/bones.mp3")} volume={1.1} /></Sequence>
      <Sequence from={Math.round((T0 + SPLIT + SHIFT) * 30)}><Audio src={staticFile("ep3/part2.mp3")} startFrom={Math.round(SPLIT * 30)} /></Sequence>
      <Audio src={staticFile("ep3/sfx/part2.wav")} />
      <Audio src={staticFile("ep3/sfx/part2_music.wav")} volume={0.5} />
    </AbsoluteFill>
  );
};
