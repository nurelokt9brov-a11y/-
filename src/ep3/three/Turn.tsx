import React, { useMemo } from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { Char2, HERO2, Pose } from "./Char2";

const Env: React.FC = () => { const { gl, scene } = useThree(); useMemo(() => { scene.environment = new THREE.PMREMGenerator(gl).fromScene(new RoomEnvironment(), 0.04).texture; (scene as any).environmentIntensity = 0.5; }, [gl, scene]); return null; };
const Cam: React.FC<{ pos: [number, number, number]; tgt: [number, number, number] }> = ({ pos, tgt }) => { const { camera } = useThree(); camera.position.set(...pos); camera.lookAt(...tgt); return null; };
// 10 views: [angle around (rad), height, distance, target y, pose]
const VIEWS: [number, number, number, number, Pose][] = [
  [0, 1.3, 4.6, 1.2, {}], [0.6, 1.3, 4.6, 1.2, {}], [1.57, 1.3, 4.6, 1.2, {}], [2.5, 1.3, 4.6, 1.2, {}], [3.14, 1.3, 4.6, 1.2, {}],
  [-0.7, 1.3, 4.6, 1.2, {}], [0.3, 2.0, 1.7, 1.95, { strain: 0 }], [-0.4, 2.0, 1.7, 1.95, { strain: 1, mouth: 1 }], [0.5, 0.5, 4.4, 1.4, { lSh: [0, 0, 2.6], rSh: [0, 0, -2.6], lEl: 0, rEl: 0 }], [-0.3, 1.5, 4.4, 1.2, { lSh: [-0.2, 0, 1.4], rSh: [-0.2, 0, -1.4], lEl: 1.6, rEl: 1.6, strain: 0.5 }],
];
export const Ep3Turn: React.FC = () => {
  const f = useCurrentFrame(); const { width, height } = useVideoConfig();
  const [a, h, d, ty, pose] = VIEWS[Math.min(9, f)];
  return (
    <AbsoluteFill style={{ background: "#d9d6e8" }}>
      <ThreeCanvas width={width} height={height} shadows camera={{ fov: 35 }} gl={{ toneMapping: THREE.ACESFilmicToneMapping }}>
        <Env /><Cam pos={[Math.sin(a) * d, h, Math.cos(a) * d]} tgt={[0, ty, 0]} />
        <color attach="background" args={["#d9d6e8"]} />
        <hemisphereLight args={["#ffffff", "#8a7f99", 0.9]} />
        <directionalLight position={[2, 4, 3]} intensity={1.6} castShadow shadow-mapSize={[2048, 2048]} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow><circleGeometry args={[3, 48]} /><meshStandardMaterial color="#c9c4dc" /></mesh>
        <Char2 pose={pose} look={{ ...HERO2, shirtless: true, muscle: 1.15, pants: "#2d3550" }} />
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
