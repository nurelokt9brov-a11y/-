import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { EffectComposer, Bloom, Vignette } from "@react-three/postprocessing";

export const GLTest: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas width={width} height={height} shadows camera={{ position: [0, 1.6, 6], fov: 50 }}>
      <color attach="background" args={["#1a2440"]} />
      <fog attach="fog" args={["#1a2440", 6, 20]} />
      <ambientLight intensity={0.3} />
      <pointLight position={[1, 3, 1]} intensity={30} color="#ffb060" castShadow />
      <mesh position={[0, 0.5, 0]} rotation={[0, frame * 0.03, 0]} castShadow receiveShadow>
        <boxGeometry args={[1, 1, 1]} />
        <meshStandardMaterial color="#c08050" />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[20, 20]} />
        <meshStandardMaterial color="#6a5a50" />
      </mesh>
      <mesh position={[1, 3, 1]}>
        <sphereGeometry args={[0.1]} />
        <meshBasicMaterial color={[8, 5, 2]} toneMapped={false} />
      </mesh>
      <EffectComposer>
        <Bloom intensity={1.2} luminanceThreshold={0.9} mipmapBlur />
        <Vignette darkness={0.5} />
      </EffectComposer>
    </ThreeCanvas>
  );
};
