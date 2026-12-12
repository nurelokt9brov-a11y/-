import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, HERO3_SCHOOL, MIRA3, DAX3 } from "./three/Char3";
import { Env, Cam } from "./three/Scene2";
import { BusStop, Cafeteria, EXTRAS } from "./three/Sets3";
import { HospRoom, MetalBall, slothBusDrawing, notebookPage, SubButton } from "./three/Sets7";
import { BigText, Word } from "../ep2/Engine";
import { makeTL, TLAudio } from "./Timeline";
import words from "./words7.json";

const LEAD = 0.3;
const TL = makeTL(45.52, [
  { at: 17.35, line: "dax/race2" },
  { at: 17.35, line: "hero/okay" },
  { at: 25.88, line: "mira/night" },
  { at: 25.88, line: "hero/normal" },
  { at: 25.88, line: "mira/lucky" },
]);
const A = TL.A;
export const P7_FRAMES = Math.round((TL.total + LEAD + 2.5) * 30);
const L = (k: string) => TL.lines.find((l) => l.key === k)!;
const LD = L("dax/race2"), LO = L("hero/okay"), LN = L("mira/night"), LH = L("hero/normal"), LL = L("mira/lucky");

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const sit = (s: number, p: Pose = {}): [Pose, number] => [{ lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, lSh: [-0.6, 0, 0.12], rSh: [-0.6, 0, -0.12], lEl: 1.0, rEl: 1.0, ...p }, 0.5 - 0.93 * s];

type Scene = "hosp" | "ball" | "fine" | "stop" | "race2" | "okay" | "go" | "nosloth" | "lunch" | "night" | "normal" | "lucky" | "drawing" | "hnight" | "plan" | "sub";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const SHOTS: Shot[] = [
  { a: -1, b: A(5.36), s: "hosp", cam: (u) => ({ pos: V(1.6 - u * 0.4, 1.5, 1.8 - u * 0.3), tgt: V(-0.3, 1.1, -0.6), fov: 44 }) },
  { a: A(5.36), b: A(10.34), s: "ball", cam: (u) => ({ pos: V(0.0, 0.45 - u * 0.05, 0.55 - u * 0.12), tgt: V(0, 0.06, 0), fov: 38 }) },
  { a: A(10.34), b: A(14.7), s: "fine", cam: (u, t) => ({ pos: V(-4 + (t - A(10.34)) * 0.7 + 1.6, 1.4, 3.0), tgt: V(-4 + (t - A(10.34)) * 0.7, 1.2, 0.2), fov: 42 }) },
  { a: A(14.7), b: LD.t0 - 0.15, s: "stop", cam: (u) => ({ pos: V(1.8 - u * 0.3, 1.5, 3.4), tgt: V(-0.2, 1.2, 0.0), fov: 42 }) },
  { a: LD.t0 - 0.15, b: LO.t0 - 0.1, s: "race2", cam: () => ({ pos: V(-0.2, 1.65, 1.9), tgt: V(-0.5, 1.6, 0.0), fov: 38 }) },
  { a: LO.t0 - 0.1, b: A(17.36), s: "okay", cam: () => ({ pos: V(0.2, 1.6, 1.3), tgt: V(0.9, 1.55, -0.1), fov: 36 }) },
  { a: A(17.36), b: A(20.8), s: "go", cam: (u) => ({ pos: V(-1.3 + u * 0.2, 1.5, -2.5), tgt: V(0.0, 1.5, 1.6), fov: 46 }) },
  { a: A(20.8), b: A(23.02), s: "nosloth", cam: (u) => ({ pos: V(0.3, 1.6, 1.6 - u * 0.2), tgt: V(-0.5, 1.55, 0.0), fov: 38 }) },
  { a: A(23.02), b: LN.t0 - 0.15, s: "lunch", cam: (u) => ({ pos: V(0.0, 1.35, 1.9 - u * 0.2), tgt: V(-0.05, 1.05, -0.7), fov: 40 }) },
  { a: LN.t0 - 0.15, b: LH.t0 - 0.1, s: "night", cam: () => ({ pos: V(0.6, 1.3, 1.0), tgt: V(-0.4, 1.15, -0.75), fov: 36 }) },
  { a: LH.t0 - 0.1, b: LL.t0 - 0.1, s: "normal", cam: () => ({ pos: V(-0.6, 1.3, 1.0), tgt: V(0.35, 1.2, -0.75), fov: 36 }) },
  { a: LL.t0 - 0.1, b: A(25.89), s: "lucky", cam: () => ({ pos: V(0.0, 1.35, 1.7), tgt: V(-0.05, 1.05, -0.7), fov: 40 }) },
  { a: A(25.89), b: A(32.0), s: "drawing", cam: (u) => ({ pos: V(0.0, 1.55, 0.25), tgt: V(0.0, 0.8, -0.35), fov: 44 }) },
  { a: A(32.0), b: A(38.1), s: "hnight", cam: (u) => ({ pos: V(1.3 - u * 0.4, 1.45, 1.4 - u * 0.4), tgt: V(-0.3, 1.15, -0.6), fov: 42 }) },
  { a: A(38.1), b: A(41.7), s: "plan", cam: (u) => ({ pos: V(0, 0.9 - u * 0.25, 0.05), tgt: V(0, 0, 0), fov: 40 }) },
  { a: A(41.7), b: 999, s: "sub", cam: (u) => ({ pos: V(0, 1.7, 2.6 - u * 0.3), tgt: V(0, 0.9, 0), fov: 42 }) },
];

const Day: React.FC<{ bg?: string }> = ({ bg = "#e8efe4" }) => (<>
  <color attach="background" args={[bg]} /><ambientLight intensity={0.65} /><hemisphereLight args={["#ffffff", "#5a4030", 0.6]} />
  <directionalLight position={[4, 8, 5]} intensity={2.2} color="#fff3e0" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} />
</>);
const walk = (f: number, amp = 0.4, sp = 0.25): Pose => { const s = Math.sin(f * sp) * amp; return { lHip: [s, 0, 0.03], rHip: [-s, 0, -0.03], lKn: Math.max(0, -s) * 0.8, rKn: Math.max(0, s) * 0.8, lSh: [-s * 0.6, 0, 0.12], rSh: [s * 0.6, 0, -0.12], lEl: 0.3, rEl: 0.3 }; };

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  const busDraw = useMemo(() => new THREE.MeshStandardMaterial({ map: slothBusDrawing(), roughness: 0.8 }), []);
  const nb = useMemo(() => new THREE.MeshStandardMaterial({ map: notebookPage(), roughness: 0.9 }), []);
  if (s === "hosp") {
    const poke = Math.max(0, Math.sin(f * 0.25));
    return (<><Day bg="#dfeef0" /><HospRoom f={f} gp={{ rSh: [-1.1 + poke * 0.25, 0, -0.1], rEl: 0.8, lSh: [-0.3, 0, 0.3], headX: 0.25, blink: 0.4, mouth: Math.sin(f * 0.5) > 0.3 ? 1.2 : 0, strain: 0.3 }} />
      <Char3 pose={{ bend: Math.abs(Math.sin(f * 0.4)) * 0.12, mouth: 1.7, blink: 0.6, lSh: [-0.2, 0, 0.5], rSh: [-1.2, 0, -0.4], rEl: 1.6 }} look={HERO3_SCHOOL} position={[1.3, 0, -0.1]} rotationY={-1.0} scale={0.8} t={f} /></>);
  }
  if (s === "ball") return (<><ambientLight intensity={0.4} /><spotLight position={[0.4, 1.4, 0.8]} angle={0.5} penumbra={0.6} intensity={5} castShadow target-position={[0, 0, 0]} /><pointLight position={[-0.6, 0.3, 0.3]} color="#a03cff" intensity={1.2} /><MetalBall f={f} /></>);
  if (s === "fine") return (<><BusStop bus={false} /><Day bg="#ffd9a8" /><Char3 pose={{ ...walk(f), blink: 0.3, mouth: 0 }} look={HERO3_SCHOOL} position={[-4 + (t - A(10.34)) * 0.7, 0, 0.2]} rotationY={Math.PI / 2} scale={0.8} t={f} /></>);
  if (s === "stop" || s === "race2" || s === "okay" || s === "go" || s === "nosloth") {
    const daxPose: Pose = s === "go" ? { lHip: [0.9, 0, 0.03], rHip: [-0.7, 0, -0.03], lKn: 0.5, rKn: 1.0, lSh: [-1.0, 0, 0.2], rSh: [0.8, 0, -0.2], lEl: 1.4, rEl: 1.4, bend: 0.3, mouth: 1.7, blink: -0.4, headY: 0.8 }
      : s === "nosloth" ? { mouth: ip(t, [A(21.6), A(21.9)], [1.7, 0]), blink: 0.2, headX: ip(t, [A(21.8), A(22.2), A(22.5)], [0, 0.25, 0]), lSh: [-0.2, 0, 0.2] }
      : { lSh: [-1.2, 0.6, 0.2], rSh: [-1.2, -0.6, -0.2], lEl: 1.8, rEl: 1.8, mouth: TL.mouth("dax/race2", t), blink: 0.3, headX: -0.05 };
    const busX = s === "go" || s === "nosloth" ? 1.0 : s === "stop" ? ip(t, [A(14.7), A(17.0)], [30, 1.0], Easing.out(Easing.cubic)) : 1.0;
    return (<><Day bg="#ffe2b8" /><BusStop bus={false} />
      <group position={[busX - 3.5, 0, 0]}><BusOnly /></group>
      <Char3 pose={daxPose} look={DAX3} position={[-0.5, 0, 0.0]} rotationY={s === "go" ? Math.PI / 2 : s === "nosloth" ? 1.2 : 0.5} scale={0.82} t={f} />
      {(s === "stop" || s === "race2" || s === "okay") && <Char3 pose={{ blink: 0.4, mouth: TL.mouth("hero/okay", t), lSh: [-0.2, 0, 0.15], headY: -0.3 }} look={HERO3_SCHOOL} position={[0.9, 0, -0.1]} rotationY={-0.8} scale={0.8} t={f} />}
      {(s === "go" || s === "nosloth") && <Char3 pose={{ blink: 0.3, lSh: [-0.6, 0, 0.12], rSh: [-1.6, 0, -0.5], rEl: 1.2 }} look={HERO3_SCHOOL} position={[busX + 1.3, 1.15, 2.85]} rotationY={Math.PI} scale={0.7} t={f} />}
      {s === "go" && Array.from({ length: 10 }, (_, i) => <mesh key={i} position={[-0.8 + Math.sin(i * 3) * 0.8, 0.4 + (i % 4) * 0.35, 0.5 + Math.cos(i) * 0.4]} rotation={[i, i * 2, 0]}><planeGeometry args={[0.08, 0.05]} /><meshStandardMaterial color={i % 2 ? "#e9a23b" : "#c8552e"} side={THREE.DoubleSide} /></mesh>)}
    </>);
  }
  if (s === "lunch" || s === "night" || s === "normal" || s === "lucky" || s === "drawing") {
    const slide = s === "lunch" ? ip(t, [A(23.2), A(24.6)], [1.4, 0], Easing.out(Easing.cubic)) : 0;
    const [hp, hy] = sit(0.78, { blink: 0.3, mouth: TL.mouth("hero/normal", t), lSh: [-0.9, 0, 0.1], rSh: [-0.9, 0, -0.1], lEl: 1.3, rEl: 1.3, headY: s === "night" || s === "lucky" ? 0.35 : 0 });
    const [mp, my] = sit(0.7, { blink: 0.2, mouth: TL.mouth("mira/night", t) || TL.mouth("mira/lucky", t), headY: s === "normal" ? -0.45 : 0.2, rSh: [s === "drawing" ? -1.3 : -0.9, 0, -0.1], rEl: s === "drawing" ? 0.4 : 1.2, lSh: [-0.9, 0, 0.1], lEl: 1.3 });
    const push = s === "drawing" ? ip(t, [A(26.1), A(27.4)], [0, 1], Easing.out(Easing.cubic)) : 0;
    return (<><Day /><Cafeteria f={f} />
      <Char3 pose={hp} look={HERO3_SCHOOL} position={[0.35, hy, -0.75]} scale={0.78} t={f} />
      <Char3 pose={mp} look={MIRA3} position={[-0.42 - slide, my, -0.75]} rotationY={0.25} scale={0.7} t={f} />
      {s === "drawing" && <mesh material={busDraw} position={[-0.3 + push * 0.35, 0.815, -0.3]} rotation={[-Math.PI / 2, 0, push * 0.15]}><planeGeometry args={[0.4, 0.4]} /></mesh>}
    </>);
  }
  if (s === "hnight") {
    const draw = Math.sin(f * 0.6) * 0.08;
    return (<><ambientLight intensity={0.12} color="#8090ff" /><HospRoom f={f} night tray={false} notebook gp={{ rSh: [-1.0 + draw, 0.2, -0.1], rEl: 1.4, lSh: [-0.9, -0.2, 0.2], lEl: 1.2, headX: 0.35, blink: 0.35, mouth: 0, strain: 0 }} /></>);
  }
  if (s === "plan") return (<><color attach="background" args={["#100c08"]} /><ambientLight intensity={0.2} /><pointLight position={[-0.4, 0.6, 0.3]} color="#ffbf6e" intensity={3} distance={2} /><mesh material={nb} rotation={[-Math.PI / 2, 0, 0]}><planeGeometry args={[1.0, 0.75]} /></mesh>
    <group position={[0.25 + Math.sin(f * 0.2) * 0.05, 0.05, 0.12]} rotation={[0.3, 0, -0.6]}><mesh position={[0, 0.12, 0]}><cylinderGeometry args={[0.008, 0.008, 0.25, 8]} /><meshStandardMaterial color="#e9c46a" /></mesh></group></>);
  if (s === "sub") {
    const press = ip(t, [A(43.4), A(44.1), A(44.8), A(45.2)], [0, 1, 1, 0], Easing.inOut(Easing.sin));
    return (<><Day bg="#1b1830" /><mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[20, 20]} /><meshStandardMaterial color="#2a2440" /></mesh>
      <group position={[0, 0.6, 0]}><SubButton press={press} /></group>
      <mesh position={[0, 0.3, 0]}><boxGeometry args={[2.4, 0.6, 1.0]} /><meshStandardMaterial color="#3a3450" /></mesh>
      <Char3 pose={{ rSh: [-1.2 - press * 0.3, 0, -0.1], rEl: 0.5 + press * 0.3, bend: 0.15 + press * 0.1, blink: 0.25, mouth: 0, headX: 0.25 }} look={HERO3_SCHOOL} position={[0.35, 0, -0.95]} scale={0.85} t={f} />
    </>);
  }
  return null;
};

// bus body copied from BusStop (bus only)
const BusOnly: React.FC = () => {
  const m = useMemo(() => ({ bus: new THREE.MeshStandardMaterial({ color: "#ffc93c", roughness: 0.5 }), glass: new THREE.MeshStandardMaterial({ color: "#9fd0ff", roughness: 0.1, metalness: 0.3, transparent: true, opacity: 0.55 }), tire: new THREE.MeshStandardMaterial({ color: "#111" }) }), []);
  return (
    <group position={[3.5, 0, 3.4]}>
      <mesh position={[0, 1.05, 0]} material={m.bus} castShadow><boxGeometry args={[7, 1.4, 2.3]} /></mesh>
      <mesh position={[0, 2.55, 0]} material={m.bus} castShadow><boxGeometry args={[7, 0.4, 2.3]} /></mesh>
      <mesh position={[0, 2.05, 1.12]} material={m.bus}><boxGeometry args={[7, 0.6, 0.06]} /></mesh>
      {[-3.45, 3.45].map((x) => <mesh key={x} position={[x, 2.05, 0]} material={m.bus}><boxGeometry args={[0.1, 0.6, 2.3]} /></mesh>)}
      {Array.from({ length: 7 }, (_, i) => <mesh key={"p" + i} position={[-3.2 + i * 1.0, 2.05, -1.12]} material={m.bus}><boxGeometry args={[0.2, 0.6, 0.06]} /></mesh>)}
      {Array.from({ length: 6 }, (_, i) => <mesh key={i} position={[-2.7 + i * 1.0, 2.05, -1.16]} material={m.glass}><planeGeometry args={[0.8, 0.6]} /></mesh>)}
      {[-2.3, 2.3].map((x) => <mesh key={x} position={[x, 0.42, -1.1]} rotation={[Math.PI / 2, 0, 0]} material={m.tire}><cylinderGeometry args={[0.42, 0.42, 0.3, 18]} /></mesh>)}
    </group>
  );
};

export const Ep3Part7: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, TL.total + 2) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  pos = pos.clone().add(V(Math.sin(f * 0.13) * 0.02, Math.sin(f * 0.17) * 0.015, 0));
  const T0 = LEAD;
  const flash = ip(t, [A(17.5), A(17.52), A(17.8)], [0, 0.5, 0]);
  const endFade = ip(t, [TL.total + 1.4, TL.total + 2.2], [0, 1]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter: shot.s === "go" ? "saturate(1.15)" : undefined }}>
        <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.02, far: 200 }}>
          <Env />
          <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
          <World s={shot.s} t={t} f={f} />
          <EffectComposer multisampling={4}>
            <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
            <Bloom intensity={0.7} luminanceThreshold={0.86} luminanceSmoothing={0.2} mipmapBlur />
            <Noise opacity={0.035} />
            <Vignette eskil={false} offset={0.25} darkness={0.6} />
          </EffectComposer>
        </ThreeCanvas>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <BigText text="3 DAYS. 3 COMPLAINTS." at={T0 + A(1.2)} size={110} dur={2.6} y={-330} color="#ffffff" />
      <BigText text="THE MACHINE: GONE" at={T0 + A(5.6)} size={120} dur={2.4} y={-330} color="#ff3b5c" />
      <BigText text="MONDAY" at={T0 + A(14.8)} size={150} dur={1.8} y={-330} color="#ffffff" />
      <BigText text="GO—" at={T0 + A(17.45)} size={240} dur={0.9} y={-280} />
      <BigText text="ALREADY SEATED" at={T0 + A(18.6)} size={120} dur={1.8} y={-330} color="#5fe0a0" />
      <BigText text="FIRST." at={T0 + A(31.3)} size={200} dur={1.2} y={-300} color="#ff3b5c" />
      <BigText text="MACHINE No. 2" at={T0 + A(38.4)} size={140} dur={1.6} y={-330} color="#ffffff" />
      <BigText text="MAX: 1000 G" at={T0 + A(40.0)} size={170} dur={1.7} y={-330} color="#ff3b5c" />
      <TLAudio tl={TL} file="ep3/part7.mp3" words={(words as any).words as Word[]} lead={T0} />
      <Audio src={staticFile("ep3/sfx/part7.wav")} />
      <Audio src={staticFile("ep3/sfx/part7_music.wav")} volume={0.5} />
      <AbsoluteFill style={{ background: "#000", opacity: endFade }} />
    </AbsoluteFill>
  );
};
