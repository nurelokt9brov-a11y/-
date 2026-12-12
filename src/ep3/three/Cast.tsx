import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Env, Cam } from "./Scene2";
import { Char3, Look3, HERO3, HERO3_SCHOOL, KID3, MIRA3, DAX3, GRANDPA3, DOCTOR3, MAN3, ASTRO3, PILOT3 } from "./Char3";
import { Pose } from "./Char2";

const CAST: { name: string; role: string; look: Look3; s: number; pose?: Pose }[] = [
  { name: "HERO", role: "в школе", look: HERO3_SCHOOL, s: 1 },
  { name: "HERO", role: "10 лет в 100G", look: HERO3, s: 1, pose: { lSh: [0, 0, 0.35], rSh: [0, 0, -0.35] } },
  { name: "HERO", role: "в детстве", look: KID3, s: 0.68 },
  { name: "MIRA", role: "подруга", look: MIRA3, s: 0.9 },
  { name: "DAX", role: "задира", look: DAX3, s: 1.02, pose: { lSh: [0, 0, 0.2], rSh: [0, 0, -0.2], headX: -0.08 } },
  { name: "GRANDPA ILYA", role: "дедушка", look: GRANDPA3, s: 0.94, pose: { bend: 0.1 } },
  { name: "DOCTOR", role: "врач", look: DOCTOR3, s: 1 },
  { name: "MAN", role: "гость", look: MAN3, s: 1.02 },
  { name: "ASTRONAUT", role: "космос", look: ASTRO3, s: 1 },
  { name: "PILOT", role: "лётчик 9G", look: PILOT3, s: 1 },
];

const label = (name: string, role: string) => {
  const c = document.createElement("canvas"); c.width = 512; c.height = 160; const x = c.getContext("2d")!;
  x.fillStyle = "#1b1830"; x.textAlign = "center"; x.font = "64px Anton, Impact, sans-serif"; x.fillText(name, 256, 70);
  x.fillStyle = "#5a5570"; x.font = "bold 40px sans-serif"; x.fillText(role, 256, 130);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
};
const Label: React.FC<{ name: string; role: string; p: [number, number, number] }> = ({ name, role, p }) => {
  const tex = React.useMemo(() => label(name, role), [name, role]);
  return <mesh position={p} rotation={p[1] < 0.2 ? [-0.6, 0, 0] : [0, 0, 0]}><planeGeometry args={[1.6, 0.5]} /><meshBasicMaterial map={tex} transparent /></mesh>;
};

export const Ep3Cast: React.FC = () => {
  const { width, height } = useVideoConfig();
  const gap = 2.0;
  const place = (i: number): [number, number, number] => { const row = i < 5 ? 1 : 0; const k = i % 5; return [(k - 2) * gap + (row ? 0 : gap * 0.5) - gap * 0.25, row ? 0 : 1.2, row ? 1.6 : -1.6]; };
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#ece9f4, #cdc8de)" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 30, near: 0.1, far: 80 }}>
        <Env />
        <Cam pos={new THREE.Vector3(0, 2.8, 15.5)} tgt={new THREE.Vector3(0, 2.15, 0)} fov={31} />
        <ambientLight intensity={0.6} />
        <directionalLight position={[3, 7, 8]} intensity={2} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-4} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 20]} /><shadowMaterial opacity={0.18} /></mesh>
        <mesh position={[0, 0.6, -1.6]} receiveShadow castShadow><boxGeometry args={[12, 1.2, 1.6]} /><meshStandardMaterial color="#bdb6d4" roughness={0.9} /></mesh>
        {CAST.map((c, i) => { const p = place(i); return (
          <group key={i}>
            <Char3 pose={{ ...(c.pose ?? {}), blink: 0 }} look={c.look} scale={c.s} position={p} rotationY={-0.08} t={30} />
            <Label name={c.name} role={c.role} p={p[1] < 0.5 ? [p[0], 0.02, p[2] + 0.75] : [p[0], p[1] + 2.75 * c.s + 0.25, p[2]]} />
          </group>); })}
      </ThreeCanvas>
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 30 }}>
        <div style={{ fontFamily: "Anton, Impact, sans-serif", fontSize: 64, color: "#1b1830", letterSpacing: 3 }}>EPISODE 3 · CAST</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Ep3Mira: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#ece9f4, #cdc8de)" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 30, near: 0.1, far: 80 }}>
        <Env />
        <Cam pos={new THREE.Vector3(0, 1.9, 8.2)} tgt={new THREE.Vector3(0, 1.45, 0)} fov={30} />
        <ambientLight intensity={0.6} />
        <directionalLight position={[3, 7, 8]} intensity={2} castShadow shadow-mapSize={[2048, 2048]} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><planeGeometry args={[40, 20]} /><shadowMaterial opacity={0.18} /></mesh>
        <Char3 pose={{ blink: 0, lSh: [0, 0, 0.1], rSh: [0.2, 0, -0.15], rEl: 0.6 }} look={MIRA3} position={[-2.3, 0, 0]} rotationY={0} t={30} />
        <Char3 pose={{ blink: 0, headY: 0.15 }} look={MIRA3} position={[0, 0, 0]} rotationY={-0.7} t={30} />
        <Char3 pose={{ blink: 0 }} look={MIRA3} position={[2.3, 0, 0]} rotationY={-Math.PI / 2} t={30} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
