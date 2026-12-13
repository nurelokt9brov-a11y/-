import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO } from "@react-three/postprocessing";
import * as THREE from "three";
import { Env, Cam, Room, Cracks, Dust } from "./three/Scene2";
import { Char3, HERO3 } from "./three/Char3";
import { Pose } from "./three/Char2";

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
// crushed to one knee, one fist on the cracked floor, glaring up at the viewer
const POSE: Pose = {
  y: -0.42, bend: 0.38, headX: -0.32, headZ: 0.08, lookY: 0.55, lookX: 0.1,
  lHip: [-1.55, 0, 0.1], lKn: 1.7, rHip: [0.3, 0, -0.1], rKn: 1.6,
  lSh: [-0.35, 0, 0.5], lEl: 0.5, rSh: [-1.25, 0, -0.2], rEl: 0.1,
  strain: 1, mouth: 1, blink: 0.1,
};

export const Ep3Thumb2: React.FC = () => {
  const { width, height } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: "#120a24" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 40, near: 0.03, far: 60 }}>
        <Env />
        <Cam pos={V(2.2, 0.9, 2.85)} tgt={V(0.45, 1.08, -0.05)} fov={41} roll={-0.06} />
        <color attach="background" args={["#120a24"]} />
        <ambientLight intensity={0.35} color="#b9a8ff" />
        <hemisphereLight args={["#9a8cff", "#2a1a10", 0.5]} />
        <spotLight position={[2.4, 3.2, 3.4]} angle={0.45} penumbra={0.7} intensity={34} color="#fff1dc" distance={14} castShadow target-position={[0.3, 0.6, 0.3]} />
        <pointLight position={[-1.2, 1.6, -0.6]} intensity={3} color="#b04dff" distance={6} />
        <pointLight position={[0.3, 0.05, 0.35]} intensity={1.4} color="#c040ff" distance={3} />
        <Room v={1} hit={2} />
        <Cracks p={1} age={2.5} />
        <Dust f={40} on={1} />
        <Char3 pose={POSE} look={HERO3} t={40} position={[0.3, 0, 0.35]} rotationY={0.3} />
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={1.8} distanceFalloff={0.6} />
          <Bloom intensity={1.1} luminanceThreshold={0.8} luminanceSmoothing={0.2} mipmapBlur />
          <Vignette eskil={false} offset={0.3} darkness={0.55} />
        </EffectComposer>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
