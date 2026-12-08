import React from "react";
import { AbsoluteFill, Audio, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK, Person } from "../characters/Person";
import { Coach, Fish, HeroFinal, HeroAcademy, Judge, Machine, Ryder, Sprinter, Starter, StudentA, StudentB, StudentC } from "../characters/cast";
import { AcademyPool, Bubbles, Cam, Flash, H, Layer, StormSky, Underwater, Vignette, W } from "./scenes";
import { Blur, Crowd, ease, FONT, Head, NameCard, PhoneSmall, Place, PoolEdge, Pop, RaceTop, Stamp, Swimmer, WaterFront, Who } from "./kit";

// PART 7 — FINALS DAY. Cuts follow public/audio/part7.mp3 timings.
export const PART7_FRAMES = 3942;

const Hero: Who = (o) => <HeroAcademy expression="calm" {...o} />;

// ---------------------------------------------------------------- sets
const Stands: React.FC<{ expression?: any; phones?: number; sign?: boolean; signDown?: number; bright?: boolean }> = ({ expression = "smile", phones = 0.2, sign, signDown = 0, bright = true }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: bright ? "linear-gradient(180deg, #1f4e8c, #2b6cb0)" : "#1a2a44" }} />
    <Layer>
      {Array.from({ length: 5 }).map((_, r) => <rect key={r} x={0} y={260 + r * 170} width={W} height={24} fill="#13315c" />)}
      {[0, 1, 2, 3].map((r) => (
        <g key={r}>
          <Crowd n={13} y={300 + r * 170 + 120} s={0.42} seed={`st${r}`} expression={expression} phones={phones} />
        </g>
      ))}
      {sign && (
        <g transform={`translate(1240 ${560 + signDown * 260})`} opacity={1 - signDown * 0.6}>
          <rect x={-170} y={-120} width={340} height={200} rx={10} fill="#fff" stroke={INK} strokeWidth={6} />
          <path d="M -110 -20 Q -40 -80 40 -20 Q -40 40 -110 -20 Z M -110 -20 L -150 -60 L -150 20 Z" fill="#4cc9f0" stroke={INK} strokeWidth={5} />
          <circle cx={10} cy={-32} r={6} fill={INK} />
          <rect x={70} y={-40} width={70} height={46} rx={8} fill="#ffd84a" stroke={INK} strokeWidth={5} />
          <text x={0} y={60} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={30} fill="#d62839">FISH BOY</text>
        </g>
      )}
    </Layer>
  </AbsoluteFill>
);

const Scoreboard: React.FC<{ rows: [string, string][]; hi?: number; title: string; at?: number }> = ({ rows, hi = -1, title, at = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0b0f1a", alignItems: "center", justifyContent: "center" }}>
      <div style={{ width: 1300, background: "#111827", border: "10px solid #2b3b55", borderRadius: 16, padding: 30, fontFamily: "DejaVu Sans Mono, monospace" }}>
        <div style={{ color: "#ffd166", fontSize: 64, fontWeight: 700, marginBottom: 20 }}>{title}</div>
        {rows.map(([n, v], i) => (
          <div key={i} style={{ display: "flex", justifyContent: "space-between", fontSize: 58, fontWeight: 700, color: i === hi ? "#0b0f1a" : "#e6edf5", background: i === hi ? "#2ef2a0" : "transparent", padding: "6px 18px", opacity: f >= at + i * 6 ? 1 : 0 }}>
            <span>{`${i + 1}. ${n}`}</span><span>{v}</span>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const LiveCounter: React.FC<{ from: number; to: number; dur: number }> = ({ from, to, dur }) => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [0, dur * 0.7], [from, to], { extrapolateRight: "clamp" }) / 10) * 10;
  return (
    <div style={{ position: "absolute", left: 60, top: 50, display: "flex", gap: 16, alignItems: "center", fontFamily: FONT }}>
      <div style={{ background: "#d62839", color: "#fff", fontWeight: 900, fontSize: 44, padding: "6px 20px", borderRadius: 8 }}>● LIVE</div>
      <div style={{ background: "rgba(0,0,0,0.6)", color: "#fff", fontWeight: 800, fontSize: 44, padding: "6px 20px", borderRadius: 8 }}>👁 {v.toLocaleString("en-US")}</div>
    </div>
  );
};

// Underwater side cut of the pool, scrolling distance markers.
const UnderLane: React.FC<{ dist: number; who: Who; props?: any; wall?: number }> = ({ dist, who, props, wall }) => {
  const f = useCurrentFrame();
  const pxPerM = 80;
  const off = dist * pxPerM;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #7cd4ef 0%, #2fa8cf 40%, #1d7fa6 100%)" }} />
      <Layer>
        <rect x={0} y={0} width={W} height={50} fill="#bff0ff" opacity={0.6} />
        {Array.from({ length: 40 }).map((_, i) => {
          const m = Math.floor(dist / 5) * 5 - 15 + i * 5;
          const x = 760 + m * pxPerM - off;
          if (x < -100 || x > W + 100 || m < 0) return null;
          return (
            <g key={i}>
              <rect x={x - 4} y={H - 120} width={8} height={80} fill="#1f4e8c" />
              {m % 25 === 0 && <text x={x} y={H - 140} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={48} fill="#fff">{m} m</text>}
            </g>
          );
        })}
        <rect x={0} y={H - 40} width={W} height={40} fill="#1f4e8c" />
        <rect x={0} y={H / 2 + 200} width={W} height={10} fill="#1f4e8c" opacity={0.4} />
        {wall !== undefined && <rect x={760 + wall * pxPerM - off} y={0} width={60} height={H} fill="#e9ecef" stroke={INK} strokeWidth={6} />}
        <Swimmer who={who} x={760} y={480} s={0.75} water="rgba(0,0,0,0)" props={{ armPose: "down", kick: true, ...props }} />
      </Layer>
      <Bubbles x={900} y={470} count={4} seed="ul" spread={10} />
    </AbsoluteFill>
  );
};

const DistRun: React.FC<{ dur: number; from: number; to: number; who: Who; props?: any; pops?: [string, number][] }> = ({ dur, from, to, who, props, pops = [] }) => {
  const f = useCurrentFrame();
  const d = interpolate(f, [0, dur], [from, to]);
  return (
    <Cam dur={dur} z={[1.0, 1.04]}>
      <UnderLane dist={d} who={who} props={props} />
      <div style={{ position: "absolute", right: 60, top: 50, background: "#111827", border: "8px solid #2b3b55", borderRadius: 12, color: "#2ef2a0", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 72, fontWeight: 700, padding: "6px 30px" }}>{`${Math.floor(d)} m`}</div>
      {pops.map(([t, at]) => <Pop key={t} text={t} x={960} y={250} size={150} color="#fff" bg="#1f4e8c" at={at} mono />)}
    </Cam>
  );
};

const BruiseBeach: React.FC<{ dark?: number }> = ({ dark = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #3b2a4f 0%, #6b4a7a 35%, #a88aa0 60%, #d8c8b0 100%)" }} />
      <Layer>
        {Array.from({ length: 7 }).map((_, i) => <ellipse key={i} cx={((i * 320 + f * 0.8) % (W + 600)) - 300} cy={120 + (i % 3) * 80} rx={300} ry={70} fill="#2b1f3d" opacity={0.55} />)}
        <rect x={0} y={520} width={W} height={280} fill="#3d5a80" />
        {Array.from({ length: 5 }).map((_, i) => <polyline key={i} points={Array.from({ length: 26 }).map((_, k) => `${k * 80 - 40},${540 + i * 55 + Math.sin(k + f / 8 + i) * 8}`).join(" ")} stroke="#cfdde3" strokeWidth={3} fill="none" opacity={0.4} />)}
        <path d={`M 0 800 Q 960 770 ${W} 800 L ${W} ${H} L 0 ${H} Z`} fill="#d9c49a" />
        {[200, 1720].map((x) => <g key={x}><rect x={x - 6} y={520} width={12} height={290} fill="#444" /><path d={`M ${x} 520 L ${x + 90} 545 L ${x} 570 Z`} fill="#ff8c42" /></g>)}
      </Layer>
      <AbsoluteFill style={{ background: "#120a1c", opacity: dark }} />
    </AbsoluteFill>
  );
};

const Wetsuit = (seed: number): React.ReactNode => {
  const r = (k: string) => random(`ws${k}${seed}`);
  return <Person seed={seed} skin={["#f6e0cc", "#e8c3a0", "#c98e66", "#8d5a3b"][Math.floor(r("s") * 4)]} hairStyle="swimcap" hairAccent={["#ffd166", "#ef476f", "#06d6a0", "#4cc9f0", "#f78c6b"][Math.floor(r("c") * 5)]} top="wetsuit" topColor="#15161c" topAccent="#555" bottom="wetsuit" bottomColor="#15161c" expression="neutral" tall={0.95 + r("t") * 0.12} bulk={0.9 + r("b") * 0.3} />;
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const shots: Shot[] = [
  // "Finals day."
  { from: 0, to: 36, el: (d) => (
    <Cam dur={d} z={[1.1, 1.0]}>
      <AcademyPool />
      <Pop text="FINALS DAY" x={960} y={280} size={150} color="#fff" bg="#d62839" at={0} />
      <Flash at={[0]} color="#ffffff" />
    </Cam>
  ) },
  // "Three events. Points from all three decide the champion."
  { from: 36, to: 147, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#13315c" }} />
      {[["50 m FREE", 360, 6], ["UNDERWATER", 960, 14], ["OPEN WATER", 1560, 22]].map(([t, x, at]) => <Pop key={t as string} text={t as string} x={x as number} y={460} size={70} color="#fff" bg="#1f4e8c" at={at as number} />)}
      <Pop text="= CHAMPION" x={960} y={700} size={110} color={INK} bg="#ffd166" at={60} />
    </Cam>
  ) },
  // "Half the city is in the stands."
  { from: 147, to: 204, el: (d) => <Cam dur={d} z={[1.06, 1.0]}><Stands /></Cam> },
  // "The other half is watching the live stream."
  { from: 204, to: 273, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Blur px={4}><Stands /></Blur>
      <LiveCounter from={12000} to={18400} dur={d} />
    </Cam>
  ) },
  // "Somebody in the third row is holding a sign."
  { from: 273, to: 351, el: (d) => <Cam dur={d} z={[1.0, 1.2]} origin="65% 55%"><Stands sign /></Cam> },
  // "A drawing of a fish with a sponge."
  { from: 351, to: 426, el: (d) => <Cam dur={d} z={[2.2, 2.4]} origin="64.5% 53%"><Stands sign /></Cam> },
  // "You put on your goggles."
  { from: 426, to: 468, el: (d) => <GogglesOn dur={d} /> },
  // "The tape is still holding."
  { from: 468, to: 528, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Blur><AcademyPool /></Blur>
      <Head cx={960} cy={560} s={4.4}><Hero expression="determined" gogglesOnEyes /></Head>
    </Cam>
  ) },
  // "Event 1. 50 meters freestyle."
  { from: 528, to: 615, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <PoolEdge waterY={780} />
      <Layer>
        {([[Sprinter, 360], [Ryder, 700], [Hero, 1040], [Fish, 1380], [Machine, 1700]] as [Who, number][]).map(([C, x], i) => <Place key={i} x={x} y={730} s={0.8}><C expression="determined" armPose="reach" /></Place>)}
      </Layer>
      <WaterFront y={800} />
      <NameCard title="EVENT 1" sub="50 m FREESTYLE" color="#1f4e8c" at={2} />
    </Cam>
  ) },
  // "The horn."
  { from: 615, to: 642, el: () => (
    <AbsoluteFill style={{ background: "#d62839", alignItems: "center", justifyContent: "center" }}>
      <Pop text="HORN!" x={960} y={540} size={220} color="#fff" at={0} />
    </AbsoluteFill>
  ) },
  // "The sprinter is off the block before the sound reaches the back row."
  { from: 642, to: 783, el: (d) => (
    <Cam dur={d} z={[1.0, 1.04]}>
      <RaceTop racers={[
        { who: Sprinter, lane: 0, at: (f) => Math.min(1, 0.02 + f / 150) },
        { who: Ryder, lane: 1, at: (f) => Math.min(1, f / 160) },
        { who: Fish, lane: 2, at: (f) => Math.min(1, f / 165) },
        { who: Machine, lane: 3, at: (f) => Math.min(1, f / 170) },
        { who: Hero, lane: 4, at: (f) => Math.min(1, f / 280) },
      ]} lanes={5} />
      <Pop text="0.6 s" x={1600} y={60} size={70} color="#fff" bg="#2a9d8f" at={4} mono />
    </Cam>
  ) },
  // "Ryder touches the wall in 22 seconds."
  { from: 783, to: 870, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <PoolEdge waterY={560} />
      <Head cx={960} cy={560} s={2.4}><Ryder expression="smirk" goggles="new" gogglesOnEyes armPose="raise" /></Head>
      <WaterFront y={760} />
      <Pop text="0:22" x={1500} y={200} size={150} color="#fff" bg="#d62839" at={14} mono />
    </Cam>
  ) },
  // "You touch it in 39."
  { from: 870, to: 927, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <PoolEdge waterY={560} />
      <Head cx={960} cy={560} s={2.4}><Hero expression="neutral" gogglesOnEyes /></Head>
      <WaterFront y={760} />
      <Pop text="0:39" x={1500} y={200} size={150} color="#fff" bg={INK} at={6} mono />
    </Cam>
  ) },
  // "Last. Again."
  { from: 927, to: 990, el: () => (
    <Scoreboard title="50 m FREESTYLE" rows={[["RYDER", "0:22.1"], ["SPRINTER", "0:22.4"], ["FISH", "0:23.0"], ["MACHINE", "0:24.2"], ["YOU", "0:39.0"]]} hi={4} />
  ) },
  // "The stands laugh. Someone makes bubble sounds into a microphone."
  { from: 990, to: 1113, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Stands expression="laugh" />
      <Layer><Place x={960} y={1260} s={1.6}><StudentB expression="laugh" talk armPose="phone" leftHand={<g transform="translate(0 -6)"><rect x={-10} y={-40} width={20} height={50} rx={6} fill="#555" stroke={INK} strokeWidth={4} /><circle cx={0} cy={-46} r={16} fill="#333" stroke={INK} strokeWidth={4} /></g>} /></Place></Layer>
      <Pop text="BLUB BLUB BLUB" x={960} y={180} size={90} color="#fff" bg="#4cc9f0" at={40} rot={-4} />
    </Cam>
  ) },
  // "You don't look up."
  { from: 1113, to: 1167, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><AcademyPool /></Blur>
      <Head cx={960} cy={520} s={2.9} rot={8}><Hero expression="calm" /></Head>
    </Cam>
  ) },
  // "Event 2. Underwater distance. One breath. No fins."
  { from: 1167, to: 1308, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Underwater darkness={0} />
      <NameCard title="EVENT 2" sub="UNDERWATER DISTANCE" color="#1f4e8c" at={2} />
      <Pop text="1 BREATH" x={1440} y={240} size={80} color="#fff" bg="#2a9d8f" at={56} />
      <Pop text="NO FINS" x={1440} y={420} size={80} color="#fff" bg="#e76f51" at={86} />
    </Cam>
  ) },
  // "Swim as far as you can without coming up."
  { from: 1308, to: 1386, el: (d) => <DistRun dur={d} from={0} to={12} who={Sprinter} props={{ goggles: "new" }} /> },
  // "Safety divers wait at the bottom of every lane."
  { from: 1386, to: 1476, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #7cd4ef 0%, #2fa8cf 40%, #1d7fa6 100%)" }} />
      <Layer>
        <rect x={0} y={H - 60} width={W} height={60} fill="#1f4e8c" />
        {[300, 760, 1220, 1680].map((x, i) => <Place key={x} x={x} y={H - 60} s={0.75}><Person seed={i * 3} skin={["#b97a56", "#e8c3a0", "#8d5a3b", "#f1d0b5"][i]} hairStyle="buzz" top="wetsuit" topColor="#d62839" topAccent="#fff" bottom="wetsuit" bottomColor="#222" expression="calm" goggles="new" gogglesOnEyes label="SAFETY" /></Place>)}
      </Layer>
      <Bubbles x={300} y={700} count={6} seed="s1" />
      <Bubbles x={1220} y={700} count={6} seed="s2" />
      <Pop text="SAFETY DIVERS" x={960} y={200} size={90} color="#fff" bg="#d62839" at={6} />
    </Cam>
  ) },
  // "The sprinter comes up at 30 meters. The fish at 45. The machine at 60. Ryder at 75."
  { from: 1476, to: 1701, el: (d) => <Results dur={d} /> },
  // "The academy record. Again."
  { from: 1701, to: 1782, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><AcademyPool /></Blur>
      <Head cx={960} cy={500} s={2.8}><Ryder expression="smirk" armPose="raise" /></Head>
      <Stamp text="RECORD" x={1480} y={260} at={10} size={90} color="#ffd166" />
    </Cam>
  ) },
  // "The stands explode."
  { from: 1782, to: 1836, el: (d) => <Cam dur={d} z={[1.0, 1.08]}><Stands expression="laugh" phones={0.4} /><Flash at={[0, 20]} color="#ffffff" /></Cam> },
  // "Your turn."
  { from: 1836, to: 1896, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <PoolEdge waterY={780} />
      <Layer><Place x={960} y={740} s={1.15}><Hero expression="calm" gogglesOnEyes /></Place></Layer>
      <WaterFront y={800} />
      <Pop text="YOUR TURN" x={960} y={140} size={90} color="#fff" bg={INK} at={6} />
    </Cam>
  ) },
  // "You breathe slowly. Once. Twice."
  { from: 1896, to: 2007, el: (d) => <Breathe dur={d} /> },
  // "Your heart drops."
  { from: 2007, to: 2049, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#071a1f" }} />
      <Pop text="72 → 48 BPM" x={960} y={540} size={130} color="#2ef2a0" at={2} mono />
    </Cam>
  ) },
  // "You sink."
  { from: 2049, to: 2085, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Underwater lookUp />
      <SinkHero />
    </Cam>
  ) },
  // "25 meters. The wall. You turn. 50. You turn. 75."
  { from: 2085, to: 2286, el: (d) => <Laps dur={d} /> },
  // "The stands go quiet."
  { from: 2286, to: 2343, el: (d) => <Cam dur={d} z={[1.0, 1.05]}><Stands expression="neutral" phones={0.1} bright={false} /></Cam> },
  // "100."
  { from: 2343, to: 2382, el: (d) => <DistRun dur={d} from={98} to={102} who={Hero} props={{ expression: "calm" }} pops={[["100 m", 2]]} /> },
  // "Someone in the third row lowers the fish sign."
  { from: 2382, to: 2469, el: (d) => <SignDown dur={d} /> },
  // "125. 150."
  { from: 2469, to: 2574, el: (d) => <DistRun dur={d} from={123} to={151} who={Hero} props={{ expression: "calm" }} pops={[["125", 2], ["150", 54]]} /> },
  // "You come up slowly. Goggles off."
  { from: 2574, to: 2658, el: (d) => <ComeUp dur={d} /> },
  // "You raise one hand and make the okay sign..."
  { from: 2658, to: 2859, el: (d) => <OkSign dur={d} /> },
  // "The judge looks at his clipboard. Then he looks at it again."
  { from: 2859, to: 2973, el: (d) => <JudgeLook dur={d} /> },
  // "Valid."
  { from: 2973, to: 3003, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Blur><PoolEdge waterY={900} /></Blur>
      <Head cx={960} cy={480} s={2.8}><Judge expression="neutral" talk rightHand={undefined} /></Head>
      <Stamp text="VALID" x={1460} y={240} at={2} size={110} color="#2a9d8f" />
    </Cam>
  ) },
  // "Nobody is laughing. For the first time, every phone in the stands is pointed at you."
  { from: 3003, to: 3162, el: (d) => <Cam dur={d} z={[1.0, 1.08]}><Stands expression="worried" phones={1} /></Cam> },
  // "And nobody is making bubble sounds."
  { from: 3162, to: 3246, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><Stands expression="neutral" phones={0.6} /></Blur>
      <Head cx={960} cy={500} s={2.6}><StudentB expression="worried" lookX={0.6} /></Head>
    </Cam>
  ) },
  // "Event 3. Open water. 2 kilometers."
  { from: 3246, to: 3342, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <BruiseBeach />
      <NameCard title="EVENT 3" sub="OPEN WATER · 2 KM" color="#1f4e8c" at={2} />
    </Cam>
  ) },
  // "The scoreboard says Ryder is first. You've climbed to fourth."
  { from: 3342, to: 3462, el: () => (
    <Scoreboard title="OVERALL" rows={[["RYDER", "198"], ["SPRINTER", "171"], ["FISH", "166"], ["YOU", "160"], ["MACHINE", "158"]]} hi={3} at={4} />
  ) },
  // "20 swimmers in black wetsuits stand on the sand."
  { from: 3462, to: 3558, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]} x={[30, -30]}>
      <BruiseBeach />
      <Layer>
        {Array.from({ length: 20 }).map((_, i) => (
          <Place key={i} x={80 + i * 92} y={900 + (i % 2) * 30} s={0.5}>
            {i === 9 ? <HeroFinal expression="determined" /> : i === 12 ? <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" expression="smirk" /> : Wetsuit(i)}
          </Place>
        ))}
      </Layer>
      <Pop text="20" x={960} y={180} size={150} color="#fff" at={4} />
    </Cam>
  ) },
  // "Out on the horizon, the sky is turning the color of a bruise."
  { from: 3558, to: 3675, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]} origin="50% 30%">
      <DarkeningBeach />
    </Cam>
  ) },
  // "The officials look at the clouds. They look at the cameras."
  { from: 3675, to: 3774, el: (d) => <Officials dur={d} /> },
  // "The live stream has 50,000 people now."
  { from: 3774, to: 3900, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <BruiseBeach dark={0.2} />
      <LiveCounter from={31000} to={50000} dur={d} />
      <Pop text="50,000" x={960} y={480} size={200} color="#fff" bg="#d62839" at={80} mono />
    </Cam>
  ) },
  // "They blow the horn."
  { from: 3900, to: PART7_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <BruiseBeach dark={0.25} />
      <Layer><Place x={960} y={1000} s={1.2}><Starter expression="worried" rightHand={undefined} armPose="raise" /></Place></Layer>
      <Pop text="HORN!" x={960} y={200} size={140} color="#fff" bg="#d62839" at={10} />
    </Cam>
  ) },
];

// ---------------------------------------------------------------- shot components
const SinkHero: React.FC = () => {
  const f = useCurrentFrame();
  return <Layer><Place x={960} y={interpolate(f, [0, 36], [700, 1000])} s={0.9}><Hero expression="calm" gogglesOnEyes armPose="raise" /></Place></Layer>;
};
const DarkeningBeach: React.FC = () => {
  const f = useCurrentFrame();
  return <BruiseBeach dark={ease(f, 0, 117, 0, 0.25)} />;
};

const GogglesOn: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 4, 26);
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <Blur><AcademyPool /></Blur>
      <Head cx={960} cy={500} s={3.0}><Hero expression="determined" gogglesOnEyes={t > 0.9} armPose={t < 0.9 ? "raise" : "down"} /></Head>
    </Cam>
  );
};

const Results: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const stage = f < 54 ? 0 : f < 108 ? 1 : f < 162 ? 2 : 3;
  const who = [Sprinter, Fish, Machine, Ryder][stage];
  const at = [36, 90, 144, 192][stage];
  const base = [0, 54, 108, 162][stage];
  const target = [30, 45, 60, 75][stage];
  const dist = Math.min(target, interpolate(f, [base, at], [target - 8, target], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <AbsoluteFill>
      <UnderLane dist={dist} who={who} props={{ goggles: "new" }} wall={target + 0.5} />
      <Pop key={stage} text={`${["SPRINTER", "FISH", "MACHINE", "RYDER"][stage]} · ${target} m`} x={960} y={220} size={100} color="#fff" bg={["#2a9d8f", "#4cc9f0", "#6c757d", "#d62839"][stage]} at={at} />
    </AbsoluteFill>
  );
};

const Breathe: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const chest = 1 + Math.max(0, Math.sin((f / dur) * Math.PI * 2)) * 0.06;
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <Blur><PoolEdge waterY={600} /></Blur>
      <Layer><g transform={`translate(960 1250) scale(${2.6 * chest} 2.6)`}><Hero expression="calm" gogglesOnEyes /></g></Layer>
      <WaterFront y={940} />
      <Pop text="ONCE" x={480} y={220} size={80} color="#fff" at={16} />
      <Pop text="TWICE" x={1440} y={220} size={80} color="#fff" at={54} />
    </Cam>
  );
};

const Laps: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  // 0..42: 20→25 + wall, 42..102: 25→50, 102..162: 50→75, then 75→80
  const seg = f < 42 ? [0, 42, 20, 25] : f < 102 ? [42, 102, 25, 50] : f < 162 ? [102, 162, 50, 75] : [162, dur, 75, 80];
  const d = interpolate(f, [seg[0], seg[1]], [seg[2], seg[3]], { extrapolateRight: "clamp" });
  const nextWall = Math.ceil(d / 25 + 0.0001) * 25;
  return (
    <AbsoluteFill>
      <UnderLane dist={d} who={Hero} props={{ expression: "calm" }} wall={nextWall} />
      <Pop key={seg[3]} text={`${seg[2]} m`} x={960} y={220} size={130} color="#fff" bg="#1f4e8c" at={seg[0]} mono />
      {[42, 102, 162].map((a) => <Flash key={a} at={[a]} color="#ffffff" />)}
      <div style={{ position: "absolute", right: 60, top: 50, background: "#111827", border: "8px solid #2b3b55", borderRadius: 12, color: "#2ef2a0", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 72, fontWeight: 700, padding: "6px 30px" }}>{`${Math.floor(d)} m`}</div>
    </AbsoluteFill>
  );
};

const SignDown: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return <Cam dur={dur} z={[1.8, 1.9]} origin="64.5% 60%"><Stands sign signDown={ease(f, 30, 70)} expression="worried" /></Cam>;
};

const ComeUp: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 0, 40);
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <PoolEdge waterY={500} />
      <Head cx={960} cy={760 - t * 200} s={2.6}><Hero expression="calm" gogglesOnEyes={f < 50} armPose={f > 40 && f < 70 ? "raise" : "down"} /></Head>
      <WaterFront y={720} />
    </Cam>
  );
};

const OkSign: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.1]}>
    <PoolEdge waterY={500} />
    <Head cx={820} cy={560} s={2.6}><Hero expression="calm" armPose="wave" /></Head>
    <Layer>
      <g transform="translate(1290 330) scale(2.4)">
        <circle cx={0} cy={0} r={34} fill="#f6e7d8" stroke={INK} strokeWidth={6} />
        <circle cx={-6} cy={-8} r={14} fill="none" stroke={INK} strokeWidth={6} />
        {[0, 1, 2].map((i) => <rect key={i} x={10 + i * 12} y={-70} width={12} height={46} rx={6} fill="#f6e7d8" stroke={INK} strokeWidth={5} />)}
      </g>
    </Layer>
    <WaterFront y={720} />
    <Pop text="OK" x={1520} y={180} size={110} color="#fff" bg="#2a9d8f" at={20} />
    <Pop text="= I'M CONSCIOUS" x={1400} y={900} size={60} color={INK} bg="#fff" at={120} />
  </Cam>
);

const JudgeLook: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <Blur><PoolEdge waterY={900} /></Blur>
      <Head cx={960} cy={480} s={2.8}><Judge expression={f > 50 ? "worried" : "neutral"} lookX={f % 40 < 20 ? 0.6 : -0.2} armPose="phone" leftHand={undefined} /></Head>
      <Pop text="150 m ?!" x={1500} y={260} size={90} color="#fff" bg="#1f4e8c" at={56} />
    </Cam>
  );
};

const Officials: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const look = f < 40 ? 0 : 1;
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <BruiseBeach dark={0.15} />
      <Layer>
        <Place x={720} y={1000} s={1.1}><Starter expression="worried" lookX={look ? 1 : 0} rightHand={undefined} /></Place>
        <Place x={1100} y={1000} s={1.1}><Judge expression="worried" lookX={look ? 1 : 0} rightHand={undefined} /></Place>
        {look === 1 && <g transform="translate(1650 760)"><rect x={-90} y={-60} width={180} height={120} rx={12} fill="#22252e" stroke={INK} strokeWidth={6} /><circle cx={0} cy={0} r={40} fill="#4a5568" stroke={INK} strokeWidth={6} /><circle cx={60} cy={-40} r={10} fill="#ff2a3d" /><rect x={-10} y={60} width={20} height={240} fill="#555" /></g>}
      </Layer>
    </Cam>
  );
};

export const Part7: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.35} />
    <Audio src={staticFile("audio/part7.mp3")} />
  </AbsoluteFill>
);
