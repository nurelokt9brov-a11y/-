import React from "react";
import { AbsoluteFill, useCurrentFrame, interpolate, Easing } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Preload } from "../ghost/assets";
import { Outdoor } from "./sets";
import { Toon, type Look } from "./toon";
import { O, Water, Cloud, Barrel } from "./props";
import { usePbrMat, Slab } from "../prison/sets";
import { font } from "../prison/overlays";

// 2-second style test: sailor on deck, bright sea, soft depth of field, slow push-in.
const SAILOR: Look = { shirt: "#f4f0e8", stripes: "#2a4a8a", shirt2: "#3a2a1c", pants: "#2a3a5a", hair: "#3a2414", hairStyle: "messy", hat: "cap", hatColor: "#e0287a", hatBand: "#c01e64", collar: "#2a4a8a" };

const CAPTION = [
  { w: "SAILORS", a: 0 },
  { w: "COULDN'T", a: 40 },
  { w: "SWIM.", a: 78 },
];

const OUT = Array.from({ length: 24 }, (_, i) => {
  const a = (i / 24) * Math.PI * 2;
  return `${(Math.cos(a) * 7).toFixed(1)}px ${(Math.sin(a) * 7).toFixed(1)}px 0 #16121c`;
}).join(", ") + ", 0 10px 16px rgba(0,0,0,0.5)";

const Scene: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 60;
  const deck = usePbrMat("wood_floor_worn", [3, 6], "#d8a878");
  const roll = Math.sin(t * 1.4) * 0.025;
  const talk = Math.abs(Math.sin(t * 13)) * 0.8;
  const shrug = interpolate(f, [70, 90], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.8)) });
  return (
    <Stage bg="#8fd0ff" exposure={1.05} bloom={0.3} bloomThreshold={0.95} dof={{ focus: 2.4, range: 2.2, bokeh: 3 }}>
      <Outdoor time="day" sunDir={[-6, 10, 8]} shadowR={8} />
      <Water t={t} y={-1.2} size={400} color="#2fa8e0" />
      {[[-30, 22, -80, 6], [25, 28, -90, 7], [0, 35, -120, 8], [55, 18, -100, 5]].map(([x, y, z, s], i) => (
        <Cloud key={i} p={[x + t * 0.6, y, z]} s={s} />
      ))}
      <group rotation={[roll, 0, roll * 0.6]}>
        {/* deck */}
        <Slab p={[0, -0.1, -2]} s={[6, 0.2, 12]} mat={deck} />
        {/* rails */}
        {[-2.9, 2.9].map((x) => (
          <group key={x}>
            <O geo={<boxGeometry args={[0.12, 0.12, 12]} />} color="#7a4a26" p={[x, 1.0, -2]} w={1.04} />
            {Array.from({ length: 13 }, (_, i) => (
              <O key={i} geo={<cylinderGeometry args={[0.05, 0.05, 1.0, 10]} />} color="#8a5a32" p={[x, 0.5, -8 + i]} w={1.08} />
            ))}
          </group>
        ))}
        {/* mast + sail */}
        <O geo={<cylinderGeometry args={[0.16, 0.2, 9, 16]} />} color="#8a5a32" p={[0.9, 4.5, -3.5]} w={1.03} />
        <O geo={<boxGeometry args={[3.6, 3.2, 0.06]} />} color="#f4ecd8" p={[0.9, 4.6, -3.2]} r={[0.08, 0, 0]} w={1.02} />
        <O geo={<cylinderGeometry args={[0.07, 0.07, 4.2, 10]} />} color="#7a4a26" p={[0.9, 6.25, -3.2]} r={[0, 0, Math.PI / 2]} />
        {/* cargo */}
        <Barrel p={[-1.8, 0, -1.6]} />
        <Barrel p={[-1.3, 0, -2.2]} s={0.9} />
        <O geo={<boxGeometry args={[0.7, 0.6, 0.7]} />} color="#b07a46" p={[1.9, 0.3, -1.2]} r={[0, 0.4, 0]} />
        {/* coiled rope */}
        <O geo={<torusGeometry args={[0.25, 0.06, 10, 28]} />} color="#c9a46a" p={[1.4, 0.06, 0.6]} r={[Math.PI / 2, 0, 0]} />
        {/* life ring, unused */}
        <O geo={<torusGeometry args={[0.32, 0.09, 14, 32]} />} color="#e8402a" p={[-2.83, 0.85, 0.2]} r={[0, Math.PI / 2, 0]} />
        <Toon look={SAILOR} face={f < 70 ? { eyes: "sly", brows: "up", mouth: "open", talk } : { eyes: "open", brows: "up", mouth: "smile", look: [0.4, 0] }} rig={{ armL: [20, 20 + shrug * 50, 40 + shrug * 60], armR: [20, 20 + shrug * 50, 40 + shrug * 60], headTilt: 4 + shrug * 6, bob: Math.sin(t * 5) * 0.006, twist: Math.sin(t * 1.5) * 4 }} t={t} p={[0, 0, 0]} />
      </group>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.9, 1.35, 3.6], look: [0.05, 1.05, 0], fov: 38 }, { f: 120, pos: [0.45, 1.3, 2.7], look: [0, 1.1, 0], fov: 38 }]} />
    </Stage>
  );
};

const Caption: React.FC = () => {
  const f = useCurrentFrame();
  const cur = [...CAPTION].reverse().find((c) => f >= c.a);
  if (!cur) return null;
  const s = interpolate(f - cur.a, [0, 6], [0.75, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  return (
    <div style={{ position: "absolute", top: "63%", width: "100%", textAlign: "center", fontFamily: font, fontWeight: 900, fontStyle: "italic", fontSize: 96, color: "#fff", textShadow: OUT, transform: `scale(${s})` }}>
      {cur.w}
    </div>
  );
};

export const SailorTest: React.FC = () => (
  <Preload hdris={["kloofendal_48d_partly_cloudy_puresky"]} textures={["wood_floor_worn"]}>
    <AbsoluteFill>
      <Scene />
      <Caption />
    </AbsoluteFill>
  </Preload>
);
