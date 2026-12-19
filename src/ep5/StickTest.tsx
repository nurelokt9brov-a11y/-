// Test still: new reference-proportion servant (remark 33), full body like the reference bench shot.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, N8AO } from "@react-three/postprocessing";
import * as THREE from "three";
import { Cam } from "../ep3/three/Scene2";
import { Stick, S_SERVANT } from "./Stick";
import { DiningHall } from "./Sets";

export const StickTest: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping }} camera={{ fov: 40, near: 0.05, far: 200 }}>
        <color attach="background" args={["#f3e1c0"]} />
        <Cam pos={new THREE.Vector3(0.15, 1.05, 5.2)} tgt={new THREE.Vector3(0, 0.88, 1.5)} fov={38} />
        <hemisphereLight args={["#fff1dc", "#c08a5a", 1.4]} />
        <directionalLight position={[-6, 8, 5]} intensity={1.25} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.0005} />
        <DiningHall />
        <Stick look={S_SERVANT} position={[-0.34, 0, 1.7]} rotationY={0.35} pose={{ smile: 1, lSh: [-0.2, 0, 0.12], rSh: [-1.1, 0, -0.1], rEl: 1.3 }} />
        <Stick look={S_SERVANT} position={[0.36, 0, 1.5]} rotationY={-0.5} pose={{ lookX: -0.8, brow: 0.4 }} />
        <EffectComposer multisampling={4}><N8AO aoRadius={0.35} intensity={0.9} distanceFalloff={0.5} /></EffectComposer>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
