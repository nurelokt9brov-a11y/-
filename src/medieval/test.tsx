import React from "react";
import { useCurrentFrame, interpolate, Easing } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig, Dust, Box, Cyl } from "../rat/kit";
import { Sky, Model, Preload } from "../ghost/assets";
import { Ground, Cottage, Trees } from "../mystery/land";
import { Far } from "../mystery/sea";
import { Toon, run, laugh, type Look } from "./toon";
import { usePbrMat, Slab } from "../prison/sets";

export const TOM: Look = { shirt: "#d9c9a4", vest: "#6b4a2c", lace: true, shirt2: "#b89a62", rope: true, patch: "#8a6a3a", collar: "#d9c9a4", pants: "#5a4a36", hair: "#6b4426", hairStyle: "messy", hat: "cap", hatColor: "#9c3a2a", hatBand: "#3a2a1c" };
const MOM: Look = { shirt: "#6f7f52", apron: "#e8dcc0", hat: "coif", hatColor: "#b5583e", hair: "#5a3a22", pants: "#4a3c2e", shirt2: "#4a3220", collar: "#efe6d2" };

const Fence: React.FC<{ z: number; x0: number; x1: number }> = ({ z, x0, x1 }) => {
  const wood = usePbrMat("rough_wood", [1, 1], "#a08060");
  const n = Math.round((x1 - x0) / 1.2);
  return (
    <group>
      {Array.from({ length: n + 1 }, (_, i) => (
        <Slab key={i} p={[x0 + i * 1.2, 0.5, z]} s={[0.1, 1, 0.1]} mat={wood} />
      ))}
      <Slab p={[(x0 + x1) / 2, 0.75, z]} s={[x1 - x0, 0.07, 0.05]} mat={wood} />
      <Slab p={[(x0 + x1) / 2, 0.4, z]} s={[x1 - x0, 0.07, 0.05]} mat={wood} />
    </group>
  );
};

const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 60;
  const stop = 95;
  const k = interpolate(f, [0, stop], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.quad) });
  const z = -6 + k * 6;
  const running = f < stop;
  const hay = usePbrMat("reed_roof_04", [2, 1], "#d8c07a");
  return (
    <Stage bg="#e8c6a0" exposure={0.9} bloom={0.6} bloomThreshold={0.95} fog={["#e6c8a8", 14, 90]}>
      <Far far={600} />
      <Sky id="qwantani_sunrise_puresky" intensity={0.7} bg={0.6} rotation={1.2} />
      <directionalLight position={[-14, 9, 10]} intensity={2.6} color="#ffc890" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} shadow-bias={-0.0004} />
      <ambientLight intensity={0.25} color="#ffe0c0" />
      <CameraRig frame={f} keys={[{ f: 0, pos: [2.0, 1.15, z + 6.0], look: [-0.3, 1.35, z - 1.5], fov: 48 }, { f: stop, pos: [1.9, 1.2, 6.8], look: [-0.4, 1.4, -0.5], fov: 46 }, { f: 180, pos: [1.6, 1.2, 6.2], look: [-0.4, 1.42, -0.5], fov: 46 }]} />
      <Ground id="muddy_tracks" color="#b8a488" repeat={80} amp={0.25} flat={12} />
      <Cottage p={[-5, 0, -6]} r={0.4} s={0.9} />
      <Cottage p={[5.5, 0, -10]} r={-0.5} s={1} />
      <Cottage p={[-6, 0, -16]} r={0.2} s={1} />
      <Fence z={-1.8} x0={2.2} x1={7} />
      <Fence z={-4} x0={-9} x1={-2.4} />
      <Trees n={14} x={[-30, 30]} z={[-40, -14]} seed={4} s={1.3} ids={["tree_small_02"]} />
      {[[2.8, -3], [3.6, -3.4], [-2.8, -7.5]].map(([x, zz], i) => (
        <mesh key={i} position={[x, 0.45, zz]} rotation={[Math.PI / 2, 0, 0.3 * i]} material={hay} castShadow receiveShadow>
          <cylinderGeometry args={[0.45, 0.45, 0.9, 20]} />
        </mesh>
      ))}
      <Model id="wooden_crate_01" p={[1.5, 0, 2.6]} s={1.2} r={0.4} />
      <Toon look={TOM} face={running ? { eyes: "big", brows: "up", mouth: "grin" } : { eyes: "happy", brows: "up", mouth: "laugh" }} rig={running ? run(t, 1) : laugh(t)} t={t} p={[0, 0, z]} rot={0.15} />
      <Toon look={MOM} face={{ eyes: "open", brows: "calm", mouth: "smile", look: [0.6, 0] }} rig={{ armL: [20, 10, 90], armR: [60, 20, 60], headTilt: 6 }} t={t} p={[-2.2, 0, -3]} rot={0.6} />
      <Dust center={[0, 0.4, z]} spread={[1.5, 0.8, 1.5]} n={50} frame={f} color="#e8d2b0" />
    </Stage>
  );
};

const CompareScene: React.FC = () => {
  const hay = usePbrMat("reed_roof_04", [2, 1], "#d8c07a");
  return (
    <Stage bg="#e8c6a0" exposure={0.95} bloom={0.4} bloomThreshold={0.95} fog={["#e6c8a8", 14, 90]}>
      <Far far={600} />
      <Sky id="qwantani_sunrise_puresky" intensity={0.8} bg={0.6} rotation={1.2} />
      <directionalLight position={[-6, 9, 10]} intensity={2.2} color="#fff0e0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} shadow-bias={-0.0004} />
      <ambientLight intensity={0.5} color="#ffe8d0" />
      <CameraRig frame={0} keys={[{ f: 0, pos: [0, 1.2, 3.4], look: [0, 1.0, 0], fov: 40 }]} />
      <Ground id="muddy_tracks" color="#b8a488" repeat={80} amp={0.25} flat={12} />
      <Cottage p={[-2.5, 0, -5]} r={0.4} s={0.9} />
      <Fence z={-2} x0={0.5} x1={6} />
      <mesh position={[1.6, 0.45, -2.6]} rotation={[Math.PI / 2, 0, 0.3]} material={hay} castShadow receiveShadow>
        <cylinderGeometry args={[0.45, 0.45, 0.9, 20]} />
      </mesh>
      <Toon look={TOM} face={{ eyes: "open", brows: "calm", mouth: "smile" }} rig={{ armL: [10, 8, 20], armR: [-10, 8, 20] }} t={0} p={[0, 0, 0]} rot={0} />
    </Stage>
  );
};

export const MedCompare: React.FC = () => (
  <Preload models={["wooden_crate_01"]} hdris={["qwantani_sunrise_puresky"]} textures={["muddy_tracks", "weathered_planks", "reed_roof_04", "rough_wood"]}>
    <CompareScene />
  </Preload>
);

export const MedTest: React.FC = () => (
  <Preload models={["tree_small_02", "wooden_barrels_01", "wooden_crate_01"]} hdris={["qwantani_sunrise_puresky"]} textures={["muddy_tracks", "weathered_planks", "reed_roof_04", "rough_wood"]}>
    <Scene />
  </Preload>
);
