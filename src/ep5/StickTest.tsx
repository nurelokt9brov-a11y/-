// Test still: 3D servant built from the approved drawing — front view (to match the drawing) and 3/4 view.
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Cam } from "../ep3/three/Scene2";
import { Servant3D } from "./Servant3D";

export const StickTest: React.FC = () => {
  const f = useCurrentFrame();
  const yaw = f === 0 ? 0 : 0.6;
  return (
    <AbsoluteFill style={{ background: "#d8c8a8" }}>
      <ThreeCanvas width={1080} height={1920} gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping }} camera={{ fov: 20, near: 0.05, far: 100 }}>
        <Cam pos={new THREE.Vector3(0, 0.95, 6.6)} tgt={new THREE.Vector3(0, 0.92, 0)} fov={20} />
        <ambientLight intensity={0.9} />
        <directionalLight position={[-5, 3, 4]} intensity={1.6} />
        <Servant3D rotationY={yaw} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
