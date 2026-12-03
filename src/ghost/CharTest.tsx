import React from "react";
import { useCurrentFrame } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Char, ContactShadow } from "../rat/characters";
import { Countryside, GI, GI2, Cyclist1, Cyclist2, Scout, SoundMan, Tank } from "./sets";

export const CharTest: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const row: [typeof GI, object, number][] = [
    [GI, { eyes: "happy", mouth: "grin", armR: [175, 0] }, -1.0],
    [Cyclist1, { eyes: "shock", mouth: "o", sweat: true }, -0.35],
    [Cyclist2, { eyes: "dot", mouth: "open", armL: [40, 60] }, 0.3],
    [Scout, { eyes: "squint", mouth: "flat", armR: [120, 60], propR: "binoculars" }, 0.95],
  ];
  return (
    <Stage bg="#a8cdf0" fog={["#cfe0f0", 25, 90]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0, 1.25, 6.6], look: [0, 1.05, 0], fov: 42 }]} />
      <Countryside frame={f} camp={false} />
      <Tank p={[0.6, 0, -4]} rot={-0.5} rubber />
      {row.map(([spec, pose, x], i) => (
        <group key={i}>
          <Char spec={spec} pose={pose as never} t={t} p={[x, 0, 0]} height={1.8} />
          <ContactShadow p={[x, 0, 0]} r={0.25} />
        </group>
      ))}
      <Char spec={GI2} pose={{ armL: [150, 20], armR: [150, 20], eyes: "dot", mouth: "smile" }} t={t} p={[-0.6, 0, -2.2]} height={1.8} />
      <Char spec={SoundMan} pose={{ eyes: "happy", mouth: "smile" }} t={t} p={[0.5, 0, -2.4]} height={1.8} />
    </Stage>
  );
};
