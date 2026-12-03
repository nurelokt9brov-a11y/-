import React from "react";
import * as THREE from "three";
import { interpolate, Easing } from "remotion";
import { Stage } from "./Stage";
import { CameraRig, Bulb, Box, Cyl, useSign, rand, Shaft } from "./kit";
import { Char, Rat, ContactShadow } from "./characters";
import { Office, Street, Sewer, Bathroom, Farm, TailJar, Officer, Clerk, Villager, Villager2, Catcher, Lady } from "./sets";

export type ShotProps = { f: number; dur: number };
const T = (f: number) => f / 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const pop = Easing.out(Easing.back(1.6));
const walk = (t: number, speed = 1) => Math.sin(t * Math.PI * 2 * 1.6 * speed);
const ramp = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });

// Each shot's local frame f starts 4 frames before its cut (dissolve overlap).

// 1 (0.0-5.2s) Hook: officer raises a rat tail.
export const S01: React.FC<ShotProps> = ({ f, dur }) => {
  const lift = ramp(f, 12, 36, pop);
  return (
    <Stage bg="#101626" fog={["#151a28", 7, 16]} exposure={1.05}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.5, 1.85, 5.0], look: [0, 1.55, 0], fov: 42 }, { f: dur, pos: [0.25, 1.72, 3.3], look: [0.15, 1.65, 0], fov: 40 }]} />
      <Office frame={f} jars={8} />
      <Char
        spec={Officer}
        t={T(f)}
        p={[0, 0, -0.35]}
        height={2.25}
        pose={{ eyes: "side", mouth: lift > 0.5 ? "smile" : "flat", armR: [12 + lift * 98, 8 + lift * 52], propR: lift > 0.4 ? "tail" : "none", armL: [10, 8], lookX: 0.7 }}
      />
      <ContactShadow p={[0, 0, -0.35]} r={0.4} />
      <TailJar p={[-0.75, 0.82, 0.55]} h={0.36} />
    </Stage>
  );
};

// 2 (5.2-8.1s) Hanoi 1902: colonial street at dusk, camera cranes down.
export const S02: React.FC<ShotProps> = ({ f, dur }) => (
  <Stage bg="#5b6aa8" fog={["#c79a8a", 18, 60]} exposure={1.0}>
    <CameraRig frame={f} keys={[{ f: 0, pos: [0.6, 4.2, 6.5], look: [0, 1.8, -6], fov: 50 }, { f: dur, pos: [0.2, 2.0, 4.2], look: [0, 1.6, -6], fov: 48 }]} />
    <Street frame={f} />
    {/* sky gradient backdrop */}
    <mesh position={[0, 8, -30]}>
      <planeGeometry args={[60, 24]} />
      <meshBasicMaterial color={new THREE.Color("#f0a37a").multiplyScalar(1.1)} toneMapped={false} />
    </mesh>
    <Char spec={Villager} t={T(f)} p={[-1.2 + T(f) * 0.25, 0, -2.5]} height={1.8} pose={{ legSwing: walk(T(f)), armL: [10 - walk(T(f)) * 20, 10], armR: [10 + walk(T(f)) * 20, 10], eyes: "dot", mouth: "smile" }} />
    <ContactShadow p={[-1.2 + T(f) * 0.25, 0, -2.5]} r={0.3} />
    <Char spec={Villager2} t={T(f) + 1} p={[1.4 - T(f) * 0.2, 0, -5]} height={1.8} flip pose={{ legSwing: walk(T(f) + 0.3), eyes: "dot", mouth: "flat" }} />
    <ContactShadow p={[1.4 - T(f) * 0.2, 0, -5]} r={0.3} />
    <Char spec={Officer} t={T(f)} p={[2.6, 0.12, -8]} height={1.8} pose={{ eyes: "side", mouth: "flat", armR: [20, 30], propR: "clipboard" }} />
  </Stage>
);

// 3 (8.1-11.3s) Shiny new sewers: proud officer on the ledge, camera glides in.
export const S03: React.FC<ShotProps> = ({ f, dur }) => (
  <Stage bg="#0b0f14" fog={["#0d1216", 9, 30]} exposure={1.15} bloom={1.0}>
    <CameraRig frame={f} keys={[{ f: 0, pos: [0.0, 1.3, 4.5], look: [0, 1.2, -6], fov: 55 }, { f: dur, pos: [0.0, 1.2, 1.9], look: [0.4, 1.1, -6], fov: 52 }]} roll={interpolate(f, [0, dur], [0.03, -0.01])} />
    <Sewer frame={f} />
    <Char spec={Officer} t={T(f)} p={[0.95, 0.5, -2.6]} height={1.8} pose={{ eyes: "happy", mouth: "grin", armR: [150, -10], armL: [20, 40], propL: "clipboard" }} />
    <ContactShadow p={[0.95, 0.5, -2.6]} r={0.3} />
  </Stage>
);

// 4 (11.3-14.0s) Rat highway: rats stream along the ledges toward the camera.
export const S04: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#07090c" fog={["#0b0e12", 8, 26]} exposure={1.2} bloom={1.0}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.9, 0.85, 2.6], look: [-0.6, 0.6, -6], fov: 50 }, { f: dur, pos: [-0.5, 0.75, 1.4], look: [-0.9, 0.6, -6], fov: 46 }]} roll={0.04} />
      <Sewer frame={f} />
      {Array.from({ length: 18 }).map((_, i) => {
        const side = i % 2 ? 1 : -1;
        const speed = 3.2 + rand(i) * 1.6;
        const z0 = -14 - rand(i * 7) * 10;
        const z = z0 + ((t * speed + rand(i * 3) * 10) % 18);
        return <Rat key={i} p={[side > 0 ? -0.95 - rand(i * 5) * 0.5 : -0.3 + rand(i * 5) * 0.5, side > 0 ? 0.5 : 0.08, z]} t={t * 6 + i} size={0.6} flip={false} />;
      })}
    </Stage>
  );
};

// 5 (14.0-17.5s) A rat pops out of a fancy toilet; the lady screams.
export const S05: React.FC<ShotProps> = ({ f, dur }) => {
  const lid = ramp(f, 34, 42, pop);
  const ratUp = ramp(f, 38, 50, pop);
  const scared = f > 46;
  return (
    <Stage bg="#2a2420" fog={["#2a2420", 6, 14]} exposure={1.1}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [1.6, 1.4, 3.2], look: [0.1, 0.8, -1], fov: 44 }, { f: 40, pos: [1.2, 1.2, 2.4], look: [0.2, 0.7, -1.1], fov: 42 }, { f: dur, pos: [1.5, 1.35, 2.9], look: [0.1, 0.9, -1], fov: 44 }]} />
      <Bathroom frame={f} lid={lid} />
      <Rat p={[0.3, 0.32 + ratUp * 0.42, -1.05]} t={T(f) * 4} size={0.5} running={false} face={-0.3} />
      <Char
        spec={Lady}
        t={T(f)}
        p={[0.95 + (scared ? ramp(f, 46, 70) * 0.25 : 0), 0, -0.75]}
        height={1.85}
        flip
        pose={scared ? { eyes: "shock", mouth: "open", armL: [150, 10], armR: [150, 10], sweat: true, squash: 1 + Math.sin(f) * 0.02 } : { eyes: "happy", mouth: "smile", armR: [60, 80] }}
      />
      <ContactShadow p={[0.95, 0, -0.75]} r={0.32} />
    </Stage>
  );
};

// 6 (17.5-23.2s) Rat catchers with lanterns, chalkboard "20,000 A DAY".
export const S06: React.FC<ShotProps> = ({ f, dur }) => {
  const board = useSign(["20,000", "A DAY"], { bg: "#1f2a24", fg: "#f1f1e6", border: "#6b4a2a", w: 512, h: 320 });
  const tired = f > 140;
  const t = T(f);
  return (
    <Stage bg="#07090c" fog={["#0c0f12", 8, 24]} exposure={1.25} bloom={1.1}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.5, 4.6], look: [0, 1.1, -2], fov: 48 }, { f: dur, pos: [0.1, 1.35, 3.0], look: [0, 1.15, -2], fov: 44 }]} />
      <Sewer frame={f} lit="lantern" />
      <mesh position={[-0.15, 2.45, -3.8]} rotation={[0, 0, 0]}>
        <planeGeometry args={[1.5, 0.95]} />
        <meshStandardMaterial map={board} roughness={0.9} />
      </mesh>
      <Char spec={Catcher} t={t} p={[-0.75, 0.5, -1.6]} height={1.8} pose={{ eyes: tired ? "squint" : "angry", mouth: tired ? "frown" : "flat", armR: [140, 20], propR: "net", armL: [30, 40], propL: "lantern", sweat: tired }} />
      <Bulb p={[-0.4, 1.35, -1.55]} color="#ffb35c" intensity={6} distance={6} size={0.05} />
      <Char spec={{ ...Catcher, outfit: "#55606b" }} t={t + 2} p={[0.75, 0.5, -2.2]} height={1.8} flip pose={{ eyes: tired ? "squint" : "dot", mouth: "flat", armR: [40 + Math.sin(t * 8) * 30, 40], propR: "net", sweat: tired }} />
      <Char spec={{ ...Catcher, outfit: "#7a4a3a" }} t={t + 4} p={[0.05, 0.08, -4.6]} height={1.8} pose={{ eyes: "dot", mouth: "open", armL: [150, 0], armR: [150, 0] }} />
      {Array.from({ length: 10 }).map((_, i) => (
        <Rat key={i} p={[-0.55 + (i % 5) * 0.22 + rand(i) * 0.05, 0.08 + Math.floor(i / 5) * 0.1, -0.6 - Math.floor(i / 5) * 0.15]} t={i} size={0.4} running={false} flip={i % 2 === 0} />
      ))}
      {Array.from({ length: 6 }).map((_, i) => {
        const z = -10 + ((t * 3 + i * 3) % 10);
        return <Rat key={`r${i}`} p={[0.95 + rand(i) * 0.3, 0.5, z]} t={t * 6 + i} size={0.45} />;
      })}
    </Stage>
  );
};

// 7 (23.2-28.3s) The brilliant idea: lightbulb above the head, then the poster.
export const S07: React.FC<ShotProps> = ({ f, dur }) => {
  const idea = ramp(f, 30, 38, pop);
  const flash = interpolate(f, [30, 33, 44], [0, 1, 0], clamp);
  return (
    <Stage bg="#cfe0f2" fog={["#d9c6a8", 8, 18]} exposure={1.0 + flash * 0.6} bloom={1.0 + flash}>
      <CameraRig
        frame={f}
        keys={[
          { f: 0, pos: [0.3, 1.7, 3.6], look: [0, 1.6, -0.5], fov: 42 },
          { f: 60, pos: [0.2, 1.75, 3.0], look: [0, 1.75, -0.5], fov: 40 },
          { f: 92, pos: [1.6, 2.1, 0.6], look: [3.2, 2.3, -2.9], fov: 42 },
          { f: dur, pos: [2.2, 2.2, -0.6], look: [3.2, 2.3, -2.9], fov: 40 },
        ]}
      />
      <Office frame={f} night={false} jars={4} />
      <Char
        spec={Officer}
        t={T(f)}
        p={[0, 0, -0.35]}
        height={2.25}
        pose={idea > 0.5 ? { eyes: "shock", mouth: "grin", armR: [160, -20], armL: [20, 30] } : { eyes: "squint", mouth: "flat", armR: [120, 120], armL: [12, 10] }}
      />
      {idea > 0.01 && (
        <group position={[0, 2.75 + idea * 0.1, -0.3]} scale={idea}>
          <Bulb p={[0, 0, 0]} color="#fff1b0" intensity={6 + flash * 20} distance={8} size={0.16} glow={4 + flash * 6} />
          <Cyl p={[0, -0.2, 0]} r={0.07} h={0.12} color="#9a9aa0" metal={0.8} rough={0.3} />
        </group>
      )}
    </Stage>
  );
};

// 8 (28.3-33.9s) Counter: "TAILS ONLY". A villager hands a tail to the clerk.
export const S08: React.FC<ShotProps> = ({ f, dur }) => {
  const sign = useSign(["TAILS", "ONLY"], { bg: "#efe2c2", fg: "#7a1d25", border: "#7a1d25", w: 512, h: 320 });
  const wood = "#5a3820";
  const t = T(f);
  const reach = ramp(f, 40, 70);
  return (
    <Stage bg="#d8c7a6" fog={["#d8c7a6", 9, 20]} exposure={1.0}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [1.2, 1.7, 5.0], look: [0.1, 1.35, 0], fov: 44 }, { f: dur, pos: [0.6, 1.6, 3.9], look: [-0.2, 1.35, 0], fov: 42 }]} />
      <Office frame={f} night={false} jars={8} windowLight={false} />
      {/* counter */}
      <Box p={[-0.6, 0.6, 0.5]} s={[1.6, 1.2, 0.5]} color={wood} />
      <Box p={[-0.6, 1.22, 0.5]} s={[1.8, 0.06, 0.7]} color="#6b4428" rough={0.5} />
      <mesh position={[-0.6, 2.55, 0.1]}>
        <planeGeometry args={[1.2, 0.75]} />
        <meshStandardMaterial map={sign} roughness={0.9} />
      </mesh>
      <Char spec={Clerk} t={t} p={[-0.7, 0, -0.05]} height={2.1} pose={{ eyes: "squint", mouth: "frown", armL: [150, 30], armR: [40 + reach * 40, 60], propR: reach > 0.8 ? "stamp" : "none" }} />
      <Char spec={Villager} t={t} p={[0.15 + (1 - reach) * 0.5, 0, 1.0]} height={1.85} flip pose={{ eyes: "happy", mouth: "grin", armR: [60 + reach * 30, 20], propR: "tail", legSwing: reach < 1 ? walk(t) * 0.6 : 0 }} />
      <ContactShadow p={[0.15 + (1 - reach) * 0.5, 0, 1.0]} r={0.3} />
      {[0, 1, 2, 3].map((i) => (
        <group key={i}>
          <Char spec={i % 2 ? Villager2 : { ...Villager, outfit: "#6b6aa0" }} t={t + i} p={[0.75 + i * 0.5, 0, 0.35 - i * 0.65]} height={1.8} flip pose={{ eyes: "dot", mouth: "smile", armR: [40, 30], propR: "tail" }} />
          <ContactShadow p={[0.75 + i * 0.5, 0, 0.35 - i * 0.65]} r={0.3} />
        </group>
      ))}
    </Stage>
  );
};

// 9 (33.9-36.1s) Tails pour in by the thousands: a basket overflowing.
export const S09: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#2a1e16" fog={["#2a1e16", 5, 12]} exposure={1.1}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.0, 2.6, 2.4], look: [0, 0.6, 0], fov: 46 }, { f: dur, pos: [0.0, 2.1, 1.6], look: [0, 0.6, 0], fov: 44 }]} roll={0.05} />
      <hemisphereLight args={["#ffe2b0", "#3a2a1a", 0.7]} />
      <Bulb p={[0.8, 2.4, 0.6]} color="#ffb35c" intensity={10} distance={8} size={0.06} shadow />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[10, 10]} />
        <meshStandardMaterial color="#6b4a2e" roughness={0.9} />
      </mesh>
      {/* big basket */}
      <mesh position={[0, 0.35, 0]} castShadow receiveShadow>
        <cylinderGeometry args={[0.75, 0.6, 0.7, 32, 1, true]} />
        <meshStandardMaterial color="#b08a4a" roughness={1} side={THREE.DoubleSide} />
      </mesh>
      <Cyl p={[0, 0.55, 0]} r={0.72} h={0.04} color="#d98d93" />
      {/* resting pile */}
      {Array.from({ length: 70 }).map((_, i) => {
        const a = rand(i) * Math.PI * 2, r = Math.sqrt(rand(i * 3)) * (i < 45 ? 0.7 : 1.3);
        const y = i < 45 ? 0.58 + rand(i * 9) * 0.25 : 0.03;
        return (
          <mesh key={i} position={[Math.cos(a) * r, y, Math.sin(a) * r]} rotation={[rand(i * 2) * 3, rand(i * 4) * 3, rand(i * 5) * 3]} castShadow>
            <torusGeometry args={[0.07 + rand(i) * 0.04, 0.012, 6, 14, Math.PI * (1 + rand(i * 6))]} />
            <meshStandardMaterial color={i % 3 ? "#d98d93" : "#c47a80"} roughness={0.8} />
          </mesh>
        );
      })}
      {/* falling tails */}
      {Array.from({ length: 26 }).map((_, i) => {
        const period = 1.1 + rand(i) * 0.6;
        const ph = (t + rand(i * 7) * period) % period;
        const y = 3 - ph * ph * 3.2;
        return (
          <mesh key={`f${i}`} position={[(rand(i * 3) - 0.5) * 1.2, Math.max(0.6, y), (rand(i * 5) - 0.5) * 1.0]} rotation={[t * 4 + i, t * 3, i]} castShadow>
            <torusGeometry args={[0.09, 0.013, 6, 14, Math.PI * 1.4]} />
            <meshStandardMaterial color="#d98d93" roughness={0.8} />
          </mesh>
        );
      })}
    </Stage>
  );
};

// 10 (36.1-39.2s) The officer notices something strange: slow push-in on his face.
export const S10: React.FC<ShotProps> = ({ f, dur }) => {
  const notice = f > 60;
  return (
    <Stage bg="#cfe0f2" fog={["#d9c6a8", 8, 18]} exposure={1.0}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.6, 2.0, 2.6], look: [0, 1.95, -0.3], fov: 40 }, { f: dur, pos: [-0.25, 2.05, 1.2], look: [0, 2.0, -0.3], fov: 36 }]} />
      <Office frame={f} night={false} jars={8} />
      <Char spec={Officer} t={T(f)} p={[0, 0, -0.35]} height={2.25} pose={notice ? { eyes: "shock", mouth: "o", lookX: -1, armR: [20, 40], headTilt: -4 } : { eyes: "side", mouth: "flat", lookX: -1, armR: [100, 110] }} />
    </Stage>
  );
};

// 11 (39.2-42.1s) Rats with no tails run down the street (low camera, quick).
export const S11: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <Stage bg="#7d8ac2" fog={["#c49a8a", 8, 30]} exposure={1.0}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [-0.8, 0.35, 2.6], look: [0.3, 0.4, -3], fov: 52 }, { f: dur, pos: [-0.2, 0.32, 1.6], look: [0.8, 0.45, -3], fov: 48 }]} roll={-0.05} />
      <Street frame={f} />
      {Array.from({ length: 12 }).map((_, i) => {
        const speed = 2.6 + rand(i) * 1.2;
        const x = -3 + ((t * speed + rand(i * 7) * 6) % 6.5);
        return <Rat key={i} p={[x, 0, -0.2 - rand(i * 3) * 2.0]} t={t * 6 + i} tail={false} size={0.75} />;
      })}
      <Char spec={Officer} t={t} p={[1.6, 0.12, -5]} height={1.8} flip pose={{ eyes: "shock", mouth: "open", armR: [100, 0] }} />
    </Stage>
  );
};

// 12 (42.1-48.1s) A villager snips the tail and lets the rat go. Night, lantern.
export const S12: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const snip = 63, release = 99;
  const cut = f > snip;
  const tailFall = ramp(f, snip, snip + 18, Easing.in(Easing.quad));
  const run = ramp(f, release, release + 40, Easing.in(Easing.quad));
  return (
    <Stage bg="#0d1424" fog={["#101a2c", 5, 18]} exposure={1.1} bloom={1.1}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.5, 3.4], look: [0, 1.2, 0], fov: 42 }, { f: snip, pos: [0.35, 1.35, 2.4], look: [0.25, 1.15, 0], fov: 40 }, { f: dur, pos: [0.8, 1.1, 3.4], look: [0.4, 0.7, 0], fov: 44 }]} />
      <Farm frame={f} cages={false} />
      <hemisphereLight args={["#344a7a", "#120c08", 0.5]} />
      <Bulb p={[-1.2, 2.0, 0.4]} color="#ffb35c" intensity={8} distance={7} size={0.07} shadow />
      <Char
        spec={Villager}
        t={t}
        p={[0, 0, 0]}
        height={2.0}
        pose={{
          eyes: cut ? "happy" : "side",
          mouth: cut ? "grin" : "flat",
          armL: run > 0 ? [30, 20] : [70, 40],
          armR: [80, 60],
          propR: "scissors",
          lookX: 0.5,
        }}
      />
      <ContactShadow p={[0, 0, 0]} r={0.35} />
      {/* rat held in the left hand, then released and runs away */}
      {run === 0 ? (
        <Rat p={[-0.55, 0.95, 0.05]} t={t * 3} tail={!cut} size={0.5} running={false} flip />
      ) : (
        <Rat p={[-0.55 - run * 3.5, 0.95 * (1 - Math.min(1, run * 4)), 0.3]} t={t * 8} tail={false} size={0.5} flip />
      )}
      {cut && (
        <mesh position={[-0.85, Math.max(0.05, 0.9 - tailFall * 0.85), 0.1]} rotation={[0, 0, tailFall * 3]}>
          <torusGeometry args={[0.09, 0.013, 6, 14, Math.PI * 1.4]} />
          <meshStandardMaterial color="#d98d93" />
        </mesh>
      )}
      {/* "so they could make more rats": little rats appear */}
      {f > 128 &&
        Array.from({ length: 7 }).map((_, i) => {
          const s = ramp(f, 128 + i * 4, 140 + i * 4, pop);
          return <Rat key={i} p={[-1.6 + i * 0.45, 0, 0.9 + rand(i) * 0.4]} t={t * 4 + i} size={0.3 * s} running={false} flip={i % 2 === 0} />;
        })}
    </Stage>
  );
};

// 13 (48.1-52.8s) Outside the city: the inspector walks in, then the reveal: rat farms.
export const S13: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const reveal = 102;
  const walkIn = ramp(f, 0, 80);
  const shocked = f > reveal - 6;
  return (
    <Stage bg="#e4a98a" fog={["#e0a487", 25, 90]} exposure={1.0}>
      <CameraRig
        frame={f}
        keys={[
          { f: 0, pos: [-2.6, 1.4, 5.2], look: [-1.2, 1.0, 0], fov: 46 },
          { f: reveal - 10, pos: [-2.2, 1.35, 4.2], look: [-1.0, 1.0, 0], fov: 44 },
          { f: dur, pos: [0.2, 4.2, 7.0], look: [-0.6, 0.4, -0.8], fov: 50 },
        ]}
      />
      <Farm frame={f} />
      <Char spec={Officer} t={t} p={[-3.6 + walkIn * 1.4, 0, 1.6]} height={1.9} pose={shocked ? { eyes: "shock", mouth: "open", armL: [150, 10], armR: [150, 10], sweat: true } : { legSwing: walkIn < 1 ? walk(t) : 0, eyes: "side", mouth: "flat", armR: [20, 30], propR: "clipboard" }} />
      <ContactShadow p={[-3.6 + walkIn * 1.4, 0, 1.6]} r={0.3} />
      {Array.from({ length: 8 }).flatMap((_, c) =>
        Array.from({ length: 3 }).map((__, k) => {
          const x = -2.6 + (c % 4) * 1.25 + (k - 1) * 0.28;
          const z = -0.45 - Math.floor(c / 4) * 1.3 + (k % 2) * 0.12;
          return <Rat key={`${c}-${k}`} p={[x, 0.06, z]} t={t * 3 + c * 3 + k} size={0.32} running={false} flip={(c + k) % 2 === 0} />;
        }),
      )}
      <Char spec={Villager2} t={t} p={[0.9, 0, -2.6]} height={1.85} flip pose={{ eyes: "happy", mouth: "grin", armR: [70, 30], propR: "rat" }} />
      <ContactShadow p={[0.9, 0, -2.6]} r={0.3} />
    </Stage>
  );
};

// 14 (52.8-57.7s) Ending: the officer slumps among jars of tails, camera pulls out.
export const S14: React.FC<ShotProps> = ({ f, dur }) => (
  <Stage bg="#101626" fog={["#151a28", 6, 15]} exposure={1.05}>
    <CameraRig frame={f} keys={[{ f: 0, pos: [0.1, 1.6, 2.2], look: [0, 1.4, 0], fov: 40 }, { f: dur, pos: [0.4, 2.4, 5.6], look: [0, 1.2, 0], fov: 44 }]} />
    <Office frame={f} jars={8} />
    <Char spec={Officer} t={T(f)} p={[0, 0, -0.35]} height={2.25} pose={{ eyes: "squint", mouth: "frown", armL: [150, 60], armR: [150, 60], sweat: true, headTilt: 6 }} />
    {Array.from({ length: 5 }).map((_, i) => (
      <TailJar key={i} p={[-1.0 + i * 0.5, 0.82, 0.35 + (i % 2) * 0.25]} h={0.34 + rand(i) * 0.1} />
    ))}
    {Array.from({ length: 5 }).map((_, i) => (
      <Rat key={i} p={[-1.4 + i * 0.7, 0, 1.4 + rand(i) * 0.5]} t={T(f) * 6 + i} tail={false} size={0.4} flip={i % 2 === 0} />
    ))}
  </Stage>
);
