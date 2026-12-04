import React from "react";
import { AbsoluteFill, interpolate, Easing, spring } from "remotion";
import * as THREE from "three";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Char, ContactShadow, type CharSpec, type Pose } from "../rat/characters";
import { Sky, Model, usePbr } from "../ghost/assets";
import { tex } from "../ghost/sets";
import { SoundWaves } from "../ghost/props";
import { Ocean, StormSky, Bolt, strikes, Far, SEA, bob, type SeaLook } from "./sea";
import { SailShip, Steamer, Collier, Avenger, Electra, Jet, Mariner } from "./vehicles";
import { Ground, CarvedPost, Palisade, Cottage, Trees, IceField, Flakes, RockIsle, Lighthouse, Radar } from "./land";
import { CAST } from "./cast";

export type ShotProps = { f: number; dur: number };
const T = (f: number) => f / 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const ramp = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const walk = (t: number, speed = 1) => Math.sin(t * Math.PI * 2 * 1.5 * speed);
type V3 = [number, number, number];

const P: React.FC<{ spec: CharSpec; pose: Pose; t: number; p: V3; h?: number; flip?: boolean; light?: number; face?: number; o?: number; shadow?: boolean }> = ({ spec, pose, t, p, h = 1.8, flip, light = 0.06, face, o = 1, shadow = true }) => (
  <>
    <Char spec={spec} pose={pose} t={t} p={p} height={h} flip={flip} light={light} face={face} opacity={o} />
    {shadow && o > 0.05 && <ContactShadow p={[p[0], p[1] + 0.01, p[2]]} r={0.26 * (h / 1.8)} opacity={0.35 * o} />}
  </>
);

const font = "MontserratLocal, sans-serif";
const OUT = Array.from({ length: 16 }, (_, i) => {
  const a = (i / 16) * Math.PI * 2;
  return `${(Math.cos(a) * 5).toFixed(1)}px ${(Math.sin(a) * 5).toFixed(1)}px 0 #0a1418`;
}).join(", ");

// numbered case badge: dark disc with a cold glow
export const Badge: React.FC<{ n: number; f: number }> = ({ n, f }) => {
  const s = spring({ frame: f - 2, fps: 30, config: { damping: 11, stiffness: 180 } });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: 150,
          left: "50%",
          width: 200,
          height: 200,
          marginLeft: -100,
          borderRadius: 100,
          background: "radial-gradient(circle at 35% 30%, #3f6f7c, #12303a 60%, #061418)",
          border: "8px solid #bdf3ff",
          boxShadow: "0 0 40px rgba(120,230,255,0.6), 0 14px 30px rgba(0,0,0,0.5)",
          transform: `scale(${s}) rotate(${(1 - s) * -30}deg)`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: font,
          fontWeight: 900,
          fontSize: n >= 10 ? 104 : 124,
          color: "#fff",
          textShadow: OUT,
        }}
      >
        {n}
      </div>
    </AbsoluteFill>
  );
};

export const Label: React.FC<{ text: string; f: number; at: number; top?: number; size?: number; color?: string }> = ({ text, f, at, top = 380, size = 110, color = "#bdf3ff" }) => {
  const s = spring({ frame: f - at, fps: 30, config: { damping: 12, stiffness: 200 } });
  if (f < at) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top, width: "100%", textAlign: "center", fontFamily: font, fontWeight: 900, fontSize: size, color, textShadow: OUT, transform: `scale(${0.6 + 0.4 * s})`, opacity: s }}>{text}</div>
    </AbsoluteFill>
  );
};

// ---------- shared sea setup ----------
const SeaWorld: React.FC<{ t: number; look: SeaLook; amp?: number; flash?: number; vortex?: number; vdir?: V3; env?: string; envI?: number; dark?: number; tint?: string; sky?: boolean; sun?: number }> = ({ t, look, amp = 1, flash = 0, vortex = 0, vdir, env = "kloofendal_overcast_puresky", envI = 0.5, dark = 1, tint, sky = true, sun = 1.6 }) => (
  <>
    <Far />
    <Sky id={env} intensity={envI * (1 + flash * 2)} bg={0} />
    {sky && <StormSky t={t} vortex={vortex} vdir={vdir} flash={flash} dark={dark} tint={tint} horizon={look.horizon} />}
    <directionalLight position={[look.sun[0] * 100, look.sun[1] * 100 + 30, look.sun[2] * 100]} intensity={sun + flash * 4} color={look.sunColor} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} shadow-camera-far={300} />
    <ambientLight intensity={0.15 + flash} color="#9fc8d8" />
    <Ocean t={t} look={look} amp={amp} flash={flash} />
  </>
);

// a vessel riding the swell; children are in hull space (bow +x, keel y=0)
const Float: React.FC<{ p: V3; rot: number; t: number; amp: number; L: number; B: number; draft: number; children: React.ReactNode; k?: number }> = ({ p, rot, t, amp, L, B, draft, children, k = 1 }) => {
  const b = bob(p, t, amp, L, B, rot);
  return (
    <group position={[p[0], b.y * k - draft, p[2]]} rotation={[0, rot, 0]}>
      <group rotation={[b.rx * k, 0, b.rz * k]}>{children}</group>
    </group>
  );
};

// 1 (0-4.5s) Hook: storm, a glowing vortex in the clouds, a sailing ship and a plane heading into it
export const M01: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const fl = strikes(f, [8, 62, 110]);
  const look = SEA.storm;
  return (
    <Stage bg="#1a2a32" exposure={1.0} bloom={1.1} bloomThreshold={0.9} fog={["#33505a", 80, 1400]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [8, 5, 46], look: [0, 30, -260], fov: 52 }, { f: dur, pos: [4, 6.5, 30], look: [0, 34, -260], fov: 50 }]} />
      <SeaWorld t={t + 3} look={look} amp={1.3} flash={fl} vortex={1} vdir={[0, 0.24, -1]} />
      <Float p={[0, 0, -30]} rot={Math.PI / 2 + 0.35} t={t + 3} amp={1.3} L={30} B={7} draft={1.8}>
        <SailShip hull="#1d1d1e" sails={1} tatter={0.4} wind={t * 2} lantern={1} />
      </Float>
      <group position={[38 - t * 6, 34 + Math.sin(t) * 0.5, -140 - t * 10]} rotation={[0.1, Math.PI / 2 + 0.25, 0.1]} scale={1.2}>
        <Avenger t={t} />
      </group>
      <Bolt from={[-260, 330, -900]} to={[-230, 0, -900]} seed={3} on={strikes(f, [8])} width={1.6} />
      <Bolt from={[300, 360, -1000]} to={[280, 40, -1000]} seed={7} on={strikes(f, [62])} width={1.8} />
      <Bolt from={[-120, 300, -700]} to={[-160, 0, -700]} seed={11} on={strikes(f, [110])} width={1.3} />
    </Stage>
  );
};

// 2 (4.5-8.9s) #1 Roanoke: an empty fort in the woods, CROATOAN carved on a post
const Roanoke: React.FC<ShotProps & { wide?: boolean }> = ({ f, dur, wide }) => {
  const t = T(f);
  const glow = wide ? 0 : ramp(f, 100, 120);
  return (
    <>
      <Stage bg="#a8b4b0" exposure={0.85} bloom={0.6} bloomThreshold={1.1} fog={["#a7b1ab", 12, 90]}>
        <Far />
        <Sky id="kloofendal_overcast_puresky" intensity={0.9} bg={1} />
        <directionalLight position={[-20, 30, 20]} intensity={1.6} color="#f2ead8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />
        {wide ? (
          <CameraRig frame={f} keys={[{ f: 0, pos: [-14, 5, 22], look: [-2, 2, -4], fov: 50 }, { f: dur, pos: [-6, 3.2, 15], look: [0, 2, -4], fov: 48 }]} />
        ) : (
          <CameraRig frame={f} keys={[{ f: 0, pos: [5, 2.4, 11], look: [0, 2.2, 0], fov: 48 }, { f: 100, pos: [2.6, 2.1, 7.6], look: [0.5, 2.0, 0], fov: 46 }, { f: dur, pos: [2.2, 2.1, 6.6], look: [0.5, 2.0, 0], fov: 45 }]} />
        )}
        <Ground id="forest_ground_04" color="#b8b49a" repeat={60} amp={0.35} flat={10} />
        <CarvedPost p={[0, 0, 0]} glow={glow} />
        <Palisade c={[0, 0, 6]} r={14} from={Math.PI * 1.1} to={Math.PI * 1.95} />
        <Cottage p={[-9, 0, -6]} r={0.5} />
        <Cottage p={[8, 0, -9]} r={-0.4} />
        <Trees n={22} x={[-40, 40]} z={[-60, -16]} s={2.2} seed={4} />
        <Trees n={8} x={[-30, -12]} z={[-14, 14]} s={2.0} seed={9} />
        <Model id="shrub_02" p={[2.5, 0, 1]} s={1.2} />
        <Model id="shrub_01" p={[-2.2, 0, 1.5]} s={1.4} r={1} />
        {wide ? (
          <P spec={CAST.Colonist} t={t} p={[-4 + ramp(f, 0, dur, Easing.linear) * 3, 0, 4]} pose={{ eyes: "shock", mouth: "o", armL: [40, 20], armR: [40, 20], lookX: Math.sin(t * 1.5), legSwing: walk(t, 0.7) * 0.6 }} />
        ) : (
          <P spec={CAST.Colonist} t={t} p={[1.25, 0, 1.4]} face={-0.2} pose={{ eyes: "shock", mouth: "o", armL: [70, 25], armR: [20, 10], lookX: -0.8, headTilt: -6 }} />
        )}
      </Stage>
      {wide && <Badge n={1} f={f} />}
      {wide && <Label text="100+ PEOPLE" f={f} at={95} />}
    </>
  );
};

export const M02a: React.FC<ShotProps> = (p) => <Roanoke {...p} wide />;
export const M02: React.FC<ShotProps> = (p) => <Roanoke {...p} />;

// 3 (8.9-12.8s) #2 Mary Celeste: drifting in fog, torn sails; the captain fades on "Gone"
const Celeste: React.FC<ShotProps & { deck?: boolean }> = ({ f, dur, deck }) => {
  const t = T(f);
  const look = SEA.fog;
  const gone = deck ? 1 - ramp(f, 140, 160) : 1;
  return (
    <>
      <Stage bg="#a3b2b0" exposure={0.95} bloom={0.6} bloomThreshold={1.1} fog={[look.fog, 10, 240]}>
        <CameraRig frame={f} keys={deck ? [{ f: 0, pos: [-4.5, 5.2, 10.5], look: [-6, 4.2, 3], fov: 46 }, { f: dur, pos: [-6.4, 4.8, 9.6], look: [-7.4, 4.3, 3.6], fov: 44 }] : [{ f: 0, pos: [10, 7, 70], look: [0, 9, 0], fov: 46 }, { f: dur, pos: [2, 8, 46], look: [0, 9, 0], fov: 46 }]} />
        <SeaWorld t={t} look={look} amp={0.45} sky={false} envI={0.8} sun={1.2} />
        <color attach="background" args={[look.fog]} />
        <Float p={[0, 0, 0]} rot={0.15} t={t} amp={0.45} L={30} B={7} draft={1.75}>
          <SailShip hull="#2a2a28" sails={0.7} tatter={1} wind={t} />
          <Model id="wooden_barrels_01" p={[-5, 5.1, -1.6]} s={1} />
          <Model id="wooden_crate_01" p={[-6, 5.1, 2.2]} s={1.1} r={0.4} />
          {deck && (
            <group position={[-4.5, 5.1, 2.0]}>
              <Model id="WoodenTable_01" p={[0, 0, 0]} s={1} />
              <Model id="jug_01" p={[-0.2, 0.78, 0]} s={1.2} />
              <Model id="ceramic_vase_01" p={[0.3, 0.78, 0.1]} s={0.8} />
              <Model id="Lantern_01" p={[0.05, 0.78, -0.25]} s={0.9} />
            </group>
          )}
          <P spec={CAST.Captain} t={t} p={[-8, 5.1, 2.6]} pose={{ armR: [150, 40], propR: "spyglass", eyes: "squint", mouth: "flat" }} o={gone} />
        </Float>
      </Stage>
      {!deck && <Badge n={2} f={f} />}
    </>
  );
};
export const M03: React.FC<ShotProps> = (p) => <Celeste {...p} />;
export const M03b: React.FC<ShotProps> = (p) => <Celeste {...p} deck />;

// 4 (12.8-18.8s) #3 Franklin: two ships locked in the Arctic ice, an officer with a lantern
export const M04: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const o = 1 - ramp(f, dur - 40, dur - 10);
  return (
    <>
      <Stage bg="#cfdde6" exposure={0.8} bloom={0.6} bloomThreshold={1.2} fog={["#c9d8e2", 25, 420]}>
        <Far />
        <Sky id="snow_field_puresky" intensity={0.9} bg={1} />
        <directionalLight position={[40, 18, -30]} intensity={2.2} color="#ffe6c8" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-50} shadow-camera-right={50} shadow-camera-top={50} shadow-camera-bottom={-50} shadow-camera-far={200} />
        <CameraRig frame={f} keys={[{ f: 0, pos: [6, 1.8, 16], look: [-2, 6, -20], fov: 50 }, { f: dur, pos: [3.5, 1.7, 10.5], look: [-3, 7, -20], fov: 46 }]} />
        <Ground id="snow_02" color="#f4f8fb" size={1200} repeat={160} amp={0.5} flat={6} />
        <IceField n={60} R={180} />
        <group position={[-10, -1.4, -26]} rotation={[0.03, 0.5, 0.08]}>
          <SailShip hull="#141414" band="#d9b23a" bare />
        </group>
        <group position={[30, -1.8, -70]} rotation={[-0.04, 2.6, -0.1]}>
          <SailShip hull="#141414" band="#d9b23a" bare />
        </group>
        <P spec={CAST.ArcticOfficer} t={t} p={[1.2 - t * 0.12, 0, 4]} flip pose={{ armR: [60, 30], propR: "lantern", eyes: "dot", mouth: "frown", legSwing: walk(t, 0.6) * 0.5 }} o={o} />
        <Flakes t={t} n={700} c={[0, 5, 0]} spread={[30, 14, 30]} size={0.07} fall={1.0} />
      </Stage>
      <Badge n={3} f={f} />
      <Label text="129 MEN" f={f} at={112} />
    </>
  );
};

// 5 (18.8-23.3s) #4 Flannan Isles: lighthouse on a rock in a storm; three keepers fade one by one
export const M05: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.night;
  const fl = strikes(f, [20, 96]);
  const fade = (a: number) => 1 - ramp(f, a, a + 14);
  return (
    <>
      <Stage bg="#0e1a26" exposure={1.1} bloom={1.2} bloomThreshold={0.8} fog={["#16242e", 40, 700]}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [60, 16, 100], look: [0, 12, 0], fov: 44 }, { f: 60, pos: [5, 7.8, 18], look: [1.5, 8.0, -2], fov: 54 }, { f: dur, pos: [4.6, 7.7, 16], look: [2, 7.9, -1], fov: 52 }]} />
        <SeaWorld t={t} look={look} amp={1.3} flash={fl} dark={0.5} tint="#6fa8c0" envI={0.15} sun={0.5} />
        <RockIsle p={[0, -2, 0]} />
        <Lighthouse p={[-4, 5.5, -5]} t={t} />
        {[
          [CAST.Keeper, 4.2, 112],
          [{ ...CAST.Keeper, beard: "#6b4a2a", outfit: "#d9ad25" } as CharSpec, 5.6, 124],
          [{ ...CAST.Keeper, beard: undefined, mustache: true, hair: "#3a2a1c", outfit: "#e8c03a" } as CharSpec, 7.0, 136],
        ].map(([spec, x, at], i) => (
          <P key={i} spec={spec as CharSpec} t={t + i} p={[(x as number) - 2, 5.56, 7.5]} pose={{ armR: [55, 35], propR: i === 0 ? "lantern" : "none", eyes: "shock", mouth: "o" }} o={fade(at as number)} light={0.12} />
        ))}
        <Flakes t={t} n={900} c={[8, 12, 10]} spread={[40, 24, 30]} size={0.05} fall={14} wind={2} color="#a8c8d8" />
        <Bolt from={[-200, 300, -600]} to={[-170, 0, -600]} seed={5} on={strikes(f, [20])} />
        <Bolt from={[220, 300, -700]} to={[200, 0, -700]} seed={9} on={strikes(f, [96])} />
      </Stage>
      <Badge n={4} f={f} />
    </>
  );
};

// 6 (23.3-27.8s) #5 SS Waratah: a passenger waves from the deck, then the liner melts into the storm haze
export const M06: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = { ...SEA.storm, fogNear: 30, fogFar: interpolate(f, [0, 195, dur], [900, 700, 130], clamp) };
  const fogFar = look.fogFar;
  const wave = Math.sin(t * 9);
  return (
    <>
      <Stage bg="#33505a" exposure={1.0} bloom={0.9} bloomThreshold={0.95} fog={["#33505a", 20, fogFar]}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [t * 6 - 21, 7.6, 12], look: [t * 6 - 21, 7.3, 4], fov: 46 }, { f: 110, pos: [t * 6 + 10, 14, 60], look: [t * 6 - 5, 12, 0], fov: 46 }, { f: dur, pos: [t * 6 + 40, 18, 170], look: [t * 6, 12, 0], fov: 44 }]} />
        <SeaWorld t={t} look={look} amp={1.1} flash={strikes(f, [70])} dark={0.8} />
        <Float p={[t * 6, 0, 0]} rot={0} t={t} amp={1.1} L={90} B={14} draft={3.2} k={0.6}>
          <Steamer t={t} lit={0.6} />
          <P spec={CAST.Passenger} t={t} p={[-21, 9.1, 4.5]} pose={{ armR: [150 + wave * 15, 30], eyes: "happy", mouth: "grin" }} />
        </Float>
      </Stage>
      <Badge n={5} f={f} />
      <Label text="211" f={f} at={140} size={150} />
    </>
  );
};

// 7 (27.8-33.5s) #6 USS Cyclops: the collier at dusk; a sailor on deck, then 306 souls gone
export const M07: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.storm;
  return (
    <>
      <Stage bg="#33505a" exposure={1.0} bloom={0.8} bloomThreshold={1.0} fog={[look.fog, 120, 1600]}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [t * 4 + 23, 8.6, 15], look: [t * 4 + 19, 7.9, 5], fov: 44 }, { f: 130, pos: [t * 4 + 50, 16, 56], look: [t * 4 + 16, 13, 0], fov: 46 }, { f: dur, pos: [t * 4 + 110, 22, 150], look: [t * 4 + 5, 14, 0], fov: 44 }]} />
        <SeaWorld t={t} look={look} amp={0.7} dark={0.9} envI={0.6} sun={1.6} flash={strikes(f, [100])} />
        <Float p={[t * 4, 0, 0]} rot={0} t={t} amp={0.7} L={100} B={16} draft={3.5} k={0.5}>
          <Collier t={t} />
          <P spec={CAST.NavySailor} t={t} p={[19, 10.1, 5.5]} pose={{ armR: [125, 45], eyes: "dot", mouth: "grin" }} o={1 - ramp(f, 180, 205)} />
        </Float>
      </Stage>
      <Badge n={6} f={f} />
      <Label text="306" f={f} at={140} size={150} />
    </>
  );
};

// 8 (33.5-39.7s) #7 Percy Fawcett walks into the Amazon and dissolves into the green haze
export const M08: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const k = ramp(f, 30, dur, Easing.linear);
  const x = 0.6 - k * 4.2, z = 1 - k * 11;
  return (
    <>
      <Stage bg="#6f8a5a" exposure={0.85} bloom={0.7} bloomThreshold={1.1} fog={["#7a9468", 4, 42]}>
        <Far />
        <Sky id="kloofendal_28d_misty_puresky" intensity={0.8} bg={0} />
        <directionalLight position={[-10, 30, 10]} intensity={2.0} color="#fff2d0" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-20} shadow-camera-right={20} shadow-camera-top={20} shadow-camera-bottom={-20} />
        <CameraRig frame={f} keys={[{ f: 0, pos: [2.2, 1.6, 6.5], look: [0, 1.4, 0], fov: 48 }, { f: dur, pos: [1.2, 1.7, 5.0], look: [-2, 1.5, -6], fov: 46 }]} />
        <Ground id="forest_ground_04" color="#8a9a6a" repeat={50} amp={0.3} flat={4} />
        <Trees n={16} x={[-18, 18]} z={[-40, -4]} s={3.2} seed={2} ids={["island_tree_02", "tree_small_02"]} avoid={(px, pz) => Math.abs(px + pz * 0.38) < 2.5 && pz > -14} />
        <Trees n={30} x={[-10, 10]} z={[-24, 3]} s={4} seed={5} ids={["fern_02", "calathea_orbifolia_01"]} avoid={(px, pz) => Math.abs(px - (0.6 + (pz - 1) * 0.38)) < 1.4} />
        <Trees n={10} x={[-12, 12]} z={[-30, -2]} s={2.2} seed={8} ids={["pachira_aquatica_01"]} avoid={(px, pz) => Math.abs(px - (0.6 + (pz - 1) * 0.38)) < 1.8} />
        <Trees n={6} x={[2.5, 5]} z={[2, 5]} s={4.5} seed={13} ids={["fern_02"]} />
        <P spec={CAST.Explorer} t={t} p={[x, 0, z]} flip={f > 30} pose={{ armR: [70, 50], propR: "map", eyes: f > 30 ? "side" : "dot", mouth: "smile", legSwing: f > 30 ? walk(t, 0.8) : 0 }} o={1 - ramp(f, 205, 235)} />
        <Flakes t={t} n={200} c={[0, 2, -4]} spread={[14, 4, 14]} size={0.025} fall={0.15} color="#fff6c0" />
      </Stage>
      <Badge n={7} f={f} />
    </>
  );
};

// 9 (39.7-45.1s) #8 Amelia Earhart: the Electra over the Pacific, radio rings, then it flies on into the clouds
export const M09: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.day;
  const px = t * 60;
  const P0: V3 = [px, 70, 0];
  const recede = ramp(f, 195, dur);
  return (
    <>
      <Stage bg="#b8cfe0" exposure={0.85} bloom={0.6} bloomThreshold={1.2} fog={[look.fog, 200, 3000]}>
        <CameraRig
          frame={f}
          keys={[
            { f: 0, pos: [px + 7.5, 70.6, 7.2], look: [px + 4, 70.45, 0], fov: 42 },
            { f: 170, pos: [px + 8, 71.4, 11], look: [px + 3, 70.3, 0], fov: 42 },
            { f: dur, pos: [px - 40 - recede * 60, 74, 40], look: [px, 70, 0], fov: 40 },
          ]}
        />
        <Far />
        <Sky id="kloofendal_48d_partly_cloudy_puresky" intensity={1.0} bg={1} />
        <directionalLight position={[60, 120, 40]} intensity={2.6} color="#fff1d6" />
        <Ocean t={t} look={look} amp={0.7} center={[px, 0]} />
        <group position={[P0[0] + recede * 30, P0[1], P0[2]]} rotation={[0.04 * Math.sin(t), 0, 0.02]}>
          <Electra t={t} clear />
          <Char spec={CAST.Aviatrix} t={t} p={[4.25, -0.45, 0.05]} height={1.1} pose={{ armR: [80, 70], propR: "handset", eyes: "dot", mouth: f > 110 && f < 190 ? "open" : "flat" }} light={0.15} />
          {f < 195 && <SoundWaves p={[2.5, 1.4, 0]} t={t} color="#ffffff" rot={0} scale={1.0} />}
        </group>
      </Stage>
      <Badge n={8} f={f} />
    </>
  );
};

// 10 (45.1-50.4s) #9 Flight 19: five Avengers fly into the swirling storm over the Bermuda Triangle
export const M10: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.storm;
  const fl = strikes(f, [40, 150]);
  const k = ramp(f, 0, dur, Easing.in(Easing.quad));
  const form: V3[] = [
    [0, 0, 0],
    [-9, -1, 8],
    [-9, 1, -8],
    [-18, -2, 16],
    [-18, 2, -16],
  ];
  // formation flies towards -z (into the vortex), lead at origin then pulled into the eye
  const base: V3 = [0, 60 + k * 70, -t * 50 - k * 320];
  return (
    <>
      <Stage bg="#1a2a32" exposure={1.0} bloom={1.1} bloomThreshold={0.9} fog={["#33505a", 80, 1400]}>
        <CameraRig
          frame={f}
          keys={[
            { f: 0, pos: [20, 68, base[2] + 52], look: [0, 61, base[2] - 30], fov: 46 },
            { f: dur, pos: [12, 60, base[2] + 80], look: [0, 80, base[2] - 220], fov: 50 },
          ]}
        />
        <SeaWorld t={t} look={look} amp={1.2} flash={fl} vortex={1} vdir={[0, 0.35, -1]} tint="#a8e4f0" />
        {form.map((o, i) => {
          const vanish = 1 - ramp(f, 122 + i * 8, 146 + i * 8);
          if (vanish < 0.02) return null;
          return (
            <group key={i} position={[base[0] + o[2], base[1] + o[1] + Math.sin(t * 2 + i) * 0.3, base[2] - o[0] * 1.0 + 0]} rotation={[0, Math.PI / 2, Math.sin(t + i) * 0.05]} scale={vanish}>
              <Avenger t={t + i} lit={0.2} />
            </group>
          );
        })}
        <Bolt from={[-250, 330, -900]} to={[-220, 0, -900]} seed={4} on={strikes(f, [40])} width={1.6} />
        <Bolt from={[260, 340, -950]} to={[240, 0, -950]} seed={8} on={strikes(f, [150])} width={1.6} />
      </Stage>
      <Badge n={9} f={f} />
    </>
  );
};

// 11 (50.4-57.8s) #10 MH370: a jet at night over the ocean, then the radar blip that fades and never returns
export const M11: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.night;
  const radar = ramp(f, 140, 154);
  const px = t * 80;
  const blip = 1 - ramp(f, 245, 265);
  return (
    <>
      {radar < 1 && (
        <Stage bg="#050a14" exposure={1.1} bloom={1.3} bloomThreshold={0.7} fog={[look.fog, 200, 2400]}>
          <CameraRig frame={f} keys={[{ f: 0, pos: [px + 70, 290, 75], look: [px, 302, 0], fov: 40 }, { f: 154, pos: [px + 50, 292, 80], look: [px - 5, 302, 0], fov: 42 }]} />
          <SeaWorld t={t} look={look} amp={0.8} dark={0.22} tint="#5a7a9a" envI={0.08} sun={0.6} />
          <group position={[px, 302, 0]} rotation={[0, 0, 0.02]}>
            <Jet t={t} />
          </group>
          <Stars />
        </Stage>
      )}
      {radar > 0 && (
        <AbsoluteFill style={{ opacity: radar, background: "radial-gradient(ellipse at 50% 42%, #0b1f1a 0%, #030807 70%)", alignItems: "center", justifyContent: "center" }}>
          <div style={{ marginTop: -100 }}>
            <Radar t={t} blip={blip} size={760} />
          </div>
        </AbsoluteFill>
      )}
      <Badge n={10} f={f} />
      <Label text="239" f={f} at={150} top={360} size={120} />
    </>
  );
};

// 4b: the keepers' door ajar, one oilskin coat still on its peg, storm light flickering
export const M05b: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const fl = strikes(f, [30]);
  return (
    <Stage bg="#0e1a26" exposure={1.05} bloom={0.9} bloomThreshold={0.9}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.5, 4.2], look: [-0.1, 1.4, 0], fov: 46 }, { f: dur, pos: [0.15, 1.45, 3.1], look: [-0.2, 1.45, 0], fov: 44 }]} />
      <Sky id="kloofendal_overcast_puresky" intensity={0.12 + fl * 0.6} bg={0} />
      <ambientLight intensity={0.25 + fl * 1.5} color="#9fc8d8" />
      <pointLight position={[1.5, 2.4, 2]} intensity={6} distance={8} color="#ffcf8a" />
      <CoatWall t={t} />
    </Stage>
  );
};

// 9b: the PBM Mariner rescue flying boat heads into the storm and is swallowed by a flash
export const M10b: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const look = SEA.storm;
  const fl = strikes(f, [38]);
  const gone = 1 - ramp(f, 40, 44);
  const x = -t * 45;
  return (
    <Stage bg="#1a2a32" exposure={1.0} bloom={1.2} bloomThreshold={0.85} fog={["#33505a", 80, 1400]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [x + 30, 52, 30], look: [x - 4, 50, 0], fov: 42 }, { f: dur, pos: [x + 40, 50, 40], look: [x - 20, 56, -30], fov: 44 }]} />
      <SeaWorld t={t} look={look} amp={1.2} flash={fl + (1 - gone) * 0.4 * (1 - ramp(f, 44, 60))} vortex={0.8} vdir={[-0.6, 0.3, -1]} tint="#a8e4f0" />
      {gone > 0 && (
        <group position={[x, 50, 0]} rotation={[0, Math.PI, 0.05 * Math.sin(t)]}>
          <Mariner t={t} />
        </group>
      )}
      <Bolt from={[-120, 200, -260]} to={[-80, 52, -30]} seed={12} on={strikes(f, [38])} width={1.4} />
    </Stage>
  );
};

const CoatWall: React.FC<{ t: number }> = ({ t }) => {
  const wall = usePbr("white_plaster_rough_01", [2, 1.5]);
  const coat = React.useMemo(
    () =>
      tex(256, 512, (c) => {
        c.lineJoin = "round";
        c.fillStyle = "#e3b82e";
        c.strokeStyle = "#1d1a24";
        c.lineWidth = 9;
        c.beginPath();
        c.moveTo(128, 30);
        c.quadraticCurveTo(70, 40, 52, 110);
        c.lineTo(20, 300);
        c.lineTo(48, 312);
        c.lineTo(62, 230);
        c.lineTo(56, 480);
        c.lineTo(200, 480);
        c.lineTo(194, 230);
        c.lineTo(208, 312);
        c.lineTo(236, 300);
        c.lineTo(204, 110);
        c.quadraticCurveTo(186, 40, 128, 30);
        c.closePath();
        c.fill();
        c.stroke();
        c.beginPath();
        c.moveTo(128, 70);
        c.lineTo(128, 470);
        c.stroke();
        c.fillStyle = "#1d1a24";
        for (let y = 130; y < 440; y += 70) {
          c.beginPath();
          c.arc(142, y, 7, 0, Math.PI * 2);
          c.fill();
        }
        c.fillStyle = "rgba(0,0,0,0.12)";
        c.fillRect(150, 90, 50, 380);
      }),
    [],
  );
  const sway = Math.sin(t * 1.3) * 0.03;
  return (
    <group>
      <mesh position={[0, 1.5, -0.05]} receiveShadow>
        <planeGeometry args={[6, 3.4]} />
        <meshStandardMaterial {...(wall ?? {})} color="#d9d4c8" />
      </mesh>
      <mesh position={[0, 0, 1]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[6, 3]} />
        <meshStandardMaterial color="#3a3530" roughness={1} />
      </mesh>
      {/* door frame + open door with the storm outside */}
      <mesh position={[0.95, 1.05, -0.04]}>
        <planeGeometry args={[1.0, 2.1]} />
        <meshBasicMaterial color="#1a2c38" />
      </mesh>
      <mesh position={[1.42, 1.05, 0.38]} rotation={[0, -1.1, 0]} castShadow>
        <boxGeometry args={[1.0, 2.1, 0.06]} />
        <meshStandardMaterial color="#26313a" />
      </mesh>
      <mesh position={[0.95, 2.14, -0.02]}>
        <boxGeometry args={[1.2, 0.1, 0.08]} />
        <meshStandardMaterial color="#26313a" />
      </mesh>
      {/* peg + coat */}
      <mesh position={[-0.45, 1.98, 0.02]} rotation={[Math.PI / 2, 0, 0]}>
        <cylinderGeometry args={[0.025, 0.025, 0.12, 8]} />
        <meshStandardMaterial color="#4a3a2a" />
      </mesh>
      <mesh position={[-0.45, 1.5, 0.06]} rotation={[0, 0, sway]}>
        <planeGeometry args={[0.6, 1.2]} />
        <meshStandardMaterial map={coat} transparent alphaTest={0.4} side={THREE.DoubleSide} emissive="#ffffff" emissiveMap={coat} emissiveIntensity={0.15} />
      </mesh>
      {/* two empty pegs */}
      {[-1.15, -1.85].map((x) => (
        <mesh key={x} position={[x, 1.98, 0.02]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.025, 0.025, 0.12, 8]} />
          <meshStandardMaterial color="#4a3a2a" />
        </mesh>
      ))}
      <Model id="Lantern_01" p={[-1.5, 0, 0.4]} s={1.3} />
    </group>
  );
};

const Stars: React.FC = () => {
  const geo = React.useMemo(() => {
    const g = new THREE.BufferGeometry();
    const n = 1500;
    const a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = Math.sin(i * 12.9898) * 43758.5453;
      const v = Math.sin(i * 78.233) * 12345.678;
      const th = (u - Math.floor(u)) * Math.PI * 2;
      const y = 0.08 + (v - Math.floor(v)) * 0.92;
      const r = Math.sqrt(1 - y * y);
      a.set([Math.cos(th) * r * 2500, y * 2500, Math.sin(th) * r * 2500], i * 3);
    }
    g.setAttribute("position", new THREE.BufferAttribute(a, 3));
    return g;
  }, []);
  return (
    <points geometry={geo} frustumCulled={false}>
      <pointsMaterial color="#dfe8ff" size={2.2} sizeAttenuation={false} fog={false} transparent opacity={0.8} />
    </points>
  );
};

// 12 (57.8-59.5s) Outro: the whole cast on a foggy pier, fading one by one
const PierShot: React.FC<ShotProps & { intro?: boolean }> = ({ f, dur, intro }) => {
  const t = T(f);
  const look = SEA.fog;
  const order = ["Colonist", "Captain", "ArcticOfficer", "Keeper", "Passenger", "NavySailor", "Explorer", "Aviatrix", "NavyPilot", "AirlinePilot"];
  return (
    <Stage bg={look.fog} exposure={0.95} bloom={0.6} bloomThreshold={1.1} fog={[look.fog, 6, 60]}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.4, 1.9, 7.5], look: [0, 1.4, -6], fov: 50 }, { f: dur, pos: [0.3, 1.9, 6.4], look: [0, 1.4, -6], fov: 48 }]} />
      <SeaWorld t={t} look={look} amp={0.3} sky={false} envI={0.8} sun={1.0} />
      <color attach="background" args={[look.fog]} />
      <Pier />
      {order.map((k, i) => {
        const z = -i * 2.2;
        const x = (i % 2 ? 0.6 : -0.6);
        return <P key={k} spec={CAST[k]} t={t + i} p={[x, 1.0, z]} pose={{ eyes: "dot", mouth: "flat" }} o={intro ? ramp(f, 6 + i * 8, 18 + i * 8) : 1 - ramp(f, 12 + (9 - i) * 7, 30 + (9 - i) * 7)} />;
      })}
    </Stage>
  );
};

export const M12: React.FC<ShotProps> = (p) => <PierShot {...p} />;
export const M01b: React.FC<ShotProps> = (p) => <PierShot {...p} intro />;

const Pier: React.FC = () => (
  <group>
    <mesh position={[0, 0.9, -12]} receiveShadow castShadow>
      <boxGeometry args={[3, 0.2, 40]} />
      <meshStandardMaterial color="#6e5a44" roughness={1} />
    </mesh>
    {Array.from({ length: 12 }, (_, i) => [-1.4, 1.4].map((x) => (
      <mesh key={`${i}${x}`} position={[x, 0, 6 - i * 3.6]}>
        <cylinderGeometry args={[0.14, 0.14, 3, 8]} />
        <meshStandardMaterial color="#3e3228" />
      </mesh>
    )))}
  </group>
);

export const SHOTS = [M01, M01b, M02a, M02, M03, M03b, M04, M05, M05b, M06, M07, M08, M09, M10, M10b, M11, M12];
