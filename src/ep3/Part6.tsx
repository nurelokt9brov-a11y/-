import React from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, HERO3_SCHOOL, MIRA3, GRANDPA3, Look3 } from "./three/Char3";
import { Env, Cam } from "./three/Scene2";
import { HouseNight, Machine, Lying } from "./three/Sets2";
import { Sparks } from "./three/Gym";
import { SUIT3, SuitLight } from "./three/Sets5";
import { Basement, Dial, LockDoor, PowerBox, stairPos, STEPS } from "./three/Sets6";
import { BigText, Word } from "../ep2/Engine";
import { makeTL, TLAudio } from "./Timeline";
import words from "./words6.json";

const LEAD = 0.3;
const TL = makeTL(69.76, [
  { at: 7.65, line: "grandpa/take" },
  { at: 43.6, line: "hero/gotyou" },
  { at: 43.6, line: "grandpa/promised" },
  { at: 43.6, line: "hero/watching" },
]);
const A = TL.A;
export const P6_FRAMES = Math.round((TL.total + LEAD + 1.4) * 30);
const L = (k: string) => TL.lines.find((l) => l.key === k)!;
const LT = L("grandpa/take"), L1 = L("hero/gotyou"), L2 = L("grandpa/promised"), L3 = L("hero/watching");

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const HERO: Look3 = { ...HERO3_SCHOOL };
const GP: Look3 = { ...GRANDPA3 };
const MACH: [number, number, number] = [1.9, 0, -0.9];
const GP_FLOOR: [number, number, number] = [0.9, 0.17, 0.35];

type Scene = "lock" | "base" | "take" | "dial" | "machine" | "flat" | "gpfloor" | "house" | "stairs" | "knees" | "step" | "gray" | "gotyou" | "promised" | "watching" | "lift" | "climb" | "power" | "die" | "sit";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const heroDown = (t: number) => { const u = ip(t, [A(28.4), A(39.4)], [0, 1]); const k = (STEPS - 1) * (1 - u); const i = Math.floor(k), fr = k - i; const p0 = stairPos(Math.min(STEPS - 1, i)), p1 = stairPos(Math.max(0, i - 1)); return { x: p0[0] + (p1[0] - p0[0]) * fr * (u >= 1 ? 0 : 1), y: (u >= 1 ? 0 : p0[1] + (p1[1] - p0[1]) * fr) + 0.025, u }; };
const heroUp = (t: number) => { const u = ip(t, [A(48.3), A(56.6)], [0, 1]); const k = u * (STEPS - 1); const i = Math.floor(k), fr = k - i; const p0 = stairPos(i), p1 = stairPos(Math.min(STEPS - 1, i + 1)); return { x: p0[0] + (p1[0] - p0[0]) * fr, y: p0[1] + (p1[1] - p0[1]) * fr + 0.025 }; };

const SHOTS: Shot[] = [
  { a: -1, b: A(2.84), s: "lock", cam: (u) => ({ pos: V(0.75 - u * 0.1, 0.85, 0.85 - u * 0.15), tgt: V(0.25, 0.65, 0), fov: 38 }) },
  { a: A(2.84), b: LT.t0 - 0.15, s: "base", cam: (u) => ({ pos: V(-1.2 + u * 0.6, 1.6, 3.6 - u * 0.5), tgt: V(1.0, 1.2, -0.6), fov: 46 }) },
  { a: LT.t0 - 0.15, b: A(7.66), s: "take", cam: () => ({ pos: V(0.0, 1.75, 2.1), tgt: V(0.9, 1.65, -0.2), fov: 38 }) },
  { a: A(7.66), b: A(10.38), s: "dial", cam: (u) => ({ pos: V(0.1, 0.1, 1.9 - u * 0.4), tgt: V(0, 0, 0), fov: 40 }) },
  { a: A(10.38), b: A(16.24), s: "machine", cam: (u, t) => ({ pos: V(-0.3 + u * 0.4, 2.2, 3.6 - u * 0.5), tgt: V(1.6, 1.2, -0.8), fov: 50, roll: Math.sin(t * 2) * 0.03 }) },
  { a: A(16.24), b: A(22.7), s: "flat", cam: (u) => ({ pos: V(-0.9 - u * 0.3, 2.0, 3.6), tgt: V(-1.3, 0.1, 0.9), fov: 46 }) },
  { a: A(22.7), b: A(24.4), s: "gpfloor", cam: () => ({ pos: V(1.3, 1.15, 2.4), tgt: V(0.9, 0.25, 0.35), fov: 44 }) },
  { a: A(24.4), b: A(28.38), s: "house", cam: (u) => ({ pos: V(5.8 - u * 0.8, 1.5, 8.0 - u * 0.6), tgt: V(-0.8, 1.4, -1.0), fov: 44 }) },
  { a: A(28.38), b: A(32.0), s: "stairs", cam: (u, t) => { const h = heroDown(t); return { pos: V(h.x + 1.6, h.y + 1.3, 0.6), tgt: V(h.x - 0.1, h.y + 1.1, -2.1), fov: 46 }; } },
  { a: A(32.0), b: A(35.0), s: "knees", cam: (u, t) => { const h = heroDown(t); return { pos: V(h.x + 0.9, h.y + 0.55, -1.1), tgt: V(h.x, h.y + 0.5, -2.1), fov: 42 }; } },
  { a: A(35.0), b: A(39.64), s: "step", cam: (u, t) => { const h = heroDown(t); return { pos: V(h.x + 2.2, h.y + 1.0, 0.4), tgt: V(h.x, h.y + 0.9, -2.1), fov: 46 }; } },
  { a: A(39.64), b: L1.t0 - 0.15, s: "gray", cam: (u, t) => ({ pos: V(0.3, 1.45, 1.3 - u * 0.25), tgt: V(-0.75, 1.35, -0.2), fov: 36 }) },
  { a: L1.t0 - 0.15, b: L2.t0 - 0.1, s: "gotyou", cam: () => ({ pos: V(-1.4, 1.0, 1.1), tgt: V(0.3, 0.6, 0.6), fov: 42 }) },
  { a: L2.t0 - 0.1, b: L3.t0 - 0.1, s: "promised", cam: () => ({ pos: V(0.25, 1.05, -0.3), tgt: V(0.45, 0.3, 0.35), fov: 40 }) },
  { a: L3.t0 - 0.1, b: A(43.61), s: "watching", cam: () => ({ pos: V(0.05, 1.1, -0.45), tgt: V(0.45, 0.9, 1.05), fov: 44 }) },
  { a: A(43.61), b: A(48.16), s: "lift", cam: (u) => ({ pos: V(0.3, 1.5, 3.2 - u * 0.6), tgt: V(0.3, 1.25, 0.3), fov: 42 }) },
  { a: A(48.16), b: A(56.88), s: "climb", cam: (u, t) => { const h = heroUp(t); return { pos: V(h.x + 1.3, h.y + 1.0, 0.2), tgt: V(h.x - 0.3, h.y + 0.9, -2.1), fov: 48 }; } },
  { a: A(56.88), b: A(62.5), s: "power", cam: (u) => ({ pos: V(7.4 - u * 0.3, 1.6, 3.8), tgt: V(4.4, 1.3, 2.6), fov: 40 }) },
  { a: A(62.5), b: A(65.6), s: "die", cam: (u) => ({ pos: V(-1.0, 1.4, 3.4 - u * 0.4), tgt: V(1.8, 1.3, -0.9), fov: 44 }) },
  { a: A(65.6), b: 999, s: "sit", cam: (u) => ({ pos: V(6.5 - u * 1.0, 2.0, 9.5 - u * 0.5), tgt: V(-1.0, 1.0, -1.0), fov: 44 }) },
];

const Carry: React.FC<{ f: number; walk?: number; strain?: number }> = ({ f, walk = 0, strain = 0.6 }) => {
  const sw = Math.sin(f * 0.12) * 0.3 * walk;
  const hp: Pose = { lSh: [-1.25, 0.25, 0.1], rSh: [-1.25, -0.25, -0.1], lEl: 0.7, rEl: 0.7, lHip: [sw, 0, 0.03], rHip: [-sw, 0, -0.03], lKn: Math.max(0, -sw) + 0.15, rKn: Math.max(0, sw) + 0.15, strain, mouth: 1, blink: 0.25, bend: -0.05 };
  return (
    <group>
      <Char3 pose={hp} look={HERO} t={f} />
      <Lying look={GP} pose={{ blink: 0.6, headX: -0.3, lSh: [0, 0, 0.6], rSh: [0, 0, -0.2], lKn: 0.4, rKn: 0.4 }} scale={0.62} feet={[0.55, 1.12, 0.45]} f={f} />
    </group>
  );
};
const BaseLights: React.FC<{ red?: number; dim?: number }> = ({ red = 0, dim = 1 }) => (<>
  <ambientLight intensity={0.25 * dim} color="#9a90ff" /><hemisphereLight args={["#6a5aa0", "#1a1010", 0.35 * dim]} />
  <pointLight position={[MACH[0], 1.4, MACH[2] + 1.2]} color={red > 0.5 ? "#ff2a3a" : "#a03cff"} intensity={(4 + red * 6) * dim} distance={9} />
</>);

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  if (s === "lock") return (<><ambientLight intensity={0.15} color="#8090ff" /><spotLight position={[1.5, 1.6, 2.2]} angle={0.35} penumbra={0.4} intensity={20} color="#fff1c0" target-position={[0.25, 0.65, 0]} castShadow /><LockDoor cut={ip(t, [A(1.2), A(2.2)], [0, 1])} f={f} /></>);
  if (s === "base" || s === "take" || s === "machine" || s === "flat" || s === "gpfloor" || s === "die" || s === "gray" || s === "gotyou" || s === "promised" || s === "watching" || s === "lift" || s === "stairs" || s === "knees" || s === "step" || s === "climb") {
    const red = t > A(8.6) && t < A(65) ? 1 : 0;
    const off = s === "die" ? ip(t, [A(62.6), A(64.8)], [0, 1]) : 0;
    const spin = t < A(8.6) ? t * 2 : t * 2 + (t - A(8.6)) * (t - A(8.6)) * 0.8 * (1 - off);
    const shake = red ? (s === "machine" ? 0.02 : 0.008) * (1 - off) : 0;
    const gpStand = s === "base" || s === "take";
    const gpPose: Pose = s === "take" ? { rSh: [-1.0, -0.4, -0.1], rEl: 0.6, mouth: TL.mouth("grandpa/take", t), blink: 0.1, headX: -0.05, strain: 0.3 } : { lSh: [-0.2, 0, 0.5], rSh: [-0.2, 0, -0.5], blink: 0.2, strain: 0.2 };
    const flatT = ip(t, [A(16.3), A(16.7)], [0, 1], Easing.in(Easing.quad));
    const crawl = ip(t, [A(19.3), A(22.6)], [0, 1]);
    const h = heroDown(t);
    return (<>
      <BaseLights red={red} dim={1 - off * 0.8} />
      <Basement f={f} broken={s === "climb" ? 1 : s === "step" ? 0.3 : 0} shake={shake} glow={1 - off} />
      <group position={MACH} scale={0.7}><Machine spin={spin} red={red} off={off} /></group>
      {gpStand && <Char3 pose={gpPose} look={GP} position={[0.9, 0, -0.2]} rotationY={-0.6} scale={0.94} t={f} />}
      {(s === "gpfloor" || s === "gray" || s === "gotyou" || s === "promised" || s === "watching" || s === "stairs" || s === "knees" || s === "step") && <Lying look={GP} pose={{ blink: s === "promised" ? 0.45 : 0.3, strain: 0.8, mouth: TL.mouth("grandpa/promised", t) || (s === "gpfloor" ? 1 : 0), lSh: [-0.4 + Math.sin(f * 0.3) * 0.2 * (s === "gpfloor" ? 1 : 0), 0, 0.6], rSh: [0, 0, -0.4], headX: -0.2, headY: s === "promised" ? -0.5 : 0 }} scale={0.94} feet={[GP_FLOOR[0] + 1.2, GP_FLOOR[1], GP_FLOOR[2]]} f={f} />}
      {(s === "base" || s === "take") && [0, 1, 2].map((i) => <SuitLight key={i} p={[-3.0 + i * 0.5, 0, 0.4 + (i % 2) * 0.7]} ry={1.6 - i * 0.15} f={f} i={i} walk={0.3} />)}
      {(s === "machine" || s === "flat") && [0, 1, 2].map((i) => <group key={i} position={[-2.0 + i * 0.7 - crawl * 1.4, 0, 0.3 + i * 0.6]}>
        {flatT < 1 && s === "machine" ? <SuitLight p={[0, 0, 0]} ry={1.6 - i * 0.15} f={f} i={i} walk={0} /> :
          <group position={[0, 0.1, 0]} rotation={[Math.PI / 2, 0, -Math.PI / 2]}><Char3 pose={{ lSh: [-2.8 + Math.sin(f * 0.25 + i) * 0.4 * crawl, 0, 0.3], rSh: [-2.8 - Math.sin(f * 0.25 + i) * 0.4 * crawl, 0, -0.3], strain: 1, mouth: 1, blink: 0.3, headX: -0.6 }} look={SUIT3} scale={0.95} t={f} /></group>}
      </group>)}
      {(s === "stairs" || s === "knees" || s === "step") && <Char3 pose={{ lHip: [Math.sin(f * 0.07) * 0.4, 0, 0.03], rHip: [-Math.sin(f * 0.07) * 0.4, 0, -0.03], lKn: 0.4 + Math.max(0, Math.sin(f * 0.07)) * 0.5, rKn: 0.4 + Math.max(0, -Math.sin(f * 0.07)) * 0.5, bend: 0.25, lSh: [-0.3, 0, 0.4], rSh: [-0.5, 0, -0.3], lEl: 0.5, rEl: 0.6, strain: 1, mouth: 1, blink: 0.35, headX: 0.15 }} look={HERO} position={[h.x, h.y, -2.1]} rotationY={Math.PI / 2} scale={0.8} t={f} />}
      {s === "gray" && <Char3 pose={{ strain: 1, mouth: 1, blink: 0.45, headX: 0.1, bend: 0.2 }} look={HERO} position={[-0.75, 0, -0.2]} rotationY={0.6} scale={0.8} t={f} />}
      {(s === "gotyou" || s === "promised" || s === "watching") && <Char3 pose={{ lHip: [-1.2, 0, 0.1], rHip: [0.3, 0, -0.1], lKn: 1.8, rKn: 2.2, y: -0.5, bend: 0.35, lSh: [-1.0, 0, 0.2], rSh: [-0.9, 0, -0.2], lEl: 0.5, rEl: 0.5, mouth: TL.mouth("hero/gotyou", t) || TL.mouth("hero/watching", t), blink: 0.3, headX: 0.4, strain: 0.5 }} look={HERO} position={[0.45, 0, 1.05]} rotationY={Math.PI + 0.3} scale={0.8} t={f} />}
      {s === "lift" && <group position={[0.15, 0, 0.6]} scale={0.8}><Carry f={f} strain={ip(t, [A(43.7), A(45.5)], [1, 0.4])} /></group>}
      {s === "climb" && <group position={[heroUp(t).x, heroUp(t).y, -2.1]} rotation={[0, -Math.PI / 2, 0]} scale={0.8}><Carry f={f} walk={1} strain={1} /></group>}
      {s === "die" && Array.from({ length: 8 }, (_, i) => { const ph = ((t - A(62.5)) * 0.4 + i * 0.13) % 1; return <mesh key={i} position={[MACH[0] + Math.sin(i * 2.1) * 0.5, 1.6 + ph * 1.4, MACH[2] + Math.cos(i) * 0.4]} scale={0.3 + ph * 0.8}><sphereGeometry args={[0.5, 10, 8]} /><meshStandardMaterial color="#8a8494" transparent opacity={0.35 * (1 - ph) * off} depthWrite={false} /></mesh>; })}
    </>);
  }
  if (s === "house" || s === "power" || s === "sit") {
    const squash = s === "house" ? ip(t, [A(24.4), A(28.3)], [0.1, 0.8]) : s === "power" ? 0.85 : ip(t, [A(65.6), A(67)], [0.85, 0.3]);
    const sink = s === "sit" ? ip(t, [A(66.2), A(69.4)], [0, 1.6], Easing.inOut(Easing.sin)) : 0;
    const pulled = ip(t, [A(60.1), A(61.9)], [0, 1]);
    return (<><ambientLight intensity={0.25} color="#8090ff" /><hemisphereLight args={["#5060c0", "#101018", 0.4]} /><directionalLight position={[9, 9, -10]} intensity={0.8} color="#b8c8ff" castShadow />
      <HouseNight cartX={100} f={f} squash={squash} sink={sink} purple={s === "sit" ? ip(t, [A(65.6), A(66.5)], [1, 0]) : 1} />
      <group position={[4.5, 0, 2.3]}><PowerBox pulled={pulled} f={f} /></group>
      {s === "power" && <>
        <Char3 pose={{ lSh: [-2.0 + Math.sin(f * 0.8) * 0.3 * (pulled > 0 && pulled < 1 ? 1 : 0), 0, 0.2], rSh: [-1.8, 0, -0.2], lEl: 0.5, rEl: 0.6, strain: 0.8, mouth: 1, blink: 0.2, bend: -0.05 }} look={MIRA3} position={[4.5, 0, 2.95]} rotationY={Math.PI} scale={0.8} t={f} />
        {[0, 1, 2].map((i) => <Sparks key={i} age={t - A(60.1) - i * 0.5} at={[4.4 + i * 0.1, 1.5, 2.55]} n={30} />)}
        <pointLight position={[5.2, 1.8, 3.6]} color="#ffd9a0" intensity={3} distance={4} />
      </>}
      {s === "sit" && <Char3 pose={{ y: -0.6, lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, lSh: [-1.0, 0.3, 0.1], rSh: [-1.0, -0.3, -0.1], lEl: 0.8, rEl: 0.8, blink: 0.4 }} look={HERO} position={[2.2, -0.3, 2.0]} rotationY={-0.6} scale={0.8} t={f} />}
      {s === "sit" && <Lying look={GP} pose={{ blink: 0.6 }} scale={0.62} feet={[3.3, 0.14, 2.5]} f={f} />}
    </>);
  }
  if (s === "dial") return (<><color attach="background" args={["#0a0810"]} /><ambientLight intensity={0.35} /><spotLight position={[1, 2, 3]} intensity={10} angle={0.5} penumbra={0.6} /><Dial turn={ip(t, [A(8.4), A(9.7)], [0.33, 1], Easing.inOut(Easing.cubic))} red={ip(t, [A(8.6), A(9.7)], [0, 1])} />
    <group position={[0.75, 0.25, 0.35]} rotation={[0, 0, ip(t, [A(8.4), A(9.7)], [0.3, -1.8], Easing.inOut(Easing.cubic))]}><mesh position={[0.18, 0, 0]}><capsuleGeometry args={[0.1, 0.35, 6, 12]} /><meshStandardMaterial color="#f0dccb" /></mesh></group></>);
  return null;
};

export const Ep3Part6: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, TL.total + 1) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  const heavy = t > A(8.6) && t < A(62.6) ? (shot.s === "machine" ? 0.03 : 0.008) : shot.s === "sit" ? 0.01 : 0.003;
  pos = pos.clone().add(V(Math.sin(f * 2.9) * heavy + Math.sin(f * 0.13) * 0.02, Math.cos(f * 3.7) * heavy + Math.sin(f * 0.17) * 0.015, 0));
  const T0 = LEAD;
  const gray = shot.s === "gray" ? ip(t, [A(39.8), A(42.8)], [0, 1]) : 0;
  const redTint = shot.s === "machine" ? 0.06 : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter: gray ? `saturate(${1 - gray * 0.8}) contrast(${1 + gray * 0.2})` : undefined }}>
        <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.02, far: 200 }}>
          <Env />
          <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
          <World s={shot.s} t={t} f={f} />
          <EffectComposer multisampling={4}>
            <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
            <Bloom intensity={0.8} luminanceThreshold={0.8} luminanceSmoothing={0.2} mipmapBlur />
            <Noise opacity={0.04} />
            <Vignette eskil={false} offset={0.25} darkness={0.7} />
          </EffectComposer>
        </ThreeCanvas>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(40,40,40,0) 25%, rgba(70,70,70,0.95) 70%)", opacity: gray }} />
      <AbsoluteFill style={{ background: "#ff1030", opacity: redTint, mixBlendMode: "multiply" }} />
      <BigText text="2:14 AM" at={T0 + 0.1} size={160} dur={2.4} y={-330} color="#ffffff" />
      <BigText text="MAX: 100" at={T0 + A(10.6)} size={140} dur={1.8} y={-330} color="#ffffff" />
      <BigText text="200 G" at={T0 + A(13.3)} size={220} dur={1.2} y={-300} color="#ff3b5c" />
      <BigText text="300 G" at={T0 + A(14.6)} size={260} dur={1.6} y={-300} color="#ff3b5c" />
      <BigText text="AGE 81" at={T0 + A(24.5)} size={150} dur={1.6} y={-330} color="#ffffff" />
      <BigText text="120 G" at={T0 + A(30.4)} size={200} dur={1.4} y={-320} color="#ff9f1c" />
      <BigText text="150 G" at={T0 + A(33.3)} size={210} dur={1.4} y={-320} color="#ff6b3c" />
      <BigText text="1 ELEPHANT / LEG" at={T0 + A(35.6)} size={120} dur={2.2} y={-330} />
      <BigText text="200 G" at={T0 + A(38.2)} size={240} dur={1.4} y={-320} color="#ff3b5c" />
      <BigText text="81 YEARS OF STUBBORN" at={T0 + A(53.6)} size={110} dur={2.6} y={-330} />
      <TLAudio tl={TL} file="ep3/part6.mp3" words={(words as any).words as Word[]} lead={T0} />
      <Audio src={staticFile("ep3/sfx/part6.wav")} />
      <Audio src={staticFile("ep3/sfx/part6_music.wav")} volume={0.5} />
    </AbsoluteFill>
  );
};
