// Ep5 test: "The King Who Ate While Everyone Watched" — servant shots (vertical 9:16).
// Shot A (0–5 s): 40 identical servants carry dishes through the palace gallery (dolly back).
// Shot B (5–10 s): a row of servants along the dining-hall wall, all chewing in sync (dolly along row).
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, Easing, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, HueSaturation, BrightnessContrast } from "@react-three/postprocessing";
import * as THREE from "three";
import "@react-three/fiber";
import { Pose } from "../ep3/three/Char2";
import { Char3, Look3 } from "../ep3/three/Char3";
import { Env, Cam, std, B } from "../ep3/three/Scene2";

export const KINGTEST_FRAMES = 300;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const io = Easing.inOut(Easing.sin);
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

// ONE servant, duplicated. Royal-blue livery, white powdered wig.
export const SERVANT3: Look3 = { skin: "#f1dccb", pants: "#f2ead8", shirt: "#2b4fae", sleeves: true, hair: "bob", hairColor: "#f6f4ee", shoes: "#1a1620" };
const N = 40;
const SC = 0.8;

// ---------------- materials ----------------
const useMats = () => useMemo(() => ({
  floorA: std({ color: "#e9d9b8", roughness: 0.35 }),
  floorB: std({ color: "#9a6a3e", roughness: 0.35 }),
  wall: std({ color: "#f3e6c8" }),
  panel: std({ color: "#e6d1a6" }),
  gold: std({ color: "#e0aa3a", metalness: 0.6, roughness: 0.3 }),
  mirror: std({ color: "#b9d6ee", metalness: 0.5, roughness: 0.12 }),
  sky: new THREE.MeshBasicMaterial({ color: "#8fd0ff" }),
  ceil: std({ color: "#f0d9a8" }),
  fresco: std({ color: "#e8c27a", metalness: 0.3, roughness: 0.4 }),
  red: std({ color: "#9e2430" }),
  silver: std({ color: "#e8ecf2", metalness: 0.85, roughness: 0.18 }),
  flame: new THREE.MeshBasicMaterial({ color: "#ffd27a" }),
  cloth: std({ color: "#fbf7ee" }),
  wood: std({ color: "#7a4a2a" }),
}), []);
type Mats = ReturnType<typeof useMats>;

// ---------------- gallery (long hall along -z) ----------------
const HW = 3.2; // half width
const LEN = 70;
const Gallery: React.FC<{ m: Mats }> = ({ m }) => {
  const tiles = useMemo(() => {
    const g = new THREE.PlaneGeometry(1, 1); const out: React.ReactNode[] = [];
    for (let i = 0; i < 7; i++) for (let j = 0; j < LEN; j++) {
      out.push(<mesh key={`${i}_${j}`} geometry={g} material={(i + j) % 2 ? m.floorA : m.floorB} position={[-3 + i, 0.001, 4 - j]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow />);
    }
    return out;
  }, [m]);
  const bays = Array.from({ length: Math.ceil(LEN / 4) }, (_, k) => 3 - k * 4);
  return (
    <group>
      {tiles}
      {/* red runner carpet */}
      <B s={[1.6, 0.01, LEN]} p={[0, 0.006, 4 - LEN / 2]} m={m.red} />
      {/* ceiling + fresco band */}
      <B s={[HW * 2, 0.2, LEN]} p={[0, 5.6, 4 - LEN / 2]} m={m.ceil} />
      <B s={[HW * 1.2, 0.05, LEN]} p={[0, 5.48, 4 - LEN / 2]} m={m.fresco} />
      <B s={[HW * 2, 5.6, 0.3]} p={[0, 2.8, 4 - LEN]} m={m.wall} />
      <B s={[2.2, 4.2, 0.1]} p={[0, 2.1, 4.2 - LEN]} m={m.gold} />
      {bays.map((z, k) => (
        <group key={k} position={[0, 0, z]}>
          {/* left wall: tall arched windows with sky */}
          <B s={[0.3, 5.6, 1.2]} p={[-HW, 2.8, -1.4]} m={m.wall} />
          <B s={[0.3, 5.6, 1.2]} p={[-HW, 2.8, 1.4]} m={m.wall} />
          <B s={[0.3, 1.0, 1.8]} p={[-HW, 0.5, 0]} m={m.panel} />
          <B s={[0.3, 0.9, 1.8]} p={[-HW, 5.15, 0]} m={m.wall} />
          <mesh position={[-HW - 0.2, 2.85, 0]} rotation={[0, Math.PI / 2, 0]} material={m.sky}><planeGeometry args={[1.8, 3.7]} /></mesh>
          <B s={[0.06, 3.7, 0.06]} p={[-HW + 0.05, 2.85, 0]} m={m.gold} />
          <B s={[0.06, 0.06, 1.8]} p={[-HW + 0.05, 2.85, 0]} m={m.gold} />
          <B s={[0.12, 5.4, 0.22]} p={[-HW + 0.16, 2.7, 0.95]} m={m.gold} />
          {/* right wall: mirror arches */}
          <B s={[0.3, 5.6, 4]} p={[HW, 2.8, 0]} m={m.wall} />
          <B s={[0.05, 3.5, 1.7]} p={[HW - 0.17, 2.75, 0]} m={m.mirror} />
          <B s={[0.08, 0.1, 1.9]} p={[HW - 0.18, 4.55, 0]} m={m.gold} />
          <B s={[0.08, 0.1, 1.9]} p={[HW - 0.18, 0.95, 0]} m={m.gold} />
          <B s={[0.12, 5.4, 0.22]} p={[HW - 0.16, 2.7, 0.95]} m={m.gold} />
          {/* chandelier */}
          <Chandelier m={m} p={[0, 4.3, 0]} />
        </group>
      ))}
    </group>
  );
};
const Chandelier: React.FC<{ m: Mats; p: [number, number, number] }> = ({ m, p }) => (
  <group position={p}>
    <B s={[0.03, 1.2, 0.03]} p={[0, 0.6, 0]} m={m.gold} />
    <mesh material={m.gold}><torusGeometry args={[0.45, 0.04, 8, 24]} /></mesh>
    <mesh material={m.gold} position={[0, -0.15, 0]}><sphereGeometry args={[0.14, 16, 12]} /></mesh>
    {Array.from({ length: 8 }, (_, i) => { const a = (i / 8) * Math.PI * 2; return <mesh key={i} material={m.flame} position={[Math.cos(a) * 0.45, 0.1, Math.sin(a) * 0.45]}><sphereGeometry args={[0.04, 8, 6]} /></mesh>; })}
  </group>
);

// silver platter with cloche, carried in front of the chest
const Platter: React.FC<{ m: Mats }> = ({ m }) => (
  <group>
    <mesh material={m.silver} castShadow><cylinderGeometry args={[0.32, 0.3, 0.03, 32]} /></mesh>
    <mesh material={m.silver} position={[0, 0.015, 0]} castShadow><sphereGeometry args={[0.24, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
    <mesh material={m.gold} position={[0, 0.27, 0]}><sphereGeometry args={[0.035, 12, 8]} /></mesh>
  </group>
);

const carry = (t: number, i: number): Pose => {
  const ph = t * 7.5 + i * 0.15; const s = Math.sin(ph) * 0.32;
  return { lHip: [s, 0, 0.03], rHip: [-s, 0, -0.03], lKn: Math.max(0, -s) * 0.9, rKn: Math.max(0, s) * 0.9, y: -Math.abs(Math.cos(ph)) * 0.03,
    lSh: [-0.75, 0.25, 0.1], rSh: [-0.75, -0.25, -0.1], lEl: 1.15, rEl: 1.15, headX: -0.05, blink: 0.15, mouth: 0 };
};

// ---------------- shot A: procession ----------------
const SP = 1.1; // walking speed m/s
const GAP = 1.35;
const Procession: React.FC<{ t: number; m: Mats }> = ({ t, m }) => (
  <group>
    {Array.from({ length: N }, (_, i) => {
      const z = -1.2 - i * GAP + t * SP;
      const x = (i % 2 ? 0.05 : -0.05);
      return (
        <group key={i} position={[x, 0, z]}>
          <Char3 pose={carry(t, i)} look={SERVANT3} scale={SC} t={t * 30} />
          <group position={[0, 1.3 * SC, 0.46 * SC]}><Platter m={m} /></group>
        </group>
      );
    })}
  </group>
);

// ---------------- shot B: chewing row ----------------
const chewMouth = (t: number) => { const c = (t * 2.6) % 1; return c < 0.45 ? 1.0 : 0.0; };
const Chewers: React.FC<{ t: number; m: Mats }> = ({ t, m }) => {
  const c = (t * 2.6) % 1;
  const nod = Math.sin(t * 2.6 * Math.PI * 2) * 0.05;
  return (
    <group>
      {Array.from({ length: N }, (_, i) => {
        const z = 2 - i * 0.95;
        const pose: Pose = { lSh: [0.25, 0, 0.12], rSh: [0.25, 0, -0.12], lEl: 0.25, rEl: 0.25, headX: 0.04 + nod, headY: 0.12, mouth: chewMouth(t), blink: c < 0.45 ? 0.35 : 0.15, lookX: 0.6, strain: 0 };
        return <Char3 key={i} pose={pose} look={SERVANT3} position={[HW - 0.75, 0, z]} rotationY={-Math.PI / 2 + 0.15} scale={SC} t={t * 30} />;
      })}
      {/* the king's table they are staring at (soft in background) */}
      <group position={[-1.4, 0, -2]}>
        <B s={[1.4, 0.06, 6]} p={[0, 0.82, 0]} m={m.cloth} />
        <B s={[1.3, 0.8, 5.8]} p={[0, 0.4, 0]} m={m.red} />
        {[-2, -0.6, 0.8, 2.2].map((z, k) => <group key={k} position={[0, 0.86, z]}><Platter m={m} /></group>)}
      </group>
    </group>
  );
};

// ---------------- lights ----------------
const Lights: React.FC = () => (
  <>
    <hemisphereLight args={["#bfe3ff", "#d9a46a", 1.1]} />
    <ambientLight intensity={0.35} color="#fff1dc" />
    <directionalLight position={[-8, 9, 3]} intensity={3.2} color="#ffd8a0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-40} shadow-camera-far={60} shadow-bias={-0.0004} />
    <pointLight position={[0, 4, 0]} intensity={6} distance={14} color="#ffc070" />
  </>
);

// ---------------- composition ----------------
export const KingTest: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30;
  const m = useMats();
  const A = t < 5;
  const u = A ? t / 5 : (t - 5) / 5;
  let pos: THREE.Vector3, tgt: THREE.Vector3, fov: number;
  if (A) {
    // in front of the column, low, slightly to the side, dollying back at walking speed
    const back = t * SP;
    pos = V(1.25, 1.75, 4.6 + back);
    tgt = V(-0.25, 0.95, -8 + back);
    fov = 42;
  } else {
    // dolly along the row at face height
    const z = ip(u, [0, 1], [2.6, -3.2], io);
    pos = V(0.55, 1.55, z + 2.4);
    tgt = V(HW - 0.9, 1.05, z - 7);
    fov = 42;
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.05, far: 120 }}>
        <color attach="background" args={["#8fd0ff"]} />
        <fog attach="fog" args={["#f6dfb4", 14, 60]} />
        <Env />
        <Cam pos={pos} tgt={tgt} fov={fov} />
        <Lights />
        <Gallery m={m} />
        {A ? <Procession t={t} m={m} /> : <Chewers t={t - 5} m={m} />}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.4} intensity={1.2} distanceFalloff={0.6} />
          <Bloom intensity={0.6} luminanceThreshold={0.85} luminanceSmoothing={0.2} mipmapBlur />
          <HueSaturation saturation={0.18} />
          <BrightnessContrast brightness={0.02} contrast={0.05} />
          <Vignette eskil={false} offset={0.3} darkness={0.45} />
        </EffectComposer>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
