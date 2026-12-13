import React from "react";
import { useCurrentFrame } from "remotion";
import { useThree } from "@react-three/fiber";
import { Stage } from "../rat/Stage";
import { Kai, Pose } from "./hero";
import { NightStreet } from "./street";

type V3 = [number, number, number];

const CamRig: React.FC<{ pos: V3; look: V3; fov: number }> = ({ pos, look, fov }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  (camera as unknown as { fov: number }).fov = fov;
  camera.lookAt(...look);
  camera.updateProjectionMatrix();
  return null;
};

const SHOTS: Record<string, { pos: V3; look: V3; fov: number; pose: Pose; rot: number }> = {
  // calm close-up, half-lidded eyes
  portrait: { pos: [0.3, 1.62, 0.1], look: [0, 1.6, 2.0], fov: 32, rot: Math.PI - 0.2, pose: { headY: 0.1, headX: 0.04 } },
  // full body under the lamp, frozen rain around
  full: { pos: [0.9, 1.15, -1.6], look: [0, 1.0, 2.0], fov: 40, rot: Math.PI - 0.35, pose: { lSh: [-0.1, 0, -0.18], rSh: [0.15, 0, 0.16], rEl: 0.3, headY: 0.25, headX: -0.05 } },
  // wide establishing: hero small, rain hanging, lamps
  wide: { pos: [-1.6, 0.7, -3.2], look: [0.3, 1.6, 6], fov: 52, rot: Math.PI * 0.9, pose: { lookX: 0.4, headY: -0.3 } },
  // surprised: wide eyes, reaching to a drop
  reach: { pos: [-1.5, 1.5, 0.4], look: [0.1, 1.55, 2.0], fov: 42, rot: Math.PI + 0.5, pose: { eyes: "wide", brows: "up", lSh: [-1.35, 0, -0.75], lEl: 0.25, headX: -0.08, lookY: -0.3, mouth: 0.3 } },
};

export const StoryHeroTest: React.FC<{ shot: string }> = ({ shot }) => {
  const f = useCurrentFrame();
  const s = SHOTS[shot] ?? SHOTS.portrait;
  return (
    <Stage bg="#141a33" fog={["#141a33", 9, 34]} exposure={1.05} bloom={0.8} bloomThreshold={0.8}>
      <CamRig pos={s.pos} look={s.look} fov={s.fov} />
      <NightStreet avoid={[s.pos, 1.3]} />
      <Kai p={[0, 0, 2]} rot={s.rot} pose={s.pose} t={f / 30} />
    </Stage>
  );
};
