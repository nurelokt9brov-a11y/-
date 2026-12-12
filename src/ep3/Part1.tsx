import React from "react";
import { AbsoluteFill, Audio, interpolate, Easing, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, ChromaticAberration, Noise } from "@react-three/postprocessing";
import { BlendFunction } from "postprocessing";
import * as THREE from "three";
import { Pose, mixPose } from "./three/Char2";
import { Char3, HERO3, HERO3_SCHOOL, MIRA3, DAX3 } from "./three/Char3";
import { Env, Cam, Room, Gauge, Cracks } from "./three/Scene2";
import { GymRoom, Truss, Crowd, Sparks } from "./three/Gym";
import { Captions, BigText, Word } from "../ep2/Engine";
import words from "./words1.json";

const LEAD = 0.3;
export const P1_FRAMES = Math.round((48.43 + LEAD + 1.4) * 30);

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const lerpV = (a: THREE.Vector3, b: THREE.Vector3, t: number) => a.clone().lerp(b, t);

// --- layout ---
const HERO_P: [number, number, number] = [0.2, 0, -1.6];
const MIRA_P: [number, number, number] = [-0.85, 0, -0.85];
const DAX_P: [number, number, number] = [3.6, 0, -0.6];
const TZ = -0.95, TX = 0.2;
const STOP_Y = 2.33; // truss centre when the hand stops it
const CATCH = 19.1;

const trussY = (t: number) => {
  if (t < 2.2) return 11;
  if (t < 5.6) return ip(t, [2.2, 5.6], [11, 7.6], Easing.in(Easing.quad));
  if (t < 16.4) return ip(t, [5.6, 16.4], [7.6, 4.3]);
  if (t < CATCH) return ip(t, [16.4, CATCH], [4.3, STOP_Y], Easing.out(Easing.quad)) - (t > CATCH - 0.15 ? 0 : 0);
  if (t < 30.9) return STOP_Y - (t < CATCH + 0.4 ? Math.sin((t - CATCH) / 0.4 * Math.PI) * 0.06 : 0);
  return ip(t, [30.9, 34.2], [STOP_Y, 0.65], Easing.inOut(Easing.sin));
};
const trussZ = (t: number) => ip(t, [30.9, 34.2], [TZ, 0.25], Easing.inOut(Easing.sin));

// --- poses ---
const STAND: Pose = { lSh: [0, 0, 0.1], rSh: [0, 0, -0.1] };
const LOOKUP: Pose = { ...STAND, headX: -0.55, lookY: 0.8 };
const REACH: Pose = { ...LOOKUP, rSh: [-2.35, 0, -0.12], rEl: 0.1, headX: -0.5, lookY: 0.9 };
const HOLD: Pose = { ...REACH, y: -0.06, lKn: 0.15, rKn: 0.15, lHip: [-0.1, 0, 0.05], rHip: [-0.1, 0, -0.05], strain: 0.15 };
const SETDOWN: Pose = { ...HOLD, bend: 0.35, rSh: [-1.35, 0, -0.1], rEl: 0.2, headX: 0.25, lookY: -0.3, y: -0.18, lKn: 0.5, rKn: 0.5, lHip: [-0.55, 0, 0.05], rHip: [-0.55, 0, -0.05] };
const SIT: Pose = { y: -0.62, lHip: [-1.45, 0, 0.35], rHip: [-1.45, 0, -0.35], lKn: 1.9, rKn: 1.9, lSh: [-0.5, 0, 0.2], rSh: [-0.5, 0, -0.2], lEl: 1.1, rEl: 1.1, bend: 0.1 };
const MIRA_UP: Pose = { ...SIT, headX: -0.5, lookY: 0.9, blink: -0.4, mouth: 1.6 };
const DAX_SHOUT: Pose = { rSh: [-1.55, 0.2, -0.2], rEl: 0.05, lSh: [-0.3, 0, 0.3], lEl: 1.2, bend: 0.12, mouth: 2.1, strain: 0.4, headX: 0.05 };
const LIE: Pose = { strain: 0.8, mouth: 0, blink: 0.95, lSh: [0, 0, 0.05], rSh: [0, 0, -0.05] };

const heroPose = (t: number): Pose => {
  let p = mixPose(STAND, LOOKUP, ip(t, [11.3, 12.6], [0, 1], Easing.inOut(Easing.sin)));
  p = mixPose(p, REACH, ip(t, [16.5, 18.2], [0, 1], Easing.inOut(Easing.sin)));
  p = mixPose(p, HOLD, ip(t, [CATCH - 0.05, CATCH + 0.12], [0, 1]));
  if (t > CATCH && t < CATCH + 0.6) p.y = (p.y ?? 0) - Math.sin((t - CATCH) / 0.6 * Math.PI) * 0.05;
  p = mixPose(p, SETDOWN, ip(t, [30.9, 34.2], [0, 1], Easing.inOut(Easing.sin)));
  p = mixPose(p, { ...STAND, headX: 0.1 }, ip(t, [34.6, 36], [0, 1], Easing.inOut(Easing.sin)));
  const b = Math.floor(t * 30) % 110; p.blink = (p.blink ?? 0) + (b < 4 ? 0.9 : 0);
  return p;
};

// --- shots (part-local seconds) ---
type Shot = { a: number; b: number; scene: "gym" | "bed" | "can"; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const SHOTS: Shot[] = [
  { a: -1, b: 3.4, scene: "gym", cam: (u) => ({ pos: V(0.2 + u * 0.6, 3.2 - u * 0.3, 8.3 - u * 1.4), tgt: V(0.2, 5.6 - u * 0.6, -3), fov: 62 }) },
  { a: 3.4, b: 5.6, scene: "gym", cam: (u, t) => ({ pos: V(1.6 - u * 0.3, 0.45, 0.9), tgt: V(TX, trussY(t) - 0.3, TZ), fov: 58, roll: 0.08 }) },
  { a: 5.6, b: 9.2, scene: "gym", cam: (u, t) => ({ pos: V(9.5 - u * 0.8, 3.2, 2.6), tgt: V(0.6, trussY(t) * 0.55 + 0.8, -1.8), fov: 48 }) },
  { a: 9.2, b: 11.2, scene: "gym", cam: (u) => ({ pos: V(-1.2 + u * 0.8, 2.3, 3.4 - u * 0.4), tgt: V(-0.6, 2.2, -4.5), fov: 44 }) },
  { a: 11.2, b: 13.6, scene: "gym", cam: (u) => ({ pos: V(0.5, 1.75 - u * 0.15, 0.55 - u * 0.3), tgt: V(HERO_P[0], 1.85, HERO_P[2]), fov: 34 }) },
  { a: 13.6, b: 16.4, scene: "gym", cam: (u) => ({ pos: V(5.6 - u * 0.5, 1.7, 2.4), tgt: V(2.0, 1.6, -1.4), fov: 50, roll: -0.03 }) },
  { a: 16.4, b: CATCH, scene: "gym", cam: (u, t) => ({ pos: V(1.6, 0.35, 0.6), tgt: V(TX, Math.min(trussY(t), 4.5) - 0.6, -1.2), fov: 60, roll: 0.05 }) },
  { a: CATCH, b: 22.2, scene: "gym", cam: (u) => ({ pos: V(2.8 - u * 0.4, 1.35, 2.6 - u * 0.4), tgt: V(0.5, 1.4, -1.3), fov: 46 }) },
  { a: 22.2, b: 28.3, scene: "gym", cam: (u) => ({ pos: V(2.6 - u * 0.3, 1.75, 1.9 - u * 0.2), tgt: V(0.0, 2.05, -1.15), fov: 28 }) },
  { a: 28.3, b: 30.9, scene: "can", cam: (u) => ({ pos: V(0, 0.3, 1.1 - u * 0.15), tgt: V(0, 0.12, 0), fov: 34 }) },
  { a: 30.9, b: 34.5, scene: "gym", cam: (u) => ({ pos: V(3.2 - u * 0.6, 1.6, 2.4), tgt: V(0.4, 1.1, -1.3), fov: 46 }) },
  { a: 34.5, b: 36.7, scene: "gym", cam: (u) => ({ pos: V(-0.5 + u * 1.2, 2.4, 3.8), tgt: V(0, 2.3, -4.5), fov: 48 }) },
  { a: 36.7, b: 39.7, scene: "bed", cam: (u) => ({ pos: V(-1.4, 1.25 - u * 0.15, -0.1), tgt: V(-2.45, 0.55, -1.45), fov: 38 }) },
  { a: 39.7, b: 41.7, scene: "bed", cam: (u) => ({ pos: V(0.4 - u * 0.3, 1.5, 0.9), tgt: V(-1.4, 0.55, -1.45), fov: 42 }) },
  { a: 41.7, b: 46.0, scene: "bed", cam: (u) => ({ pos: V(-0.7 + u * 0.4, 2.0 + u * 0.7, 1.0 + u * 1.3), tgt: V(-1.7, 0.9 + u * 1.0, -1.8), fov: 44 }) },
  { a: 46.0, b: 60, scene: "gym", cam: (u) => ({ pos: V(0.4, 2.2 + u * 1.2, 4.0 + u * 5), tgt: V(0.3, 1.8, -2), fov: 46 }) },
];

const GymWorld: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const ty = trussY(t), tz = trussZ(t);
  const lookUp = ip(t, [9.2, 10.2], [0, 1]) * ip(t, [46, 47.5], [1, 0.6]);
  const panic = ip(t, [13.4, 14.2, CATCH, CATCH + 2], [0, 1, 1, 0.2]);
  const phones = ip(t, [34.5, 35.6], [0, 1]);
  const tilt = t > 2.0 && t < CATCH ? 0.04 * Math.min(1, (t - 2) * 2) : ip(t, [CATCH, CATCH + 0.5], [0.04, 0]);
  const flick = t > 2 && t < 6 ? (Math.sin(t * 47) > 0.2 ? 1 : 0.25) : 1;
  let mira = mixPose(SIT, MIRA_UP, ip(t, [9.4, 10.4], [0, 1]));
  mira = mixPose(mira, { ...SIT, headX: -0.2, lookY: 0.5, mouth: 0.6 }, ip(t, [CATCH + 1, CATCH + 3], [0, 1]));
  let dax = mixPose({ ...STAND, headX: -0.4, lookY: 0.7 }, DAX_SHOUT, ip(t, [13.6, 14.0], [0, 1]) * ip(t, [16.6, 17.2], [1, 0]));
  dax = mixPose(dax, { ...STAND, headX: -0.2, blink: -0.5, mouth: 1.7 }, ip(t, [CATCH, CATCH + 0.5], [0, 1]));
  const crackP = ip(t, [CATCH, CATCH + 0.35], [0, 1], Easing.out(Easing.quad));
  return (
    <>
      <color attach="background" args={["#1a1820"]} />
      <fog attach="fog" args={["#2a2632", 14, 34]} />
      <ambientLight intensity={0.35} color="#fff1dc" />
      <hemisphereLight args={["#fff3dd", "#5a4030", 0.6]} />
      <directionalLight position={[4, 11, 6]} intensity={1.6} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} shadow-camera-far={40} />
      <spotLight position={[2, 6, 5]} angle={0.5} penumbra={0.9} intensity={30} distance={18} color="#ffffff" target-position={[0.4, 1.4, -1.8]} />
      {[-8, 0, 8].map((x) => <pointLight key={x} position={[x, 10, 0]} intensity={8} distance={22} color="#ffe9c4" />)}
      <GymRoom />
      <group position={[TX, 0, tz]}><Truss y={ty} tilt={tilt} lightsOn={flick} dent={t > CATCH ? 0.6 : 0} /></group>
      <Sparks age={t - 2.0} at={[TX - 3.3, 11.3, TZ]} />
      <Sparks age={t - 2.35} at={[TX + 3.3, 11.3, TZ]} />
      <Crowd lookUp={lookUp} panic={panic} phones={phones} t={t} skipNear={skipNear} />
      <Char3 pose={heroPose(t)} look={HERO3_SCHOOL} t={f} position={HERO_P} rotationY={0} />
      <Char3 pose={mira} look={MIRA3} t={f} position={MIRA_P} rotationY={0.45} scale={0.86} />
      <Char3 pose={dax} look={DAX3} t={f} position={DAX_P} rotationY={-0.9} />
      {t > CATCH - 0.05 && (
        <group position={[HERO_P[0], 0, HERO_P[2]]} scale={0.45}><group position={[-0.3, 0, -0.35]}><Cracks p={crackP} age={Math.max(0, t - CATCH)} /></group></group>
      )}
    </>
  );
};
const skipNear = (x: number, z: number) => false;

const BedWorld: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const s = t - 36.7;
  const sleep: Pose = { ...LIE, mouth: Math.sin(f * 0.05) > 0.7 ? 0.6 : 0 };
  return (
    <>
      <color attach="background" args={["#0d0a18"]} />
      <fog attach="fog" args={["#140f26", 6, 14]} />
      <ambientLight intensity={0.25} color="#a9a0ff" />
      <hemisphereLight args={["#8a7dff", "#2a1a10", 0.45]} />
      <directionalLight position={[2.5, 3.5, -3]} intensity={1.1} color="#9fb4ff" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} />
      <spotLight position={[0, 4, 3]} angle={0.6} penumbra={0.8} intensity={12} color="#ffffff" distance={14} target-position={[-1.7, 0.5, -1.45]} />
      <pointLight position={[-1.6, 1.2, -0.6]} intensity={0.5} color="#a03cff" distance={5} />
      <pointLight position={[-0.8, 2.2, 0.6]} intensity={2.5} color="#ffe8d0" distance={6} />
      <Room v={1} hit={s} />
      <Gauge v={ip(t, [41.7, 43.5], [0.35, 1], Easing.out(Easing.cubic)) + Math.sin(f * 1.3) * 0.006} />
      <group position={[-0.55, 0.8 - Math.min(1, s * 3) * 0.12, -1.45]} rotation={[0, 0, Math.PI / 2]} scale={[1, 1, 1]}>
        <Char3 pose={sleep} look={HERO3} t={f} rotationY={Math.PI / 2} position={[0, 0, 0]} scale={0.72} />
      </group>
    </>
  );
};

const CanWorld: React.FC<{ t: number }> = ({ t }) => {
  const k = ip(t, [29.1, 29.35], [0, 1], Easing.in(Easing.quad));
  return (
    <>
      <color attach="background" args={["#121018"]} />
      <ambientLight intensity={0.4} />
      <directionalLight position={[1, 3, 2]} intensity={2} castShadow />
      <spotLight position={[0, 2, 1]} angle={0.5} penumbra={1} intensity={6} target-position={[0, 0, 0]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[6, 6]} /><meshStandardMaterial color="#6b4a35" roughness={0.6} /></mesh>
      <group scale={[1 + k * 0.55, 1 - k * 0.78, 1 + k * 0.55]} rotation={[0, 0, k * 0.15]}>
        <mesh position={[0, 0.115, 0]} castShadow><cylinderGeometry args={[0.065, 0.065, 0.23, 40, 8]} /><meshStandardMaterial color="#d62d3a" metalness={0.7} roughness={0.25} /></mesh>
        <mesh position={[0, 0.115, 0]}><cylinderGeometry args={[0.0655, 0.0655, 0.06, 40]} /><meshStandardMaterial color="#f4f4f4" metalness={0.5} roughness={0.3} /></mesh>
        <mesh position={[0, 0.232, 0]}><cylinderGeometry args={[0.055, 0.065, 0.01, 40]} /><meshStandardMaterial color="#c0c4cc" metalness={0.9} roughness={0.2} /></mesh>
      </group>
      {k > 0.9 && [0, 1, 2, 3, 4, 5, 6, 7].map((i) => { const a = (i / 8) * 6.28, d = 0.08 + (t - 29.35) * 0.5; return <mesh key={i} position={[Math.cos(a) * d, 0.02 + Math.max(0, 0.05 - (t - 29.35) * 0.1), Math.sin(a) * d]}><sphereGeometry args={[0.008, 8, 6]} /><meshStandardMaterial color="#ffd8a0" transparent opacity={0.8} /></mesh>; })}
    </>
  );
};

export const Ep3Part1: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];
  const u = (t - Math.max(shot.a, -LEAD)) / (shot.b - Math.max(shot.a, -LEAD));
  let { pos, tgt, fov, roll = 0 } = shot.cam(Math.min(1, u), t);
  // shake: snap, fall rumble, catch
  const shk = (t > 2 && t < 2.6 ? 0.05 : 0) + (t > CATCH && t < CATCH + 1.2 ? 0.14 * Math.exp(-(t - CATCH) * 4) : 0) + (shot.scene === "gym" && t > 5.6 && t < CATCH ? 0.006 : 0);
  pos = pos.clone().add(V(Math.sin(f * 2.9) * shk, Math.cos(f * 3.7) * shk, 0));
  const flash = ip(t, [CATCH - 0.03, CATCH, CATCH + 0.4], [0, 0.65, 0]) + ip(t, [29.33, 29.36, 29.6], [0, 0.35, 0]);
  const ca = t > CATCH && t < CATCH + 0.4 ? 0.0025 : 0.0008;
  const slowmo = t > 5.6 && t < CATCH ? 1 : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.03, far: 80 }}>
        <Env />
        <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
        {shot.scene === "gym" && <GymWorld t={t} f={f} />}
        {shot.scene === "bed" && <BedWorld t={t} f={f} />}
        {shot.scene === "can" && <CanWorld t={t} />}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={1.8} distanceFalloff={0.6} />
          <Bloom intensity={0.8} luminanceThreshold={0.86} luminanceSmoothing={0.2} mipmapBlur />
          <ChromaticAberration offset={new THREE.Vector2(ca, ca * 0.6)} blendFunction={BlendFunction.NORMAL} />
          <Noise opacity={0.035} />
          <Vignette eskil={false} offset={0.25} darkness={slowmo ? 0.85 : 0.65} />
        </EffectComposer>
      </ThreeCanvas>
      {slowmo ? <AbsoluteFill style={{ background: "rgba(40,60,120,0.12)", mixBlendMode: "multiply" }} /> : null}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <BigText text="2 TONS" at={LEAD + 3.6} size={190} dur={1.9} y={-260} />
      <BigText text="18 M" at={LEAD + 5.5} size={210} dur={2.6} y={-250} rot={3} />
      <BigText text="GENTLE." at={LEAD + 24.2} size={170} dur={2.0} y={-300} color="#ffffff" />
      <BigText text="SODA CAN" at={LEAD + 28.6} size={170} dur={2.1} y={-300} />
      <BigText text="PILLOW: 50 KG" at={LEAD + 37.2} size={150} dur={2.4} y={-300} />
      <BigText text="BLANKET > DAX" at={LEAD + 39.9} size={150} dur={1.8} y={-300} />
      <BigText text="100x GRAVITY" at={LEAD + 42.4} size={170} dur={3.4} y={-300} color="#ff3b5c" />
      <BigText text="10 YEARS" at={LEAD + 44.0} size={150} dur={1.9} y={-110} rot={3} />
      <Captions words={(words as any).words as Word[]} offset={LEAD} />
      <Sequence from={Math.round(LEAD * 30)}><Audio src={staticFile("ep3/part1.mp3")} /></Sequence>
      <Audio src={staticFile("ep3/sfx/part1.wav")} />
    </AbsoluteFill>
  );
};
