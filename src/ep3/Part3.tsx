import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, Look3, KID3, HERO3_SCHOOL, MIRA3, DAX3, GRANDPA3 } from "./three/Char3";
import { Env, Cam, Room } from "./three/Scene2";
import { Machine } from "./three/Sets2";
import { Hallway, DoorSlab, DeskPencil, Cafeteria, Tray, BusStop, Track, Sketchbook, MiraDesk, EXTRAS, slothDrawing } from "./three/Sets3";
import { BigText, Word } from "../ep2/Engine";
import { makeTL, TLAudio } from "./Timeline";
import words from "./words3.json";

const LEAD = 0.3;
const TL = makeTL(56.27, [
  { at: 20.3, line: "dax/race" },
  { at: 40.9, line: "mira/marathon" },
  { at: 46.0, line: "hero/sleep" },
  { at: 50.9, line: "mira/slow" },
]);
const A = TL.A;
export const P3_FRAMES = Math.round((TL.total + LEAD + 1.2) * 30);
const L = (k: string) => TL.lines.find((l) => l.key === k)!;

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const SUIT3: Look3 = { skin: "#d8c8b8", pants: "#121218", shirt: "#18181f", sleeves: true, hair: "buzz", hairColor: "#111", glasses: true, shoes: "#000" };
const KIDS: Look3 = { ...KID3, shirt: "#e9c46a", pants: "#3b3f52" };

// sitting on a 0.475 bench: returns pose + y offset for scale s
const sit = (s: number, p: Pose = {}): [Pose, number] => [{ lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, lSh: [-0.6, 0, 0.12], rSh: [-0.6, 0, -0.12], lEl: 1.0, rEl: 1.0, ...p }, 0.5 - 0.93 * s];

type Scene = "out" | "door" | "pencil" | "juice" | "slow" | "name" | "daxline" | "track" | "tray" | "mira" | "miranight" | "marathon" | "swear" | "suits" | "sleep" | "draw" | "slowline" | "pillow" | "flat";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const LD = L("dax/race"), LM = L("mira/marathon"), LH = L("hero/sleep"), LS = L("mira/slow");
const SHOTS: Shot[] = [
  { a: -1, b: A(6.2), s: "out", cam: (u, t) => ({ pos: V(-6 + t * 0.9 + 0.5, 1.4, 4.2), tgt: V(-6 + t * 0.9 + 1.5, 1.0, -0.2), fov: 42 }) },
  { a: A(6.2), b: A(9.6), s: "door", cam: (u) => ({ pos: V(1.9 - u * 0.3, 1.35, 0.5 - u * 0.2), tgt: V(-0.1, 1.0, -0.8), fov: 46 }) },
  { a: A(9.6), b: A(11.9), s: "pencil", cam: (u) => ({ pos: V(0.25, 0.55 - u * 0.1, 0.9 - u * 0.15), tgt: V(0, 0.08, 0), fov: 34 }) },
  { a: A(11.9), b: A(14.1), s: "juice", cam: (u) => ({ pos: V(1.9, 0.7, 1.9), tgt: V(0.4, 1.6, -0.2), fov: 52, roll: -0.05 }) },
  { a: A(14.1), b: A(18.1), s: "slow", cam: (u) => ({ pos: V(3.6 - u * 0.4, 1.45, 0.7), tgt: V(0, 1.25, 0.3), fov: 42 }) },
  { a: A(18.1), b: LD.t0 - 0.2, s: "name", cam: (u) => ({ pos: V(-1.3 + u * 0.3, 1.5, 2.3), tgt: V(0.9, 1.35, -1.2), fov: 44 }) },
  { a: LD.t0 - 0.2, b: A(20.31), s: "daxline", cam: (u) => ({ pos: V(2.6 - u * 0.4, 1.5, 3.2 - u * 0.3), tgt: V(-0.4, 1.15, -0.5), fov: 42 }) },
  { a: A(20.31), b: A(26.4), s: "track", cam: (u, t) => { const x = -14 + (t - A(20.31)) * 6.5; return { pos: V(x + 1.5, 1.2, 4.5), tgt: V(x + 0.6, 1.1, 0), fov: 40 }; } },
  { a: A(26.4), b: A(32.5), s: "tray", cam: (u) => ({ pos: V(3.2 - u * 0.5, 1.5, 4.8 - u * 0.5), tgt: V(0.6, 1.0, 1.8), fov: 42 }) },
  { a: A(32.5), b: A(37.4), s: "mira", cam: (u) => ({ pos: V(-0.1, 1.35, 1.9 - u * 0.3), tgt: V(-0.05, 1.05, -0.7), fov: 40 }) },
  { a: A(37.4), b: LM.t0 - 0.2, s: "miranight", cam: (u) => ({ pos: V(-1.7 + u * 0.15, 1.2, -0.95), tgt: V(0, 1.1, 0.2), fov: 46 }) },
  { a: LM.t0 - 0.2, b: A(40.91), s: "marathon", cam: (u) => ({ pos: V(-0.9 + u * 0.15, 1.3, 1.1), tgt: V(-0.1, 1.15, -0.75), fov: 38 }) },
  { a: A(40.91), b: A(43.5), s: "swear", cam: (u) => ({ pos: V(1.4 - u * 0.2, 1.35, -0.2), tgt: V(-0.5, 1.45, -0.6), fov: 38 }) },
  { a: A(43.5), b: LH.t0 - 0.2, s: "suits", cam: (u) => ({ pos: V(0, 1.4, 6.2 - u * 0.8), tgt: V(0, 1.3, 0), fov: 42 }) },
  { a: LH.t0 - 0.2, b: A(46.01), s: "sleep", cam: (u) => ({ pos: V(0.55, 1.3, 0.6), tgt: V(0.35, 1.25, -0.75), fov: 34 }) },
  { a: A(46.01), b: LS.t0 - 0.2, s: "draw", cam: (u) => ({ pos: V(0.4, 1.9 - u * 0.2, 1.0 - u * 0.15), tgt: V(0.45, 0, 0), fov: 40 }) },
  { a: LS.t0 - 0.2, b: A(50.91), s: "slowline", cam: (u) => ({ pos: V(0.1, 1.4, 1.8 - u * 0.2), tgt: V(-0.05, 1.0, -0.6), fov: 40 }) },
  { a: A(50.91), b: A(53.3), s: "pillow", cam: (u) => ({ pos: V(-1.4, 1.35, -0.2), tgt: V(-2.3, 0.65, -1.3), fov: 40 }) },
  { a: A(53.3), b: 999, s: "flat", cam: (u) => ({ pos: V(-1.0, 1.4, 0.6), tgt: V(-1.4, 1.25, -0.6), fov: 40 }) },
];

const Lights: React.FC<{ bg?: string; sun?: number; night?: boolean }> = ({ bg = "#cfe0f0", sun = 2.2, night }) => (
  <>
    <color attach="background" args={[bg]} />
    <ambientLight intensity={night ? 0.3 : 0.65} color={night ? "#a9a0ff" : "#ffffff"} />
    <hemisphereLight args={[night ? "#8a7dff" : "#ffffff", "#5a4030", night ? 0.45 : 0.6]} />
    <directionalLight position={[4, 8, 5]} intensity={night ? 0.9 : sun} color={night ? "#9fb4ff" : "#fff3e0"} castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} />
  </>
);

const walkPose = (f: number, amp = 0.45, speed = 0.3): Pose => { const sw = Math.sin(f * speed) * amp; return { lHip: [sw, 0, 0.03], rHip: [-sw, 0, -0.03], lKn: Math.max(0, -sw) * 0.8, rKn: Math.max(0, sw) * 0.8, lSh: [-sw * 0.7, 0, 0.12], rSh: [sw * 0.7, 0, -0.12], lEl: 0.3, rEl: 0.3 }; };
const runPose = (f: number): Pose => { const sw = Math.sin(f * 0.75) * 1.0; return { bend: 0.25, lHip: [sw, 0, 0.03], rHip: [-sw, 0, -0.03], lKn: 0.4 + Math.max(0, -sw) * 1.2, rKn: 0.4 + Math.max(0, sw) * 1.2, lSh: [-sw * 1.1, 0, 0.15], rSh: [sw * 1.1, 0, -0.15], lEl: 1.4, rEl: 1.4, strain: 0.3, mouth: 0 }; };

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  const drawing = useMemo(() => new THREE.MeshStandardMaterial({ map: slothDrawing(), side: THREE.DoubleSide, roughness: 0.6 }), []);
  const slothTex = useMemo(() => { const c = document.createElement("canvas"); c.width = 512; c.height = 192; const x = c.getContext("2d")!; x.fillStyle = "#e0242f"; x.font = "bold 150px 'Comic Sans MS', cursive"; x.textAlign = "center"; x.fillText("SLOTH", 256, 150); const tt = new THREE.CanvasTexture(c); tt.colorSpace = THREE.SRGBColorSpace; return tt; }, []);
  if (s === "out") {
    const x = -6 + t * 0.9; const hop = Math.abs(Math.sin(t * 2.4)) * 0.7;
    return (<><BusStop bus={false} /><Lights bg="#9fd0ff" /><Char3 pose={{ ...walkPose(f, 0.6, 0.24), blink: -0.3, mouth: hop > 0.5 ? 1.6 : 0, lSh: [0, 0, 0.9 * Math.min(1, hop * 2)], rSh: [0, 0, -0.9 * Math.min(1, hop * 2)] }} look={KIDS} position={[x, hop, 0.2]} rotationY={Math.PI / 2} scale={0.6} t={f} /></>);
  }
  if (s === "door") {
    const pull = ip(t, [A(7.85), A(8.3)], [0, 1], Easing.out(Easing.back(2)));
    return (<><Lights bg="#efe6d2" /><Hallway door />
      <DoorSlab p={[0.55 * (1 - pull) + 0.35 * pull, 1.2 + pull * 0.05, -1.86 + pull * 1.1]} r={[0, -pull * 0.5, pull * 0.12]} />
      <Char3 pose={{ rSh: [-1.0 - pull * 0.3, 0, -0.1], rEl: 0.6, lSh: [-1.2, 0, 0.1], lEl: 0.4, blink: pull > 0.5 ? -0.45 : 0, mouth: pull > 0.5 ? 1.8 : 0, headX: -0.05 }} look={KIDS} position={[-0.25, 0, -0.35 + pull * 0.35]} rotationY={Math.PI - 0.9 - pull * 0.8} scale={0.62} t={f} />
    </>);
  }
  if (s === "pencil") return (<><Lights bg="#efe6d2" /><DeskPencil snap={t < A(10.3) ? -1 : ip(t, [A(10.3), A(11.6)], [0.001, 1])} /></>);
  if (s === "juice") {
    const j = t < A(12.3) ? 0 : ip(t, [A(12.3), A(12.75)], [0.01, 1]) + ip(t, [A(12.75), A(14.0)], [0, 0.9]);
    const [p, y] = sit(0.62, { rSh: [-1.3, 0, -0.1], rEl: 0.5, headX: -0.4 * Math.min(1, j), blink: j > 0.5 ? -0.4 : 0, mouth: j > 0.8 ? 1.7 : 0 });
    return (<><Lights bg="#e8efe4" /><Cafeteria f={f} juice={j} extras={false} /><Char3 pose={p} look={KIDS} position={[0.4, y, -0.75]} scale={0.62} t={f} /></>);
  }
  if (s === "slow" || s === "name") {
    const rush = (i: number) => ((f * (0.09 + i * 0.012) + i * 3) % 14) - 7;
    return (<><Lights bg="#efe6d2" /><Hallway />
      {s === "slow" && <Char3 pose={{ ...walkPose(f, 0.25, 0.07), blink: 0.4 }} look={HERO3_SCHOOL} position={[0.6 - (t - A(14.1)) * 0.12, 0, 0.3]} rotationY={Math.PI / 2} scale={0.78} t={f} />}
      {s === "slow" && EXTRAS.slice(0, 5).map((lk, i) => <Char3 key={i} pose={walkPose(f + i * 10, 0.7, 0.55)} look={lk} position={[Math.min(2.6, i % 2 ? rush(i) : -rush(i)), 0, i % 2 ? 1.3 : -0.9]} rotationY={i % 2 ? Math.PI / 2 : -Math.PI / 2} scale={0.74} t={f} />)}
      {s === "name" && <>
        <mesh position={[0.3, 1.5, -1.49]}><planeGeometry args={[1.6, 0.6]} /><meshBasicMaterial transparent map={slothTex} /></mesh>
        <Char3 pose={{ blink: 0.4, headX: 0.05 }} look={HERO3_SCHOOL} position={[-1.1, 0, -0.6]} rotationY={Math.PI - 0.6} scale={0.78} t={f} />
        {EXTRAS.slice(0, 3).map((lk, i) => <Char3 key={i} pose={{ rSh: [-1.5, 0.3, -0.2], rEl: 0.1, mouth: Math.sin(f * 0.6 + i) > 0 ? 1.8 : 0.5, blink: 0.6, bend: Math.sin(f * 0.5 + i) * 0.08 }} look={lk} position={[1.7 + i * 0.7, 0, 0.6 - i * 0.2]} rotationY={-1.9} scale={0.74} t={f} />)}
      </>}
    </>);
  }
  if (s === "daxline") {
    const [hp, hy] = sit(0.78, { blink: 0.45, headY: -0.3 });
    return (<><BusStop /><Lights bg="#9fd0ff" />
      <Char3 pose={hp} look={HERO3_SCHOOL} position={[0.5, hy, -1.0]} scale={0.78} t={f} />
      <Char3 pose={{ rSh: [-1.5, 0.3, -0.25], rEl: 0.05, lSh: [-0.4, 0, 0.3], lEl: 1.5, mouth: TL.mouth("dax/race", t), bend: -0.05, headX: -0.05 }} look={DAX3} position={[-1.3, 0, 0.2]} rotationY={0.9} scale={0.82} t={f} />
      {EXTRAS.slice(0, 2).map((lk, i) => <Char3 key={i} pose={{ mouth: Math.sin(f * 0.6 + i) > 0 ? 1.8 : 0.4, blink: 0.6, bend: Math.abs(Math.sin(f * 0.4 + i)) * 0.15, lSh: [-0.3, 0, 0.4], lEl: 1.6 }} look={lk} position={[-2.2 + i * 0.1, 0, -0.4 + i * 1.0]} rotationY={0.8} scale={0.74} t={f} />)}
    </>);
  }
  if (s === "track") {
    const x = -14 + (t - A(20.31)) * 6.5;
    return (<><Track /><Lights bg="#a8d4ff" /><Char3 pose={runPose(f)} look={DAX3} position={[x, Math.abs(Math.sin(f * 0.75)) * 0.08, 0]} rotationY={Math.PI / 2} scale={0.82} t={f} />
      {EXTRAS.slice(0, 3).map((lk, i) => <Char3 key={i} pose={runPose(f + i * 7)} look={lk} position={[x - 2.5 - i * 1.4, 0, (i - 1) * 0.9 - 0.6]} rotationY={Math.PI / 2} scale={0.74} t={f} />)}</>);
  }
  if (s === "tray") {
    const dx = ip(t, [A(26.4), A(28.5)], [-3.5, 0.3]);
    const swipe = ip(t, [A(28.3), A(28.6)], [0, 1]);
    const sp = ip(t, [A(28.55), A(32.4)], [0, 0.55], Easing.out(Easing.quad));
    const hp: Pose = { lSh: [-1.1, 0, 0.15], rSh: [-1.1, 0, -0.15], lEl: 0.5, rEl: 0.5, blink: 0.45 };
    return (<><Lights bg="#e8efe4" /><Cafeteria f={f} />
      <Char3 pose={sp > 0.02 ? { ...hp, lSh: [-0.5, 0, 0.15], rSh: [-0.5, 0, -0.15] } : hp} look={HERO3_SCHOOL} position={[1.0, 0, 1.5]} rotationY={-0.3} scale={0.78} t={f} />
      <Tray p={[1.0 - 0.13, 0.98 - sp * 1.6, 1.5 + 0.42 + sp * 0.5]} r={[sp * 3, 0, sp * 4]} spill={sp} />
      <Char3 pose={{ ...walkPose(f, 0.45, 0.32), rSh: [-1.2 * swipe, 0, -0.2 - swipe * 0.6], rEl: 0.2, mouth: swipe > 0.5 ? 0.6 : 0, headY: 0.4 }} look={DAX3} position={[dx, 0, 2.35]} rotationY={Math.PI / 2} scale={0.82} t={f} />
    </>);
  }
  if (s === "mira" || s === "marathon" || s === "sleep" || s === "slowline") {
    const [hp, hy] = sit(0.78, { lSh: [-0.9, 0, 0.1], rSh: [-0.9, 0, -0.1], lEl: 1.3, rEl: 1.3, blink: 0.45, mouth: TL.mouth("hero/sleep", t), headY: s === "sleep" ? -0.25 : 0 });
    const miraTalk = TL.mouth("mira/marathon", t) || TL.mouth("mira/slow", t);
    const [mp, my] = sit(0.7, { rSh: [s === "mira" ? -1.1 + Math.sin(f * 0.6) * 0.06 : -0.9, 0, -0.1], rEl: 1.2, lSh: [-0.9, 0, 0.1], lEl: 1.4, headX: s === "mira" ? 0.35 : 0.05, headY: s === "mira" ? 0 : 0.45, blink: 0.35, mouth: miraTalk, strain: 0 });
    return (<><Lights bg="#e8efe4" /><Cafeteria f={f} />
      <Char3 pose={hp} look={HERO3_SCHOOL} position={[0.35, hy, -0.75]} rotationY={0} scale={0.78} t={f} />
      <Char3 pose={mp} look={MIRA3} position={[-0.42, my, -0.75]} rotationY={0.25} scale={0.7} t={f} />
      {s === "slowline" ? <mesh material={drawing} position={[-0.25, 0.95 + ip(t, [LS.t0 - 0.2, LS.t0 + 0.6], [-0.15, 0.1], Easing.out(Easing.back(1.5))), -0.25]} rotation={[-0.15, 0.25, 0]}><planeGeometry args={[0.42, 0.42]} /></mesh>
        : <mesh position={[-0.4, 0.81, -0.35]} rotation={[-Math.PI / 2, 0, 0.3]}><boxGeometry args={[0.36, 0.48, 0.02]} /><meshStandardMaterial color="#1b1830" /></mesh>}
    </>);
  }
  if (s === "miranight") return (<><ambientLight intensity={0.15} /><MiraDesk f={f} mira={MIRA3} /></>);
  if (s === "swear") return (<><Lights night bg="#0d0a18" /><Room v={0} hit={-1} />
    <Char3 pose={{ bend: 0.2, rSh: [-2.1, 0.5, -0.05], rEl: 2.5, headX: 0.25, blink: 0.2, strain: 0.3 }} look={GRANDPA3} position={[-0.5, 0, -0.6]} rotationY={0.9} scale={0.94} t={f} />
    <Char3 pose={{ headX: -0.3, lookY: 0.5, blink: -0.1 }} look={KIDS} position={[0.6, 0, 0.2]} rotationY={-2.3} scale={0.6} t={f} /></>);
  if (s === "suits") return (<><color attach="background" args={["#05060a"]} /><ambientLight intensity={0.08} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[30, 30]} /><meshStandardMaterial color="#14161c" /></mesh>
    <Machine spin={f * 0.05} red={0} />
    {[-2.2, 2.2, 0].map((x, i) => <Char3 key={i} pose={{ lSh: [0, 0, 0.1], rSh: [0, 0, -0.1], headX: -0.1 }} look={SUIT3} position={[x, 0, i === 2 ? 2.4 : 1.4]} rotationY={i === 2 ? Math.PI : x > 0 ? -2.3 : 2.3} scale={1} t={f} />)}</>);
  if (s === "draw") return (<><Lights bg="#5a3c28" sun={0.9} /><pointLight position={[0.5, 1.5, 0.5]} intensity={0.8} /><Sketchbook reveal={ip(t, [A(46.1), A(48.4)], [0, 1], Easing.inOut(Easing.sin))} /></>);
  if (s === "pillow" || s === "flat") {
    const slide = ip(t, [A(51.2), A(52.6)], [0, 1], Easing.inOut(Easing.sin));
    const turn = ip(t, [A(53.5), A(54.6)], [0, 1], Easing.out(Easing.back(1.4)));
    return (<><Lights bg={s === "flat" ? "#cfe0f0" : "#0d0a18"} night={s === "pillow"} /><Room v={s === "pillow" ? 1 : 0} hit={-1} />
      {s === "pillow" && <mesh material={drawing} position={[-1.4 - slide * 1.0, 0.72 - slide * 0.04, -1.3 - slide * 0.15]} rotation={[-Math.PI / 2, 0, 0.3 - slide * 0.3]}><planeGeometry args={[0.45, 0.45]} /></mesh>}
      {s === "flat" && <group position={[-1.4, 1.25, -0.6]} rotation={[0, -Math.PI / 2 + turn * (Math.PI / 2 + 0.25), 0]}><mesh material={drawing}><planeGeometry args={[0.7, 0.7]} /></mesh></group>}
    </>);
  }
  return null;
};

export const Ep3Part3: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, TL.total + 1) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  const sh = shot.s === "door" && t > A(7.85) && t < A(8.6) ? 0.05 : 0.004;
  pos = pos.clone().add(V(Math.sin(f * 2.9) * sh + Math.sin(f * 0.13) * 0.02, Math.cos(f * 3.7) * sh + Math.sin(f * 0.17) * 0.015, 0));
  const T0 = LEAD;
  const flash = ip(t, [A(7.84), A(7.86), A(8.1)], [0, 0.4, 0]) + ip(t, [A(10.28), A(10.3), A(10.5)], [0, 0.3, 0]);
  const filter = shot.s === "swear" || shot.s === "suits" ? "sepia(0.5) contrast(1.1)" : shot.s === "tray" && t > A(28.55) ? "saturate(1.2)" : undefined;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter }}>
        <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.02, far: 150 }}>
          <Env />
          <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
          <World s={shot.s} t={t} f={f} />
          <EffectComposer multisampling={4}>
            <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
            <Bloom intensity={0.7} luminanceThreshold={0.86} luminanceSmoothing={0.2} mipmapBlur />
            <Noise opacity={0.035} />
            <Vignette eskil={false} offset={0.25} darkness={0.65} />
          </EffectComposer>
        </ThreeCanvas>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <BigText text="NORMAL GRAVITY = TOO EASY" at={T0 + 1.4} size={110} dur={2.4} y={-330} />
      <BigText text="DOOR: GONE" at={T0 + A(8.4)} size={150} dur={1.3} y={-330} color="#ff3b5c" />
      <BigText text="SNAP!" at={T0 + A(10.3)} size={220} dur={1.2} y={-300} color="#ffffff" />
      <BigText text="SPLASH!" at={T0 + A(13.0)} size={200} dur={1.1} y={-300} color="#ff9f1c" />
      <BigText text="SLOWLY..." at={T0 + A(15.0)} size={170} dur={2.6} y={-330} color="#ffffff" rot={0} />
      <BigText text="FASTEST IN THE DISTRICT" at={T0 + A(20.6)} size={110} dur={2.2} y={-330} />
      <BigText text="NEVER LOST. EVER." at={T0 + A(24.4)} size={130} dur={1.9} y={-330} color="#ff3b5c" />
      <BigText text="CATCH IT = CRUSH IT" at={T0 + A(30.7)} size={120} dur={1.8} y={-330} color="#ff3b5c" />
      <BigText text="3:47 AM" at={T0 + A(37.6)} size={150} dur={2.0} y={-330} color="#ffffff" />
      <BigText text="TOP SECRET" at={T0 + A(42.3)} size={160} dur={1.6} y={-330} color="#ff3b5c" />
      <BigText text="FLATTEST DRAWING IN THE WORLD" at={T0 + A(53.9)} size={100} dur={2.6} y={-330} />
      <TLAudio tl={TL} file="ep3/part3.mp3" words={(words as any).words as Word[]} lead={T0} />
      <Audio src={staticFile("ep3/sfx/part3.wav")} />
      <Audio src={staticFile("ep3/sfx/part3_music.wav")} volume={0.5} />
    </AbsoluteFill>
  );
};
