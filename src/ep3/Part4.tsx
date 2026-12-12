import React from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, KID3, GRANDPA3, MAN3, HERO3_SCHOOL, MIRA3, DAX3 } from "./three/Char3";
import { Env, Cam, Room, Cracks } from "./three/Scene2";
import { Lying } from "./three/Sets2";
import { GymRoom, Truss, Crowd, Sparks } from "./three/Gym";
import { Heart, SledTrack, Kitchen, BearScale, DropTile, DoorHall, Cake } from "./three/Sets4";
import { BigText, Word } from "../ep2/Engine";
import { makeTL, TLAudio } from "./Timeline";
import words from "./words4.json";

const LEAD = 0.3;
const TL = makeTL(61.04, [{ at: 55.95, line: "grandpa/birthday" }]);
const A = TL.A;
export const P4_FRAMES = Math.round((TL.total + LEAD + 1.2) * 30);
const LB = TL.lines[0];

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const TEEN = { ...KID3, shirt: "#8e96a8", pants: "#3b3f52", band: "#c8323c" };

type Scene = "g6" | "heart" | "g8" | "sled" | "stapp" | "wake" | "kitchen" | "g10" | "bear" | "drop" | "hold" | "hall" | "years" | "situp" | "cake" | "promise" | "gym";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const gaugeCam = (u: number) => ({ pos: V(-1.3 + u * 0.05, 2.62, -1.25 - u * 0.25), tgt: V(-1.6, 2.7, -2.36), fov: 36 });
const SHOTS: Shot[] = [
  { a: -1, b: A(2.4), s: "g6", cam: gaugeCam },
  { a: A(2.4), b: A(8.0), s: "heart", cam: (u) => ({ pos: V(0.3 - u * 0.3, 0.1, 4.2 - u * 0.8), tgt: V(0, 0, 0), fov: 36 }) },
  { a: A(8.0), b: A(10.8), s: "g8", cam: gaugeCam },
  { a: A(10.8), b: A(16.9), s: "sled", cam: (u, t) => { const x = sledX(t); return { pos: V(x + 2.6 - u * 1.0, 1.3, 4.0), tgt: V(x - 0.3, 0.9, 0), fov: 40 }; } },
  { a: A(16.9), b: A(19.5), s: "stapp", cam: (u) => ({ pos: V(0.05, 1.95, 1.7 - u * 0.3), tgt: V(0, 1.9, 0), fov: 34 }) },
  { a: A(19.5), b: A(22.3), s: "wake", cam: (u) => ({ pos: V(-1.0 - u * 0.2, 1.55, -0.55), tgt: V(-2.2, 0.85, -1.45), fov: 40 }) },
  { a: A(22.3), b: A(27.6), s: "kitchen", cam: (u) => ({ pos: V(-1.2 + u * 1.2, 1.6, 3.6 - u * 0.4), tgt: V(0.0, 1.0, -0.6), fov: 46 }) },
  { a: A(27.6), b: A(30.2), s: "g10", cam: gaugeCam },
  { a: A(30.2), b: A(33.3), s: "bear", cam: (u) => ({ pos: V(0, 1.5, 6.4 - u * 0.6), tgt: V(0, 1.2, 0), fov: 42 }) },
  { a: A(33.3), b: A(36.5), s: "drop", cam: (u) => ({ pos: V(0.0, 0.18, 0.6 - u * 0.08), tgt: V(0, 0.05, 0), fov: 40 }) },
  { a: A(36.5), b: A(41.8), s: "hold", cam: (u) => ({ pos: V(-0.7 - u * 0.6, 1.9 - u * 0.35, 0.7 - u * 0.6), tgt: V(-2.1, 0.8, -1.45), fov: 40 }) },
  { a: A(41.8), b: A(49.8), s: "hall", cam: (u) => ({ pos: V(1.2 - u * 0.4, 1.3, 2.3 - u * 0.5), tgt: V(-0.5, 0.9, -0.6), fov: 44 }) },
  { a: A(49.8), b: A(53.3), s: "years", cam: (u) => ({ pos: V(0.2, 1.6, 3.4 + u * 0.4), tgt: V(-0.3, 1.0, -0.6), fov: 44 }) },
  { a: A(53.3), b: LB.t0 - 0.15, s: "situp", cam: (u) => ({ pos: V(0.4 - u * 0.3, 1.4, 1.2 - u * 0.2), tgt: V(-1.9, 0.8, -1.45), fov: 42 }) },
  { a: LB.t0 - 0.15, b: A(56.0), s: "cake", cam: (u) => ({ pos: V(-2.2, 1.6, -0.75), tgt: V(-0.3, 1.55, -0.45), fov: 42 }) },
  { a: A(56.0), b: A(58.6), s: "promise", cam: (u) => ({ pos: V(-0.5 - u * 0.15, 1.5, -0.75), tgt: V(-2.2, 1.4, -1.45), fov: 40 }) },
  { a: A(58.6), b: 999, s: "gym", cam: (u) => ({ pos: V(1.6, 1.2, 3.2 - u * 0.4), tgt: V(0, 7.5 - u * 1.5, -1), fov: 56, roll: -0.06 }) },
];
const SLED0 = A(10.8);
const sledX = (t: number) => { const u = t - SLED0; return u < 5.2 ? -30 + u * u * 4.5 : -30 + 5.2 * 5.2 * 4.5 + (1 - Math.exp(-(u - 5.2) * 6)) * 4; };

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
const Blanket: React.FC = () => <mesh position={[-1.05, 0.73, -1.45]}><boxGeometry args={[1.0, 0.07, 1.25]} /><meshStandardMaterial color="#3f4ab8" roughness={0.95} /></mesh>;

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  if (s === "g6" || s === "g8" || s === "g10") {
    const st = s === "g6" ? -0.3 : s === "g8" ? A(8.0) : A(27.6);
    const target = s === "g6" ? 0.2 : s === "g8" ? 0.46 : 1.0;
    const v = ip(t, [st + 0.3, st + 1.6], [target - 0.12, target], Easing.out(Easing.back(2))) + Math.sin(f * 1.3) * 0.004 * target;
    return (<><BedroomLights purple={0.4 + target} /><Room v={v} hit={-1} /></>);
  }
  if (s === "heart") {
    const ph = ((t - A(2.4)) * (t < A(5.4) ? 1.2 : 0.63)) % 1;
    const beat = Math.exp(-ph * 9) + 0.5 * Math.exp(-Math.max(0, ph - 0.18) * 9) * (ph > 0.18 ? 1 : 0);
    return (<><color attach="background" args={["#08040a"]} /><ambientLight intensity={0.25} /><spotLight position={[2, 3, 4]} intensity={30} angle={0.6} penumbra={0.8} /><pointLight position={[-2, -1, 2]} color="#ff3050" intensity={4} /><Heart beat={beat} thick={ip(t, [A(2.6), A(4.8)], [0.85, 1.12], Easing.out(Easing.cubic))} /></>);
  }
  if (s === "sled") return (<><ambientLight intensity={0.7} /><directionalLight position={[10, 14, 8]} intensity={2.4} castShadow shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={20} shadow-camera-bottom={-20} /><SledTrack x={sledX(t)} f={f} dust={t} /></>);
  if (s === "stapp") {
    const sh = Math.sin(f * 2.7) * 0.012 * ip(t, [A(16.9), A(18)], [1, 0.3]);
    return (<><color attach="background" args={["#f2d8a8"]} /><ambientLight intensity={0.7} /><directionalLight position={[2, 4, 3]} intensity={2.2} /><Char3 pose={{ strain: 1, mouth: 1, blink: 0.1, headX: -0.1 + sh, headZ: sh }} look={{ ...MAN3, hair: "buzz" }} position={[0, 0, 0]} scale={1} t={f} /></>);
  }
  if (s === "wake" || s === "hold") {
    const kp: Pose = s === "wake" ? { blink: ip(t, [A(19.6), A(20.6)], [1, -0.1]), strain: 0, mouth: t > A(20.8) ? 0.5 : 0, lookY: 0.3 } : { blink: -0.05, strain: 0.25 + Math.sin(f * 0.05) * 0.05, lookY: 0.5 };
    return (<><BedroomLights night={s === "hold"} purple={s === "hold" ? 1.6 : 0.2} /><Room v={s === "hold" ? 1 : 0.3} hit={-1} /><Lying look={TEEN} pose={kp} scale={0.72} feet={[-0.5, 0.76, -1.45]} f={f} /><Blanket /></>);
  }
  if (s === "kitchen") return (<><ambientLight intensity={0.6} /><hemisphereLight args={["#fff8e8", "#6a4a30", 0.5]} /><directionalLight position={[3, 6, 4]} intensity={2} castShadow shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} /><Kitchen f={f} stir={t * 2.2} eat={ip(t, [A(22.3), A(27.6)], [0, 1])} hero={TEEN} /></>);
  if (s === "bear") {
    const tilt = ip(t, [A(30.2), A(31.4)], [0.35, 0], Easing.out(Easing.elastic(1.2)));
    return (<><ambientLight intensity={0.45} /><spotLight position={[0, 7, 4]} angle={0.6} penumbra={0.7} intensity={50} castShadow target-position={[0, 1, 0]} /><pointLight position={[-3, 2, 2]} color="#7fa8ff" intensity={3} /><BearScale tilt={tilt} band="#c8323c" /></>);
  }
  if (s === "drop") {
    const hitT = A(34.6);
    const dropY = t < hitT ? 0.04 + (hitT - t) * (hitT - t) * 2.2 : 0;
    return (<><ambientLight intensity={0.3} color="#a9a0ff" /><spotLight position={[0.6, 2.5, 1.0]} angle={0.5} penumbra={0.6} intensity={12} castShadow color="#d8c8ff" target-position={[0, 0, 0]} /><pointLight position={[-0.5, 0.4, 0.3]} color="#a03cff" intensity={1.2} /><DropTile dropY={dropY} crack={ip(t, [hitT, hitT + 0.25], [0, 1], Easing.out(Easing.cubic))} splash={t > hitT ? (t - hitT) * 2.2 : 0} /></>);
  }
  if (s === "hall" || s === "years") {
    const look = Math.sin(f * 0.03);
    const gp: Pose = s === "hall"
      ? { lSh: [-1.0, 0.3, 0.2], lEl: 1.2, rSh: [-0.5, 0, -0.1], rEl: 1.4, headX: 0.1 + (look > 0.6 ? 0.25 : 0), lookY: look > 0.6 ? -0.5 : 0, blink: 0.3 }
      : { lSh: [-1.0, 0.3, 0.2], lEl: 1.2, rSh: [-0.5, 0, -0.1], rEl: 1.4, headX: 0.15, blink: Math.sin(f * 0.6) > 0.7 ? 1 : 0.4 };
    const nl = s === "years" ? (Math.sin(t * 9) > 0 ? 3 : 0.3) : 1.2;
    return (<><ambientLight intensity={0.18} color="#9a90ff" /><hemisphereLight args={["#6a5aa0", "#1a1010", 0.3]} /><DoorHall f={f} glow={1 + Math.sin(f * 0.2) * 0.1} nightLight={nl} gp={gp} />
      <group position={[-1.1, 0, -0.35]} rotation={[0, 0.5, 0]}><mesh position={[0.15, 0.78, 0.32]} rotation={[1.2, 0, 0]}><cylinderGeometry args={[0.045, 0.045, 0.015, 20]} /><meshStandardMaterial color="#d8d8e0" metalness={0.8} roughness={0.2} /></mesh></group></>);
  }
  if (s === "situp" || s === "cake" || s === "promise") {
    const up = s === "situp" ? ip(t, [A(53.6), A(55.4)], [0, 1], Easing.inOut(Easing.cubic)) : 1;
    const hp: Pose = { lHip: [-1.5, 0, 0.08], rHip: [-1.5, 0, -0.08], lKn: 0, rKn: 0, bend: -1.45 * (1 - up), lSh: [-0.3 + up * 0.2, 0, 0.3], rSh: [-0.3 + up * 0.2, 0, -0.3], lEl: 0.3, rEl: 0.3, blink: s === "promise" ? 0.35 : 0.15, headX: s === "promise" ? ip(t, [A(56.6), A(57.0), A(57.4)], [0, 0.25, 0]) : 0, headY: s === "cake" ? 0.4 : 0, strain: 0 };
    const S = 0.78;
    return (<><BedroomLights night purple={0.6} /><Room v={0} hit={-1} />
      <Char3 pose={hp} look={TEEN} position={[-2.35, 0.63 - 0.93 * S, -1.45]} rotationY={Math.PI / 2} scale={S} t={f} />
      <group position={[-0.6, 0.012, -0.3]} scale={0.7}><Cracks p={1} age={6} /></group>
      {s !== "situp" && <>
        <Char3 pose={{ lSh: [-1.15, 0.35, 0.1], rSh: [-1.15, -0.35, -0.1], lEl: 0.9, rEl: 0.9, mouth: TL.mouth("grandpa/birthday", t), headX: 0.1, blink: 0.25, bend: 0.08 }} look={GRANDPA3} position={[-0.3, 0, -0.45]} rotationY={-1.75} scale={0.94} t={f} />
        <group position={[-0.78, 1.0, -0.5]}><Cake f={f} /></group>
      </>}
    </>);
  }
  if (s === "gym") {
    const tt = t - A(58.6);
    const ty = Math.max(6.5, 17 - tt * tt * 3.2);
    return (<>
      <color attach="background" args={["#1a1820"]} /><fog attach="fog" args={["#2a2632", 22, 60]} />
      <ambientLight intensity={0.35} color="#fff1dc" /><hemisphereLight args={["#fff3dd", "#5a4030", 0.6]} />
      <directionalLight position={[6, 18, 10]} intensity={1.6} color="#fff0d6" />
      {[-14, -5, 5, 14].map((x) => <pointLight key={x} position={[x, 17, -4]} intensity={14} distance={34} color="#ffe9c4" />)}
      <group scale={1.45}><GymRoom /></group>
      <group position={[0, 0, -0.95]}><Truss y={ty} tilt={0.04} lightsOn={Math.sin(tt * 40) > 0 ? 1 : 0.2} top={19.6} /></group>
      <Sparks age={tt} at={[-3.3, 17.3, -0.95]} n={60} /><Sparks age={tt - 0.2} at={[3.3, 17.3, -0.95]} n={60} />
      <group scale={1.45}><Crowd lookUp={1} panic={1} phones={0} t={t} /></group>
      <Char3 pose={{ headX: -0.5, lookY: 0.8 }} look={HERO3_SCHOOL} t={f} position={[0.2, 0, -1.6]} />
    </>);
  }
  return null;
};

const ECG: React.FC<{ t: number; bpm: number; label: string; color?: string; x?: number; y?: number }> = ({ t, bpm, label, color = "#ff4d5a", x = 1360, y = 760 }) => {
  const W = 480, H = 140, pts: string[] = [];
  for (let i = 0; i <= 160; i++) { const tt = t - (160 - i) * 0.02; const ph = (tt * bpm / 60) % 1; let v = 0; if (ph < 0.04) v = -ph * 8; else if (ph < 0.08) v = -0.32 + (ph - 0.04) * 40; else if (ph < 0.12) v = 1.28 - (ph - 0.08) * 40; else if (ph > 0.3 && ph < 0.4) v = Math.sin(((ph - 0.3) / 0.1) * Math.PI) * 0.25; pts.push(`${(i / 160) * W},${H * 0.6 - v * H * 0.45}`); }
  return (
    <div style={{ position: "absolute", left: x, top: y, width: W, padding: 18, background: "rgba(5,8,14,0.72)", borderRadius: 18, border: `3px solid ${color}` }}>
      <svg width={W} height={H}><polyline points={pts.join(" ")} fill="none" stroke={color} strokeWidth={5} strokeLinejoin="round" /></svg>
      <div style={{ fontFamily: "Anton, Impact, sans-serif", fontSize: 52, color, lineHeight: 1, whiteSpace: "nowrap" }}>{label}</div>
    </div>
  );
};

export const Ep3Part4: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, TL.total + 1) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  const sh = shot.s === "g10" ? 0.012 : shot.s === "sled" ? 0.03 : shot.s === "gym" ? 0.04 : shot.s === "drop" && t > A(34.6) && t < A(35.0) ? 0.01 : 0.004;
  pos = pos.clone().add(V(Math.sin(f * 2.9) * sh + Math.sin(f * 0.13) * 0.02, Math.cos(f * 3.7) * sh + Math.sin(f * 0.17) * 0.015, 0));
  const T0 = LEAD;
  const filter = shot.s === "sled" || shot.s === "stapp" ? `sepia(0.55) contrast(1.05)${shot.s === "stapp" ? " saturate(1.4)" : ""}` : undefined;
  const redEyes = shot.s === "stapp" ? ip(t, [A(17.3), A(18.0)], [0, 0.55]) : 0;
  const flash = ip(t, [A(34.6), A(34.62), A(34.9)], [0, 0.35, 0]);
  const bpmHall = Math.round(ip(t, [A(41.8), A(46.5), A(47.6)], [96, 142, 176]) + Math.sin(f * 0.3) * 2);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter }}>
        <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.02, far: 300 }}>
          <Env />
          <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
          <World s={shot.s} t={t} f={f} />
          <EffectComposer multisampling={4}>
            <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
            <Bloom intensity={0.7} luminanceThreshold={0.86} luminanceSmoothing={0.2} mipmapBlur />
            <Noise opacity={shot.s === "sled" || shot.s === "stapp" ? 0.09 : 0.035} />
            <Vignette eskil={false} offset={0.25} darkness={0.65} />
          </EffectComposer>
        </ThreeCanvas>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(255,0,20,0.0) 20%, rgba(200,0,20,0.9) 75%)", opacity: redEyes, mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      {shot.s === "heart" && <ECG t={t} bpm={t < A(5.4) ? 72 : 38} label={t < A(5.4) ? "PULSE 72" : "PULSE 38"} />}
      {shot.s === "hall" && <ECG t={t} bpm={bpmHall} label={`BPM ${bpmHall} / MAX 180`} color={bpmHall > 165 ? "#ff3b5c" : "#5fe0a0"} x={1300} y={80} />}
      <BigText text="YEAR 6" at={T0 + 0} size={170} dur={2.5} y={-320} color="#ffffff" />
      <BigText text="20 G" at={T0 + A(1.3)} size={240} dur={1.4} y={260} />
      <BigText text="YEAR 8" at={T0 + A(8.1)} size={170} dur={2.6} y={-320} color="#ffffff" />
      <BigText text="46 G" at={T0 + A(9.7)} size={240} dur={1.2} y={260} />
      <BigText text="1954" at={T0 + A(12.3)} size={160} dur={3.0} y={-330} color="#ffffff" />
      <BigText text="DR. JOHN STAPP" at={T0 + A(12.8)} size={100} dur={2.6} y={-190} color="#ffffff" />
      <BigText text="8,000 KCAL / DAY" at={T0 + A(22.6)} size={130} dur={2.6} y={-330} />
      <BigText text="YEAR 10" at={T0 + A(27.7)} size={170} dur={2.5} y={-320} color="#ffffff" />
      <BigText text="100 G" at={T0 + A(29.1)} size={260} dur={1.2} y={260} color="#ff3b5c" />
      <BigText text="YOUR HEAD = 1 POLAR BEAR" at={T0 + A(30.8)} size={110} dur={2.4} y={-330} />
      <BigText text="CRACK." at={T0 + A(34.7)} size={200} dur={1.4} y={-300} color="#ffffff" />
      <BigText text="YOU WIN." at={T0 + A(39.9)} size={180} dur={1.8} y={-300} />
      <BigText text="3,650 NIGHTS" at={T0 + A(50.2)} size={160} dur={2.8} y={-320} />
      <BigText text="ZERO MISSED" at={T0 + A(51.6)} size={120} dur={1.5} y={300} color="#5fe0a0" />
      <BigText text="AGE 16" at={T0 + A(53.5)} size={150} dur={2.0} y={-330} color="#ffffff" />
      <BigText text="6 MONTHS LATER..." at={T0 + A(58.7)} size={120} dur={2.2} y={-330} color="#ffffff" />
      <TLAudio tl={TL} file="ep3/part4.mp3" words={(words as any).words as Word[]} lead={T0} />
      <Audio src={staticFile("ep3/sfx/part4.wav")} />
      <Audio src={staticFile("ep3/sfx/part4_music.wav")} volume={0.5} />
    </AbsoluteFill>
  );
};
