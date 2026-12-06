import React from "react";
import { AbsoluteFill, interpolate, Easing, spring } from "remotion";
import * as THREE from "three";
import { Stage } from "../rat/Stage";
import { CameraRig } from "../rat/kit";
import { Char, ContactShadow, type CharSpec, type Pose } from "../rat/characters";
import { Model } from "../ghost/assets";
import { Desert, Pyramid, Giza, Block, Sledge, Rope, House, Bread, Table, Ramp, Nile, NileBoat, Stars, handPos, RopeLine, useOchre, Worker, Worker2, Worker3, Archaeologist, Pharaoh, Scribe } from "./sets";

export type ShotProps = { f: number; dur: number };
const T = (f: number) => f / 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const pop = Easing.out(Easing.back(1.6));
const ramp = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const walk = (t: number, speed = 1) => Math.sin(t * Math.PI * 2 * 1.5 * speed);

const DAY = { bg: "#bcd3ea", exposure: 0.78, bloomThreshold: 1.5, bloom: 0.55, fog: ["#e0cfae", 40, 1100] as [string, number, number] };
const SUNSET = { bg: "#e8a070", exposure: 0.9, bloomThreshold: 1.1, bloom: 0.9, fog: ["#e0a878", 90, 1100] as [string, number, number] };

const P: React.FC<{ spec: CharSpec; pose: Pose; t: number; p: [number, number, number]; h?: number; flip?: boolean; light?: number; face?: number }> = ({ spec, pose, t, p, h = 1.8, flip, light = 0.05, face }) => (
  <>
    <Char spec={spec} pose={pose} t={t} p={p} height={h} flip={flip} light={light} face={face} />
    <ContactShadow p={[p[0], 0, p[2]]} r={0.26 * (h / 1.8)} opacity={0.35} />
  </>
);

const font = "MontserratLocal, sans-serif";
const OUT = Array.from({ length: 16 }, (_, i) => {
  const a = (i / 16) * Math.PI * 2;
  return `${(Math.cos(a) * 5).toFixed(1)}px ${(Math.sin(a) * 5).toFixed(1)}px 0 #16121c`;
}).join(", ");

// Big gold numeral for each secret
export const Badge: React.FC<{ n: number; f: number }> = ({ n, f }) => {
  const s = spring({ frame: f - 2, fps: 30, config: { damping: 11, stiffness: 180 } });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: 150,
          left: "50%",
          width: 210,
          height: 210,
          marginLeft: -105,
          borderRadius: 105,
          background: "radial-gradient(circle at 35% 30%, #ffe9a6, #e0a92e 55%, #9a6a12)",
          border: "9px solid #16121c",
          boxShadow: "0 14px 30px rgba(0,0,0,0.45)",
          transform: `scale(${s}) rotate(${(1 - s) * -30}deg)`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: font,
          fontWeight: 900,
          fontSize: 130,
          color: "#fff",
          textShadow: OUT,
        }}
      >
        {n}
      </div>
    </AbsoluteFill>
  );
};

// Floating label (heights, counts)
export const Label: React.FC<{ text: string; f: number; at: number; top?: number; size?: number; color?: string }> = ({ text, f, at, top = 330, size = 110, color = "#ffd66b" }) => {
  const s = spring({ frame: f - at, fps: 30, config: { damping: 12, stiffness: 200 } });
  if (f < at) return null;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top, width: "100%", textAlign: "center", fontFamily: font, fontWeight: 900, fontSize: size, color, textShadow: OUT, transform: `scale(${0.6 + 0.4 * s})`, opacity: s }}>
        {text}
      </div>
    </AbsoluteFill>
  );
};

// 1 (0-5.3s) Hook: cutaway Great Pyramid at sunset, chambers glowing, the hidden room pulses.
export const P01: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const pulse = 0.6 + 0.4 * Math.sin(t * 5);
  const v = ramp(f, 40, 70) * pulse + ramp(f, 40, 70) * 0.4;
  return (
    <Stage {...SUNSET}>
      <CameraRig
        frame={f}
        keys={[
          { f: 0, pos: [46, 6, 130], look: [0, 17, -20], fov: 40 },
          { f: dur, pos: [24, 14, 62], look: [-3, 19, -20], fov: 38 },
        ]}
      />
      <Desert frame={f} light="sunset" rocks={false} />
      <Pyramid p={[0, 0, -20]} scale={0.3} cut glow={0.9 + 0.2 * Math.sin(t * 3)} voidGlow={v} />
      <Giza z={-900} x={-300} scale={0.5} />
    </Stage>
  );
};

// 2 (5.3-8.0s) "Here are 10 secrets": the archaeologist presents the Giza plateau.
export const P02: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const wave = ramp(f, 6, 18, pop);
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.6, 1.4, 6.2], look: [0.4, 2.6, -10], fov: 46 }, { f: dur, pos: [0.2, 1.3, 5.2], look: [0.2, 3.0, -10], fov: 44 }]} />
        <Desert frame={f} />
        <Giza z={-650} x={90} scale={0.5} rot={0} />
        <P spec={Archaeologist} t={t} p={[-0.1, 0, 1.6]} pose={{ eyes: "happy", mouth: "grin", armR: [90 + wave * 50, 20], armL: [20, 10], propL: "brush" }} />
      </Stage>
      <Label text="10 SECRETS" f={f} at={14} top={300} size={120} />
    </>
  );
};

// 3 (8.0-14.3s) #1 It used to shine: the cased pyramid gleams white in the sun.
export const P03: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const cased = 0.05 + ramp(f, 0, 70) * 0.95;
  return (
    <>
      <Stage {...DAY} bloomThreshold={1.05} bloom={0.9}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [-8, 1.6, 14], look: [0, 22, -240], fov: 48 }, { f: dur, pos: [-4, 2.0, 6], look: [0, 26, -240], fov: 44 }]} />
        <Desert frame={f} />
        <Pyramid p={[0, 0, -240]} scale={0.5} casing={cased} shine={0.9} rot={0.55} />
        <Giza z={-560} x={-180} scale={0.5} casing={cased} shine={0.6} khufu={false} />
        <Block p={[3.5, 0, -2]} s={[1.5, 0.9, 1.1]} r={0.4} />
        <Sledge p={[3.5, 0, -2]} r={0.4} />
        <P spec={Worker} t={t} p={[1.6, 0, 1.2]} pose={{ eyes: "shock", mouth: "o", armR: [150, 10], armL: [20, 10], lookX: 0.3 }} />
        <P spec={Worker2} t={t + 1} p={[2.5, 0, 0.4]} pose={{ eyes: "squint", mouth: "smile", armR: [160, 30], armL: [160, 30], headTilt: -6 }} />
      </Stage>
      <Badge n={1} f={f} />
    </>
  );
};

// 4 (14.3-19.4s) #2 Tallest building on Earth for ~4,000 years: crane up from a worker to the apex.
export const P04: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <>
      <Stage {...DAY}>
        <CameraRig
          frame={f}
          keys={[
            { f: 0, pos: [2.0, 1.2, 8], look: [0, 1.6, 0], fov: 46 },
            { f: 50, pos: [3.5, 3, 12], look: [0, 22, -150], fov: 50 },
            { f: dur, pos: [8, 26, 60], look: [0, 50, -150], fov: 50 },
          ]}
        />
        <Desert frame={f} />
        <Pyramid p={[0, 0, -150]} scale={0.5} casing={1} shine={0.7} rot={0.5} />
        <Giza z={-470} x={-150} scale={0.5} casing={1} shine={0.5} khufu={false} />
        <P spec={Worker3} t={t} p={[0, 0, 0]} pose={{ eyes: "shock", mouth: "open", armR: [30, 10], armL: [30, 10], headTilt: 10, lookX: 0 }} />
      </Stage>
      <Badge n={2} f={f} />
      <Label text="146 m" f={f} at={60} top={360} />
      <Label text="≈ 3,800 YEARS" f={f} at={88} top={480} size={80} color="#ffffff" />
    </>
  );
};

// 5 (19.4-22.0s) #3 Not slaves: a crew hauls a block on a sledge towards the camera, all holding one rope.
const PULL_L: [number, number] = [38, 18];
const PULL_R: [number, number] = [38, 18];
export const P05: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const k = interpolate(f, [0, dur], [0, 1.4]);
  // the haul runs diagonally from back-left to front-right
  const at = (u: number, side = 0): [number, number, number] => [-2.2 + u * 0.62 + side * 0.25, 0, -4.5 + u * 0.78 - side * 0.2];
  const crew: [CharSpec, number, number][] = [
    [Worker, 2.3, 0.2],
    [Worker2, 3.3, -0.2],
    [Worker3, 4.3, 0.2],
    [Worker, 5.3, -0.2],
  ];
  const s0 = at(k);
  const nose = at(k + 1.25);
  const pts: [number, number, number][] = [[nose[0], 0.35, nose[2]]];
  const bodies = crew.map(([spec, u, side], i) => {
    const q = at(k + u, side);
    const bob = Math.abs(walk(t + i * 0.3, 0.7)) * 0.03;
    const pp: [number, number, number] = [q[0], bob, q[2]];
    pts.push(handPos(pp, 1.8, PULL_L, -1), handPos(pp, 1.8, PULL_R, 1));
    return { spec, pp, i };
  });
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.2, 1.6, 7.5], look: [-0.4, 1.0, -1.5], fov: 46 }, { f: dur, pos: [0.5, 1.6, 7.0], look: [0.0, 1.0, -1.0], fov: 44 }]} />
        <Desert frame={f} />
        <Giza z={-600} x={-60} scale={0.5} casing={0.4} />
        <group position={s0} rotation={[0, -Math.atan2(0.78, 0.62), 0]}>
          <Sledge p={[0, 0, 0]} />
          <Block p={[0, 0.23, 0]} s={[1.7, 1.1, 1.2]} />
        </group>
        {bodies.map(({ spec, pp, i }) => (
          <P key={i} spec={spec} t={t + i} p={pp} pose={{ armL: PULL_L, armR: PULL_R, legSwing: walk(t + i * 0.3, 0.7), eyes: "happy", mouth: i % 2 ? "grin" : "smile", headTilt: 6 }} />
        ))}
        <RopeLine pts={pts} />
        <Model id="jug_01" p={[2.2, 0, 1.6]} s={2.4} />
        <Model id="wicker_basket_01" p={[-2.4, 0, 0.6]} s={1.2} />
      </Stage>
      <Badge n={3} f={f} />
      <Label text="NOT SLAVES" f={f} at={20} top={360} size={100} color="#ffffff" />
    </>
  );
};

// 6 (22.0-26.6s) Paid in bread and beer: the workers' village, a table full of food.
export const P06: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const cheer = ramp(f, 30, 42, pop);
  return (
    <Stage {...DAY}>
      <CameraRig frame={f} keys={[{ f: 0, pos: [0.4, 1.7, 10.5], look: [0, 1.4, -1.5], fov: 46 }, { f: dur, pos: [-0.3, 1.6, 9.2], look: [0, 1.3, -1.5], fov: 44 }]} />
      <Desert frame={f} rocks={false} />
      <Giza z={-620} x={60} scale={0.5} casing={1} shine={0.5} rot={0.1} />
      <House p={[-5.2, 0, -6.5]} r={0.25} />
      <House p={[0.4, 0, -8]} s={[3.6, 2.4, 2.6]} />
      <House p={[5.6, 0, -6.8]} r={-0.3} s={[3, 2.1, 2.4]} />
      <Model id="stone_fire_pit" p={[3.4, 0, -3.2]} s={1} />
      <Table p={[0, 0, -1.2]} w={2.2} />
      <Bread p={[-0.5, 0.79, -1.3]} n={6} />
      <Model id="ceramic_vase_01" p={[0.45, 0.79, -1.25]} s={1.6} />
      <Model id="jug_01" p={[0.85, 0.79, -1.1]} s={1.6} />
      <Model id="wicker_basket_01" p={[-2.6, 0, -0.6]} s={1.2} />
      <P spec={Worker3} t={t + 2} p={[-0.2, 0, -1.9]} pose={{ eyes: "happy", mouth: "smile", armR: [60, 40], armL: [60, 40] }} />
      <P spec={Worker} t={t} p={[-1.3, 0, 0.1]} pose={{ eyes: "happy", mouth: "grin", armR: [120 + cheer * 40, 20], armL: [30, 20], propR: "bread" }} />
      <P spec={Worker2} t={t + 1} p={[1.35, 0, 0.15]} flip pose={{ eyes: "happy", mouth: "open", armR: [110 + cheer * 50, 30], armL: [20, 10], propR: "jar" }} />
    </Stage>
  );
};

// 7 (26.6-31.6s) #4 Graffiti: a worker paints "FRIENDS OF KHUFU" in red ochre on a block.
export const P07: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const mark = useOchre(["FRIENDS", "OF KHUFU"]);
  const proud = f > 90;
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.5, 9.8], look: [0, 1.1, 0], fov: 44 }, { f: dur, pos: [0.1, 1.4, 8.4], look: [0, 1.05, 0], fov: 42 }]} />
        <Desert frame={f} />
        <Giza z={-640} x={-120} scale={0.5} casing={0.5} />
        <Block p={[0, 0, 0]} s={[2.6, 1.6, 1.4]} mark={mark} />
        <Block p={[3.2, 0, -2.4]} s={[1.6, 1.0, 1.2]} r={0.3} />
        <Block p={[-3.4, 0, -2.2]} s={[1.6, 1.0, 1.2]} r={-0.2} />
        <P spec={Worker} t={t} p={[1.6, 0, 1.0]} flip={!proud} pose={proud ? { eyes: "happy", mouth: "grin", armR: [170, 10], armL: [20, 10], propR: "brush" } : { eyes: "squint", mouth: "smile", armR: [95, -20], armL: [20, 10], propR: "brush" }} />
        <P spec={Worker2} t={t + 1} p={[-1.65, 0, 1.0]} pose={{ eyes: f > 70 ? "happy" : "dot", mouth: f > 70 ? "grin" : "smile", armR: [40, 20], armL: [40, 20] }} />
      </Stage>
      <Badge n={4} f={f} />
    </>
  );
};

// 8 (31.6-36s) #5 2.3 million blocks: crane up over the half-built pyramid and its ramp.
export const P08: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const n = Math.round(interpolate(f, [10, dur - 20], [0, 2300000], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const blocks: [number, number, number][] = [];
  for (let i = 0; i < 21; i++) blocks.push([-6 + (i % 7) * 2, 0, -3 - Math.floor(i / 7) * 1.8]);
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [1, 3.2, 10], look: [0, 1.2, -3], fov: 46 }, { f: dur, pos: [70, 70, 110], look: [0, 18, -70], fov: 46 }]} />
        <Desert frame={f} sunSize={24} />
        <Pyramid p={[0, 0, -70]} scale={0.5} built={0.55} />
        <Ramp from={[0, 0, 26]} to={[0, 40.5, -44]} w={10} />
        {blocks.map((b, i) => (
          <Block key={i} p={b} r={(i % 3) * 0.05} s={[1.5, 0.95, 1.1]} />
        ))}
        {[0, 1, 2, 3, 4].map((i) => (
          <P key={i} spec={[Worker, Worker2, Worker3][i % 3]} t={t + i} p={[-4.2 + i * 2.1, 0, -0.6 + (i % 2) * 0.8]} pose={{ armL: [14, 12], armR: [14, 12], legSwing: walk(t + i * 0.4) * 0.6, eyes: "dot", mouth: "smile" }} />
        ))}
      </Stage>
      <Badge n={5} f={f} />
      <Label text={n.toLocaleString("en-US")} f={f} at={8} top={360} size={120} />
    </>
  );
};


const NIGHT = { bg: "#0b1020", exposure: 1.0, bloomThreshold: 0.9, bloom: 1.0 };

// 9 #6 Granite: an 80-ton red granite beam on a big sledge, a long line of haulers.
export const P09: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const x = interpolate(f, [0, dur], [-0.6, 0.6]);
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [-1.2, 1.3, 13], look: [0.6, 1.5, 0], fov: 48 }, { f: dur, pos: [-0.4, 1.4, 11.5], look: [0.8, 1.5, 0], fov: 46 }]} />
        <Desert frame={f} />
        <Giza z={-650} x={-80} scale={0.5} casing={0.6} />
        <group position={[x, 0, 0]} rotation={[0, 0.5, 0]}>
          <Sledge p={[0, 0, 0]} />
          <group scale={[2.4, 1, 1.6]}>
            <Sledge p={[0, 0, 0]} />
          </group>
          <Block p={[0, 0.23, 0]} s={[5.2, 1.5, 1.7]} granite />
        </group>
        {(() => {
          const pts: [number, number, number][] = [[x + 2.3, 0.35, -1.2]];
          const men = [0, 1, 2, 3].map((i) => {
            const pp: [number, number, number] = [x + 1.7 + i * 1.0, 0, 1.6 + i * 0.6];
            pts.push(handPos(pp, 1.8, PULL_L, -1), handPos(pp, 1.8, PULL_R, 1));
            return <P key={i} spec={[Worker, Worker2, Worker3, Worker][i]} t={t + i} p={pp} pose={{ armL: PULL_L, armR: PULL_R, legSwing: walk(t + i * 0.3, 0.5), eyes: i === 1 ? "shock" : "squint", mouth: i === 1 ? "o" : "flat", sweat: true }} />;
          });
          return (
            <>
              {men}
              <RopeLine pts={pts} />
            </>
          );
        })()}
        <P spec={Worker2} t={t} p={[x - 1.6, 0, 3.2]} pose={{ armL: [20, 10], armR: [150, 0], eyes: "shock", mouth: "open", lookX: 0.5 }} />
      </Stage>
      <Badge n={6} f={f} />
      <Label text="80 TONS" f={f} at={20} top={360} size={120} />
      <Label text="800+ km" f={f} at={70} top={490} size={84} color="#ffffff" />
    </>
  );
};

// 10 #7 A branch of the Nile next to the pyramids: a cargo boat glides past with a block.
export const P10: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const bx = interpolate(f, [0, dur], [-7, 2]);
  return (
    <>
      <Stage {...DAY} bloomThreshold={1.3}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0, 2.4, 13], look: [-1, 1.6, -6], fov: 46 }, { f: dur, pos: [1.5, 2.0, 11], look: [0.5, 1.8, -6], fov: 44 }]} />
        <Desert frame={f} rocks={false} />
        <Nile frame={f} z={-6} w={14} />
        <Giza z={-420} x={-40} scale={0.5} casing={0.7} shine={0.5} />
        <NileBoat p={[bx, -0.25, -6]} t={t} />
        <Block p={[bx + 1.2, 0.45, -6]} s={[1.7, 1.0, 1.2]} />
        <P spec={Worker} t={t} p={[bx - 1.6, 0.45, -5.6]} pose={{ armL: [30, 10], armR: [130, 10], eyes: "happy", mouth: "smile" }} />
        <P spec={Worker2} t={t + 1} p={[bx + 3.4, 0.45, -5.6]} pose={{ armL: [100, 30], armR: [100, 30], eyes: "dot", mouth: "smile" }} />
        <P spec={Worker3} t={t + 2} p={[1.8, 0, 2.6]} pose={{ armL: [20, 10], armR: [160, 0], eyes: "happy", mouth: "grin" }} />
      </Stage>
      <Badge n={7} f={f} />
    </>
  );
};

// Papyrus page with hieratic-like ink lines
const PapyrusOverlay: React.FC<{ f: number; at: number }> = ({ f, at }) => {
  const s = spring({ frame: f - at, fps: 30, config: { damping: 14, stiffness: 140 } });
  if (f < at) return null;
  const rows = 7;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div
        style={{
          position: "absolute",
          top: 300,
          left: "50%",
          width: 640,
          marginLeft: -320,
          height: 470,
          background: "linear-gradient(90deg, #d9c48e, #efe0b0 20%, #e8d5a0 80%, #cdb57c)",
          border: "7px solid #16121c",
          borderRadius: 18,
          boxShadow: "0 20px 40px rgba(0,0,0,0.5)",
          transform: `translateY(${(1 - s) * 400}px) rotate(${(1 - s) * 12 - 2}deg)`,
          padding: "60px 50px",
          boxSizing: "border-box",
        }}
      >
        <div style={{ fontFamily: font, fontWeight: 900, fontSize: 52, color: "#3a2412", marginBottom: 26 }}>MERER'S DIARY</div>
        {Array.from({ length: rows }, (_, i) => {
          const w = 60 + ((i * 37) % 35);
          const shown = interpolate(f - at - 10 - i * 5, [0, 12], [0, w], clamp);
          return <div key={i} style={{ height: 12, width: `${shown}%`, background: "#2a1a10", borderRadius: 6, marginBottom: 20, opacity: 0.8 }} />;
        })}
      </div>
    </AbsoluteFill>
  );
};

// 11 #8 Merer's diary: the scribe writes on papyrus by the river, a boat behind him.
export const P11: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <>
      <Stage {...DAY}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [0.3, 1.4, 5.6], look: [0, 1.2, -2], fov: 46 }, { f: dur, pos: [0, 1.35, 4.8], look: [0, 1.2, -2], fov: 44 }]} />
        <Desert frame={f} rocks={false} />
        <Nile frame={f} z={-9} w={12} />
        <Giza z={-460} x={60} scale={0.5} casing={0.8} />
        <NileBoat p={[-3, -0.25, -9]} t={t} r={0.2} />
        <Model id="ceramic_vase_01" p={[1.3, 0, 0.3]} s={2.2} />
        <Model id="wicker_basket_01" p={[-1.4, 0, 0.5]} s={1.2} />
        <P spec={Scribe} t={t} p={[0, 0, 0.8]} pose={{ armL: [70, 30], armR: [80, -20], propL: "papyrus", propR: "brush", eyes: "squint", mouth: "smile", headTilt: 8 }} />
      </Stage>
      <Badge n={8} f={f} />
      <PapyrusOverlay f={f} at={40} />
    </>
  );
};

// 12 #9 True north: night, stars wheel around the pole star right above the pyramid, a golden meridian on the ground.
export const P12: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const line = ramp(f, 15, 60);
  const gold = new THREE.Color(3, 2.1, 0.7);
  return (
    <>
      <Stage {...NIGHT}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [2.2, 1.5, 68.5], look: [0.4, 16, -100], fov: 50 }, { f: dur, pos: [2.0, 1.7, 66.5], look: [0.4, 19, -100], fov: 48 }]} />
        <Desert frame={f} light="night" rocks={false} dust={false} envBg={0} />
        <Stars frame={f} spin={0.0012} />
        <Pyramid p={[0, 0, -40]} scale={0.3} />
        <mesh position={[0, 0.06, 64 - 52 * line]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[0.35, 104 * line + 0.01]} />
          <meshBasicMaterial color={gold} toneMapped={false} />
        </mesh>
        <P spec={Worker} t={t} p={[1.5, 0, 63.2]} pose={{ armR: [165, 0], armL: [20, 10], eyes: "happy", mouth: "smile", propL: "torch", lookX: 0 }} light={0.08} />
        <pointLight position={[1.1, 1.4, 63.5]} intensity={1.2} distance={6} color="#ffb060" />
      </Stage>
      <Badge n={9} f={f} />
      <Label text="N ↑" f={f} at={50} top={360} size={110} />
    </>
  );
};

// 13 #10 2017 muon scan: scientist with the cutaway pyramid, a scan sweeps up and finds the void.
export const P13: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  const scan = interpolate(f, [10, 190], [0, 0.45], clamp);
  const found = ramp(f, 186, 204);
  return (
    <>
      <Stage {...SUNSET}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [14, 3, 120], look: [-2, 18, -20], fov: 40 }, { f: dur, pos: [6, 12, 70], look: [-3, 18, -20], fov: 38 }]} />
        <Desert frame={f} light="sunset" rocks={false} />
        <Pyramid p={[0, 0, -20]} scale={0.3} cut glow={0.7} scan={scan} voidGlow={0.2 + found * (0.8 + 0.2 * Math.sin(t * 6))} />
      </Stage>
      <Badge n={10} f={f} />
      <Label text="2017" f={f} at={8} top={360} size={110} color="#9fe3ff" />
    </>
  );
};

// 14 Finale: push into the glowing void. "Nobody knows what's inside. Yet."
export const P14: React.FC<ShotProps> = ({ f, dur }) => {
  const t = T(f);
  return (
    <>
      <Stage {...SUNSET}>
        <CameraRig frame={f} keys={[{ f: 0, pos: [10, 16, 60], look: [-2, 18, -20], fov: 38 }, { f: dur, pos: [-1.5, 18.3, 10], look: [-2.2, 18.4, -20], fov: 30 }]} />
        <Desert frame={f} light="sunset" rocks={false} />
        <Pyramid p={[0, 0, -20]} scale={0.3} cut glow={0.8} voidGlow={1 + 0.3 * Math.sin(t * 5)} />
      </Stage>
      <Label text="?" f={f} at={Math.round(dur * 0.55)} top={760} size={300} color="#bfe8ff" />
    </>
  );
};

export const SHOTS = [P01, P02, P03, P04, P05, P06, P07, P08, P09, P10, P11, P12, P13, P14];
