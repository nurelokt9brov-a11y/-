// Ep5 short: "The King Who Ate While Everyone Watched" — 1080x1920, voice-driven (public/ep5/voice.mp3).
// Rules applied: every camera move follows something or reveals; every gesture/turn has a reason;
// no overshoot easings, no shake, no bloom; clothes follow body via critically-damped follow().
import React, { useMemo, useState } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, N8AO, Vignette } from "@react-three/postprocessing";
import * as THREE from "three";
import "@react-three/fiber";
import { Cam } from "../ep3/three/Scene2";
import { Toon, TPose, TLook, follow, L_SERVANT, L_KING, L_GUARD, L_PIERRE, L_RENTER, COURTIERS, L_DUCHESS } from "./Toon";
import { Exterior, Gallery, DiningHall, HALL, Sword, Halberd, Turnip, Coin, Goat, Dish, Cloche, Plate, Napkin, GEO, MAT } from "./Sets";
import WORDS from "./words.json";

export const SHORT_FRAMES = Math.round(54.5 * 30);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const io = Easing.inOut(Easing.sin);
const eo = Easing.out(Easing.cubic);
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
type P3 = [number, number, number];
const lerp3 = (a: P3, b: P3, k: number): P3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// ---------- poses ----------
const walk = (t: number, ph = 0, amp = 0.38): TPose => { const s = Math.sin(t * 7.5 + ph) * amp; return { lHip: s, rHip: -s, lKn: Math.max(0, -s) * 0.9, rKn: Math.max(0, s) * 0.9, lSh: [-s * 0.7, 0, 0.14], rSh: [s * 0.7, 0, -0.14], y: -Math.abs(Math.cos(t * 7.5 + ph)) * 0.025 }; };
const carry = (t: number, ph = 0): TPose => ({ ...walk(t, ph, 0.32), lSh: [-0.75, 0.25, 0.1], rSh: [-0.75, -0.25, -0.1], lEl: 1.15, rEl: 1.15 });
const SIT: TPose = { y: -0.2, lHip: -1.45, rHip: -1.45, lKn: 1.45, rKn: 1.45 };
const blinkAt = (t: number, k: number) => (((t * 30 + k * 37) | 0) % 113 < 4 ? 0.9 : 0);
const chewAt = (t: number) => (Math.sin(t * 2.6 * Math.PI * 2) > 0 ? 0.9 : 0);

// ---------- layouts ----------
const CROWD = (() => {
  const out: { p: P3; r: number; look: TLook; s: number; k: number }[] = [];
  let k = 0;
  for (let row = 0; row < 2; row++) for (let i = 0; i < 9; i++) {
    const a = -0.8 + i * 0.25 + row * 0.12; const R = 3.6 + row * 0.95;
    const x = Math.sin(a) * R, z = 0.2 + Math.cos(a) * R * 0.85;
    out.push({ p: [x, 0, z], r: Math.atan2(-x, -(z + 0.4)), look: COURTIERS[(i + row * 3) % COURTIERS.length], s: 0.92 + ((i * 7 + row * 3) % 5) * 0.03, k: k++ });
  }
  return out;
})();
const KING_P: P3 = [0, 0, -0.62];
const TABLE_Y = 0.84;

// ---------- shots (seconds, voice timeline) ----------
type Shot = { a: number; b: number; id: string };
const SHOTS: Shot[] = [
  { a: 0.0, b: 2.9, id: "napkin" }, { a: 2.9, b: 5.0, id: "clock" }, { a: 5.0, b: 6.4, id: "sit" }, { a: 6.4, b: 9.7, id: "reveal" },
  { a: 9.7, b: 11.0, id: "queue" }, { a: 11.0, b: 12.9, id: "check" }, { a: 12.9, b: 15.3, id: "rent" }, { a: 15.3, b: 17.0, id: "kitchen" },
  { a: 17.0, b: 19.4, id: "procession" }, { a: 19.4, b: 22.3, id: "stand" }, { a: 22.3, b: 23.8, id: "shout" }, { a: 23.8, b: 26.8, id: "cold" },
  { a: 26.8, b: 28.1, id: "eat" },
  { a: 28.1, b: 29.9, id: "m_soup" }, { a: 29.9, b: 30.95, id: "m_pheasant" }, { a: 30.95, b: 31.9, id: "m_partridge" }, { a: 31.9, b: 32.75, id: "m_salad" },
  { a: 32.75, b: 33.5, id: "m_mutton" }, { a: 33.5, b: 34.3, id: "m_ham" }, { a: 34.3, b: 35.0, id: "m_pastries" }, { a: 35.0, b: 35.5, id: "m_fruit" },
  { a: 35.5, b: 37.6, id: "egg" }, { a: 37.6, b: 40.4, id: "watch" }, { a: 40.4, b: 44.1, id: "stools" }, { a: 44.1, b: 46.7, id: "hungry" },
  { a: 46.7, b: 49.1, id: "chewrow" }, { a: 49.1, b: 50.4, id: "night" }, { a: 50.4, b: 51.9, id: "back" }, { a: 51.9, b: 54.5, id: "end" },
];
const shotAt = (t: number) => SHOTS.find((s) => t >= s.a && t < s.b) ?? SHOTS[SHOTS.length - 1];

// ---------- worlds ----------
const KingSeat: React.FC<{ t: number; pose?: TPose; rHand?: React.ReactNode }> = ({ t, pose = {}, rHand }) => (
  <Toon look={L_KING} position={KING_P} pose={{ ...SIT, blink: blinkAt(t, 1), lSh: [-0.6, 0, 0.3], lEl: 0.9, rSh: [-0.6, 0, -0.3], rEl: 0.9, ...pose }} rHand={rHand} />
);
const Crowd: React.FC<{ t: number; nod?: number; shuffle?: number; skip?: (i: number) => boolean }> = ({ t, nod = 0, shuffle = 0, skip }) => (
  <group>
    {CROWD.map((c, i) => {
      if (skip && skip(i)) return null;
      const off = shuffle * 1.6; const dx = Math.sin(c.r + Math.PI) * off, dz = Math.cos(c.r + Math.PI) * off;
      const w = shuffle > 0.001 ? walk(t, i) : {};
      return <Toon key={i} look={c.look} position={[c.p[0] + dx, 0, c.p[2] + dz]} rotationY={c.r} scale={c.s}
        pose={{ ...w, headX: 0.05 + nod * 0.28, blink: blinkAt(t, i + 3), lookY: -0.2, lSh: (w as TPose).lSh ?? [0.05, 0, 0.14], rSh: (w as TPose).rSh ?? [0.05, 0, -0.14] }} />;
    })}
  </group>
);
const Duchesses: React.FC<{ t: number }> = ({ t }) => (
  <group>
    {[[-1.9, 1.1], [-1.2, 1.7]].map(([x, z], i) => <Toon key={i} look={L_DUCHESS[i]} position={[x, 0, z]} rotationY={Math.atan2(-x, -(z + 0.4))} pose={{ y: -0.42, blink: blinkAt(t, 20 + i), lookY: -0.1, lSh: [-0.3, 0, 0.3], rSh: [-0.3, 0, -0.3], lEl: 1.2, rEl: 1.2, smile: 1 }} />)}
  </group>
);

// ---------- lights ----------
const DayLights: React.FC<{ night?: boolean }> = ({ night }) => night ? (
  <>
    <hemisphereLight args={["#6f8fd6", "#1e2a52", 1.15]} />
    <directionalLight position={[-6, 10, 6]} intensity={0.9} color="#b8ccff" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-14} shadow-camera-right={14} shadow-camera-top={14} shadow-camera-bottom={-14} shadow-bias={-0.0005} />
    <pointLight position={[0, 3, 3]} intensity={6} distance={12} color="#ffc070" />
  </>
) : (
  <>
    <hemisphereLight args={["#dff1ff", "#a8c86a", 1.35]} />
    <directionalLight position={[-8, 12, 9]} intensity={1.55} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-16} shadow-camera-right={16} shadow-camera-top={16} shadow-camera-bottom={-16} shadow-camera-far={60} shadow-bias={-0.0005} />
  </>
);
const HallLights: React.FC = () => (
  <>
    <hemisphereLight args={["#fff1dc", "#c08a5a", 1.4]} />
    <directionalLight position={[-6, 8, 5]} intensity={1.25} color="#fff0d6" castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} shadow-camera-far={40} shadow-bias={-0.0005} />
  </>
);

// ---------- per-shot scene ----------
type Out = { world: "ext" | "night" | "gal" | "hall"; pos: P3; tgt: P3; fov: number; node: React.ReactNode };

const sceneAt = (t: number, s: Shot): Out => {
  const u = (t - s.a) / (s.b - s.a);
  switch (s.id) {
    case "napkin": {
      // the king flicks his napkin up; camera follows it down to his place at the table
      const k1 = ip(t, [0, 0.7], [0, 1], eo), k2 = ip(t, [0.7, 2.9], [0, 1], io);
      const up: P3 = lerp3([0.45, 1.35, -0.25], [0.2, 3.3, 0.3], k1);
      const np: P3 = t < 0.7 ? up : [0.2 - 0.2 * k2 + Math.sin(t * 3) * 0.12 * (1 - k2), 3.3 - (3.3 - (TABLE_Y + 0.02)) * k2, 0.3 + 0.15 * k2];
      const tilt = Math.sin(t * 3.2) * 0.5 * (1 - k2);
      const node = (<>
        <DiningHall /><Crowd t={t} /><Duchesses t={t} />
        <Toon look={L_KING} position={KING_P} pose={{ rSh: [ip(t, [0, 0.4, 1.2], [-2.6, -2.6, -0.3], io), 0, -0.2], rEl: ip(t, [0, 0.4], [0.3, 0.2]), lookY: ip(t, [0, 1.2, 2.4], [0.9, 0.9, -0.7]), headX: ip(t, [0, 1.2, 2.4], [-0.35, -0.35, 0.3]), blink: blinkAt(t, 1), smile: 1 }} />
        <group position={np} rotation={[-Math.PI / 2 + tilt * (1 - k2), 0, tilt]}><Napkin /></group>
        <group position={[0, TABLE_Y, 0.45]}><Plate /></group>
      </>);
      return { world: "hall", pos: [np[0] + 0.3, np[1] + 0.55, np[2] + 2.3], tgt: [np[0], np[1] - 0.15, np[2]], fov: 44, node };
    }
    case "clock": {
      // the bell strikes ten: camera rises with the sound from the clock to the swinging bell
      const bell = t > 3.7 ? Math.sin((t - 3.7) * 7) * 0.32 * Math.exp(-(t - 3.7) * 0.7) : 0;
      const k = ip(t, [3.7, 5.0], [0, 1], io);
      const push = ip(t, [2.9, 3.75], [0, 1], io);
      const node = <><Exterior night={0} t={t} bell={bell} shutter={0} /></>;
      return { world: "ext", pos: lerp3(lerp3([1.6, 9.2, 3.2], [1.2, 9.4, 1.5], push), [2.2, 12.2, 3.2], k), tgt: lerp3([0, 9.6, -4.5], [0, 12.9, -6], k), fov: 40, node };
    }
    case "sit": {
      // king picks the napkin, sits down on "sits" (5.08); camera follows his head down
      const k = ip(t, [5.0, 5.6], [0, 1], io);
      const pose: TPose = { y: -0.2 * k, lHip: -1.45 * k, rHip: -1.45 * k, lKn: 1.45 * k, rKn: 1.45 * k, bend: ip(t, [5.0, 5.3, 5.6], [0, 0.18, 0]), lSh: [-0.6 * k, 0, 0.3], rSh: [ip(t, [5.0, 5.6, 6.0], [-0.4, -1.2, -0.6]), 0, -0.2], rEl: ip(t, [5.6, 6.0], [0.4, 1.4]), blink: blinkAt(t, 1), smile: 1, lookY: -0.3 };
      const headY = 1.56 - 0.2 * k;
      const node = (<><DiningHall /><Crowd t={t} /><Duchesses t={t} /><Toon look={L_KING} position={KING_P} pose={pose} /><group position={[0, TABLE_Y, 0.45]}><Plate /></group></>);
      return { world: "hall", pos: [0.9, 1.65 - 0.12 * k, 2.2], tgt: [0, headY - 0.1, -0.5], fov: 38, node };
    }
    case "reveal": {
      // camera pulls back over the crowd; on "chew" (8.3) every head nods with the king's bite
      const k = ip(t, [6.4, 8.2], [0, 1], io);
      const nod = ip(t, [8.25, 8.45, 8.8], [0, 1, 0], io);
      const node = (<><DiningHall /><Crowd t={t} nod={nod} /><Duchesses t={t} />
        <KingSeat t={t} pose={{ mouth: t > 8.2 && t < 9.2 ? chewAt(t) : 0, rSh: [ip(t, [7.8, 8.2], [-0.6, -1.5]), 0, -0.2], rEl: ip(t, [7.8, 8.2], [0.9, 2.0]), headX: nod * 0.15 }} rHand={<Dish kind="partridge" />} />
        <group position={[0, TABLE_Y, 0.45]}><Dish kind="pheasant" /></group></>);
      return { world: "hall", pos: lerp3([0.5, 1.75, 1.6], [1.2, 3.3, 7.4], k), tgt: lerp3([0, 1.35, -0.6], [0, 1.0, -0.3], k), fov: 42, node };
    }
    case "queue": {
      // anyone can get in: camera tracks the goat walking through the gate
      const gz = ip(t, [9.7, 11.0], [6.0, 1.2]);
      const walkers = [0, 1, 2, 3, 4].map((i) => ({ z: gz + 1.4 + i * 1.3 - (i === 0 ? 2.6 : 0), x: (i % 2 ? 0.35 : -0.3), look: COURTIERS[i] }));
      const wave = t > 9.85 ? Math.sin((t - 9.85) * 9) * 0.35 : 0;
      const node = (<><Exterior night={0} t={t} bell={0} shutter={0} />
        {walkers.map((w, i) => <Toon key={i} look={w.look} position={[w.x, 0, w.z]} rotationY={Math.PI} pose={{ ...walk(t, i), blink: blinkAt(t, i) }} />)}
        <group position={[0.1, 0, gz]} rotation={[0, -Math.PI / 2, 0]}><Goat t={t} /></group>
        <Toon look={L_GUARD} position={[1.05, 0, 2.45]} rotationY={-Math.PI / 2} pose={{ rSh: [-0.9 + wave, 0, -0.5], rEl: 0.5, headY: 0.4, blink: 0.45, lSh: [0.1, 0, 0.15] }} hip={<group rotation={[0, 0, 0.15]}><Sword /></group>} />
        <group position={[1.05, 1.0, 2.05]}><Halberd /></group>
        <Toon look={L_PIERRE} position={[-0.1, 0, gz + 8.2]} rotationY={Math.PI} pose={{ y: ip(t, [10.5, 10.7], [0, 0.06], io), headX: -0.15 }} hip={<group position={[0, -0.1, 0]}><Turnip /></group>} />
      </>);
      return { world: "ext", pos: [-3.2, 1.5, gz + 2.6], tgt: [0.1, 0.8, gz - 0.3], fov: 42, node };
    }
    case "check":
    case "rent": {
      // guard checks Pierre: halberd blocks, hat tap, sword pat; then the rental booth gag
      const drop = ip(t, [11.12, 11.32], [0, 1], eo) * (1 - ip(t, [14.62, 14.85], [0, 1], io));
      const tapHat = ip(t, [11.5, 11.68, 11.9], [0, 1, 0], io);
      const patSword = ip(t, [12.1, 12.24, 12.45], [0, 1, 0], io);
      const lift = ip(t, [11.75, 11.92, 12.2], [0, 1, 0], io);
      const nod = ip(t, [12.0, 12.12, 12.25], [0, 1, 0], io);
      const look = ip(t, [12.4, 12.6], [0, 1], io) * (1 - ip(t, [13.0, 13.15], [0, 1], io));
      const raise = ip(t, [13.2, 13.38], [0, 1], eo) * (1 - ip(t, [13.6, 13.9], [0, 1], io));
      const shake = t > 13.45 && t < 14.0 ? Math.sin((t - 13.45) * 2 * Math.PI * 3.6) * 0.28 * ip(t, [13.45, 13.55, 13.9, 14.0], [0, 1, 1, 0]) : 0;
      const droop = ip(t, [13.6, 14.05], [0, 1], io) * (1 - ip(t, [14.1, 14.3], [0, 1], eo));
      const shutter = ip(t, [14.08, 14.2], [0, 1], eo);
      const pop = ip(t, [14.1, 14.25], [0, 1], eo);
      const slide = ip(t, [14.28, 14.5], [0, 1], eo);
      const pay = ip(t, [14.45, 14.7], [0, 1], io);
      const toss = ip(t, [14.85, 15.2], [0, 1], io);
      const waveIn = t > 14.7 ? Math.sin((t - 14.7) * 9) * 0.3 : 0;
      const guard = <Toon look={L_GUARD} position={[1.05, 0, 2.45]} rotationY={-Math.PI / 2}
        pose={{ rSh: [-0.9 - drop * 0.4 + waveIn * (t > 14.85 ? 0 : 1), 0, -0.4], rEl: 0.6 - drop * 0.4, lSh: [-2.7 * tapHat + 0.25 * patSword, 0, 0.35 + 0.3 * tapHat], lEl: 0.7 * tapHat + 0.3 * patSword, headY: shake + 0.1, headX: nod * 0.18 + (t > 14.9 ? 0 : 0), blink: 0.35 + nod * 0.4, brow: 0.3, lookX: t > 14.9 ? 0.6 : -0.3 }}
        hip={<group rotation={[0, 0, 0.15]}><Sword /></group>} />;
      const coinPos: P3 | null = t > 14.45 && t < 14.7 ? lerp3([0.35, 1.2, 2.75], [2.15, 1.15, 2.85], pay).map((v, i) => (i === 1 ? v + Math.sin(pay * Math.PI) * 0.25 : v)) as P3
        : t >= 14.85 && t < 15.2 ? lerp3([2.15, 1.15, 2.85], [1.1, 1.25, 2.2], toss).map((v, i) => (i === 1 ? v + Math.sin(toss * Math.PI) * 0.4 : v)) as P3 : null;
      const pierreHand = raise > 0.01 ? <group position={[0, -0.05, 0.05]}><Turnip /></group> : null;
      const node = (<><Exterior night={0} t={t} bell={0} shutter={shutter} />
        {guard}
        <group position={[1.0, 1.0, 2.15]} rotation={[0, 0, drop * Math.PI * 0.47]}><Halberd /></group>
        <Toon look={L_PIERRE} position={[-0.15, 0, 2.75]} rotationY={Math.PI / 2}
          pose={{ smile: t < 13.1 ? 1 : 0, rSh: [-2.6 * lift - 2.0 * raise + 0.1 * droop, 0, -0.2], rEl: 0.6 * lift + 0.3 * raise, hatY: lift * 0.22 - droop * 0.22, headX: look * 0.5 + droop * 0.2, lookY: -look * 0.9 + 0.1, bend: droop * 0.2 + look * 0.1, lSh: [0.1, 0, 0.12 + droop * 0.05], blink: blinkAt(t, 5), brow: t > 13.1 ? -0.7 : 0, mouth: t > 14.15 && t < 14.4 ? 0.6 : 0, lookX: t > 14.1 ? 0.8 : 0 }}
          rHand={pierreHand} hip={raise > 0.01 ? null : <group position={[0, -0.1, 0]}><Turnip /></group>} />
        <group position={[2.6, 0, 2.7]} rotation={[0, -0.35, 0]}>
          <Toon look={L_RENTER} position={[0, -0.8 * (1 - pop), -0.15]} pose={{ smile: 1, lSh: [-1.3 * slide, 0, 0.2], lEl: 0.3, rSh: [-1.0 * slide, 0, -0.3], blink: blinkAt(t, 9), lookX: -0.5 }} />
          {t > 14.25 && <group position={[0.3 - 0.95 * slide, 1.07, 0.15 + 0.25 * slide]} rotation={[Math.PI / 2, 0, Math.PI / 2]}><Sword len={0.55} /></group>}
        </group>
        {coinPos && <group position={coinPos} rotation={[0, t * 12, 0]}><Coin s={1.6} /></group>}
      </>);
      if (s.id === "check") {
        const k = ip(t, [12.4, 12.8], [0, 1], io);
        return { world: "ext", pos: [0.45, 1.5, 7.0], tgt: [0.45, 1.25 - 0.4 * k, 2.6], fov: 42, node };
      }
      const k = ip(t, [13.95, 14.35], [0, 1], io);
      return { world: "ext", pos: lerp3([0.45, 1.5, 7.0], [1.2, 1.5, 7.0], k), tgt: lerp3([0.45, 1.25, 2.6], [1.6, 1.3, 2.6], k), fov: 44, node };
    }
    case "kitchen": {
      // the food's route: camera flies with the line of servants from the kitchen to the palace
      const fx = ip(t, [15.3, 17.0], [-9.5, -3.0]);
      const node = (<><Exterior night={0} t={t} bell={0} shutter={0} />
        {Array.from({ length: 8 }, (_, i) => { const x = fx - i * 1.3; return <group key={i}><Toon look={L_SERVANT} position={[x, 0, -0.6]} rotationY={Math.PI / 2} pose={{ ...carry(t, i * 0.4), blink: 0.1 }} /><group position={[x + 0.4, 1.06, -0.6]}><Plate r={0.28} /><Cloche r={0.22} /></group></group>; })}
      </>);
      return { world: "ext", pos: [fx - 3.5, 6.5, 8.5], tgt: [fx - 1.5, 0.9, -1.5], fov: 42, node };
    }
    case "procession":
    case "stand":
    case "shout": {
      const back = (t - 17.0) * 1.1;
      const N = 30;
      const servants = Array.from({ length: N }, (_, i) => { const z = -1.2 - i * 1.35 + back; return { z, i }; });
      const standK = (z: number) => ip(t, [20.55 - z * 0.02, 20.95 - z * 0.02], [0, 1], io);
      const benches = Array.from({ length: 10 }, (_, k) => 3 - k * 4);
      const node = (<><Gallery />
        {servants.filter((sv) => s.id !== "shout" || sv.z < -2).map(({ z, i }) => (
          <group key={i}><Toon look={L_SERVANT} position={[i % 2 ? 0.05 : -0.05, 0, z]} pose={{ ...carry(t, i * 0.15), blink: 0.15 }} /><group position={[0, 1.06, z + 0.4]}><Plate r={0.28} /><Cloche r={0.22} /></group></group>
        ))}
        {benches.map((bz, k) => { if (s.id === "shout" && Math.abs(bz + 5.9) < 1.6) return null; const st = s.id === "procession" ? 0 : standK(bz); return [0.45, -0.45].map((o, j) => (
          <Toon key={`${k}${j}`} look={COURTIERS[(k * 2 + j) % COURTIERS.length]} position={[2.55 - st * 0.25, 0, bz + o]} rotationY={-Math.PI / 2}
            pose={{ y: -0.2 * (1 - st), lHip: -1.45 * (1 - st), rHip: -1.45 * (1 - st), lKn: 1.45 * (1 - st), rKn: 1.45 * (1 - st), bend: ip(st, [0, 0.4, 1], [0, 0.25, 0]), blink: blinkAt(t, k + j), lookX: -0.4, lSh: [0, 0, 0.14], rSh: [0, 0, -0.14] }} />
        )); })}
        {s.id === "shout" && <Toon look={COURTIERS[2]} position={[2.2, 0, -5.9]} rotationY={-Math.PI / 2 - 0.25}
          pose={{ mouth: ip(t, [22.5, 22.62, 23.0, 23.1, 23.5], [0, 0.6, 0.6, 1.0, 1.0]), brow: 0.6, rSh: [ip(t, [22.4, 22.6], [0, -1.55], eo), 0, -0.1], rEl: 0.1, pointR: true, headX: -0.1, lookX: -0.6 }} />}
      </>);
      if (s.id === "procession") return { world: "gal", pos: [1.0, 1.75, 4.6 + back], tgt: [-0.25, 0.95, -8 + back], fov: 42, node };
      if (s.id === "stand") { const z = -1.2 - 2 * 1.35 + back; return { world: "gal", pos: [-1.6, 1.45, z + 2.2], tgt: [2.4, 1.1, z - 0.6], fov: 44, node }; }
      const k = ip(t, [22.3, 23.6], [0, 1], io);
      return { world: "gal", pos: lerp3([0.2, 1.6, -4.4], [0.8, 1.62, -5.0], k), tgt: [2.2, 1.45, -5.9], fov: 40, node };
    }
    case "cold": {
      // a servant lifts the cloche (camera follows the lid up), soup goes cold on "cold" (25.88)
      const lift = ip(t, [24.0, 24.6], [0, 1], io);
      const cold = ip(t, [25.8, 25.95], [0, 1]);
      const lidP: P3 = [0.0 + lift * 0.35, TABLE_Y + 0.03 + lift * 0.55, 0.45 + lift * 0.1];
      const node = (<><DiningHall /><Crowd t={t} /><KingSeat t={t} pose={{ lookY: -0.6, headX: 0.25 }} />
        <group position={[0, TABLE_Y, 0.45]}><Dish kind="soup" t={t} cold={cold} steam={1 - cold} /></group>
        <group position={lidP}><Cloche r={0.3} /></group>
        <Toon look={L_SERVANT} position={[0.95, 0, 1.05]} rotationY={-Math.PI / 2 - 0.4} pose={{ lSh: [-1.2 - lift * 0.5, 0, 0.1], lEl: 0.3, lookX: -0.5, lookY: -0.4, headX: 0.2, blink: 0.1 }} />
        {cold > 0.5 && [0, 1, 2, 3, 4].map((i) => <mesh key={i} geometry={GEO.sph} material={MAT.frost} position={[Math.cos(i * 1.3) * 0.12, TABLE_Y + 0.14 + ((t - 25.9) * 0.3 + i * 0.2) % 0.4, 0.45 + Math.sin(i * 1.3) * 0.12]} scale={0.015} />)}
      </>);
      const ky = ip(t, [24.0, 24.5, 25.1], [0, 1, 0], io);
      return { world: "hall", pos: [0.55, 1.35 + ky * 0.2, 1.65], tgt: [lift * 0.2 * (1 - ip(t, [24.6, 25.1], [0, 1])), 0.98 + ky * 0.3, 0.45], fov: 40, node };
    }
    case "eat": {
      const spoon = ip(t, [26.9, 27.3, 27.6, 27.9], [0, 1, 1, 0], io);
      const node = (<><DiningHall /><Crowd t={t} /><Duchesses t={t} />
        <KingSeat t={t} pose={{ rSh: [-0.6 - spoon * 1.0, 0, -0.3], rEl: 0.9 + spoon * 1.1, mouth: t > 27.2 && t < 27.5 ? 1 : t >= 27.5 ? chewAt(t) : 0, lookY: -0.2 }}
          rHand={<group rotation={[0.6, 0, 0]}><mesh geometry={GEO.cyl} material={MAT.silver} position={[0, -0.04, 0.06]} scale={[0.012, 0.18, 0.012]} /><mesh geometry={GEO.sph} material={MAT.silver} position={[0, -0.13, 0.08]} scale={[0.035, 0.015, 0.045]} /></group>} />
        <group position={[0, TABLE_Y, 0.45]}><Dish kind="soup" t={t} /></group></>);
      return { world: "hall", pos: [0.75, 1.62, 1.9], tgt: [0, 1.32, -0.55], fov: 38, node };
    }
    case "m_soup": case "m_pheasant": case "m_partridge": case "m_salad": case "m_mutton": case "m_ham": case "m_pastries": case "m_fruit": {
      // each dish slides in on its word (pushed by a servant's hand); camera follows the dish
      const kind = s.id.slice(2);
      const idx = ["soup", "pheasant", "partridge", "salad", "mutton", "ham", "pastries", "fruit"].indexOf(kind);
      const sd = idx % 2 ? -1 : 1;
      const node = (<><DiningHall /><Crowd t={t} /><KingSeat t={t} pose={{ lookY: -0.7, headX: 0.25, smile: 1 }} />
        {kind === "soup"
          ? [0, 1, 2, 3].map((i) => { const k = ip(t, [s.a + 0.05 + i * 0.25, s.a + 0.5 + i * 0.25], [0, 1], io); return <group key={i} position={[-0.75 + i * 0.5 + (1 - k) * 1.6, TABLE_Y, 0.45]}><Dish kind="soup" t={t} /></group>; })
          : (() => { const k = ip(t, [s.a + 0.02, s.a + 0.42], [0, 1], io); const x = sd * (1 - k) * 1.3; return (<>
              <group position={[x, TABLE_Y, 0.45]}><Dish kind={kind} t={t} /></group>
              {k < 1 && <group position={[x + sd * 0.42, TABLE_Y + 0.1, 0.45]}><mesh geometry={GEO.sph} material={MAT.white} scale={0.07} /><mesh geometry={GEO.cyl} material={MAT.ink} position={[sd * 0.3, 0, 0]} rotation={[0, 0, Math.PI / 2]} scale={[0.026, 0.5, 0.026]} /></group>}
            </>); })()}
      </>);
      if (kind === "soup") return { world: "hall", pos: [0, 1.75, 2.6], tgt: [0, 0.92, 0.45], fov: 40, node };
      const k = ip(t, [s.a + 0.02, s.a + 0.42], [0, 1], io);
      return { world: "hall", pos: [sd * 0.3 + sd * (1 - k) * 0.6, 1.42, 1.75], tgt: [sd * (1 - k) * 0.8, 0.95, 0.4], fov: 38, node };
    }
    case "egg": {
      const lift = ip(t, [35.7, 36.3], [0, 1], io);
      const node = (<><DiningHall /><Crowd t={t} /><KingSeat t={t} pose={{ lookY: -0.8, headX: 0.3, smile: t > 36.6 ? 1 : 0, brow: t > 36.6 ? -0.2 : 0 }} />
        <group position={[0, TABLE_Y, 0.45]}><Dish kind="egg" /></group>
        <group position={[lift * 0.5, TABLE_Y + 0.03 + lift * 0.6, 0.45]}><Cloche r={0.45} /></group>
        <Toon look={L_SERVANT} position={[1.05, 0, 1.0]} rotationY={-Math.PI / 2 - 0.4} pose={{ lSh: [-1.2 - lift * 0.6, 0, 0.1], lEl: 0.3, lookX: -0.5, lookY: -0.4, headX: 0.2, blink: 0.1 }} />
      </>);
      return { world: "hall", pos: [0.1, 1.2 + lift * 0.15, 2.05], tgt: [0, 1.0 + lift * 0.15, 0.2], fov: 38, node };
    }
    case "watch": {
      // camera surveys the front row of watchers (they don't move — they only watch)
      const a = ip(t, [37.6, 40.4], [-0.15, 0.8], io);
      const node = (<><DiningHall /><Crowd t={t} /><Duchesses t={t} /><KingSeat t={t} pose={{ mouth: chewAt(t), rSh: [-1.4, 0, -0.3], rEl: 1.8 }} rHand={<Dish kind="partridge" />} /></>);
      return { world: "hall", pos: [Math.sin(a) * 0.2, 1.8, 0.2 + Math.cos(a) * 0.2 * 0.85], tgt: [Math.sin(a) * 3.6, 1.35, 0.2 + Math.cos(a) * 3.6 * 0.85], fov: 50, node };
    }
    case "stools": {
      // on "stools" (43.16) camera tilts from the duchesses' faces down to the tiny stools
      const k = ip(t, [42.9, 43.4], [0, 1], io);
      const node = (<><DiningHall /><Crowd t={t} /><Duchesses t={t} /><KingSeat t={t} /></>);
      return { world: "hall", pos: lerp3([0.6, 1.35, 1.0], [0.5, 0.95, 1.05], k), tgt: lerp3([-1.55, 0.9, 1.4], [-1.55, 0.25, 1.4], k), fov: 54, node };
    }
    case "hungry": {
      // servant looks toward the king; on "bite" (45.66) he turns to the pheasant on the side table
      const B0: P3 = [3.2, 0, -6];
      const TURN = 45.62;
      const yaw = (x: number) => ip(x, [TURN, TURN + 0.32], [-0.55, 0.85], eo);
      const f = follow(yaw, t - 44.1 + 44.1 >= 0 ? t : 0, 60);
      const y = yaw(t);
      const lag = f.x - y;
      const reach = ip(t, [TURN + 0.2, TURN + 0.5], [0, 1], io);
      const node = (<><DiningHall /><Crowd t={t} />
        <Toon look={L_SERVANT} position={B0} rotationY={y}
          pose={{ lag, swing: Math.min(1, Math.abs(f.v) * 0.1), lookX: ip(t, [TURN - 0.1, TURN + 0.1], [-0.7, 0.8]), lookY: ip(t, [TURN, TURN + 0.3], [0.1, -0.6]), brow: ip(t, [44.1, TURN, TURN + 0.2], [-0.6, -0.6, 0.5]), blink: blinkAt(t, 2), mouth: t > TURN + 0.5 ? chewAt(t) : 0, rSh: [-0.9 * reach, 0, -0.12], rEl: 0.9 * reach, lSh: [0.05, 0, 0.12], headX: 0.06 * reach }} />
        <group position={[B0[0] + 0.85, 0, B0[2] + 0.75]}>
          <mesh geometry={GEO.box} material={MAT.white} position={[0, 0.45, 0]} scale={[0.9, 0.9, 0.7]} castShadow />
          <group position={[0, 0.91, 0]}><Dish kind="pheasant" /></group>
        </group>
      </>);
      return { world: "hall", pos: [B0[0] - 0.35, 1.45, B0[2] + 3.4 - (t - 44.1) * 0.08], tgt: [B0[0] + 0.25, 1.12, B0[2]], fov: 38, node };
    }
    case "chewrow": {
      // 40 servants along the wall chew air with the king; on "nothing" (47.96) every mouth snaps shut
      const shut = t >= 47.96;
      const m = shut ? 0 : chewAt(t);
      const node = (<><DiningHall /><KingSeat t={t} pose={{ mouth: chewAt(t) }} />
        {Array.from({ length: 40 }, (_, i) => <Toon key={i} look={L_SERVANT} position={[HALL.HW - 0.8, 0, 6.5 - i * 0.9]} rotationY={-Math.PI / 2 + 0.15} pose={{ mouth: m, headX: m * 0.05, lookX: 0.6, blink: shut ? 0.4 : 0.15, brow: shut ? -0.5 : 0 }} />)}
      </>);
      const z = ip(t, [46.7, 49.1], [8.6, 5.2], io);
      return { world: "hall", pos: [3.3, 1.6, z], tgt: [HALL.HW - 0.8, 1.1, z - 7], fov: 42, node };
    }
    case "night": {
      // the crowd leaves at night; camera walks backwards ahead of them
      const zc = 3.2 + (t - 49.1) * 1.2;
      const node = (<><Exterior night={1} t={t} bell={0} shutter={0} />
        {COURTIERS.map((lk, i) => <Toon key={i} look={lk} position={[(i % 3 - 1) * 0.8, 0, zc - 0.6 - Math.floor(i / 3) * 1.2]} pose={{ ...walk(t, i), blink: blinkAt(t, i) + 0.3 }} />)}
      </>);
      return { world: "night", pos: [0.9, 1.75, zc + 4.2], tgt: [0, 1.2, zc - 0.5], fov: 44, node };
    }
    case "back": {
      // same shot as the reveal: the crowd walks back into exactly the same places on "back" (51.2)
      const sh = 1 - ip(t, [50.4, 51.2], [0, 1], io);
      const node = (<><DiningHall /><Crowd t={t} shuffle={sh} /><Duchesses t={t} /><KingSeat t={t} pose={{ mouth: chewAt(t), rSh: [-1.4, 0, -0.3], rEl: 1.8 }} rHand={<Dish kind="partridge" />} /></>);
      return { world: "hall", pos: [1.2, 3.3, 7.4], tgt: [0, 1.0, -0.3], fov: 42, node };
    }
    default: {
      // end: the king notices us watching him too; slow push-in on his look
      const look = ip(t, [52.0, 52.4], [0, 1], io);
      const bite = ip(t, [53.0, 53.25, 53.5], [0, 1, 0], io);
      const node = (<><DiningHall /><Crowd t={t} /><KingSeat t={t} pose={{ lookX: 0.2 - 0.2 * look, lookY: -0.1 + 0.1 * look, headY: 0.15 * look, rSh: [-1.1 - bite * 0.4, 0, -0.3], rEl: 1.3 + bite * 0.5, mouth: t > 53.1 && t < 53.4 ? 1 : t >= 53.4 ? chewAt(t) : 0, brow: 0.4 * look }}
        rHand={<group rotation={[0.3, 0, 0]}><mesh geometry={GEO.cap} material={MAT.roastD} position={[0, 0.05, 0.06]} scale={[0.07, 0.12, 0.07]} /><mesh geometry={GEO.cyl} material={MAT.cream} position={[0, -0.08, 0.06]} scale={[0.015, 0.1, 0.015]} /></group>} /></>);
      const k = ip(t, [51.9, 54.5], [0, 1], io);
      return { world: "hall", pos: lerp3([0.3, 1.55, 2.3], [0.15, 1.5, 1.7], k), tgt: [0, 1.4, -0.6], fov: 38, node };
    }
  }
};

// ---------- captions ----------
const W = (WORDS as any).words as { w: string; s: number; e: number }[];
const useFont = () => {
  const [h] = useState(() => delayRender("font"));
  useMemo(() => { const f = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h)); }, [h]);
};
const Caption: React.FC<{ t: number }> = ({ t }) => {
  let cur: { w: string; s: number; e: number } | null = null;
  for (let i = 0; i < W.length; i++) { const nx = W[i + 1]?.s ?? 1e9; if (t >= W[i].s && t < Math.min(nx, W[i].e + 0.6)) cur = W[i]; }
  if (!cur || t > 51.9) return null;
  const k = ip(t, [cur.s, cur.s + 0.06], [0.9, 1], eo);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1240 }}>
      <div style={{ fontFamily: "CapFont", fontSize: 112, color: "#fff", WebkitTextStroke: "14px #17131c", paintOrder: "stroke fill", transform: `scale(${k})`, letterSpacing: -1, textShadow: "0 6px 0 rgba(0,0,0,0.35)" }}>{cur.w.toLowerCase()}</div>
    </AbsoluteFill>
  );
};

export const Ep5Short: React.FC = () => {
  useFont();
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30;
  const s = shotAt(t);
  const o0 = sceneAt(t, s);
  // continuous slow push-in toward the subject (never a frozen frame); eased so cuts don't start with a jolt
  const dz = 0.05 * (t - s.a) + 0.02 * Math.sin((t - s.a) * 1.3);
  const dir = V(...o0.tgt).sub(V(...o0.pos)); const len = dir.length(); dir.normalize().multiplyScalar(Math.min(dz, len * 0.15));
  const o = { ...o0, pos: [o0.pos[0] + dir.x, o0.pos[1] + dir.y, o0.pos[2] + dir.z] as P3 };
  const sky = o.world === "night" ? "#1b2550" : o.world === "ext" ? "#9fdcff" : "#f3e1c0";
  const endCard = ip(t, [52.7, 53.0], [0, 1], eo);
  const fadeOut = ip(t, [54.1, 54.5], [0, 1]);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0 }} camera={{ fov: 42, near: 0.05, far: 200 }}>
        <color attach="background" args={[sky]} />
        {o.world === "ext" || o.world === "night" ? <fog attach="fog" args={[sky, 40, 120]} /> : null}
        <Cam pos={V(...o.pos)} tgt={V(...o.tgt)} fov={o.fov} />
        {o.world === "hall" || o.world === "gal" ? <HallLights /> : <DayLights night={o.world === "night"} />}
        {o.node}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.35} intensity={0.9} distanceFalloff={0.5} />
          <Vignette eskil={false} offset={0.35} darkness={0.35} />
        </EffectComposer>
      </ThreeCanvas>
      <Caption t={t} />
      {endCard > 0 && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 300 }}>
          <div style={{ fontFamily: "CapFont", fontSize: 96, color: "#ffd23f", WebkitTextStroke: "12px #17131c", paintOrder: "stroke fill", opacity: endCard, transform: `translateY(${(1 - endCard) * 40}px)` }}>FOLLOW FOR MORE</div>
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut }} />
      <Audio src={staticFile("ep5/voice.mp3")} />
      <Audio src={staticFile("ep5/sfx.wav")} volume={0.8} />
      <Audio src={staticFile("ep5/music.wav")} volume={0.22} />
    </AbsoluteFill>
  );
};
