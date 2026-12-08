import React from "react";
import { AbsoluteFill, Audio, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { INK, Person } from "../characters/Person";
import { Fisherman, HeroFinal, HeroStreet } from "../characters/cast";
import { Bubbles, Cam, H, Layer, StormSea, Underwater, Vignette, W } from "./scenes";
import { Blur, ease, Fade, FONT, Head, NameCard, Place, Pop, Swimmer, WaterFront, Who } from "./kit";

// PART 6 — TRAINING ALONE AT SEA. Cuts follow public/audio/part6.mp3 word timings.
export const PART6_FRAMES = 3671;

const Hero: Who = (o) => <HeroFinal expression="determined" {...o} />;
const HeroSwim: Who = (o) => <HeroFinal {...o} />;

// ---------------------------------------------------------------- sets
export const DawnSea: React.FC<{ rough?: boolean; flat?: boolean; horizon?: number; sun?: number }> = ({ rough, flat, horizon = 560, sun = 0.5 }) => {
  const f = useCurrentFrame();
  const amp = rough ? 26 : flat ? 2 : 9;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, #2b3a67 0%, #7a6b9a ${30 + sun * 10}%, #f4a97f ${60 + sun * 10}%, #ffd6a5 100%)` }} />
      <Layer>
        <circle cx={1400} cy={horizon - 60 * sun} r={90} fill="#ffe3a3" opacity={0.95} />
        <rect x={0} y={horizon} width={W} height={H - horizon} fill="#3d5a80" />
        {Array.from({ length: 9 }).map((_, i) => {
          const y = horizon + 14 + i * ((H - horizon) / 9);
          const pts = Array.from({ length: 26 }).map((_, k) => `${k * 80 - 40},${y + Math.sin(k * 0.9 + f / (rough ? 6 : 12) + i) * amp * (1 + i * 0.25)}`).join(" ");
          return <polyline key={i} points={pts} stroke="#e0ecf5" strokeWidth={3 + i * 0.6} fill="none" opacity={0.35} />;
        })}
        <rect x={1340} y={horizon} width={120} height={H - horizon} fill="#ffe3a3" opacity={0.18} />
      </Layer>
    </AbsoluteFill>
  );
};

// Pier seen from the side: deck above the water, pillars going down.
export const PierSide: React.FC<{ deckY?: number; waterY?: number; x0?: number }> = ({ deckY = 380, waterY = 560, x0 = 0 }) => (
  <Layer>
    {Array.from({ length: 14 }).map((_, i) => <rect key={i} x={x0 + 40 + i * 150} y={deckY} width={34} height={H} fill="#6b4a2b" stroke={INK} strokeWidth={5} />)}
    <rect x={x0} y={deckY - 30} width={W * 2} height={40} fill="#8a6240" stroke={INK} strokeWidth={6} />
    {Array.from({ length: 30 }).map((_, i) => <line key={`r${i}`} x1={x0 + i * 70} y1={deckY - 30} x2={x0 + i * 70} y2={deckY + 10} stroke={INK} strokeWidth={3} opacity={0.5} />)}
  </Layer>
);

// Underwater: a row of wooden pillars, numbered, 10 m apart.
export const Pillars: React.FC<{ offset: number; dark?: number; numbers?: boolean }> = ({ offset, dark = 0.25, numbers = true }) => (
  <AbsoluteFill>
    <Underwater darkness={dark} />
    <Layer>
      {Array.from({ length: 16 }).map((_, i) => {
        const x = 200 + i * 420 - offset;
        if (x < -100 || x > W + 100) return null;
        return (
          <g key={i}>
            <rect x={x - 30} y={-20} width={60} height={H + 40} fill="#4a3826" stroke={INK} strokeWidth={6} />
            {Array.from({ length: 6 }).map((_, k) => <ellipse key={k} cx={x + (k % 2 ? 14 : -12)} cy={120 + k * 150} rx={10} ry={16} fill="#2f5d50" opacity={0.7} />)}
            {numbers && <text x={x} y={H - 60} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={54} fill="#fff" opacity={0.8}>{i + 1}</text>}
          </g>
        );
      })}
      <rect x={0} y={H - 30} width={W} height={30} fill="#8a7a5a" />
    </Layer>
  </AbsoluteFill>
);

const Warning: React.FC<{ at?: number }> = ({ at = 0 }) => {
  const f = useCurrentFrame();
  const o = ease(f, at, at + 8);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 40, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ background: "#ffd60a", color: INK, border: `6px solid ${INK}`, padding: "14px 34px", fontFamily: FONT, fontWeight: 900, fontSize: 44, letterSpacing: 1, boxShadow: `8px 8px 0 ${INK}` }}>
        ⚠ NEVER TRAIN BREATH-HOLDING ALONE
      </div>
    </div>
  );
};

const Bucket: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d="M -170 -120 L 170 -120 L 130 140 L -130 140 Z" fill="#8a9bb0" stroke={INK} strokeWidth={8} />
      <ellipse cx={0} cy={-120} rx={170} ry={36} fill="#bde8ff" stroke={INK} strokeWidth={8} />
      {[[-80, -126], [10, -118], [80, -128]].map(([cx, cy], i) => <rect key={i} x={cx - 26} y={cy - 18 + Math.sin(f / 9 + i) * 2} width={52} height={36} rx={6} fill="#e8f8ff" stroke="#8fc6e6" strokeWidth={4} transform={`rotate(${i * 20 - 15} ${cx} ${cy})`} />)}
      <path d="M -150 -100 Q 0 -260 150 -100" stroke={INK} strokeWidth={8} fill="none" />
    </g>
  );
};

const BpmCounter: React.FC<{ dur: number; from: number; to: number }> = ({ dur, from, to }) => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [10, dur - 20], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const period = (60 / v) * 30;
  const beat = Math.max(0, 1 - ((f % period) / period) * 5);
  return (
    <AbsoluteFill style={{ background: "#071a1f" }}>
      <Layer>
        <g transform={`translate(700 520) scale(${3.2 * (1 + beat * 0.12)})`}><path d="M 0 40 C -90 -20 -60 -90 0 -50 C 60 -90 90 -20 0 40 Z" fill="#e63946" stroke={INK} strokeWidth={6} /></g>
      </Layer>
      <div style={{ position: "absolute", left: 1040, top: 340, color: "#2ef2a0", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 260, fontWeight: 700 }}>{v}</div>
      <div style={{ position: "absolute", left: 1080, top: 640, color: "#2ef2a0", fontFamily: FONT, fontSize: 60, fontWeight: 700 }}>BPM</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const shots: Shot[] = [
  // "19 days."
  { from: 0, to: 87, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#2b3a67" }} />
      <Pop text="19 DAYS" x={960} y={500} size={220} color="#fff" at={0} mono />
      <Pop text="UNTIL THE FINALS" x={960} y={690} size={60} color="#ffd166" at={8} />
    </Cam>
  ) },
  // "5 a.m. The harbor."
  { from: 87, to: 160, el: (d) => (
    <Cam dur={d} z={[1.1, 1.0]}>
      <DawnSea sun={0.1} />
      <PierSide deckY={600} x0={-200} />
      <Layer><Place x={600} y={575} s={0.5}><Hero expression="neutral" /></Place></Layer>
      <WaterFront y={700} color="#3d5a80" opacity={0.9} />
      <Pop text="5:00 AM" x={360} y={150} size={90} color="#fff" at={2} mono />
    </Cam>
  ) },
  // "The water is 11 degrees."
  { from: 160, to: 245, el: (d) => <Thermo dur={d} /> },
  // "A swimming pool has walls, lines and no waves."
  { from: 245, to: 362, el: (d) => <PoolVsSea dur={d} pool /> },
  // "The sea has none of that and too much of everything else."
  { from: 362, to: 475, el: (d) => <PoolVsSea dur={d} /> },
  // "The first wave hits you in the face. You swallow half of it."
  { from: 475, to: 599, el: (d) => <WaveHit dur={d} /> },
  // "You swim 200 meters and crawl out onto the rocks."
  { from: 599, to: 715, el: (d) => <Rocks dur={d} /> },
  // "Coughing, you go back in."
  { from: 715, to: 802, el: (d) => <Cough dur={d} /> },
  // "14 days. Every morning, a bucket of ice water."
  { from: 802, to: 938, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #3d4a6b, #1d2438)" }} />
      <Layer><Bucket x={960} y={720} s={1.5} /></Layer>
      <Pop text="14 DAYS" x={960} y={170} size={120} color="#fff" at={0} mono />
      <Pop text="ICE WATER" x={1500} y={460} size={70} color={INK} bg="#bde8ff" at={80} rot={6} />
    </Cam>
  ) },
  // "You put your face in and count."
  { from: 938, to: 1001, el: (d) => <FaceIn dur={d} /> },
  // "Cold water triggers the dive reflex. The colder it is, the faster your heart slows down."
  { from: 1001, to: 1170, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Underwater darkness={0.1} />
      <NameCard title="DIVE REFLEX" sub="colder = slower heart" color="#1f4e8c" at={6} />
      <Head cx={1300} cy={480} s={2.4}><Hero expression="calm" /></Head>
      <Bubbles x={1300} y={560} count={8} seed="dr" spread={20} />
    </Cam>
  ) },
  // "Your heart rate drops from 72 to 51."
  { from: 1170, to: 1288, el: (d) => <BpmCounter dur={d} from={72} to={51} /> },
  // "11 days. Under the pier."
  { from: 1288, to: 1360, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <DawnSea sun={0.5} horizon={400} />
      <PierSide deckY={380} />
      <WaterFront y={560} color="#3d5a80" />
      <Pop text="11 DAYS" x={960} y={170} size={120} color="#fff" at={0} mono />
    </Cam>
  ) },
  // "There's a line of wooden pillars, 10 meters apart. One breath."
  { from: 1360, to: 1481, el: (d) => (
    <Cam dur={d} z={[1.0, 1.04]}>
      <PillarRun dur={d} speed={3} />
      <Pop text="10 m" x={410} y={480} size={80} color="#fff" at={30} mono />
      <Pop text="1 BREATH" x={1500} y={150} size={80} color="#fff" bg="#1f4e8c" at={84} />
    </Cam>
  ) },
  // "How many pillars? Day 1: 3 pillars. Day 4: 6. Day 7: 10."
  { from: 1481, to: 1705, el: (d) => <PillarDays dur={d} /> },
  // "5 days. You push for 11 pillars, then 12, and somewhere between 12 and 13..."
  { from: 1705, to: 1903, el: (d) => <Push dur={d} /> },
  // "...the world goes quiet. No pain. No warning."
  { from: 1903, to: 2032, el: (d) => <GoesQuiet dur={d} /> },
  // "You just switch off."
  { from: 2032, to: 2084, el: () => <AbsoluteFill style={{ background: "#05070d" }} /> },
  // "It's called shallow water blackout..."
  { from: 2084, to: 2257, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#0b1426" }} />
      <div style={{ position: "absolute", left: 160, top: 200, right: 160, fontFamily: FONT, color: "#fff", textAlign: "center" }}>
        <div style={{ fontSize: 110, fontWeight: 900, color: "#ff6b6b" }}>SHALLOW WATER</div>
        <div style={{ fontSize: 110, fontWeight: 900, color: "#ff6b6b" }}>BLACKOUT</div>
        <div style={{ fontSize: 48, marginTop: 50, opacity: 0.9 }}>oxygen runs out before the brain notices</div>
      </div>
      <Warning at={20} />
    </Cam>
  ) },
  // "It is the reason freedivers never ever train alone."
  { from: 2257, to: 2376, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <DawnSea sun={0.6} />
      <Layer>
        <Place x={760} y={760} s={0.8}><Person skin="#e8c3a0" hairStyle="swimcap" hairAccent="#ef476f" top="wetsuit" topColor="#222" bottom="wetsuit" bottomColor="#222" expression="calm" armPose="point" /></Place>
        <Place x={1160} y={760} s={0.8} flip><Person skin="#8d5a3b" hairStyle="swimcap" hairAccent="#4cc9f0" top="wetsuit" topColor="#222" bottom="wetsuit" bottomColor="#222" expression="kind" /></Place>
      </Layer>
      <WaterFront y={700} color="#3d5a80" />
      <Pop text="BUDDY SYSTEM" x={960} y={180} size={90} color="#fff" bg="#2a9d8f" at={4} />
      <Warning at={0} />
    </Cam>
  ) },
  // "You were alone, but an old fisherman on the pier was watching the bubbles."
  { from: 2376, to: 2503, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} origin="30% 40%">
      <DawnSea sun={0.6} horizon={400} />
      <PierSide deckY={380} />
      <Layer><Place x={500} y={352} s={0.8}><Fisherman expression="worried" lookX={1} /></Place></Layer>
      <WaterFront y={560} color="#3d5a80" />
      <Bubbles x={1200} y={640} count={10} seed="fb" spread={60} />
    </Cam>
  ) },
  // "When they stopped, he jumped."
  { from: 2503, to: 2567, el: (d) => <Jump dur={d} /> },
  // "You wake up on the wooden boards, face in the sun, a stranger shouting at you..."
  { from: 2567, to: 2808, el: (d) => <WakeOnPier dur={d} /> },
  // "You know exactly what he's saying."
  { from: 2808, to: 2865, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><DawnSea sun={0.7} /></Blur>
      <Head cx={960} cy={500} s={2.8}><HeroStreet top="wetsuit" topColor="#15161c" topAccent="#2ec4b6" bottom="wetsuit" expression="sad" goggles={undefined} lookX={0.5} /></Head>
      <Warning at={6} />
    </Cam>
  ) },
  // "The next morning, he's on the pier again at 5 a.m. With a thermos and a stopwatch."
  { from: 2865, to: 3029, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <DawnSea sun={0.15} horizon={400} />
      <PierSide deckY={380} />
      <Layer>
        <Place x={760} y={352} s={1.1}><Fisherman expression="kind" /></Place>
      </Layer>
      <WaterFront y={560} color="#3d5a80" />
      <Pop text="5:00 AM" x={1460} y={170} size={90} color="#fff" at={4} mono />
      <Pop text="THERMOS" x={600} y={440} size={50} color={INK} bg="#fff" at={70} />
      <Pop text="STOPWATCH" x={940} y={440} size={50} color={INK} bg="#fff" at={80} />
    </Cam>
  ) },
  // "He doesn't say a word. He just sits there. You go in, he watches. Every single day."
  { from: 3029, to: 3246, el: (d) => <Watches dur={d} /> },
  // "One day left. The sea is perfectly flat. You swim out further than you ever have."
  { from: 3246, to: 3421, el: (d) => <FlatSea dur={d} /> },
  // "Take one long breath and sink"
  { from: 3421, to: 3507, el: (d) => <SinkDown dur={d} /> },
  // "down here. It's quiet again."
  { from: 3507, to: 3573, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Underwater darkness={0.4} />
      <Head cx={960} cy={520} s={2.6}><HeroSwim expression="calm" goggles="taped" gogglesOnEyes /></Head>
      <Bubbles x={960} y={600} count={4} seed="qa" spread={10} />
    </Cam>
  ) },
  // "Tomorrow, the whole city will be watching."
  { from: 3573, to: PART6_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1330, #2d3f6e)" }} />
      <Layer>
        {Array.from({ length: 40 }).map((_, i) => <rect key={i} x={i * 50} y={560 - (i * 37) % 260} width={44} height={600} fill="#121b3a" />)}
        {Array.from({ length: 140 }).map((_, i) => <rect key={`w${i}`} x={10 + random(`cw${i}`) * 1900} y={420 + random(`ch${i}`) * 400} width={10} height={14} fill="#4cc9f0" opacity={0.7} />)}
      </Layer>
      <Pop text="TOMORROW" x={960} y={220} size={120} color="#fff" at={6} />
      <Pop text="● LIVE" x={960} y={360} size={70} color="#fff" bg="#d62839" at={40} />
      <Fade dur={d} outF={14} />
    </Cam>
  ) },
];

// ---------------------------------------------------------------- shot components
const Cough: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <DawnSea rough sun={0.4} />
      <Layer>
        <path d="M 0 900 Q 300 760 700 820 L 900 1080 L 0 1080 Z" fill="#4a4a55" stroke={INK} strokeWidth={8} />
        <Place x={420 + ease(f, 30, 80) * 500} y={850} s={0.9}><Hero expression="worried" walk={f > 30 ? 1 : 0} /></Place>
      </Layer>
      <Pop text="*cough*" x={600} y={260} size={70} color={INK} bg="#fff" at={4} rot={-6} />
      <Pop text="AGAIN" x={1400} y={260} size={90} color="#fff" bg="#e76f51" at={40} />
    </Cam>
  );
};

const Thermo: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const lvl = interpolate(f, [0, 22], [0.7, 0.28], { extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <DawnSea sun={0.2} />
      <Layer>
        <g transform="translate(960 560)">
          <rect x={-50} y={-380} width={100} height={640} rx={50} fill="#fff" stroke={INK} strokeWidth={8} />
          <circle cx={0} cy={300} r={100} fill="#4cc9f0" stroke={INK} strokeWidth={8} />
          <rect x={-26} y={-340 + (1 - lvl) * 600} width={52} height={lvl * 600 + 60} fill="#4cc9f0" />
        </g>
      </Layer>
      <Pop text="11°C" x={1400} y={480} size={200} color="#fff" bg="#1f4e8c" at={22} mono />
    </Cam>
  );
};

const PoolVsSea: React.FC<{ dur: number; pool?: boolean }> = ({ dur, pool }) => (
  <Cam dur={dur} z={[1.0, 1.06]}>
    {pool ? (
      <AbsoluteFill style={{ background: "#2fb3d6" }}>
        <Layer>
          {Array.from({ length: 6 }).map((_, i) => <rect key={i} x={0} y={180 + i * 150} width={W} height={8} fill="#1f4e8c" opacity={0.4} />)}
          <rect x={0} y={0} width={W} height={60} fill="#f3f6f7" />
          <rect x={0} y={H - 60} width={W} height={60} fill="#f3f6f7" />
        </Layer>
        <Pop text="WALLS" x={400} y={160} size={70} color={INK} bg="#fff" at={14} />
        <Pop text="LINES" x={960} y={160} size={70} color={INK} bg="#fff" at={50} />
        <Pop text="NO WAVES" x={1520} y={160} size={70} color={INK} bg="#fff" at={70} />
      </AbsoluteFill>
    ) : (
      <AbsoluteFill>
        <DawnSea rough sun={0.3} horizon={360} />
        <StormSea horizon={500} big />
        <Pop text="WIND" x={380} y={200} size={70} color="#fff" bg="#e76f51" at={36} rot={-6} />
        <Pop text="CURRENT" x={960} y={160} size={70} color="#fff" bg="#e76f51" at={50} />
        <Pop text="COLD" x={1540} y={220} size={70} color="#fff" bg="#e76f51" at={64} rot={6} />
      </AbsoluteFill>
    )}
  </Cam>
);

const WaveHit: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 6, 26);
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <DawnSea rough sun={0.3} horizon={300} />
      <Head cx={960} cy={520} s={2.8} rot={t * 12}><HeroSwim expression={f > 26 ? "worried" : "determined"} gogglesOnEyes /></Head>
      <Layer>
        <path d={`M ${-200 + t * 1200} 200 Q ${200 + t * 1200} 100 ${600 + t * 1200} 400 L ${600 + t * 1200} 1100 L ${-200 + t * 1200} 1100 Z`} fill="#e0ecf5" opacity={0.85 * (1 - ease(f, 26, 50))} />
      </Layer>
      <WaterFront y={760} color="#3d5a80" />
      <Pop text="*GULP*" x={1480} y={220} size={90} color={INK} bg="#fff" at={40} rot={6} />
    </Cam>
  );
};

const Rocks: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea rough sun={0.4} horizon={420} />
      <Layer>
        <Swimmer who={HeroSwim} x={200 + Math.min(f, 70) * 9} y={700} s={0.5} water="#3d5a80" />
        <path d="M 1300 1080 L 1360 760 Q 1600 640 1920 700 L 1920 1080 Z" fill="#4a4a55" stroke={INK} strokeWidth={8} />
        {f > 70 && <Place x={1520} y={760} s={0.8} rot={-30}><Hero expression="worried" armPose="reach" /></Place>}
      </Layer>
      <Pop text="200 m" x={600} y={200} size={100} color="#fff" at={6} mono />
    </Cam>
  );
};

const FaceIn: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #3d4a6b, #1d2438)" }} />
      <Layer>
        <Place x={1140} y={1010} s={1.4} rot={-48}><HeroStreet top="tshirt" topColor="#2b3a55" expression="calm" goggles={undefined} /></Place>
        <Bucket x={780} y={860} s={1.2} />
      </Layer>
      <Pop text={`${Math.floor(f / 30) + 1}…`} x={1500} y={200} size={110} color="#fff" at={0} mono />
    </Cam>
  );
};

const PillarRun: React.FC<{ dur: number; speed: number; dark?: number }> = ({ speed, dark = 0.25 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Pillars offset={f * speed} dark={dark} />
      <Layer><Swimmer who={HeroSwim} x={760} y={540} s={0.6} water="rgba(0,0,0,0)" props={{ expression: "calm", goggles: "taped" }} /></Layer>
      <Bubbles x={860} y={520} count={6} seed="pr" spread={20} />
    </AbsoluteFill>
  );
};

const PillarDays: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const day = f < 97 ? 1 : f < 147 ? 4 : 7;
  const count = f < 65 ? 0 : f < 127 ? 3 : f < 181 ? 6 : 10;
  return (
    <Cam dur={dur} z={[1.0, 1.04]}>
      <PillarRun dur={dur} speed={6} />
      <Pop key={`d${day}`} text={`DAY ${day}`} x={360} y={160} size={90} color="#fff" bg="#1f4e8c" at={day === 1 ? 34 : day === 4 ? 97 : 147} />
      {count > 0 && <Pop key={`c${count}`} text={`${count} PILLARS`} x={1460} y={160} size={90} color={INK} bg="#ffd166" at={count === 3 ? 65 : count === 6 ? 127 : 181} />}
    </Cam>
  );
};

const Push: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const n = f < 85 ? 11 : 12;
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <PillarRun dur={dur} speed={4} dark={interpolate(f, [0, dur], [0.3, 0.6])} />
      <Pop text="5 DAYS" x={360} y={160} size={90} color="#fff" at={0} mono />
      <Pop key={n} text={`${n}`} x={1500} y={170} size={140} color="#fff" bg="#e76f51" at={n === 11 ? 30 : 85} mono />
      {f > 140 && <Pop text="12 … 13" x={1500} y={380} size={80} color="#fff" at={140} mono />}
    </Cam>
  );
};

const GoesQuiet: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 0, dur);
  return (
    <AbsoluteFill style={{ filter: `grayscale(${t}) blur(${t * 6}px)` }}>
      <Cam dur={dur} z={[1.1, 1.25]}>
        <Pillars offset={1600 + f * 0.6} dark={0.6 + t * 0.3} numbers={false} />
        <Layer><g transform={`rotate(${t * 20} 760 540)`}><Swimmer who={HeroSwim} x={760} y={540} s={0.6} water="rgba(0,0,0,0)" props={{ expression: "calm", goggles: "taped", armPose: "down", kick: false }} /></g></Layer>
      </Cam>
      <AbsoluteFill style={{ background: "#05070d", opacity: t * 0.85 }} />
      <Pop text="no pain" x={700} y={540} size={60} color="#fff" at={40} />
      <Pop text="no warning" x={1250} y={620} size={60} color="#fff" at={78} />
    </AbsoluteFill>
  );
};

const Jump: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 6, 30);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea sun={0.6} horizon={400} />
      <PierSide deckY={380} />
      <Layer>
        {f < 34 && <Place x={500 + t * 500} y={352 + Math.sin(t * Math.PI) * -120 + t * 300} s={0.8} rot={t * 120}><Fisherman expression="scared" leftHand={undefined} rightHand={undefined} armPose="raise" /></Place>}
      </Layer>
      <WaterFront y={560} color="#3d5a80" />
      {f >= 30 && <Layer>{Array.from({ length: 10 }).map((_, i) => <circle key={i} cx={1000 + Math.cos(i) * (f - 30) * 8} cy={560 - Math.abs(Math.sin(i * 2)) * (f - 30) * 6} r={10} fill="#e0ecf5" stroke={INK} strokeWidth={3} />)}</Layer>}
    </Cam>
  );
};

const WakeOnPier: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#8a6240" }} />
      <Layer>
        {Array.from({ length: 10 }).map((_, i) => <rect key={i} x={0} y={i * 110} width={W} height={100} fill="#a0744b" stroke="#6b4a2b" strokeWidth={6} />)}
        <circle cx={1700} cy={140} r={260} fill="#ffe3a3" opacity={0.25} />
        <Place x={950} y={640} s={1.3} rot={-90}><HeroFinal expression={f < 40 ? "calm" : "worried"} goggles={undefined} /></Place>
        <Place x={1300} y={1080} s={1.5}><Fisherman expression="stern" talk armPose="point" leftHand={undefined} rightHand={undefined} /></Place>
      </Layer>
      <Pop text="!!!" x={1500} y={200} size={110} color="#fff" bg="#e63946" at={60} />
      <Pop text="#@%&!" x={1650} y={380} size={70} color={INK} bg="#fff" at={100} rot={8} />
      <Warning at={120} />
    </Cam>
  );
};

const Watches: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const day = 18 - Math.min(17, Math.floor(f / 13));
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea sun={0.3 + (f % 60) / 200} horizon={400} />
      <PierSide deckY={380} />
      <Layer>
        <Place x={600} y={352} s={0.95}><Fisherman expression="kind" lookX={1} /></Place>
        <Bubbles x={1300} y={700} count={8} seed="wb" spread={40} />
      </Layer>
      <WaterFront y={560} color="#3d5a80" />
      <Pop text={`${day} DAYS LEFT`} x={1460} y={170} size={80} color="#fff" at={0} mono />
    </Cam>
  );
};

const FlatSea: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <DawnSea flat sun={0.8} />
      <Layer><Swimmer who={HeroSwim} x={1500 - f * 4} y={640} s={0.35} dir={-1} water="#3d5a80" /></Layer>
      <Pop text="1 DAY LEFT" x={960} y={160} size={100} color="#fff" at={0} mono />
      <Pop text="FLAT" x={960} y={860} size={80} color="#fff" at={40} />
    </Cam>
  );
};

const SinkDown: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <Underwater darkness={interpolate(f, [0, dur], [0.1, 0.4])} lookUp />
      <Layer><Place x={960} y={600 + f * 4} s={0.9}><HeroSwim expression="calm" goggles="taped" gogglesOnEyes armPose="raise" /></Place></Layer>
      <Bubbles x={960} y={300 + f * 4} count={5} seed="sd" spread={10} />
    </Cam>
  );
};

export const Part6: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.4} />
    <Audio src={staticFile("audio/part6.mp3")} />
  </AbsoluteFill>
);
