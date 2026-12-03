import React from "react";
import { useCurrentFrame } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Char, ContactShadow } from "../rat/characters";
import { RealField, GI, GI2, Cyclist1, Cyclist2, Scout, Tank } from "./sets";
import { Model, Preload } from "./assets";

export const ASSETS = {
  models: ["grass_medium_01", "grass_medium_02", "island_tree_01", "tree_small_02", "shrub_01", "shrub_02", "rock_moss_set_01", "wooden_military_crate", "metal_jerrycan_green"],
  hdris: ["spaichingen_hill"],
  textures: ["leafy_grass", "muddy_tracks", "green_metal_rust"],
};

export const CharTest: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const row: [typeof GI, object, number][] = [
    [GI, { eyes: "happy", mouth: "grin", armR: [160, 10] }, -1.0],
    [Cyclist1, { eyes: "shock", mouth: "o", sweat: true }, -0.35],
    [Cyclist2, { eyes: "dot", mouth: "open", armL: [40, 60] }, 0.3],
    [Scout, { eyes: "squint", mouth: "flat", armR: [120, 60], propR: "binoculars" }, 0.95],
  ];
  return (
    <Preload {...ASSETS}>
    <Stage bg="#a8cdf0" exposure={0.8} bloomThreshold={1.4} bloom={0.6} dof={{ focus: 0.012, range: 0.05, bokeh: 3 }}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.4, 1.1, 6.5], look: [0, 1.4, 0], fov: 44 }]} />
      <RealField frame={f} road={false} sunI={2.4} />
      <Tank p={[0.8, 0, -3.6]} rot={-0.45} />
      <Model id="wooden_military_crate" p={[-1.6, 0, -1.2]} s={1} r={0.4} />
      <Model id="metal_jerrycan_green" p={[-1.1, 0, -0.9]} s={1} r={0.2} />
      {row.map(([spec, pose, x], i) => (
        <group key={i}>
          <Char spec={spec} pose={pose as never} t={t} p={[x, 0, 0]} height={1.8} light={0.0} />
          <ContactShadow p={[x, 0, 0]} r={0.25} opacity={0.35} />
        </group>
      ))}
      <Char spec={GI2} pose={{ armL: [150, 20], armR: [150, 20], eyes: "dot", mouth: "smile" }} t={t} p={[-0.3, 0, -2.0]} height={1.8} />
    </Stage>
    </Preload>
  );
};
