import React from "react";
import { AbsoluteFill, interpolate, Easing } from "remotion";
import { Stage } from "../rat/Stage";
import { CameraRig, type CamKey } from "../rat/kit";
import { Title, Counter, Stamp, Zzz, Flash, shake } from "../prison/overlays";
import { Toon, run, walk, laugh, type Rig, type Face, type Look } from "./toon";
import { TOM, OLD_TOM, MOM, DAD, SIS, SIS2, BRO1, BRO2, BRO3, BARBER, PRIEST, MUSIC, VILL } from "./cast";
import { Outdoor, fogFor, Village, Hut, FieldBG, RiverBG, BarberRoom, type TimeOfDay } from "./sets";
import { Ground } from "../mystery/land";
import { O, Pig, Rooster, Bread, Mug, Bucket, Candle, Hoe, Scissors, Pliers, Lute, Torch, Campfire, StrawBed, Blanket, Splash, Ripples, Fleas, Wheat, House, WoodFence, Table, Bench, Chair, Grave, Church, Bunting, Sun, Tree, Haystack } from "./props";

type V3 = [number, number, number];
type SP = { f: number; dur: number };
const T = (f: number) => f / 60;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);
const k01 = (f: number, a: number, b: number, e = io) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: e });
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];

// ---------- extra motion presets ----------
const wave = (t: number): Rig => ({ armR: [10, 150 + Math.sin(t * 14) * 18, 30], armL: [0, 12, 10], headTilt: 5 });
const dance = (t: number, ph = 0): Rig => {
  const s = Math.sin(t * 9 + ph);
  return { armL: [20, 120 + s * 30, 40], armR: [20, 120 - s * 30, 40], legL: [s > 0 ? 40 : 0, s > 0 ? 70 : 5], legR: [s < 0 ? 40 : 0, s < 0 ? 70 : 5], bob: Math.abs(s) * 0.12, twist: s * 15, headTilt: s * 10, lean: -4 };
};
const sit: Rig = { legL: [90, 90], legR: [90, 90] };
const SIT_Y = -0.36;
const sleepFace: Face = { eyes: "closed", brows: "calm", mouth: "flat" };
const happy: Face = { eyes: "happy", brows: "up", mouth: "grin" };
const talkFace = (t: number, f: Face = {}): Face => ({ eyes: "open", brows: "calm", mouth: "open", talk: Math.abs(Math.sin(t * 13)) * 0.8, ...f });

// shared stage for outdoor shots
const Out: React.FC<{ time: TimeOfDay; f: number; cam: CamKey[]; sun?: V3; shadowR?: number; exposure?: number; fog?: [number, number]; children: React.ReactNode }> = ({ time, f, cam, sun, shadowR, exposure = 0.95, fog = [18, 110], children }) => (
  <Stage bg="#cfe2f0" exposure={exposure} bloom={0.35} bloomThreshold={0.92} fog={fogFor(time, fog[0], fog[1])}>
    <Outdoor time={time} sunDir={sun} shadowR={shadowR}>
      {children}
    </Outdoor>
    <CameraRig frame={f} keys={cam} />
  </Stage>
);

const In: React.FC<{ f: number; cam: CamKey[]; exposure?: number; bg?: string; children: React.ReactNode }> = ({ f, cam, exposure = 1, bg = "#2a2018", children }) => (
  <Stage bg={bg} exposure={exposure} bloom={0.4} bloomThreshold={0.9}>
    {children}
    <CameraRig frame={f} keys={cam} />
  </Stage>
);

const ShakeWrap: React.FC<{ xy: number[]; children: React.ReactNode }> = ({ xy, children }) => <AbsoluteFill style={{ transform: `translate(${xy[0]}px, ${xy[1]}px) scale(1.04)` }}>{children}</AbsoluteFill>;

// a character lying on its back (head toward -z, face up)
const Lying: React.FC<{ look: Look; face: Face; p: V3; t: number; s?: number; rotY?: number; rig?: Rig; sitUp?: number }> = ({ look, face, p, t, s = 1, rotY = 0, rig = {}, sitUp = 0 }) => (
  <group position={p} rotation={[0, rotY, 0]}>
    <group rotation={[-Math.PI / 2 + sitUp * 1.2, 0, 0]} position={[0, 0.18 + sitUp * 0.05, sitUp * 0.4]}>
      <group position={[0, -0.86 * s, 0]}>
        <Toon look={look} face={face} rig={{ armL: [0, 8, 5], armR: [0, 8, 5], headNod: 0, bob: Math.sin(t * 2) * 0.005, legL: [sitUp * 69, 0], legR: [sitUp * 69, 0], ...rig }} t={t} p={[0, 0, 0]} s={s} shadow={false} />
      </group>
    </group>
  </group>
);

// ====================== shots ======================

// 0: "What was life really like 500 years ago?"
const S00: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const z = lerp(-9, -2.2, k01(f, 0, 200, Easing.linear));
  return (
    <AbsoluteFill>
      <Out time="dawn" f={f} cam={[{ f: 0, pos: [0, 9, 9], look: [0, 0.8, -8], fov: 46 }, { f: 210, pos: [1.2, 1.5, 3.2], look: [0, 1.1, -3.5], fov: 44 }]} sun={[-14, 9, 10]}>
        <Village t={t} />
        <Toon look={TOM} face={{ eyes: "open", brows: "up", mouth: "smile" }} rig={walk(t)} t={t} p={[0, 0, z]} />
        <Toon look={VILL[0]} face={{ eyes: "open", mouth: "smile" }} rig={{ ...walk(t + 0.3, 0.8), armR: [0, 20, 5] }} t={t} p={[lerp(-4, -1.8, k01(f, 0, 210, Easing.linear)), 0, -6]} rot={1.2} holdR={<Bucket s={0.6} p={[0, -0.22, 0]} />} />
        <Toon look={VILL[1]} face={{ eyes: "sly", mouth: "smile" }} rig={{ armR: [40, 10, 60], armL: [30, 10, 60] }} t={t} p={[3.4, 0, -6.5]} rot={-0.6} holdR={<Hoe r={[0.3, 0, 0.2]} />} />
        <Rooster p={[2.6, 0.9, -2.6]} t={t} rot={-0.5} />
        <Pig p={[-3.6, 0, -3.5]} t={t} rot={0.8} s={0.9} />
      </Out>
      <Title f={f} at={40} text="500 YEARS AGO" top={260} size={110} color="#ffd34d" />
    </AbsoluteFill>
  );
};

// 1: "Meet Tom, year 1525."
const S01: React.FC<SP> = ({ f }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="dawn" f={f} cam={[{ f: 0, pos: [0.4, 1.3, 3.6], look: [0, 1.1, 0], fov: 40 }, { f: 190, pos: [0.1, 1.3, 3.0], look: [0, 1.15, 0], fov: 40 }]} sun={[-8, 9, 10]}>
        <Village t={t} />
        <Toon look={TOM} face={f < 60 ? { eyes: "big", brows: "up", mouth: "grin" } : { eyes: "sly", brows: "up", mouth: "smile" }} rig={f < 70 ? wave(t) : { armL: [10, 10, 20], armR: [30, 25, 120], headTilt: 6 }} t={t} p={[0, 0, 0]} />
      </Out>
      <Stamp f={f} at={78} text="1525" top={150} color="#ffd34d" size={170} rot={-6} />
    </AbsoluteFill>
  );
};

// 2: "His alarm clock? A rooster."
const S02: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const crow = k01(f, 70, 82) * (1 - k01(f, 118, 130));
  const xy = shake(f, 76, 14, 40);
  return (
    <AbsoluteFill>
      <ShakeWrap xy={xy}>
        <Out time="dawn" f={f} cam={[{ f: 0, pos: [1.2, 1.3, 3.6], look: [0, 1.0, 0], fov: 40 }, { f: 75, pos: [0.7, 1.25, 2.8], look: [0, 1.05, 0], fov: 40 }, { f: 130, pos: [0.6, 1.2, 2.5], look: [0, 1.05, 0], fov: 42 }]} sun={[-12, 4, 6]}>
          <Village t={t} />
          <WoodFence a={[-1.5, 0, 0]} len={3} />
          <Rooster p={[0, 0.72, 0.05]} t={t} crow={crow} s={1.3} rot={0.4} />
          <Sun p={[-30, 6, -60]} s={4} color="#ffcf7a" />
        </Out>
      </ShakeWrap>
      {crow > 0.2 && <Title f={f} at={74} text="COCK-A-DOODLE-DOO!" top={200} size={62} color="#ff6a3a" />}
    </AbsoluteFill>
  );
};

// 3: "At four in the morning."
const S03: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const up = k01(f, 14, 30, Easing.out(Easing.back(1.6)));
  return (
    <AbsoluteFill>
      <ShakeWrap xy={shake(f, 14, 10, 14)}>
        <In f={f} cam={[{ f: 0, pos: [0, 2.9, 0.75], look: [0, 0, -0.1], fov: 46 }, { f: 110, pos: [0, 2.7, 0.65], look: [0, 0, -0.1], fov: 46 }]} exposure={0.9}>
          <Hut t={t} fire={0.25} night />
          <pointLight position={[0.5, 2, 1]} intensity={6} distance={8} color="#9ab0ff" />
          <StrawBed p={[0, 0, -0.4]} w={1.0} d={2.0} rot={0} />
          <group position={[0, Math.sin(Math.min(1, Math.max(0, (f - 14) / 18)) * Math.PI) * 0.35, 0]}>
            <Lying look={TOM} face={up > 0.1 ? { eyes: "wide", brows: "up", mouth: "o" } : sleepFace} p={[0, 0.02, -0.2]} t={t} rig={up > 0.1 ? { armL: [0, 70, 30], armR: [0, 70, 30], legL: [20, 30], legR: [-10, 30] } : {}} />
          </group>
          <Blanket p={[0, 0.1, 0.4]} w={0.75} d={0.8} color="#b07a5a" />
        </In>
      </ShakeWrap>
      <Title f={f} at={8} text="4:00 AM" top={1480} size={150} color="#ffd34d" />
    </AbsoluteFill>
  );
};

// 4: "Tom sleeps on a bag of straw."
const S04: React.FC<SP> = ({ f }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <In f={f} cam={[{ f: 0, pos: [1.6, 1.3, 1.6], look: [0, 0.2, -0.3], fov: 40 }, { f: 120, pos: [1.1, 1.0, 1.1], look: [0, 0.2, -0.4], fov: 40 }]} exposure={0.95}>
        <Hut t={t} fire={0.6} />
        <StrawBed p={[0, 0, -0.4]} w={1.0} d={2.0} />
        <Lying look={TOM} face={sleepFace} p={[0, 0.02, -0.2]} t={t} />
        <Blanket p={[0, 0.12, 0.35]} w={0.8} d={0.85} color="#8a5a4a" breathe={Math.sin(t * 2.4) * 0.015} />
      </In>
      <Zzz f={f} x={600} y={820} />
    </AbsoluteFill>
  );
};

// 5: "With his parents, his five siblings, and the family pig."
const S05: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const sleepers: [Look, number, number][] = [
    [DAD, -1.55, 1.08],
    [MOM, -0.95, 1.0],
    [TOM, -0.32, 1.0],
    [SIS, 0.22, 0.75],
    [BRO1, 0.66, 0.72],
    [BRO2, 1.08, 0.66],
    [SIS2, 1.48, 0.6],
    [BRO3, 1.86, 0.56],
  ];
  const pigIn = k01(f, 186, 202, Easing.out(Easing.back(2)));
  return (
    <AbsoluteFill>
      <In f={f} cam={[{ f: 0, pos: [-0.3, 1.5, 1.4], look: [-0.3, 0.2, -0.3], fov: 42 }, { f: 30, pos: [-0.6, 1.9, 2.0], look: [-0.6, 0.2, -0.3], fov: 44 }, { f: 100, pos: [0.1, 2.5, 3.0], look: [0.1, 0.25, -0.3], fov: 46 }, { f: 240, pos: [0.2, 2.6, 3.4], look: [0.2, 0.3, -0.2], fov: 48 }]} exposure={0.95}>
        <Hut t={t} fire={0.7} />
        <StrawBed p={[0.15, 0, -0.35]} w={4.1} d={2.1} />
        {sleepers.map(([lk, x, s], i) => {
          const show = i < 3 ? 1 : k01(f, 88 + (i - 3) * 6, 98 + (i - 3) * 6, Easing.out(Easing.back(2)));
          return (
            <group key={i} scale={[1, Math.max(0.001, show), 1]}>
              <Lying look={lk} face={sleepFace} p={[x, 0.02, -0.25 + (1 - s) * 0.5]} t={t + i} s={s} />
            </group>
          );
        })}
        <Blanket p={[0.15, 0.1, 0.4]} w={4.0} d={0.8} color="#8a5a4a" breathe={Math.sin(t * 2) * 0.01} />
        <group scale={Math.max(0.001, pigIn)} position={[0.3, 0.12, 1.05]}>
          <Pig p={[0, 0, 0]} t={t} rot={1.4} sleep />
        </group>
      </In>
      <Zzz f={f} x={300} y={760} />
      <Zzz f={f + 40} x={720} y={800} />
      <Title f={f} at={92} text="x5" top={300} size={150} color="#ffd34d" until={180} />
    </AbsoluteFill>
  );
};

// 6: "Fleas included."
const S06: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const sc = Math.sin(t * 28);
  return (
    <AbsoluteFill>
      <In f={f} cam={[{ f: 0, pos: [0.2, 1.3, 3.0], look: [-0.2, 1.0, 0], fov: 40 }, { f: 100, pos: [0.1, 1.3, 2.6], look: [-0.2, 1.05, 0], fov: 40 }]}>
        <Hut t={t} fire={0.7} />
        <Toon look={TOM} face={{ eyes: "squint", brows: "angry", mouth: "teeth" }} rig={{ armR: [70 + sc * 10, 40, 150], armL: [40, 20, 120 + sc * 15], headTilt: sc * 6, twist: sc * 6 }} t={t} p={[0, 0, 0]} />
        <Toon look={BRO1} s={0.72} face={{ eyes: "squint", brows: "sad", mouth: "teeth" }} rig={{ armR: [-20, 60, 160 + sc * 10], headTilt: -sc * 6 }} t={t} p={[-0.9, 0, -0.6]} rot={0.4} />
        <Fleas c={[0, 0.9, 0.15]} t={t} n={26} spread={0.6} />
        <Fleas c={[-0.9, 0.5, -0.4]} t={t + 0.3} n={12} spread={0.4} />
      </In>
      <Stamp f={f} at={30} text="FLEAS!" top={170} color="#e3262b" size={140} rot={-8} />
    </AbsoluteFill>
  );
};

// 7: "Breakfast: hard bread, and a mug of weak beer."
const S07: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const knock = f > 48 && f < 100 ? Math.max(0, Math.sin((f - 48) * 0.45)) : 0;
  const drink = k01(f, 128, 150);
  return (
    <AbsoluteFill>
      <ShakeWrap xy={[0, 0]}>
        <In f={f} cam={[{ f: 0, pos: [0.9, 1.5, 3.2], look: [0.3, 0.85, 0], fov: 42 }, { f: 120, pos: [0.6, 1.4, 2.6], look: [0.2, 0.9, 0], fov: 40 }, { f: 190, pos: [0.4, 1.35, 2.3], look: [0.1, 0.95, 0], fov: 40 }]}>
          <Hut t={t} fire={0.8} />
          <Table p={[0, 0, 0.35]} w={1.6} d={0.7} h={0.72} />
          <Bench p={[0, 0, -0.2]} w={1.6} />
          <Toon look={TOM} face={f < 48 ? { eyes: "big", brows: "up", mouth: "smile" } : f < 120 ? { eyes: "squint", brows: "angry", mouth: "frown" } : drink > 0.5 ? { eyes: "closed", brows: "calm", mouth: "o" } : { eyes: "open", brows: "up", mouth: "flat" }}
            rig={{ ...sit, armR: f < 120 ? [60 + knock * 25, 10, 40 - knock * 30] : [30, 10, 40], armL: f >= 120 ? [55 + drink * 25, 15, 70 + drink * 40] : [30, 15, 60], headNod: -drink * 25 }}
            t={t} p={[0, SIT_Y, -0.2]}
            holdR={f < 120 ? <Bread r={[0, 0, 1.4]} p={[0, 0, 0.05]} /> : undefined}
            holdL={f >= 120 ? <Mug p={[0, -0.05, 0.04]} r={[drink * 1.2, 0, 0]} s={1.1} /> : undefined} />
          {f >= 120 && <Bread p={[0.35, 0.8, 0.4]} />}
          {f < 120 && <Mug p={[-0.4, 0.755, 0.45]} s={1.1} />}
          <Toon look={MOM} face={{ eyes: "sly", brows: "calm", mouth: "smile" }} rig={{ armR: [50, 10, 70], armL: [20, 10, 60] }} t={t} p={[1.25, 0, 0.2]} rot={-0.9} />
        </In>
      </ShakeWrap>
      {knock > 0.8 && <Title f={f} at={50} text="KNOCK KNOCK" top={300} size={90} color="#ffd34d" until={110} />}
    </AbsoluteFill>
  );
};

// 8: "Yes, even for kids."
const S08: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const kids: [Look, number, number][] = [
    [SIS, -0.9, 0.75],
    [BRO1, -0.3, 0.72],
    [TOM, 0.32, 1.0],
    [BRO2, 0.95, 0.66],
  ];
  const cheer = k01(f, 30, 45, Easing.out(Easing.back(2)));
  return (
    <AbsoluteFill>
      <In f={f} cam={[{ f: 0, pos: [0, 1.3, 3.8], look: [0, 0.9, 0], fov: 42 }, { f: 120, pos: [0, 1.3, 3.3], look: [0, 0.95, 0], fov: 42 }]}>
        <Hut t={t} fire={0.8} />
        <Table p={[0, 0, 0.35]} w={2.6} d={0.7} h={0.62} />
        {kids.map(([lk, x, s], i) => (
          <Toon key={i} look={lk} s={s} face={{ eyes: "happy", brows: "up", mouth: i % 2 ? "laugh" : "grin" }} rig={{ armR: [60 + cheer * 40, 20, 60 - cheer * 30], armL: [10, 12, 10], headTilt: Math.sin(t * 6 + i) * 5 }} t={t + i} p={[x, 0, -0.15]} holdR={<Mug p={[0, 0, 0.03]} s={1 / s} />} />
        ))}
      </In>
      <Stamp f={f} at={10} text="YES!" top={170} color="#ffd34d" size={150} rot={-8} />
    </AbsoluteFill>
  );
};

// 9: "Then work. 12 hours in the field."
const S09: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  const sw = Math.sin(t * 7);
  const hoeRig = (ph: number): Rig => {
    const s = Math.sin(t * 7 + ph);
    return { armR: [70 + s * 45, 15, 40], armL: [60 + s * 45, 15, 50], lean: 18 + s * 10, headNod: 6 };
  };
  const sunK = k01(f, 0, dur, Easing.linear);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [3.5, 3, 6], look: [0, 0.8, 0], fov: 44 }, { f: dur, pos: [1.6, 1.6, 3.4], look: [0, 0.9, 0], fov: 42 }]} sun={[lerp(-20, 20, sunK), 14, 6]}>
        <FieldBG t={t} />
        <Wheat x={[-8, 8]} z={[-10, -1.5]} t={t} n={2200} />
        <Wheat x={[2.2, 8]} z={[-1.5, 3]} t={t} n={700} seed={9} />
        <Toon look={TOM} face={{ eyes: "squint", brows: "sad", mouth: "flat", sweat: true }} rig={hoeRig(0)} t={t} p={[0, 0, 0]} rot={0.3} holdR={<Hoe r={[1.2 + sw * 0.6, 0, 0]} p={[0, 0, 0.05]} />} />
        <Toon look={DAD} face={{ eyes: "open", brows: "angry", mouth: "flat" }} rig={hoeRig(1.3)} t={t} p={[-1.6, 0, -1.2]} rot={0.5} holdR={<Hoe r={[1.2 + Math.sin(t * 7 + 1.3) * 0.6, 0, 0]} />} />
        <Toon look={MOM} face={{ eyes: "squint", brows: "sad", mouth: "flat" }} rig={{ ...hoeRig(2.4), lean: 50 }} t={t} p={[1.5, 0, -2.2]} rot={-0.4} />
      </Out>
      <Counter f={f} at={60} to={12} label="HOURS" top={240} />
    </AbsoluteFill>
  );
};

// 10: "Toilet? A bucket."
const S10: React.FC<SP> = ({ f }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [0.4, 1.3, 3.4], look: [0.3, 1.0, 0], fov: 44 }, { f: 26, pos: [0.7, 1.1, 3.0], look: [0.35, 0.8, 0], fov: 44 }, { f: 100, pos: [0.7, 1.05, 2.7], look: [0.35, 0.8, 0], fov: 44 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        <House p={[0, 0, -2.4]} door={false} />
        <Toon look={TOM} face={f < 24 ? { eyes: "open", brows: "up", mouth: "o", look: [0.6, 0] } : { eyes: "squint", brows: "angry", mouth: "frown" }} rig={f < 24 ? { armL: [20, 40, 120], armR: [20, 40, 120], headTurn: Math.sin(t * 8) * 25 } : { armR: [80, 10, 120], headNod: 15, lean: -8 }} t={t} p={[-0.05, 0, 0]} rot={0.5} />
        <Bucket p={[0.75, 0, 0.25]} s={1.1} />
        <Fleas c={[0.75, 0.5, 0.25]} t={t} n={10} spread={0.3} />
      </Out>
      <Stamp f={f} at={30} text="TOILET" top={170} color="#7a5a3a" size={130} rot={-6} />
    </AbsoluteFill>
  );
};

// 11: "Shower? Maybe a swim in the river."
const S11: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const jump = k01(f, 30, 60, Easing.linear);
  const inWater = f >= 60;
  const sx = inWater ? lerp(-1.6, 1.8, k01(f, 60, 150, Easing.linear)) : lerp(-3.4, -1.6, jump);
  const sy = inWater ? -0.05 + Math.sin(t * 8) * 0.03 : f < 30 ? 0.2 : 0.2 + Math.sin(jump * Math.PI) * 0.9 - jump * 0.25;
  const swimRig: Rig = { armL: [((t * 420) % 360) - 180, 20, 10], armR: [((t * 420 + 180) % 360) - 180, 20, 10], legL: [Math.sin(t * 16) * 20, 5], legR: [-Math.sin(t * 16) * 20, 5], headNod: -55, twist: Math.sin(t * 7) * 10 };
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [-2.3, 1.5, 4.4], look: [-3.3, 0.9, 0], fov: 44 }, { f: 60, pos: [-0.6, 1.8, 4.4], look: [-1.4, 0.3, 0], fov: 44 }, { f: 150, pos: [1.2, 1.5, 3.4], look: [1.4, 0.1, 0], fov: 42 }]} sun={[-6, 12, 10]}>
        <RiverBG t={t} />
        {!inWater ? (
          <group position={[sx, sy, 0]} rotation={[0, Math.PI / 2, f < 30 ? 0 : -jump * 1.2]}>
            <Toon look={TOM} face={f < 30 ? { eyes: "big", brows: "up", mouth: "grin" } : { eyes: "wide", brows: "up", mouth: "laugh" }} rig={f < 30 ? { armL: [0, 160, 10], armR: [0, 160, 10], legL: [0, 30], legR: [0, 30], squash: 0.95 } : { armL: [170, 10, 0], armR: [170, 10, 0] }} t={t} p={[0, 0, 0]} shadow={false} />
          </group>
        ) : (
          <group position={[sx, sy, 0]} rotation={[0, Math.PI / 2, 0]}>
            <group rotation={[Math.PI / 2 - 0.15, 0, 0]} position={[0, 0.0, -0.9]}>
              <Toon look={TOM} face={{ eyes: "happy", brows: "up", mouth: "laugh" }} rig={swimRig} t={t} p={[0, 0, 0]} shadow={false} />
            </group>
          </group>
        )}
        <Splash p={[-1.6, 0, 0]} t={t} at={1.0} n={40} power={1.4} />
        {inWater && <Splash p={[sx + 0.3, 0, 0]} t={t} at={1.1} n={14} power={0.45} loop={0.28} />}
        {inWater && <Ripples p={[sx, 0.02, 0]} t={t} every={0.5} />}
        <Ripples p={[-1.6, 0.02, 0]} t={t} every={0.7} n={3} size={2} />
      </Out>
    </AbsoluteFill>
  );
};

// 12: "Next summer."
const S12: React.FC<SP> = ({ f }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [0.2, 1.3, 3.6], look: [0.2, 1.0, 0], fov: 40 }, { f: 70, pos: [0.2, 1.3, 3.2], look: [0.2, 1.05, 0], fov: 40 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        <Toon look={TOM} face={{ eyes: "sly", brows: "up", mouth: "smile" }} rig={{ armL: [10, 10, 20], armR: [30, 25, 120], headTilt: 8 }} t={t} p={[-0.3, 0, 0]} />
        <Toon look={MOM} face={{ eyes: "squint", brows: "angry", mouth: "frown" }} rig={{ armR: [60, 10, 150], lean: -14, headTurn: -20 }} t={t} p={[0.75, 0, -0.2]} rot={-0.7} />
        <Fleas c={[-0.3, 1.2, 0]} t={t} n={10} spread={0.5} />
        {[0, 1, 2].map((i) => (
          <mesh key={i} position={[-0.55 + i * 0.25, 1.9 + ((t * 0.6 + i * 0.3) % 1) * 0.5, 0]} rotation={[0, 0, Math.sin(t * 4 + i) * 0.3]}>
            <torusGeometry args={[0.07, 0.015, 6, 16, Math.PI]} />
            <meshBasicMaterial color="#7aa040" transparent opacity={1 - ((t * 0.6 + i * 0.3) % 1)} />
          </mesh>
        ))}
      </Out>
      <Stamp f={f} at={4} text="NEXT SUMMER" top={170} color="#3a8ad6" size={110} rot={-6} />
    </AbsoluteFill>
  );
};

// 13: "Toothache? Go to the barber."
const S13: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const z = lerp(1.0, -1.8, k01(f, 40, 108, Easing.linear));
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [0.3, 1.3, 2.4], look: [0, 1.15, 0.8], fov: 40 }, { f: 40, pos: [0.6, 1.4, 2.8], look: [0, 1.1, 0.4], fov: 42 }, { f: 110, pos: [1.6, 1.8, 3.8], look: [0, 1.2, -2], fov: 44 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        <House p={[0, 0, -4.2]} wall="#f2e8d4" roof="#9a5a3a" />
        {/* barber sign: striped pole */}
        {Array.from({ length: 7 }, (_, i) => (
          <O key={i} geo={<cylinderGeometry args={[0.09, 0.09, 0.2, 14]} />} color={i % 2 ? "#d83a3a" : "#f4f0e8"} p={[1.2, 1.0 + i * 0.2, -2.55]} w={1.04} />
        ))}
        <group position={[0, 0, z]}>
          <Toon look={TOM} face={{ eyes: "closed", brows: "sad", mouth: "teeth", tears: true }} rig={f < 40 ? { armR: [40, 40, 150], headTilt: -10 } : { ...walk(t, 0.8), armR: [40, 40, 150], headTilt: -10 }} t={t} p={[0, 0, 0]} rot={f < 40 ? 0 : Math.PI} />
          {/* swollen cheek with bandage */}
          <O geo={<sphereGeometry args={[0.09, 16, 12]} />} color="#f4b8a8" p={[f < 40 ? -0.2 : 0.2, 1.55, f < 40 ? 0.05 : -0.05]} />
        </group>
      </Out>
    </AbsoluteFill>
  );
};

// 14: "He cuts your hair and pulls your tooth."
const S14: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const pliers = f >= 82;
  const snip = Math.abs(Math.sin(t * 16));
  return (
    <AbsoluteFill>
      <In f={f} cam={[{ f: 0, pos: [1.2, 1.5, 3.4], look: [0.3, 0.95, 0], fov: 42 }, { f: 82, pos: [0.9, 1.4, 2.8], look: [0.3, 1.0, 0], fov: 40 }, { f: 160, pos: [0.8, 1.35, 2.5], look: [0.3, 1.0, 0], fov: 40 }]}>
        <BarberRoom t={t} />
        <Chair p={[0, 0, 0]} />
        <Toon look={{ ...TOM, hat: "none" }} face={pliers ? { eyes: "wide", brows: "sad", mouth: "o", sweat: true } : { eyes: "closed", brows: "sad", mouth: "frown" }} rig={{ ...sit, armL: [50, 20, 40], armR: [50, 20, 40] }} t={t} p={[0, -0.33, 0.02]} />
        <Toon look={BARBER} face={pliers ? { eyes: "sly", brows: "angry", mouth: "teeth" } : { eyes: "sly", brows: "up", mouth: "smile" }} rig={{ armR: [70, 30, 70 + (pliers ? 0 : snip * 15)], armL: [40, 20, 60], lean: 10 }} t={t} p={[0.75, 0, -0.1]} rot={-1.3} holdR={pliers ? <Pliers r={[1.4, 0, 0.4]} /> : <Scissors r={[1.2, 0, 0.3]} open={snip * 0.6} />} />
        {!pliers && Array.from({ length: 8 }, (_, i) => {
          const k = ((t * 0.9 + i * 0.13) % 1);
          return (
            <mesh key={i} position={[0.2 - i * 0.04, 1.7 - k * 1.2, 0.1 + (i % 3) * 0.05]} rotation={[0, 0, k * 6 + i]}>
              <boxGeometry args={[0.06, 0.012, 0.012]} />
              <meshToonMaterial color="#6b4426" />
            </mesh>
          );
        })}
      </In>
    </AbsoluteFill>
  );
};

// 15: "Same chair. No painkillers."
const S15: React.FC<SP> = ({ f }) => {
  const t = T(f);
  const yank = k01(f, 66, 74, Easing.in(Easing.quad));
  const toothK = k01(f, 72, 110, Easing.linear);
  return (
    <AbsoluteFill>
      <ShakeWrap xy={shake(f, 70, 26, 30)}>
        <In f={f} cam={[{ f: 0, pos: [0.8, 1.4, 2.6], look: [0.3, 1.05, 0], fov: 38 }, { f: 70, pos: [0.7, 1.4, 2.3], look: [0.3, 1.05, 0], fov: 38 }, { f: 140, pos: [1.0, 1.5, 3.0], look: [0.4, 1.0, 0], fov: 42 }]}>
          <BarberRoom t={t} />
          <Chair p={[0, 0, 0]} />
          <Toon look={{ ...TOM, hat: "none" }} face={f < 70 ? { eyes: "wide", brows: "sad", mouth: "teeth", sweat: true } : { eyes: "closed", brows: "sad", mouth: "laugh", tears: true, sweat: true }} rig={{ ...sit, armL: f < 70 ? [50, 30, 60] : [30, 100, 40], armR: f < 70 ? [50, 30, 60] : [30, 100, 40], headNod: -15 + yank * 10 }} t={t} p={[0, -0.33, 0.02]} />
          <Toon look={BARBER} face={{ eyes: "squint", brows: "angry", mouth: "teeth" }} rig={{ armR: [70 - yank * 40, 30, 70], armL: [40, 20, 60], lean: 10 - yank * 25 }} t={t} p={[0.75, 0, -0.1]} rot={-1.3} holdR={<Pliers r={[1.4, 0, 0.4]} tooth={f >= 70 && f < 74} />} />
          {f >= 74 && <O geo={<sphereGeometry args={[0.035, 14, 10]} />} color="#fffdf2" p={[lerp(0.6, 1.6, toothK), 1.6 + Math.sin(toothK * Math.PI) * 0.8 - toothK * 0.9, 0.2]} s={[1, 1.3, 1]} />}
        </In>
      </ShakeWrap>
      <Flash f={f} at={[70]} color="#fff" peak={0.6} />
      <Stamp f={f} at={74} text="NO PAINKILLERS" top={170} color="#e3262b" size={100} rot={-7} />
    </AbsoluteFill>
  );
};

// 16: "But it wasn't all bad."
const S16: React.FC<SP> = ({ f }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [0, 1.3, 2.8], look: [0, 1.1, 0], fov: 40 }, { f: 100, pos: [0, 1.35, 2.3], look: [0, 1.15, 0], fov: 40 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        <Toon look={TOM} face={{ eyes: "happy", brows: "up", mouth: "grin" }} rig={{ armL: [20, 60 + Math.sin(t * 6) * 8, 90], armR: [20, 60 + Math.sin(t * 6) * 8, 90], headTilt: Math.sin(t * 3) * 6, bob: Math.abs(Math.sin(t * 6)) * 0.03 }} t={t} p={[0, 0, 0]} />
      </Out>
    </AbsoluteFill>
  );
};

// feast table with food
const Feast: React.FC<{ t: number; p: V3 }> = ({ t, p }) => (
  <group position={p}>
    <Table p={[0, 0, 0]} w={3.6} d={0.9} h={0.75} />
    {[-1.4, -0.7, 0, 0.7, 1.4].map((x, i) => (
      <group key={x}>
        <Bread p={[x, 0.81, 0.15]} r={[0, i, 0]} />
        <Mug p={[x + 0.25, 0.785, -0.15]} />
      </group>
    ))}
    {/* roast chicken */}
    <O geo={<sphereGeometry args={[0.16, 20, 14]} />} color="#c8782e" p={[0.35, 0.86, 0]} s={[1.3, 0.8, 1]} />
    <O geo={<cylinderGeometry args={[0.32, 0.3, 0.04, 24]} />} color="#d8d0c0" p={[0.35, 0.79, 0]} />
    {/* apples */}
    {[[-0.35, 0.1], [-0.25, 0.0], [-0.45, -0.05]].map(([x, z], i) => (
      <O key={i} geo={<sphereGeometry args={[0.05, 12, 10]} />} color="#d83a2a" p={[x, 0.83, z]} />
    ))}
    {t < -1 && null}
  </group>
);

// 17: "Tom had dozens of church holidays a year, with feasts,"
const S17: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  const eaters: [Look, number, number][] = [
    [DAD, -1.4, 0],
    [MOM, -0.7, 0],
    [TOM, 0, 0],
    [VILL[0], 0.7, 0],
    [VILL[3], 1.4, 0],
  ];
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [-2, 7, 14], look: [0, 3, -6], fov: 46 }, { f: 80, pos: [0, 2.2, 4.6], look: [0, 1, 0], fov: 44 }, { f: dur, pos: [0.4, 1.6, 3.4], look: [0, 1.0, 0], fov: 42 }]} sun={[-8, 12, 10]} shadowR={18}>
        <Village t={t} />
        <Church p={[0, 0, -10]} />
        <Bunting a={[-4, 3, -2]} b={[4, 3, -2]} t={t} />
        <Bunting a={[-4, 3.2, 1.5]} b={[4, 3.2, 1.5]} t={t + 1} />
        <Feast t={t} p={[0, 0, 0]} />
        {eaters.map(([lk, x], i) => {
          const s = Math.sin(t * 5 + i * 1.3);
          return (
            <Toon key={i} look={lk} face={{ eyes: i % 2 ? "happy" : "big", brows: "up", mouth: s > 0 ? "laugh" : "grin" }} rig={{ armR: [60 + Math.max(0, s) * 50, 15, 70], armL: [30, 15, 60], headTilt: s * 6 }} t={t + i} p={[x, 0, -0.75]} holdR={i % 2 ? <Mug s={1.1} p={[0, 0, 0.04]} /> : <Bread p={[0, 0, 0.05]} r={[0, 0, 1.4]} />} />
          );
        })}
        <Toon look={PRIEST} face={{ eyes: "happy", brows: "up", mouth: "smile" }} rig={{ armR: [40, 60, 40], armL: [40, 60, 40] }} t={t} p={[2.6, 0, -1.5]} rot={-0.6} />
      </Out>
    </AbsoluteFill>
  );
};

// 18: "music, and dancing all night."
const S18: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  const dancers: [Look, number, number][] = [
    [TOM, 0, 0.6],
    [VILL[0], -1.2, -0.2],
    [VILL[1], 1.2, -0.3],
    [VILL[2], -0.6, -1.4],
    [VILL[4], 0.8, -1.5],
    [SIS, -1.9, 0.6],
  ];
  return (
    <AbsoluteFill>
      <Out time="night" f={f} cam={[{ f: 0, pos: [0, 2.4, 6], look: [0, 1, 0], fov: 44 }, { f: dur, pos: [1.2, 1.7, 4.4], look: [0, 1.0, 0], fov: 42 }]} sun={[6, 10, -8]} exposure={1.0}>
        <Village t={t} lit={1} />
        <Church p={[0, 0, -12]} />
        <Campfire p={[0, 0, -0.5]} t={t} />
        <Torch p={[-3, 0, 1]} t={t} />
        <Torch p={[3, 0, 1]} t={t} />
        <Bunting a={[-4, 3, -2]} b={[4, 3, -2]} t={t} />
        <mesh position={[-14, 16, -40]}>
          <circleGeometry args={[1.6, 32]} />
          <meshBasicMaterial color="#fff6d8" toneMapped={false} fog={false} />
        </mesh>
        {dancers.map(([lk, x, z], i) => (
          <Toon key={i} look={lk} s={lk === SIS ? 0.75 : 1} face={{ eyes: "happy", brows: "up", mouth: i % 2 ? "laugh" : "grin" }} rig={dance(t, i * 1.1)} t={t + i} p={[x + Math.sin(t * 2 + i) * 0.2, 0, z + Math.cos(t * 2 + i) * 0.2]} rot={Math.sin(t * 3 + i) * 0.6} />
        ))}
        <Toon look={MUSIC} face={{ eyes: "closed", brows: "up", mouth: "smile" }} rig={{ armL: [60, 30, 60], armR: [40, 20, 70 + Math.sin(t * 20) * 15], headTilt: Math.sin(t * 6) * 8 }} t={t} p={[2.4, 0, 0.2]} rot={-0.7} holdL={<Lute r={[0.3, 0, -1.1]} p={[0.1, 0, 0.1]} />} />
      </Out>
    </AbsoluteFill>
  );
};

// 19: "At sunset, everyone goes to bed. Candles are too expensive."
const S19: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  if (f < 120) {
    const lit = 1 - k01(f, 40, 110);
    return (
      <AbsoluteFill>
        <Out time="sunset" f={f} cam={[{ f: 0, pos: [0, 4, 10], look: [0, 1.5, -6], fov: 46 }, { f: 120, pos: [0, 3.2, 8], look: [0, 1.5, -6], fov: 44 }]} sun={[14, 5, -10]} shadowR={20}>
          <Village t={t} lit={lit} />
          <Sun p={[30, 5, -80]} s={6} color="#ffb070" />
          <Toon look={TOM} face={{ eyes: "closed", brows: "calm", mouth: "o" }} rig={{ ...walk(t, 0.6), armR: [10, 160, 30] }} t={t} p={[0, 0, lerp(-1, -2.6, k01(f, 0, 120, Easing.linear))]} rot={Math.PI} />
        </Out>
      </AbsoluteFill>
    );
  }
  const blow = k01(f, 172, 186);
  return (
    <AbsoluteFill>
      <In f={f - 120} cam={[{ f: 0, pos: [1.0, 1.45, 2.9], look: [0, 1.25, 0], fov: 40 }, { f: dur - 120, pos: [0.8, 1.4, 2.5], look: [0, 1.28, 0], fov: 40 }]} exposure={1.0}>
        <Hut t={t} fire={0} night />
        <Table p={[0, 0, 0.35]} w={1.2} d={0.6} h={0.72} />
        <Candle p={[0.25, 0.755, 0.4]} t={t} lit={1 - blow} s={1.4} />
        <pointLight position={[0.3, 1.2, 0.8]} intensity={2 * (1 - blow) + 0.4} distance={5} color="#ffb060" />
        <Toon look={TOM} face={blow > 0.05 ? { eyes: "closed", brows: "calm", mouth: "o" } : { eyes: "open", brows: "sad", mouth: "frown", look: [0.3, 0.6] }} rig={{ lean: 14 + blow * 6, armL: [30, 15, 60], armR: [30, 15, 60] }} t={t} p={[-0.1, 0, -0.25]} />
        <ambientLight intensity={0.15} />
      </In>
      <Stamp f={f} at={132} text="$$$" top={170} color="#4aaa58" size={150} rot={-8} />
    </AbsoluteFill>
  );
};

// 20: "The average lifespan? About 30. But only because so many babies died."
const S20: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="sunset" f={f} cam={[{ f: 0, pos: [0, 1.6, 4.4], look: [0, 1.0, 0], fov: 42 }, { f: dur, pos: [-0.8, 1.4, 3.2], look: [0, 0.9, -0.5], fov: 40 }]} sun={[10, 6, -6]}>
        <Ground id="sparse_grass" color="#a8b070" repeat={60} amp={0.08} flat={20} />
        <Church p={[0, 0, -12]} />
        {[[-1.4, -1.2], [-0.5, -1.6], [0.6, -1.3], [1.5, -1.8], [-1.0, -2.8], [0.2, -3.1], [1.2, -3.0]].map(([x, z], i) => (
          <Grave key={i} p={[x, 0, z]} rot={(i % 3 - 1) * 0.1} s={i < 4 ? 0.7 : 1} />
        ))}
        <Tree p={[-3.2, 0, -3.5]} s={1.4} t={t} color="#4f8a36" />
        <Toon look={{ ...TOM, hat: "none" }} face={{ eyes: "open", brows: "sad", mouth: "frown", look: [0, 0.6] }} rig={{ armL: [40, 10, 90], armR: [40, 10, 90], headNod: 16 }} t={t} p={[0.2, 0, 0.3]} rot={0.35} holdR={<O geo={<sphereGeometry args={[0.13, 16, 10, 0, Math.PI * 2, 0, 1.2]} />} color="#9c3a2a" r={[1.3, 0, 0]} />} />
      </Out>
      <Counter f={f} at={96} to={30} label="YEARS" top={240} />
    </AbsoluteFill>
  );
};

// 21: "Survive childhood, and you could easily reach 60."
const S21: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [1.2, 1.4, 3.6], look: [0, 1.0, 0], fov: 42 }, { f: dur, pos: [0.5, 1.35, 2.6], look: [0, 1.05, 0], fov: 40 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        <Toon look={OLD_TOM} face={{ eyes: "happy", brows: "up", mouth: "grin" }} rig={{ ...walk(t, 0.5), lean: 16, armR: [40, 15, 20] }} t={t} p={[0, 0, lerp(-0.6, 0.3, k01(f, 0, dur, Easing.linear))]} holdR={<O geo={<cylinderGeometry args={[0.018, 0.018, 1.0, 8]} />} color="#7a5232" p={[0, -0.45, 0.05]} />} />
        {[[-0.9, 0.62, SIS], [0.9, 0.58, BRO1], [-1.5, 0.55, BRO3]].map(([x, s, lk], i) => (
          <Toon key={i} look={lk as Look} s={s as number} face={{ eyes: "happy", brows: "up", mouth: "laugh" }} rig={run(t + i * 0.3, 0.8)} t={t + i} p={[(x as number) + Math.sin(t * 2 + i) * 0.4, 0, -0.4 + Math.cos(t * 2 + i) * 0.4]} rot={Math.sin(t * 2 + i) * 1.5} />
        ))}
      </Out>
      <Counter f={f} at={164} to={60} label="YEARS" top={240} />
    </AbsoluteFill>
  );
};

// 22: "And the funniest part? Tom thought he was living in modern times."
const S22: React.FC<SP> = ({ f, dur }) => {
  const t = T(f);
  const k = k01(f, 0, dur, Easing.linear);
  return (
    <AbsoluteFill>
      <Out time="day" f={f} cam={[{ f: 0, pos: [2.4, 1.6, 4.2], look: [0, 1.0, 0], fov: 42 }, { f: 120, pos: [1.4, 1.4, 3.6], look: [0.3, 1.0, 0], fov: 42 }, { f: dur, pos: [1.0, 1.35, 3.1], look: [0.3, 1.0, 0], fov: 42 }]} sun={[-8, 10, 10]}>
        <Village t={t} />
        {/* Tom's "modern" invention: a wheelbarrow */}
        <group position={[0.9, 0, 0.2]} rotation={[0, -0.5, 0]}>
          <O geo={<boxGeometry args={[0.6, 0.25, 0.8]} />} color="#9a6a3a" p={[0, 0.45, 0]} />
          <O geo={<cylinderGeometry args={[0.2, 0.2, 0.06, 20]} />} color="#5a3a22" p={[0, 0.2, 0.5]} r={[0, 0, Math.PI / 2]} />
          {[-0.22, 0.22].map((x) => (
            <O key={x} geo={<boxGeometry args={[0.04, 0.04, 0.6]} />} color="#7a5232" p={[x, 0.45, -0.55]} />
          ))}
        </group>
        <Toon look={TOM} face={f < 110 ? { eyes: "sly", brows: "up", mouth: "smile" } : { eyes: "big", brows: "up", mouth: "grin" }} rig={f < 110 ? { armL: [10, 10, 20], armR: [30, 25, 120], headTilt: 6 } : { armR: [10, 150, 30], armL: [30, 40, 60], headTilt: -6, bob: Math.abs(Math.sin(t * 5)) * 0.03 }} t={t} p={[0, 0, 0]} rot={0.2} />
        <Toon look={DAD} face={{ eyes: "sly", brows: "up", mouth: "smile" }} rig={{ armL: [40, 20, 110], armR: [40, 20, 110] }} t={t} p={[-1.1, 0, -0.6]} rot={0.6} />
        {k < 0 && null}
      </Out>
      <Title f={f} at={130} text="MODERN TIMES" top={150} size={110} color="#ffd34d" />
      <Title f={f} at={150} text="(1525)" top={280} size={80} color="#ffffff" />
    </AbsoluteFill>
  );
};

export const MED_SHOTS: React.FC<SP>[] = [S00, S01, S02, S03, S04, S05, S06, S07, S08, S09, S10, S11, S12, S13, S14, S15, S16, S17, S18, S19, S20, S21, S22];
export { laugh, Haystack, Hoe };
