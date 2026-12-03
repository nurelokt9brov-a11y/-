import React from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import { useVideoConfig } from "remotion";
import { Bloom, EffectComposer, Noise, Vignette, DepthOfField } from "@react-three/postprocessing";

// One 3D shot. Look targets from the reference analysis: lifted blacks (p2 ~34),
// teal/orange, bloom on practicals, gentle vignette, soft fog.
export const Stage: React.FC<{
  bg: string;
  fog?: [string, number, number];
  exposure?: number;
  bloom?: number;
  dof?: { focus: number; range: number; bokeh: number };
  bloomThreshold?: number;
  children: React.ReactNode;
}> = ({ bg, fog, exposure = 1.0, bloom = 0.9, dof, bloomThreshold = 0.85, children }) => {
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows={{ type: THREE.PCFSoftShadowMap }}
      gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: exposure }}
      camera={{ fov: 45, near: 0.05, far: 200, position: [0, 1.5, 5] }}
    >
      <color attach="background" args={[bg]} />
      {fog && <fog attach="fog" args={fog} />}
      {children}
      <EffectComposer multisampling={4}>
        {dof ? <DepthOfField focusDistance={dof.focus} focalLength={dof.range} bokehScale={dof.bokeh} /> : <></>}
        <Bloom intensity={bloom} luminanceThreshold={bloomThreshold} luminanceSmoothing={0.2} mipmapBlur />
        <Noise opacity={0.025} />
        <Vignette offset={0.3} darkness={0.55} />
      </EffectComposer>
    </ThreeCanvas>
  );
};
