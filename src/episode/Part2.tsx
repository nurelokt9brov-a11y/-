import React from "react";
import { AbsoluteFill, Audio, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK, Person, PersonProps } from "../characters/Person";
import { Coach, Fish, HeroAcademy, Machine, Ryder, Sprinter, StudentA, StudentB } from "../characters/cast";
import { AcademyPool, Cam, Flash, H, Layer, Underwater, Vignette, W, Bubbles } from "./scenes";
import { Bag, Blur, Crowd, ease, Fade, FONT, Hallway, Head, NameCard, Paper, PhoneSmall, Place, PoolEdge, Pop, RaceTop, Stamp, Swimmer, Towel, WaterFront, Who } from "./kit";

// PART 2 — THE ACADEMY. Cuts follow the word timings of public/audio/part2.mp3.
export const PART2_FRAMES = 3059;

const Hero: Who = (o) => <HeroAcademy {...o} />;
const OtherA: Who = (o) => <Person skin="#e8c3a0" hair="#7b3f1d" hairStyle="swimcap" hairAccent="#ffd166" bottom="jammers" bottomColor="#118ab2" {...o} />;
const OtherB: Who = (o) => <Person skin="#c98e66" hair="#140d0b" hairStyle="swimcap" hairAccent="#ef476f" bottom="jammers" bottomColor="#ef476f" {...o} />;

// ---------------------------------------------------------------- local sets
const RECORD_NAMES = ["RYDER", "RYDER", "RYDER", "M. OKAFOR", "RYDER", "J. LIND", "RYDER", "RYDER", "T. VEGA", "RYDER", "RYDER", "S. PARK"];
const EVENTS = ["50 FREE", "100 FREE", "200 FREE", "50 FLY", "100 BACK", "UNDERWATER", "400 IM", "1500 FREE", "50 BREAST", "100 FLY", "OPEN WATER", "RELAY"];

const RecordWall: React.FC<{ dur: number; ryder?: boolean; tilt?: boolean }> = ({ dur, ryder, tilt = true }) => {
  const f = useCurrentFrame();
  const wallH = 2300;
  const ty = tilt ? interpolate(f, [0, dur], [-(wallH - H), 0], { extrapolateRight: "clamp" }) : -600 + Math.sin(f / 60) * 10;
  const tx = ryder ? interpolate(f, [0, dur], [0, -400]) : 0;
  const sweep = ryder ? (f * 2.2) % 14 : -1;
  return (
    <AbsoluteFill style={{ background: "#13315c", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: tx - 100, top: ty, width: W + 600, height: wallH, background: "linear-gradient(180deg, #1f4e8c, #13315c)" }}>
        <div style={{ position: "absolute", top: 60, width: W + 600, textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 110, color: "#ffd166", letterSpacing: 18, textShadow: `0 8px 0 ${INK}` }}>ACADEMY RECORDS</div>
        {Array.from({ length: 12 * 7 }).map((_, i) => {
          const c = i % 7;
          const r = Math.floor(i / 7);
          const name = ryder ? "RYDER" : RECORD_NAMES[(i * 5) % RECORD_NAMES.length];
          const lit = ryder && Math.floor(sweep) === r;
          return (
            <div key={i} style={{ position: "absolute", left: 80 + c * 340, top: 250 + r * 170, width: 300, height: 140, background: lit ? "#fff3b0" : "linear-gradient(180deg, #ffe08a, #d4a017)", border: `5px solid ${INK}`, borderRadius: 10, fontFamily: FONT, textAlign: "center", boxShadow: lit ? "0 0 40px #ffd166" : "none" }}>
              <div style={{ fontSize: 22, fontWeight: 800, color: "#6b4a00", marginTop: 14 }}>{EVENTS[(i + r) % EVENTS.length]}</div>
              <div style={{ fontSize: 40, fontWeight: 900, color: name === "RYDER" ? "#a4161a" : INK }}>{name}</div>
              <div style={{ fontSize: 20, fontWeight: 700, color: "#6b4a00" }}>{`${20 + ((i * 7) % 40)}.${(i * 13) % 100}`}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

const Cork: React.FC = () => (
  <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #d8a86a, #a8743c)" }}>
    <Layer>
      {Array.from({ length: 300 }).map((_, i) => <circle key={i} cx={random(`k${i}`) * W} cy={random(`kk${i}`) * H} r={2 + random(`kr${i}`) * 3} fill="#8a5a2b" opacity={0.35} />)}
    </Layer>
  </AbsoluteFill>
);

const RANK_TOP = ["1.  RYDER", "2.  THE SPRINTER", "3.  THE FISH", "4.  THE MACHINE", "5.  M. OKAFOR", "6.  J. LIND", "7.  T. VEGA", "8.  S. PARK", "9.  A. NOVAK"];
const RANK_BOTTOM = ["195. K. MORENO", "196. L. CHEN", "197. D. BAKER", "198. R. SATO", "199. P. HUGHES", "200. YOU"];

const Clock: React.FC<{ from?: number; speed?: number; x?: number; y?: number; stopAt?: number }> = ({ from = 0, speed = 1, x = 1700, y = 70, stopAt = 1e9 }) => {
  const f = useCurrentFrame();
  const t = Math.min(stopAt, from + (f / 30) * speed);
  return (
    <div style={{ position: "absolute", left: x - 170, top: y - 40, width: 340, height: 90, background: "#111522", border: `6px solid ${INK}`, borderRadius: 12, color: "#ffd166", fontFamily: "DejaVu Sans Mono, monospace", fontWeight: 700, fontSize: 64, textAlign: "center", lineHeight: "90px" }}>
      {`0:${String(Math.floor(t)).padStart(2, "0")}.${String(Math.floor((t % 1) * 10))}`}
    </div>
  );
};

const BackOfHead: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle r={46} fill="#2a2230" stroke={INK} strokeWidth={6} />
    <path d="M -40 -20 L -30 -60 L -10 -40 L 5 -66 L 20 -42 L 40 -56 L 38 -20" fill="#2a2230" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <line x1={-46} y1={-6} x2={46} y2={-6} stroke="#2b2b36" strokeWidth={7} />
  </g>
);

const Blocks: React.FC<{ y: number; xs: number[] }> = ({ y, xs }) => (
  <>
    {xs.map((x) => (
      <g key={x}>
        <path d={`M ${x - 60} ${y} L ${x + 60} ${y - 14} L ${x + 60} ${y + 40} L ${x - 60} ${y + 40} Z`} fill="#f1f3f5" stroke={INK} strokeWidth={5} />
        <rect x={x - 60} y={y + 40} width={120} height={20} fill="#1f4e8c" stroke={INK} strokeWidth={4} />
      </g>
    ))}
  </>
);

const Splash: React.FC<{ x: number; y: number; at: number; size?: number }> = ({ x, y, at, size = 1 }) => {
  const f = useCurrentFrame();
  const t = (f - at) / 18;
  if (t < 0 || t > 1) return null;
  return (
    <g opacity={1 - t}>
      {Array.from({ length: 10 }).map((_, i) => {
        const a = Math.PI * (1.1 + (i / 9) * 0.8);
        const d = t * 140 * size;
        return <circle key={i} cx={x + Math.cos(a) * d} cy={y + Math.sin(a) * d + t * t * 120} r={(10 - t * 6) * size} fill="#e6fbff" stroke={INK} strokeWidth={3} />;
      })}
      <ellipse cx={x} cy={y} rx={t * 160 * size} ry={t * 30 * size} fill="none" stroke="#fff" strokeWidth={6} />
    </g>
  );
};

export const Poster: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: 560, top: 110, width: 800, height: 860, background: "#0b3954", border: `8px solid ${INK}`, borderRadius: 10, overflow: "hidden", fontFamily: FONT, boxShadow: "18px 18px 0 rgba(0,0,0,0.25)" }}>
      <div style={{ position: "absolute", top: 40, width: "100%", textAlign: "center", color: "#ffd166", fontSize: 120, fontWeight: 900, letterSpacing: 10 }}>FINALS</div>
      <div style={{ position: "absolute", top: 190, width: "100%", textAlign: "center", color: "#fff", fontSize: 50, fontWeight: 800 }}>OPEN WATER · 2 KM</div>
      <svg width={800} height={500} style={{ position: "absolute", top: 330 }} viewBox="0 0 800 500">
        <rect width={800} height={500} fill="#087e8b" />
        <circle cx={600} cy={90} r={60} fill="#ffd166" />
        {[0, 1, 2, 3, 4].map((i) => (
          <path key={i} d={`M -40 ${180 + i * 70} ${Array.from({ length: 12 }).map((_, k) => `q 40 ${-26 + Math.sin(f / 8 + k + i) * 6} 80 0`).join(" ")}`} stroke="#bff0ff" strokeWidth={8} fill="none" />
        ))}
      </svg>
      <Pop text="REAL SEA" x={400} y={790} size={70} color="#fff" bg="#d62839" at={at} rot={-4} />
    </div>
  );
};

const Wallet: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Layer>
      <g transform={`translate(960 ${640 + Math.sin(f / 15) * 4})`}>
        <circle cx={-330} cy={140} r={70} fill="#f6e7d8" stroke={INK} strokeWidth={8} />
        <circle cx={330} cy={140} r={70} fill="#f6e7d8" stroke={INK} strokeWidth={8} />
        <path d="M -300 -120 L 300 -120 L 310 160 L -310 160 Z" fill="#6b4226" stroke={INK} strokeWidth={10} strokeLinejoin="round" />
        <path d="M -280 -100 L 280 -100 L 280 -30 L -280 -30 Z" fill="#4a2c19" />
        <line x1={0} y1={-120} x2={0} y2={160} stroke={INK} strokeWidth={6} />
        {[[-120, 60], [-60, 90], [120, 70]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={30} fill="#c9a227" stroke={INK} strokeWidth={5} />)}
      </g>
    </Layer>
  );
};

const GogglesShop: React.FC = () => (
  <AbsoluteFill style={{ background: "#f2efe6" }}>
    <Layer>
      {Array.from({ length: 22 * 12 }).map((_, i) => <circle key={i} cx={40 + (i % 22) * 88} cy={40 + Math.floor(i / 22) * 88} r={8} fill="#d8d1bf" />)}
      {[360, 960, 1560].map((x, i) => (
        <g key={x} transform={`translate(${x} 470)`}>
          <rect x={-200} y={-260} width={400} height={500} rx={20} fill="#fff" stroke={INK} strokeWidth={8} />
          <rect x={-200} y={-260} width={400} height={80} rx={20} fill={["#ef476f", "#118ab2", "#06d6a0"][i]} stroke={INK} strokeWidth={8} />
          <text x={0} y={-205} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">PRO RACE</text>
          <g transform="translate(0 20) scale(3.2)"><Goggles r={46} kind="new" onForehead={false} /></g>
        </g>
      ))}
    </Layer>
  </AbsoluteFill>
);

const Night: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1330 0%, #1b2a55 70%, #2d3f6e 100%)" }}>
    <Layer>
      {Array.from({ length: 40 }).map((_, i) => <rect key={i} x={i * 50} y={560 - (i * 37) % 260} width={44} height={600} fill="#121b3a" />)}
      {Array.from({ length: 90 }).map((_, i) => <rect key={`w${i}`} x={10 + random(`wx${i}`) * 1900} y={420 + random(`wy${i}`) * 400} width={10} height={14} fill="#ffd166" opacity={0.6} />)}
    </Layer>
  </AbsoluteFill>
);

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const champs = (expr?: PersonProps["expression"], extra: Partial<PersonProps> = {}) => [
  [Sprinter, 560], [Fish, 820], [Machine, 1100], [Ryder, 1360],
] as [Who, number][];

const shots: Shot[] = [
  // "Blue Harbor Swimming Academy,"
  { from: 0, to: 60, el: (d) => (
    <Cam dur={d} z={[1.12, 1.0]}>
      <AcademyPool />
      <PoolSwimmers />
      <Fade dur={d} inF={10} color="#f4fbff" />
    </Cam>
  ) },
  // "200 students,"
  { from: 60, to: 108, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AcademyPool />
      <Layer><Crowd n={11} rows={2} y={1060} s={0.6} seed="st" expression="smile" talk /></Layer>
      <Pop text="200" x={960} y={250} size={220} color="#fff" at={2} />
    </Cam>
  ) },
  // "a wall of records, 3 stories high,"
  { from: 108, to: 207, el: (d) => <RecordWall dur={d} /> },
  // "and a list."
  { from: 207, to: 246, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Cork />
      <PaperDrop><Paper x={560} y={80} w={800} h={920} title="MONTHLY RANKING" rows={RANK_TOP} /></PaperDrop>
    </Cam>
  ) },
  // "Every month, every swimmer is ranked."
  { from: 246, to: 352, el: (d) => (
    <Cam dur={d} z={[1.05, 1.12]} y={[0, -60]}>
      <Cork />
      <RevealPaper rows={RANK_TOP} title="MONTHLY RANKING" />
      <Pop text="EVERY MONTH" x={1560} y={200} size={60} color="#fff" bg="#1f4e8c" at={6} rot={6} />
    </Cam>
  ) },
  // "You are number 200."
  { from: 352, to: 424, el: (d) => (
    <Cam dur={d} z={[1.0, 1.25]} origin="50% 78%">
      <Cork />
      <Paper x={560} y={60} w={800} h={960} title="PAGE 12" rows={RANK_BOTTOM} highlight={5} size={44} />
      <Stamp text="LAST" x={1200} y={860} at={34} size={60} />
    </Cam>
  ) },
  // "You've been number 200 for 11 months straight."
  { from: 424, to: 533, el: () => <ElevenMonths /> },
  // "The 50 meter freestyle, the slowest of the others swims it in 30 seconds."
  { from: 533, to: 688, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <RaceTop racers={[
        { who: Ryder, lane: 0, at: (f) => Math.min(1, f / 95) },
        { who: Sprinter, lane: 1, at: (f) => Math.min(1, f / 92) },
        { who: Fish, lane: 2, at: (f) => Math.min(1, f / 97) },
        { who: Machine, lane: 3, at: (f) => Math.min(1, f / 100) },
        { who: OtherA, lane: 4, at: (f) => Math.min(1, f / 104) },
        { who: OtherB, lane: 5, at: (f) => Math.min(1, f / 110) },
      ]} />
      <Pop text="50 m FREESTYLE" x={360} y={60} size={54} color={INK} at={2} />
      <Clock x={1700} y={60} speed={8.2} stopAt={30} />
      <Pop text="0:30" x={1460} y={940} size={120} color="#fff" bg="#2a9d8f" at={110} mono />
    </Cam>
  ) },
  // "You need 41."
  { from: 688, to: 746, el: (d) => (
    <Cam dur={d} z={[1.05, 1.0]}>
      <RaceTop racers={[{ who: Hero, lane: 2, at: (f) => 0.35 + f / 400, props: { expression: "neutral" } }]} />
      <Clock x={1700} y={60} from={36} speed={1} stopAt={41} />
      <Pop text="0:41" x={960} y={830} size={170} color="#fff" bg="#d62839" at={16} mono />
    </Cam>
  ) },
  // "Your goggles have a crack running right through the left lens."
  { from: 746, to: 834, el: (d) => <CrackClose dur={d} /> },
  // "Water gets in every lap."
  { from: 834, to: 918, el: (d) => <LeakyLens dur={d} /> },
  // "New ones cost $40."
  { from: 918, to: 985, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <GogglesShop />
      <Pop text="$40" x={960} y={860} size={150} color="#fff" bg="#d62839" at={22} rot={-6} />
    </Cam>
  ) },
  // "You don't have $40."
  { from: 985, to: 1046, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#2b3a55" }} />
      <Wallet />
      <Pop text="$3.20" x={960} y={260} size={110} color="#fff" at={14} mono />
    </Cam>
  ) },
  // "You're here on a scholarship. The academy pays for you."
  { from: 1046, to: 1152, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} y={[0, -30]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Paper x={520} y={70} w={880} h={940} title="SCHOLARSHIP" rows={["Student: #200", "Fees: covered", "Lessons: covered", "Equipment: NOT covered", "Ranking must improve"]} size={46} />
      <Stamp text="PAID BY ACADEMY" x={960} y={820} at={70} size={70} color="#1f4e8c" />
    </Cam>
  ) },
  // "And everybody knows it."
  { from: 1152, to: 1210, el: (d) => <Whispers dur={d} /> },
  // "Four swimmers win everything here."
  { from: 1210, to: 1288, el: (d) => <FourChamps dur={d} /> },
  // "The sprinter."
  { from: 1288, to: 1325, el: (d) => <Intro dur={d} who={Sprinter} title="THE SPRINTER" sub="0.6 s REACTION" color="#2a9d8f" /> },
  // "He leaves the block 6 tenths of a second after the horn."
  { from: 1325, to: 1428, el: (d) => <Dive dur={d} /> },
  // "Most people haven't even heard it yet."
  { from: 1428, to: 1498, el: (d) => <NotHeard dur={d} /> },
  // "The fish."
  { from: 1498, to: 1528, el: (d) => <Intro dur={d} who={Fish} title="THE FISH" sub="ARM SPAN 2.10 m" color="#4cc9f0" headY={385} /> },
  // "His arms span 2 meters 10."
  { from: 1528, to: 1607, el: (d) => <ArmSpan dur={d} /> },
  // "One stroke and he's a body length ahead."
  { from: 1607, to: 1688, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <RaceTop lanes={3} racers={[
        { who: OtherA, lane: 0, at: (f) => 0.2 + f / 260 },
        { who: Fish, lane: 1, at: (f) => 0.2 + f / 260 + ease(f, 14, 34, 0, 0.18) },
        { who: OtherB, lane: 2, at: (f) => 0.19 + f / 262 },
      ]} />
      <Pop text="+1 BODY LENGTH" x={1240} y={300} size={70} color="#fff" bg="#4cc9f0" at={36} />
    </Cam>
  ) },
  // "The machine."
  { from: 1688, to: 1732, el: (d) => <Intro dur={d} who={Machine} title="THE MACHINE" sub="10 KM A DAY" color="#6c757d" /> },
  // "10 kilometers a day. Every day for 6 years."
  { from: 1732, to: 1856, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <RaceTop lanes={3} racers={[{ who: Machine, lane: 1, at: (f) => { const t = (f / 70) % 2; return 0.05 + (t < 1 ? t : 2 - t) * 0.9; }, dir: (f) => ((f / 70) % 2 < 1 ? 1 : -1) }]} />
      <Pop text="10 KM / DAY" x={480} y={260} size={90} color="#fff" bg="#6c757d" at={2} />
      <Pop text="EVERY DAY" x={1420} y={260} size={70} color={INK} bg="#fff" at={46} rot={4} />
      <Pop text="6 YEARS" x={960} y={860} size={150} color="#fff" bg={INK} at={79} />
    </Cam>
  ) },
  // "He has never missed a single practice."
  { from: 1856, to: 1950, el: (d) => <Attendance dur={d} /> },
  // "And Ryder."
  { from: 1950, to: 1979, el: (d) => <Intro dur={d} who={Ryder} title="RYDER" sub="No. 1 · 3 YEARS" color="#d62839" headY={350} flash /> },
  // "His name is first on every line of the record wall. 3 years running."
  { from: 1979, to: 2133, el: (d) => (
    <AbsoluteFill>
      <RecordWall dur={d} ryder tilt={false} />
      <Pop text="3 YEARS RUNNING" x={960} y={930} size={100} color="#fff" bg="#d62839" at={101} />
    </AbsoluteFill>
  ) },
  // "Today, all 4 of them are standing at the end of your lane."
  { from: 2133, to: 2245, el: (d) => <EndOfLane dur={d} /> },
  // "Nice goggles, Ryder says."
  { from: 2245, to: 2314, el: (d) => <RyderTalk dur={d} pose="point" /> },
  // "Find them in the trash?"
  { from: 2314, to: 2358, el: (d) => <OverShoulder dur={d} /> },
  // "Everyone laughs."
  { from: 2358, to: 2407, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} origin="50% 70%">
      <AcademyPool />
      <Layer>
        <Crowd n={9} y={900} s={0.5} seed="lg" expression="laugh" phones={0.3} />
        {([[StudentA, 260], [Sprinter, 560], [Fish, 820], [Ryder, 1100], [Machine, 1370], [StudentB, 1650]] as [Who, number][]).map(([C, x], i) => (
          <Place key={i} x={x} y={1080} s={0.72}><C expression={C === Machine ? "smirk" : "laugh"} seed={i * 11} /></Place>
        ))}
      </Layer>
    </Cam>
  ) },
  // "Even the coach smiles."
  { from: 2407, to: 2463, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><AcademyPool /></Blur>
      <Head cx={960} cy={480} s={2.6}><Coach expression="smile" lookX={-0.9} /></Head>
    </Cam>
  ) },
  // "Finals are in three weeks."
  { from: 2463, to: 2514, el: (d) => (
    <AbsoluteFill>
      <RyderTalk dur={d} pose="down" />
      <Pop text="3 WEEKS" x={1500} y={240} size={110} color="#fff" bg="#1f4e8c" at={22} rot={5} />
    </AbsoluteFill>
  ) },
  // "Open water. Real sea."
  { from: 2514, to: 2589, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Hallway />
      <Poster at={40} />
    </Cam>
  ) },
  // "Do us a favor. Don't drown on camera."
  { from: 2589, to: 2671, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur px={7}>
        <AcademyPool />
        <Layer><Place x={1560} y={1200} s={1.2}><StudentA armPose="phone" leftHand={<PhoneSmall />} expression="laugh" /></Place></Layer>
      </Blur>
      <Head cx={820} cy={460} s={3.0} rot={10}><Ryder talk expression="smirk" lookX={0.5} /></Head>
    </Cam>
  ) },
  // "You say nothing."
  { from: 2671, to: 2720, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Blur><PoolEdge waterY={560} /></Blur>
      <Head cx={960} cy={520} s={3.0}><Hero expression="neutral" lookX={0} /></Head>
      <WaterFront y={700} opacity={0.78} />
    </Cam>
  ) },
  // "You pull yourself out of the pool."
  { from: 2720, to: 2788, el: (d) => <ClimbOut dur={d} /> },
  // "Pick up your bag and walk to the exit."
  { from: 2788, to: 2869, el: (d) => <WalkOut dur={d} /> },
  // "Behind you, the fish throws your towel into the water."
  { from: 2869, to: 2966, el: (d) => <TowelThrow dur={d} /> },
  // "Nobody helps you get it."
  { from: 2966, to: 3018, el: (d) => <TowelFloat dur={d} /> },
  // "You don't go home."
  { from: 3018, to: PART2_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Night />
      <Layer><Place x={960} y={1000} s={1.1}><HeroAquarium /></Place></Layer>
      <Fade dur={d} outF={14} />
    </Cam>
  ) },
];

// ---------------------------------------------------------------- shot components
const PoolSwimmers: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Layer>
      {[0, 1, 2, 3].map((i) => (
        <Swimmer key={i} who={[Ryder, Sprinter, Fish, Machine][i]} x={((f * (5 + i) + i * 500) % 2300) - 180} y={548 + i * 70} s={0.22} />
      ))}
    </Layer>
  );
};

const PaperDrop: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 8, 12], [-1100, 20, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ transform: `translateY(${y}px)` }}>{children}</AbsoluteFill>;
};

const RevealPaper: React.FC<{ rows: string[]; title: string }> = ({ rows, title }) => {
  const f = useCurrentFrame();
  return <Paper x={560} y={80} w={800} h={920} title={title} rows={rows} reveal={Math.floor(f / 9) + 1} />;
};

const ElevenMonths: React.FC = () => {
  const f = useCurrentFrame();
  const months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV"];
  return (
    <Cam dur={109} z={[1.08, 1.0]}>
      <Cork />
      {months.map((m, i) => {
        const at = 6 + i * 7;
        const o = f >= at ? 1 : 0;
        return (
          <div key={m} style={{ position: "absolute", left: 140 + (i % 6) * 280, top: 120 + Math.floor(i / 6) * 450, width: 240, height: 360, opacity: o, transform: `rotate(${((i * 37) % 9) - 4}deg)`, background: "#fffdf6", border: `5px solid ${INK}`, borderRadius: 8, fontFamily: FONT, textAlign: "center", boxShadow: "8px 10px 0 rgba(0,0,0,0.2)" }}>
            <div style={{ fontSize: 40, fontWeight: 900, color: "#1f4e8c", marginTop: 20 }}>{m}</div>
            <div style={{ fontSize: 22, color: "#888", marginTop: 6 }}>RANKING</div>
            <div style={{ fontSize: 88, fontWeight: 900, color: "#d62839", marginTop: 40, fontFamily: "DejaVu Sans Mono, monospace" }}>200</div>
          </div>
        );
      })}
      <Pop text="11 MONTHS" x={1580} y={760} size={90} color="#fff" bg="#d62839" at={60} rot={-5} />
    </Cam>
  );
};

const CrackClose: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const pulse = 1 + Math.sin(f / 5) * 0.06;
  return (
    <Cam dur={dur} z={[1.0, 1.18]} origin="46% 52%">
      <Blur><PoolEdge waterY={560} /></Blur>
      <Head cx={960} cy={560} s={4.4}><Hero expression="neutral" gogglesOnEyes /></Head>
      <Layer>
        <ellipse cx={887} cy={556} rx={80 * pulse} ry={60 * pulse} fill="none" stroke="#ff3b30" strokeWidth={8} opacity={ease(f, 20, 30)} strokeDasharray="20 14" />
      </Layer>
      <WaterFront y={880} opacity={0.7} />
    </Cam>
  );
};

const LeakyLens: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const lvl = interpolate(f, [0, dur], [0.15, 0.75]);
  const cx = 910;
  const cy = 497;
  const rx = 37;
  const ry = 26;
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <Underwater />
      <Head cx={960} cy={500} s={3} rot={Math.sin(f / 10) * 3}><Hero expression="worried" gogglesOnEyes /></Head>
      <Layer>
        <defs><clipPath id="lens"><ellipse cx={cx} cy={cy} rx={rx} ry={ry} /></clipPath></defs>
        <rect x={cx - rx} y={cy + ry - lvl * ry * 2 + Math.sin(f / 4) * 2} width={rx * 2} height={ry * 2} fill="#2a8fbf" opacity={0.85} clipPath="url(#lens)" />
      </Layer>
      <Bubbles x={1000} y={620} count={14} seed="lk" spread={40} />
    </Cam>
  );
};

const Whispers: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.05]} x={[40, -40]}>
      <Hallway />
      <Layer>
        <Place x={300} y={1000} s={0.9}><StudentA talk expression="smirk" lookX={1} /></Place>
        <Place x={480} y={1000} s={0.9} flip><StudentB expression="laugh" /></Place>
        <Place x={1480} y={1000} s={0.9}><StudentB armPose="point" flip expression="smirk" hairStyle="buzz" topColor="#ef476f" /></Place>
        <Place x={1680} y={1000} s={0.9}><StudentA talk expression="laugh" topColor="#ffd166" hairStyle="curly" /></Place>
        <Place x={700 + f * 4} y={1010} s={0.95}><HeroAcademy walk={1} expression="sad" goggles="taped" /></Place>
      </Layer>
    </Cam>
  );
};

const FourChamps: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]} origin="50% 80%">
      <AcademyPool />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,20,40,0) 40%, rgba(10,20,40,0.35) 100%)" }} />
      <Layer>
        {([[Sprinter, 480, "smirk", "hips"], [Fish, 800, "neutral", "crossed"], [Machine, 1120, "stern", "crossed"], [Ryder, 1440, "smirk", "hips"]] as [Who, number, PersonProps["expression"], PersonProps["armPose"]][]).map(([C, x, e, p], i) => {
          const t = ease(f, i * 7, i * 7 + 8);
          return <g key={i} opacity={t} transform={`translate(0 ${(1 - t) * 40})`}><Place x={x} y={1080} s={1.15}><C expression={e} armPose={p} /></Place></g>;
        })}
      </Layer>
      <Pop text="4" x={960} y={150} size={160} color="#ffd166" at={30} />
    </Cam>
  );
};

const Intro: React.FC<{ dur: number; who: Who; title: string; sub: string; color: string; headY?: number; flash?: boolean }> = ({ dur, who: C, title, sub, color, headY, flash }) => (
  <Cam dur={dur} z={[1.0, 1.1]}>
    <AbsoluteFill style={{ background: `radial-gradient(circle at 60% 45%, ${color}, #13315c 75%)` }} />
    <Layer>
      {Array.from({ length: 16 }).map((_, i) => <polygon key={i} points={`1150,470 ${1150 + Math.cos(i / 2.5) * 2000},${470 + Math.sin(i / 2.5) * 2000} ${1150 + Math.cos(i / 2.5 + 0.15) * 2000},${470 + Math.sin(i / 2.5 + 0.15) * 2000}`} fill="#fff" opacity={0.06} />)}
    </Layer>
    <Head cx={1150} cy={470} s={2.6} headY={headY}><C /></Head>
    <NameCard title={title} sub={sub} color={color} at={2} />
    {flash && <Flash at={[0]} color="#ffffff" />}
  </Cam>
);

const Dive: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 26, 46);
  const x = 420 + t * 640;
  const y = 700 - Math.sin(t * Math.PI) * 160 + t * 120;
  const rot = t * 110;
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <PoolEdge waterY={760} />
      <Layer>
        <Blocks y={706} xs={[420, 900, 1380]} />
        {f < 46 && <Place x={x} y={y} s={0.8} rot={rot}><Sprinter expression="determined" goggles="new" gogglesOnEyes armPose={t > 0 ? "raise" : "reach"} /></Place>}
        <Place x={900} y={706} s={0.8}><OtherA armPose="reach" expression="neutral" /></Place>
        <Place x={1380} y={706} s={0.8}><OtherB armPose="reach" expression="neutral" /></Place>
        <Splash x={1100} y={790} at={46} size={1.3} />
      </Layer>
      <WaterFront y={790} />
      <Pop text="BEEP" x={260} y={200} size={80} color="#fff" bg="#d62839" at={8} rot={-8} />
      <Pop text="0.6 s" x={1500} y={220} size={150} color="#fff" bg="#2a9d8f" at={26} mono />
    </Cam>
  );
};

const NotHeard: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <PoolEdge waterY={860} />
      <Layer>
        {[0, 1, 2].map((i) => {
          const r = ((f * 6 + i * 120) % 400) + 40;
          return <circle key={i} cx={-100} cy={420} r={r} fill="none" stroke="#d62839" strokeWidth={10} opacity={0.6 * (1 - r / 440)} />;
        })}
        <Blocks y={806} xs={[620, 1300]} />
        <Place x={620} y={806} s={1.1}><Fish armPose="reach" expression="neutral" lookX={-0.6} /></Place>
        <Place x={1300} y={806} s={1.1}><Machine armPose="reach" expression="neutral" lookX={-0.6} /></Place>
        <Splash x={1750} y={880} at={0} size={1.6} />
      </Layer>
      <WaterFront y={880} />
      <Pop text="?" x={620} y={190} size={110} color="#fff" at={30} />
      <Pop text="?" x={1300} y={200} size={110} color="#fff" at={38} />
    </Cam>
  );
};

const ArmSpan: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 6, 26);
  return (
    <Cam dur={dur} z={[1.04, 1.0]}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #4cc9f0, #13315c 80%)" }} />
      <Layer>
        <Place x={960} y={1060} s={1.3}><Fish armPose="spread" expression="neutral" /></Place>
        <g opacity={t}>
          <line x1={960 - 330 * t} y1={480} x2={960 + 330 * t} y2={480} stroke="#fff" strokeWidth={8} />
          <path d={`M ${960 - 330 * t} 450 v 60 M ${960 + 330 * t} 450 v 60`} stroke="#fff" strokeWidth={8} />
        </g>
      </Layer>
      <Pop text="2.10 m" x={960} y={400} size={110} color="#fff" at={28} mono />
    </Cam>
  );
};

const Attendance: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const rows = Array.from({ length: 14 }).map((_, i) => `YEAR ${1 + Math.floor(i / 2.4)} · ${["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"][i % 7]}   ✓ ✓ ✓ ✓ ✓`);
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Paper x={120} y={60} w={980} h={960} title="ATTENDANCE · THE MACHINE" rows={rows} size={32} reveal={Math.floor(f / 4) + 1} />
      <Layer><Place x={1500} y={1060} s={1.25}><Machine armPose="crossed" expression="stern" /></Place></Layer>
      <Stamp text="0 MISSED" x={620} y={860} at={58} size={80} color="#2a9d8f" />
    </Cam>
  );
};

const EndOfLane: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.12]} origin="50% 40%">
    <PoolEdge waterY={700} />
    <Layer>
      {([[Sprinter, 540, "smirk"], [Fish, 800, "neutral"], [Machine, 1110, "stern"], [Ryder, 1370, "smirk"]] as [Who, number, PersonProps["expression"]][]).map(([C, x, e], i) => (
        <Place key={i} x={x} y={672} s={0.95}><C expression={e} armPose={i % 2 ? "crossed" : "hips"} /></Place>
      ))}
    </Layer>
    <WaterFront y={760} />
    <Layer><BackOfHead x={960} y={930} s={3.2} /></Layer>
  </Cam>
);

const RyderTalk: React.FC<{ dur: number; pose: PersonProps["armPose"] }> = ({ dur, pose }) => (
  <Cam dur={dur} z={[1.0, 1.1]}>
    <Blur>
      <PoolEdge waterY={900} />
      <Layer>
        <Place x={300} y={1150} s={1.1}><Fish /></Place>
        <Place x={1650} y={1150} s={1.1}><Machine /></Place>
      </Layer>
    </Blur>
    <Layer><Place x={960} y={1450} s={2.6} rot={4}><Ryder talk armPose={pose} expression="smirk" lookX={-0.3} /></Place></Layer>
  </Cam>
);

const OverShoulder: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.08]}>
    <PoolEdge waterY={640} />
    <Layer>
      <Place x={1300} y={720} s={0.55}><Hero expression="neutral" lookX={-0.8} /></Place>
    </Layer>
    <WaterFront y={700} />
    <Layer><Place x={330} y={1700} s={3.0} rot={8}><Ryder talk armPose="point" expression="smirk" /></Place></Layer>
  </Cam>
);

const ClimbOut: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 8, 44);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <PoolEdge waterY={700} />
      <Layer><Place x={960} y={1010 - t * 330} s={1.0}><Hero expression="neutral" armPose={t < 0.7 ? "raise" : "down"} /></Place></Layer>
      <WaterFront y={760} />
      <Layer>{t > 0.2 && t < 0.9 && Array.from({ length: 6 }).map((_, i) => <circle key={i} cx={930 + i * 12} cy={700 + ((f * 9 + i * 40) % 120)} r={5} fill="#bff0ff" />)}</Layer>
    </Cam>
  );
};

const ExitDoor: React.FC<{ x: number; y: number }> = ({ x, y }) => (
  <g>
    <rect x={x - 110} y={y - 330} width={220} height={330} fill="#2d3f6e" stroke={INK} strokeWidth={8} />
    <rect x={x - 90} y={y - 420} width={180} height={60} rx={8} fill="#06d6a0" stroke={INK} strokeWidth={6} />
    <text x={x} y={y - 375} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#fff">EXIT</text>
  </g>
);

const WalkOut: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.04]}>
      <PoolEdge waterY={720} />
      <Layer>
        <ExitDoor x={1640} y={690} />
        <Place x={420 + f * 7} y={700} s={0.9}><Hero walk={1} expression="neutral" rightHand={<Bag />} /></Place>
      </Layer>
      <WaterFront y={790} />
    </Cam>
  );
};

const TowelThrow: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 36, 60);
  const tx = 640 + t * 520;
  const ty = 380 - Math.sin(t * Math.PI) * 200 + t * 440;
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <PoolEdge waterY={720} />
      <Layer>
        <ExitDoor x={1640} y={690} />
        <Place x={1580 + f * 1.2} y={700} s={0.55}><Hero walk={1} expression="neutral" rightHand={<Bag />} /></Place>
        <Place x={480} y={700} s={1.0}><Fish armPose="throw" t0={28} expression="smirk" /></Place>
        <Place x={260} y={700} s={0.9}><Sprinter expression="laugh" /></Place>
        {f >= 34 && f < 62 && <g transform={`translate(${tx} ${ty}) rotate(${t * 300})`}><Towel /></g>}
        {f < 34 && <g transform="translate(560 420)"><Towel /></g>}
        <Splash x={1160} y={820} at={60} />
      </Layer>
      <WaterFront y={790} />
      {f >= 60 && <Layer><g transform={`translate(1160 ${822 + Math.sin(f / 6) * 4})`}><Towel /></g></Layer>}
    </Cam>
  );
};

const TowelFloat: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <Blur px={6}>
        <PoolEdge waterY={600} />
        <Layer>
          <Place x={300 + f * 6} y={580} s={0.9}><StudentA walk={1} expression="neutral" /></Place>
          <Place x={1500 - f * 5} y={580} s={0.9} flip><StudentB walk={1} expression="smirk" /></Place>
        </Layer>
      </Blur>
      <WaterFront y={640} />
      <Layer><g transform={`translate(960 ${700 + f * 0.6 + Math.sin(f / 7) * 6}) rotate(${Math.sin(f / 9) * 6}) scale(2.6)`}><Towel /></g></Layer>
      <WaterFront y={760} opacity={0.5} />
    </Cam>
  );
};

import { HeroAquarium } from "../characters/cast";

export const Part2: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.3} />
    <Audio src={staticFile("audio/part2.mp3")} />
  </AbsoluteFill>
);
