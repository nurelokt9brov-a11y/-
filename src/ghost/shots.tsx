import React from "react";
import { AbsoluteFill, interpolate, Easing } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig, rand } from "../rat/kit";
import { Char, ContactShadow, type CharSpec, type Pose } from "../rat/characters";
import { RealField, Tank, GI, GI2, GI3, Artist, SoundMan, Cyclist1, Cyclist2, Scout } from "./sets";
import { Bike, Tent, Truck, SoundWaves, Boat, Pump } from "./props";
import { Workshop, Town, NightRiver, Office, MapTable, useStencil } from "./envs";
import { Model } from "./assets";

export type ShotProps = { f: number; dur: number };
const T = (f: number) => f / 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const pop = Easing.out(Easing.back(1.6));
const ramp = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const walk = (t: number, speed = 1) => Math.sin(t * Math.PI * 2 * 1.5 * speed);

// look of the outdoor day scenes
const DAY = { bg: "#a8cdf0", exposure: 0.8, bloomThreshold: 1.4, bloom: 0.6 } as const;

// a flat character with its contact shadow, lit by the scene (no emissive lift outdoors)
const P: React.FC<{ spec: CharSpec; pose: Pose; t: number; p: [number, number, number]; h?: number; flip?: boolean; light?: number; face?: number }> = ({ spec, pose, t, p, h = 1.8, flip, light = 0.05, face }) => (
  <>
    <Char spec={spec} pose={pose} t={t} p={p} height={h} flip={flip} light={light} face={face} />
    <ContactShadow p={[p[0], 0, p[2]]} r={0.26 * (h / 1.8)} opacity={0.35} />
  </>
);

const Camp: React.FC = () => (
  <>
    <Tent p={[-4.5, 0, -7]} rot={0.2} />
    <Tent p={[-0.8, 0, -9.5]} rot={-0.1} s={0.95} />
    <Tent p={[3.6, 0, -8]} rot={0.3} />
    <Truck p={[7.5, 0, -5.5]} rot={-0.6} />
    <Model id="wooden_military_crate" p={[1.8, 0, -4.2]} s={1.1} r={0.4} />
    <Model id="old_military_crate" p={[2.5, 0, -4.4]} s={1.0} r={-0.3} />
    <Model id="metal_jerrycan_green" p={[2.2, 0, -3.7]} s={1} r={0.2} />
    <Model id="wooden_barrels_01" p={[-2.6, 0, -4.6]} s={1} r={1.1} />
  </>
);

// 1 (0-4.6s) Hook: a GI holds a whole tank over his head with one hand.
export const G01: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const lift = ramp(f, 4, 30, pop);
  const bob = Math.sin(t * 3) * 0.03;
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [3.4, 0.5, 10.5], look: [0, 1.9, 0], fov: 46 }, { f: dur, pos: [2.6, 0.6, 8.6], look: [0, 1.9, 0], fov: 44 }]} />
      <RealField frame={f} road={false} />
      <Camp />
      <Tank p={[0.25, 0.1 + lift * 1.25 + bob, -0.1]} rot={0.55} rubber wobble={0.3} t={t} />
      <P spec={GI} t={t} p={[0, 0, 0.3]} pose={{ eyes: lift > 0.6 ? "happy" : "dot", mouth: lift > 0.6 ? "grin" : "flat", armR: [150 + lift * 28, 0], armL: [20, 30], headTilt: -4 }} />
    </Stage>
  );
};

// 2 (4.6-7.6s) France, 1944: wide establishing shot, camera cranes down, cyclists far on the road.
export const G02: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = -2.6 + t * 1.6;
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.5, 6.5, 15], look: [0, 1.0, -2], fov: 46 }, { f: dur, pos: [0.2, 2.6, 11], look: [0, 1.2, -2], fov: 44 }]} />
      <RealField frame={f} focus={[0, 2]} />
      <Camp />
      <Tank p={[-1.5, 0, -3.5]} rot={0.3} />
      <Bike p={[x, 0, 3.2]} t={t} />
      <P spec={Cyclist1} t={t} p={[x - 0.12, 0.18, 3.25]} pose={{ legSwing: walk(t, 1.3), armR: [75, 25], armL: [75, 25] }} />
      <Bike p={[x - 1.6, 0, 2.7]} t={t + 0.4} color="#5a2f2a" />
      <P spec={Cyclist2} t={t} p={[x - 1.72, 0.18, 2.75]} pose={{ legSwing: walk(t + 0.3, 1.3), armR: [75, 25], armL: [75, 25] }} />
    </Stage>
  );
};

// 3 (7.6-12.2s) Two cyclists ride past the camp and freeze.
export const G03: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const stop = 62;
  const ride = (k: number) => interpolate(f, [0, stop, stop + 14], [-1.8, -0.2, 0.05], { ...clamp, easing: Easing.out(Easing.quad) }) + k;
  const moving = f < stop + 8;
  const shocked = f > stop + 18;
  const x1 = ride(0.55), x2 = ride(-0.85);
  const tb = interpolate(f, [0, dur], [0, 3]);
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-1.0, 1.25, 7.2], look: [-0.6, 1.1, 2], fov: 42 }, { f: stop + 10, pos: [0.15, 1.2, 6.6], look: [0.1, 1.1, 2], fov: 40 }, { f: dur, pos: [0.15, 1.15, 5.8], look: [0.1, 1.15, 2], fov: 38 }]} />
      <RealField frame={f} />
      <Camp />
      {/* background: soldiers carrying a tank across the camp */}
      <Tank p={[-3 + tb, 1.3, -4]} rot={0} scale={1} rubber />
      {[-1.6, 1.6].map((dx, i) => (
        <P key={i} spec={i ? GI2 : GI} t={t + i} p={[-3 + tb + dx, 0, -2.6]} pose={{ armR: [168, 0], armL: [168, 0], legSwing: walk(t + i * 0.5) * 0.8, eyes: "dot", mouth: "smile" }} />
      ))}
      <Bike p={[x1, 0, 3.0]} t={moving ? t : stop / 30} />
      <P spec={Cyclist1} t={t} p={[x1 - 0.12, 0.18, 3.05]} pose={moving ? { legSwing: walk(t, 1.3), armR: [75, 25], armL: [75, 25] } : { eyes: shocked ? "shock" : "dot", mouth: shocked ? "o" : "flat", armR: [75, 25], armL: [75, 25], lookX: -0.4, sweat: shocked && f > stop + 40 }} />
      <Bike p={[x2, 0, 3.5]} t={moving ? t + 0.4 : stop / 30} color="#5a2f2a" />
      <P spec={Cyclist2} t={t} p={[x2 - 0.12, 0.18, 3.55]} pose={moving ? { legSwing: walk(t + 0.3, 1.3), armR: [75, 25], armL: [75, 25] } : { eyes: shocked ? "shock" : "dot", mouth: shocked ? "open" : "flat", armR: [75, 25], armL: [75, 25], lookX: -0.4 }} />
    </Stage>
  );
};

// 4 (12.2-17.3s) Four soldiers pick up a Sherman and carry it across the field.
export const G04: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const up = ramp(f, 10, 34, pop);
  const x = interpolate(f, [30, dur], [-0.4, 1.6], clamp);
  const walking = f > 30;
  const arm = (k: number): [number, number] => [130 + up * 40, 0 + k];
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.6, 1.0, 9.8], look: [0, 1.6, -1], fov: 46 }, { f: dur, pos: [0.8, 1.05, 8.4], look: [0.9, 1.6, -1], fov: 44 }]} />
      <RealField frame={f} road={false} />
      <Camp />
      <Tank p={[x, 0.02 + up * 1.28, -1]} rot={0} rubber wobble={walking ? 0.15 : 0} t={t} />
      {[
        [GI, -1.65, 0.75],
        [GI2, 1.65, 0.75],
      ].map(([spec, dx, z], i) => (
        <P key={i} spec={spec as CharSpec} t={t + i} p={[x + (dx as number), 0, z as number]} pose={{ armR: arm(0), armL: arm(0), legSwing: walking ? walk(t + i * 0.5) * 0.7 : 0, eyes: "dot", mouth: up > 0.5 ? "smile" : "flat" }} />
      ))}
      {[
        [GI3, -1.65, -2.75],
        [GI, 1.65, -2.75],
      ].map(([spec, dx, z], i) => (
        <P key={`b${i}`} spec={spec as CharSpec} t={t + i + 2} p={[x + (dx as number), 0, z as number]} pose={{ armR: arm(0), armL: arm(0), legSwing: walking ? walk(t + i * 0.5 + 0.25) * 0.7 : 0 }} />
      ))}
      {/* the two cyclists watching from the foreground */}
      <P spec={Cyclist1} t={t} p={[-1.25, 0, 5.4]} pose={{ eyes: "shock", mouth: "o", lookX: 0.6, sweat: true }} />
      <P spec={Cyclist2} t={t} p={[-0.55, 0, 5.9]} pose={{ eyes: "shock", mouth: "open", lookX: 0.6 }} />
    </Stage>
  );
};

// 5 (17.3-21.0s) One soldier just shrugs: "Americans are very strong."
export const G05: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const shrug = ramp(f, 24, 36, pop) * (1 - ramp(f, 80, 96));
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.9, 1.45, 4.3], look: [0.55, 1.5, 0], fov: 40 }, { f: dur, pos: [0.75, 1.5, 3.5], look: [0.55, 1.55, 0], fov: 38 }]} />
      <RealField frame={f} road={false} />
      <Camp />
      <Tank p={[0.6, 1.35, -1.6]} rot={0.15} rubber wobble={0.2} t={t} />
      <P spec={GI} t={t} p={[0.55, 0, 0]} pose={{ armL: [170, 0], armR: [60 + shrug * 40, 70 + shrug * 40], eyes: "happy", mouth: shrug > 0.3 ? "grin" : "smile", headTilt: shrug * 8 }} />
      <P spec={Cyclist1} t={t} p={[-0.45, 0, 1.4]} pose={{ eyes: "shock", mouth: "o", lookX: 0.8 }} flip />
    </Stage>
  );
};

// 6 (21.0-24.35s) The truth: a poke makes the "steel" wobble; air hisses from the valve.
export const G06: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const poke = ramp(f, 14, 22, pop) * (1 - ramp(f, 30, 40));
  const wob = f > 20 ? Math.exp(-(f - 20) / 14) : 0;
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.4, 1.45, 4.4], look: [-0.3, 1.35, 0], fov: 38 }, { f: dur, pos: [0.1, 1.4, 3.3], look: [-0.4, 1.3, 0], fov: 34 }]} />
      <RealField frame={f} road={false} />
      <Camp />
      <Tank p={[-0.6, 0, -1.3]} rot={0} rubber wobble={wob * 2.5} t={t} />
      <P spec={GI2} t={t} p={[0.75, 0, 0.1]} flip pose={{ armR: [70 + poke * 25, 10 - poke * 10], eyes: poke > 0.5 ? "squint" : "dot", mouth: "o" }} />
      {/* hiss from the valve */}
      {f > 40 &&
        Array.from({ length: 14 }).map((_, i) => {
          const ph = ((f - 40) / 22 + i / 14) % 1;
          return (
            <mesh key={i} position={[-3.05 - ph * 0.8, 1.3 + Math.sin(i * 3) * 0.1 * ph, -0.5 + Math.cos(i * 2) * 0.12 * ph]}>
              <sphereGeometry args={[0.02 + ph * 0.06, 8, 6]} />
              <meshBasicMaterial color="#ffffff" transparent opacity={(1 - ph) * 0.35} depthWrite={false} />
            </mesh>
          );
        })}
    </Stage>
  );
};

// 7 (24.35-30.05s) The Ghost Army: artists, actors and sound engineers in the workshop tent.
export const G07: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#1a140e" exposure={0.95} bloomThreshold={1.2} bloom={0.8}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.2, 1.55, 5.6], look: [0, 1.6, -1.5], fov: 50 }, { f: dur, pos: [0.0, 1.75, 3.6], look: [0, 2.2, -2.5], fov: 46 }]} />
      <Workshop frame={f} />
      <P spec={Artist} t={t} p={[-1.4, 0, -0.5]} flip light={0.12} pose={{ armR: [100, 30], propR: "brush", eyes: "squint", mouth: "smile", lookX: -0.6 }} />
      <P spec={SoundMan} t={t} p={[1.15, 0, 0.65]} light={0.12} pose={{ armR: [60, 80], armL: [40, 70], eyes: "happy", mouth: "smile" }} />
      <P spec={GI3} t={t} p={[0.05, 0, -1.3]} light={0.12} pose={{ armR: [165 + Math.sin(t * 8) * 10, 0], eyes: "happy", mouth: "grin" }} />
    </Stage>
  );
};

// 8 (30.05-33.95s) "Pretend to be 30,000 men": the camera pulls back over rows of decoys.
export const G08: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.5, 4.4], look: [0, 1.4, 0], fov: 42 }, { f: dur, pos: [1.2, 9.5, 17], look: [0, 0.5, -8], fov: 52 }]} />
      <RealField frame={f} road={false} grassN={500} focus={[0, -4]} />
      <P spec={GI} t={t} p={[0, 0, 0.4]} pose={{ armR: [110, 70], propR: "clipboard", eyes: "side", mouth: "smile", lookX: 0.5 }} />
      {Array.from({ length: 12 }).map((_, i) => (
        <Tank key={i} p={[-9 + (i % 4) * 6, 0, -4 - Math.floor(i / 4) * 6.5]} rot={0.15 + rand(i) * 0.1} rubber />
      ))}
      {Array.from({ length: 4 }).map((_, i) => (
        <Truck key={`t${i}`} p={[-7 + i * 6, 0, -22]} rot={0.1} />
      ))}
      {Array.from({ length: 5 }).map((_, i) => (
        <Tent key={`n${i}`} p={[-12 + i * 6, 0, -28]} s={0.9} />
      ))}
    </Stage>
  );
};

// 9 (33.95-36.65s) Inflatable tanks, fake trucks: a GI pumps a sagging tank up.
export const G09: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const press = Math.max(0, Math.sin(t * 9));
  const sag = interpolate(f, [0, dur], [0.95, 0.15], clamp);
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [2.2, 1.0, 5.4], look: [0, 0.9, -1], fov: 44 }, { f: dur, pos: [1.6, 1.15, 4.6], look: [-0.2, 1.0, -1], fov: 42 }]} />
      <RealField frame={f} road={false} />
      <Tank p={[-0.8, 0, -1.6]} rot={0.2} rubber sag={sag} />
      <Truck p={[5.5, 0, -6]} rot={-0.4} rubber sag={0.5 - sag * 0.3} />
      <Pump p={[1.25, 0, 0.6]} press={press} hoseTo={[-2.9, 0.9, -1.0]} />
      <P spec={GI3} t={t} p={[1.25, 0.04 + press * 0.05, 0.75]} pose={{ legSwing: press * 0.5, armR: [40, 30], armL: [40, 30], eyes: "squint", mouth: "flat", sweat: true }} />
    </Stage>
  );
};

// 10 (36.65-41.95s) Giant speakers blasting the sound of an army, heard 15 miles away.
export const G10: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#d09070" exposure={0.85} bloomThreshold={1.2} bloom={0.9}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-1.5, 1.4, 6.4], look: [-0.8, 1.9, 0], fov: 46 }, { f: dur * 0.55, pos: [1.0, 1.5, 6.0], look: [-0.9, 2.0, 0], fov: 44 }, { f: dur, pos: [3.0, 2.6, 9.0], look: [-1.0, 2.0, 0], fov: 48 }]} />
      <RealField frame={f} hdri="spruit_sunrise" sun={[-14, 4, -10]} sunColor="#ffb070" sunI={2.6} road={false} />
      <Truck p={[0, 0, 0]} rot={0} speakers />
      <SoundWaves p={[-2.2, 2.0, 1.6]} t={t} rot={-Math.PI / 2} />
      <SoundWaves p={[-2.2, 2.9, 1.2]} t={t + 0.3} rot={-Math.PI / 2} scale={1.3} />
      <P spec={SoundMan} t={t} p={[-0.6, 1.12, 0.3]} pose={{ eyes: "happy", mouth: "open", armR: [120, 40], armL: [110, 40] }} />
    </Stage>
  );
};

// 11 (41.95-44.0s) Fake radio messages.
export const G11: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#1a140e" exposure={0.95} bloomThreshold={1.2} bloom={0.8}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.6, 1.4, 3.3], look: [1.25, 1.15, 0.2], fov: 40 }, { f: dur, pos: [0.8, 1.35, 2.7], look: [1.25, 1.15, 0.2], fov: 38 }]} />
      <Workshop frame={f} />
      <P spec={SoundMan} t={t} p={[1.05, 0, 0.75]} light={0.12} pose={{ armR: [120, 70], propR: "handset", eyes: "side", mouth: "open", lookX: -0.5 }} />
    </Stage>
  );
};

// 12 (44.0-46.9s) Fake division patches in town.
export const G12: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const show = ramp(f, 10, 20, pop);
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.4, 1.4, 4.2], look: [0.1, 1.2, -0.3], fov: 42 }, { f: dur, pos: [0.25, 1.4, 3.4], look: [0.1, 1.25, -0.3], fov: 40 }]} />
      <Town frame={f} />
      <P spec={GI} t={t} p={[-0.55, 0, -0.2]} pose={{ armR: [70 + show * 60, 60], propR: show > 0.3 ? "patch" : "none", eyes: "happy", mouth: "grin" }} />
      <P spec={{ outfit: "#a34a4a", outfit2: "#5a2f2a", hat: "beret", hatColor: "#2a2230", hair: "#4a2a1a", skin: "#fbf1e6" }} t={t} p={[0.75, 0, -0.5]} flip pose={{ eyes: show > 0.5 ? "shock" : "dot", mouth: "o", armL: [40, 60] }} />
    </Stage>
  );
};

// 13 (46.9-49.15s) Enemy scout with binoculars on a hill at dusk.
export const G13: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#d09070" exposure={0.85} bloomThreshold={1.3} bloom={0.8}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.6, 1.3, 3.8], look: [0, 1.4, 0], fov: 40 }, { f: dur, pos: [-0.35, 1.35, 3.0], look: [0, 1.45, 0], fov: 38 }]} />
      <RealField frame={f} hdri="spruit_sunrise" sun={[10, 5, -12]} sunColor="#ffb070" sunI={2.4} road={false} />
      <Model id="shrub_02" p={[-0.9, 0, 0.9]} s={1.3} />
      <Model id="shrub_02" p={[0.9, 0, 1.0]} s={1.2} r={1.4} />
      <P spec={Scout} t={t} p={[0, 0, 0]} pose={{ armR: [150, 70], armL: [150, 70], propR: "binoculars", eyes: "squint", mouth: "flat", sweat: f > 40 }} />
    </Stage>
  );
};

// 14 (49.15-51.05s) Through the binoculars: a huge army... where there was almost nothing.
export const G14: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <>
      <Stage {...DAY} exposure={0.85}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [-3, 5.0, 34], look: [0, 0.8, -8], fov: 22 }, { f: dur, pos: [0, 5.0, 34], look: [2.0, 0.8, -8], fov: 21 }]} />
        <RealField frame={f} road={false} grassN={300} focus={[0, -4]} />
        {Array.from({ length: 18 }).map((_, i) => (
          <Tank key={i} p={[-12 + (i % 6) * 5, 0, -2 - Math.floor(i / 6) * 7]} rot={0.3 + rand(i) * 0.2} rubber />
        ))}
        <Truck p={[3, 0, -16]} rot={0.4} />
        <Truck p={[-4, 0, -17]} rot={0.2} />
      </Stage>
      {/* binocular mask */}
      <AbsoluteFill>
        <svg width="100%" height="100%" viewBox="0 0 1080 1920" style={{ position: "absolute" }}>
          <defs>
            <mask id="bino">
              <rect width="1080" height="1920" fill="white" />
              <circle cx="370" cy="900" r="360" fill="black" />
              <circle cx="710" cy="900" r="360" fill="black" />
            </mask>
          </defs>
          <rect width="1080" height="1920" fill="#050505" mask="url(#bino)" />
        </svg>
      </AbsoluteFill>
    </>
  );
};

// 15 (51.05-55.5s) March 1945: a fake Rhine crossing at night.
export const G15: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#05070c" exposure={1.1} bloomThreshold={1.0} bloom={1.2}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-1.5, 1.2, 7.5], look: [0, 0.8, -6], fov: 50 }, { f: dur, pos: [0.8, 1.6, 5.2], look: [0.4, 0.9, -8], fov: 46 }]} />
      <NightRiver frame={f} />
      {[-3, 1, 5].map((x, i) => (
        <Boat key={i} p={[x + t * 0.25, -0.2, -6 - i * 2.5]} rot={Math.PI / 2 + 0.1} t={t} />
      ))}
      <Truck p={[-4.5, 0, 2.4]} rot={0.5} speakers />
      <SoundWaves p={[-5.8, 2.2, 1.0]} t={t} rot={0.9} color="#cfe0ff" />
      <P spec={GI} t={t} p={[1.2, 0, 3.2]} light={0.15} pose={{ armR: [130, 40], eyes: "side", mouth: "smile", lookX: -0.6 }} />
    </Stage>
  );
};

// 16 (55.5-58.9s) The map: the enemy is pulled toward the fake crossing, away from the real one.
export const G16: React.FC<ShotProps> = ({ f, dur }) => {
  const fake = ramp(f, 4, 30);
  const enemy = ramp(f, 28, 66);
  const real = ramp(f, 60, 92);
  return (
    <Stage bg="#120d08" exposure={0.8} bloomThreshold={1.6} bloom={0.4}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.05, 2.35, 0.55], look: [0, 0.79, 0], fov: 46 }, { f: dur, pos: [0.0, 2.0, 0.4], look: [0, 0.79, 0], fov: 44 }]} />
      <MapTable frame={f} fake={fake} enemy={enemy} real={real} />
      {/* toy decoy tanks on the fake crossing, toy enemy tanks sliding toward them */}
      {[0, 1, 2].map((i) => (
        <Tank key={i} p={[-0.38 + i * 0.07, 0.79, 0.15 + i * 0.05]} rot={-0.2} scale={0.03} />
      ))}
      {[0, 1].map((i) => (
        <Tank key={`e${i}`} p={[0.5 - enemy * 0.35 + i * 0.08, 0.79, -0.3 + enemy * 0.32]} rot={2.4} scale={0.03} color="#5f6668" />
      ))}
    </Stage>
  );
};

// 17 (58.9-62.35s) Top secret for over fifty years.
export const G17: React.FC<ShotProps> = ({ f, dur }) => {
  const stamp = ramp(f, 26, 32, pop);
  const folder = useStencil(["GHOST ARMY", "23rd HQ SPECIAL TROOPS", " ", " "], { bg: "#c9a96a", fg: "#3a2e1a", w: 512, h: 360 });
  const red = useStencil(["TOP SECRET"], { bg: "rgba(0,0,0,0)", fg: "#b3262e", border: "#b3262e", w: 512, h: 160, rot: -0.12 });
  const years = useStencil([f < 70 ? "1945" : "1996"], { bg: "#efe7d4", fg: "#2a2620", w: 256, h: 256 });
  return (
    <Stage bg="#120d08" exposure={1.25} bloomThreshold={1.2} bloom={0.7}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.2, 1.75, 1.6], look: [0, 0.86, 0.05], fov: 42 }, { f: dur, pos: [0.1, 1.45, 1.15], look: [0, 0.86, 0.05], fov: 40 }]} />
      <Office frame={f} />
      <mesh position={[0, 0.875, 0.1]} rotation={[-Math.PI / 2, 0, 0.08]} castShadow receiveShadow>
        <boxGeometry args={[0.62, 0.44, 0.015]} />
        <meshStandardMaterial map={folder} roughness={0.85} />
      </mesh>
      {stamp > 0 && (
        <mesh position={[0.03, 0.885, 0.22]} rotation={[-Math.PI / 2, 0, 0.08]} scale={1.6 - stamp * 0.6}>
          <planeGeometry args={[0.5, 0.16]} />
          <meshStandardMaterial map={red} transparent opacity={Math.min(1, stamp * 1.5)} roughness={0.9} depthWrite={false} />
        </mesh>
      )}
      <mesh position={[-1.1, 2.0, -2.55]}>
        <planeGeometry args={[0.6, 0.6]} />
        <meshStandardMaterial map={years} roughness={0.9} />
      </mesh>
    </Stage>
  );
};

// 18 (62.35-end) Some of the greatest weapons of the war... were made of rubber.
export const G18: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const sag = interpolate(f, [40, dur - 10], [0, 0.85], { ...clamp, easing: Easing.in(Easing.quad) });
  return (
    <Stage bg="#d09070" exposure={0.85} bloomThreshold={1.2} bloom={0.9}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [1.2, 1.3, 4.6], look: [-0.3, 1.2, -1], fov: 42 }, { f: dur, pos: [2.2, 1.9, 8.2], look: [-0.5, 1.0, -1.5], fov: 46 }]} />
      <RealField frame={f} hdri="spruit_sunrise" sun={[-14, 4, -10]} sunColor="#ffb070" sunI={2.6} road={false} />
      <Tank p={[-1.2, 0, -1.8]} rot={0.35} rubber sag={sag} />
      <P spec={GI} t={t} p={[0.8, 0, 0.2]} pose={{ armR: [60 + (sag > 0.3 ? 40 : 0), 80], armL: [60 + (sag > 0.3 ? 40 : 0), 80], eyes: sag > 0.3 ? "happy" : "side", mouth: sag > 0.3 ? "grin" : "smile", lookX: -0.7 }} />
    </Stage>
  );
};

export const SHOTS = [G01, G02, G03, G04, G05, G06, G07, G08, G09, G10, G11, G12, G13, G14, G15, G16, G17, G18];
