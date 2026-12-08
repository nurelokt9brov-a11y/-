import React from "react";
import { AbsoluteFill, Audio, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK, Person } from "../characters/Person";
import { Coach, Fish, HeroStreet, Machine, Manager, Ryder, Sprinter, StudentA, StudentB, StudentC } from "../characters/cast";
import { Phone } from "../characters/props";
import { Cam, Flash, H, Layer, Rain, Vignette, W } from "./scenes";
import { Bag, Blur, Crowd, ease, Fade, FONT, Hallway, Head, Paper, Place, Pop, Stamp, Who } from "./kit";

// PART 4 — THE VIDEO. Cuts follow public/audio/part4.mp3 word timings.
export const PART4_FRAMES = 4528;

const Hero: Who = (o) => <HeroStreet expression="neutral" {...o} />;
const HeroSchool: Who = (o) => <HeroStreet expression="neutral" topColor="#4a5568" {...o} />;

// ---------------------------------------------------------------- sets
const PhoneUI: React.FC<{ title?: string; views?: number; showVideo?: boolean; time?: string; likes?: boolean }> = ({ title, views = 0, showVideo = true, time, likes }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle, #2b2d42, #0d0e16 80%)" }}>
      <div style={{ position: "absolute", left: 560, top: -40, width: 800, height: 1160, background: "#111", borderRadius: 70, border: `10px solid ${INK}`, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 30, top: 70, right: 30, height: 470, background: "#0f2f4a", borderRadius: 24, overflow: "hidden" }}>
          {showVideo && (
            <svg width={740} height={470} viewBox="0 0 740 470">
              <rect width={740} height={470} fill="#174a6e" />
              {Array.from({ length: 12 }).map((_, i) => <circle key={i} cx={(i * 70 + f * 2) % 760} cy={80 + (i % 4) * 90} r={6} fill="#ffd166" />)}
              <g transform="translate(370 440) scale(0.85)"><HeroStreet top="tshirt" topColor="#2b3a55" bottom="jammers" bottomColor="#23232b" expression="calm" goggles="taped" gogglesOnEyes armPose="wave" rightHand={<g transform="translate(-4 -10)"><rect x={-22} y={-16} width={44} height={30} rx={6} fill="#ffd84a" stroke={INK} strokeWidth={4} /></g>} shoes={undefined} /></g>
              <circle cx={40} cy={40} r={14} fill="#ff2a3d" />
            </svg>
          )}
          <div style={{ position: "absolute", bottom: 0, left: 0, height: 10, width: `${(f % 90) / 0.9}%`, background: "#ff2a3d" }} />
        </div>
        {time && <div style={{ position: "absolute", top: 18, left: 40, color: "#fff", fontFamily: FONT, fontSize: 32, fontWeight: 700 }}>{time}</div>}
        {title && <div style={{ position: "absolute", top: 570, left: 40, right: 40, color: "#fff", fontFamily: FONT, fontSize: 48, fontWeight: 800, lineHeight: 1.2 }}>{title}</div>}
        <div style={{ position: "absolute", top: 800, left: 40, color: "#aaa", fontFamily: FONT, fontSize: 40 }}>{views.toLocaleString("en-US")} views</div>
        {likes && <div style={{ position: "absolute", top: 870, left: 40, right: 40, color: "#fff", fontFamily: FONT, fontSize: 34, lineHeight: 1.5 }}>😂 fish boy lmaooo<br />😂😂 blub blub<br />💀 say hi to doris</div>}
      </div>
    </AbsoluteFill>
  );
};

const Cafeteria: React.FC = () => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #f1e6d2 0%, #e3d3b8 70%)" }} />
    <Layer>
      {Array.from({ length: 5 }).map((_, i) => <rect key={i} x={120 + i * 360} y={90} width={260} height={180} rx={10} fill="#cfe8f3" stroke="#a89878" strokeWidth={6} />)}
      <rect x={0} y={760} width={W} height={320} fill="#c9b38f" />
    </Layer>
  </AbsoluteFill>
);

const Table: React.FC<{ y?: number }> = ({ y = 860 }) => (
  <Layer>
    <rect x={180} y={y} width={1560} height={44} rx={10} fill="#8a5a2b" stroke={INK} strokeWidth={6} />
    <rect x={260} y={y + 44} width={30} height={180} fill="#5a3a1b" />
    <rect x={1630} y={y + 44} width={30} height={180} fill="#5a3a1b" />
    {[420, 760, 1100, 1440].map((x) => <rect key={x} x={x - 60} y={y - 14} width={120} height={16} rx={6} fill="#e9ecef" stroke={INK} strokeWidth={3} />)}
  </Layer>
);

const Office: React.FC<{ rain?: boolean }> = ({ rain = true }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #d8d2c4, #bfb6a3)" }} />
    <div style={{ position: "absolute", left: 1120, top: 110, width: 620, height: 520, background: "linear-gradient(180deg, #5b6c80, #8796a8)", border: `14px solid #6b5b4b`, overflow: "hidden" }}>
      {rain && <div style={{ position: "absolute", left: -1120, top: -110, width: W, height: H }}><Rain density={140} opacity={0.5} /></div>}
      <div style={{ position: "absolute", left: 296, top: 0, width: 14, height: 520, background: "#6b5b4b" }} />
    </div>
    <Layer>
      <rect x={160} y={160} width={300} height={220} fill="#fff" stroke="#6b5b4b" strokeWidth={8} />
      <text x={310} y={260} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#1f4e8c">COACH OF</text>
      <text x={310} y={310} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={40} fill="#1f4e8c">THE YEAR</text>
      <rect x={0} y={860} width={W} height={220} fill="#8d7b63" />
    </Layer>
  </AbsoluteFill>
);

const Desk: React.FC = () => (
  <Layer>
    <rect x={240} y={760} width={1100} height={60} rx={8} fill="#6b4226" stroke={INK} strokeWidth={6} />
    <rect x={260} y={820} width={1060} height={260} fill="#5a3a1b" stroke={INK} strokeWidth={6} />
    <rect x={420} y={720} width={220} height={40} rx={4} fill="#f8f9fa" stroke={INK} strokeWidth={4} />
  </Layer>
);

const LockerRoom: React.FC<{ dark?: number }> = ({ dark = 0 }) => (
  <AbsoluteFill>
    <Hallway tint="#cfd8de" lockers="#5d7287" />
    <Layer>
      <rect x={0} y={820} width={W} height={260} fill="#9aa6ad" />
      {Array.from({ length: 12 }).map((_, i) => <line key={i} x1={i * 170} y1={820} x2={i * 170 - 80} y2={H} stroke="#86929a" strokeWidth={3} />)}
      <rect x={300} y={790} width={1320} height={36} rx={8} fill="#a0703f" stroke={INK} strokeWidth={5} />
    </Layer>
    <AbsoluteFill style={{ background: "#0b1020", opacity: dark }} />
  </AbsoluteFill>
);

const Sink: React.FC<{ x: number; y: number; s?: number; water?: number; bubbles?: boolean }> = ({ x, y, s = 1, water = 1, bubbles }) => {
  const f = useCurrentFrame();
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-260} y={-40} width={520} height={60} rx={10} fill="#e9ecef" stroke={INK} strokeWidth={6} />
      <path d="M -220 20 L 220 20 L 190 200 L -190 200 Z" fill="#dee2e6" stroke={INK} strokeWidth={6} />
      <rect x={-30} y={-160} width={60} height={120} rx={8} fill="#adb5bd" stroke={INK} strokeWidth={5} />
      <path d="M 0 -150 Q 80 -150 80 -90" stroke="#adb5bd" strokeWidth={22} fill="none" strokeLinecap="round" />
      <ellipse cx={0} cy={-34} rx={210 * water} ry={14} fill="#7fd0ff" opacity={0.8} />
      {bubbles && Array.from({ length: 6 }).map((_, i) => <circle key={i} cx={-60 + i * 24} cy={-40 - ((f * 3 + i * 17) % 50)} r={6} fill="none" stroke="#fff" strokeWidth={3} />)}
    </g>
  );
};

const BusStop: React.FC = () => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #1a2238 0%, #2c3654 70%, #39425e 100%)" }} />
    <Layer>
      {Array.from({ length: 30 }).map((_, i) => <rect key={i} x={i * 70} y={420 - (i * 53) % 220} width={60} height={600} fill="#141a2e" />)}
      <rect x={0} y={860} width={W} height={220} fill="#22283a" />
      <rect x={0} y={850} width={W} height={14} fill="#4b5263" />
      <rect x={520} y={320} width={20} height={540} fill="#596273" />
      <rect x={1380} y={320} width={20} height={540} fill="#596273" />
      <rect x={480} y={290} width={960} height={40} rx={8} fill="#596273" stroke={INK} strokeWidth={5} />
      <rect x={560} y={680} width={780} height={30} rx={6} fill="#8a96a8" stroke={INK} strokeWidth={5} />
      <circle cx={1600} cy={300} r={60} fill="#ffd166" opacity={0.25} />
      <rect x={1590} y={300} width={16} height={560} fill="#596273" />
      <rect x={1520} y={170} width={160} height={110} rx={10} fill="#1f4e8c" stroke={INK} strokeWidth={5} />
      <text x={1600} y={240} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={46} fill="#fff">BUS</text>
    </Layer>
  </AbsoluteFill>
);

export const HalfGoggles: React.FC<{ spread?: number }> = ({ spread = 0 }) => (
  <g>
    <g transform={`translate(${-spread} 0) rotate(${-spread / 6})`}>
      <path d="M -180 0 L -40 0" stroke="#2b2b36" strokeWidth={10} />
      <ellipse cx={-90} cy={0} rx={60} ry={42} fill="#8fd3e8" stroke={INK} strokeWidth={8} />
      <path d="M -130 -26 L -98 -4 L -80 -22 L -50 20" stroke={INK} strokeWidth={5} fill="none" />
      <rect x={-40} y={-24} width={26} height={48} fill="#111" stroke={INK} strokeWidth={4} />
    </g>
    <g transform={`translate(${spread} 0) rotate(${spread / 6})`}>
      <path d="M 180 0 L 40 0" stroke="#2b2b36" strokeWidth={10} />
      <ellipse cx={90} cy={0} rx={60} ry={42} fill="#8fd3e8" stroke={INK} strokeWidth={8} />
      <path d="M 50 -30 L 80 0 L 60 20 L 120 36" stroke={INK} strokeWidth={5} fill="none" />
      <rect x={14} y={-24} width={26} height={48} fill="#111" stroke={INK} strokeWidth={4} />
    </g>
  </g>
);

export const Hands: React.FC<{ y?: number }> = ({ y = 760 }) => (
  <>
    <circle cx={720} cy={y} r={90} fill="#f6e7d8" stroke={INK} strokeWidth={8} />
    <circle cx={1200} cy={y} r={90} fill="#f6e7d8" stroke={INK} strokeWidth={8} />
  </>
);

const CountNum: React.FC<{ text: string; color?: string; bg?: string }> = ({ text, color = "#fff", bg = "rgba(10,14,30,0.92)" }) => (
  <AbsoluteFill style={{ background: bg, alignItems: "center", justifyContent: "center" }}>
    <Pop text={text} x={960} y={540} size={320} color={color} mono />
  </AbsoluteFill>
);

// The sink scene, staged from the side and kept non-graphic: we never see the face.
const SinkScene: React.FC<{ dur: number; laugh?: boolean; lettingGo?: boolean; count?: string; stern?: boolean }> = ({ dur, laugh = true, lettingGo, count, stern }) => {
  const f = useCurrentFrame();
  const e = laugh ? "laugh" : stern ? "worried" : "scared";
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <LockerRoom dark={0.25} />
      <Layer>
        <Place x={720} y={980} s={1.0} rot={-50}><HeroSchool expression="calm" /></Place>
        <Sink x={430} y={740} s={1.0} bubbles />
        <Place x={lettingGo ? 820 + ease(f, 10, 30) * 140 : 820} y={940} s={0.95}><Sprinter expression={lettingGo ? "worried" : e} armPose="reach" /></Place>
        <Place x={1060} y={940} s={0.95}><Fish expression={e} armPose="reach" /></Place>
        <Place x={1360} y={940} s={1.05}><Ryder expression={laugh ? "laugh" : "worried"} talk={!!count} armPose="point" /></Place>
        <Place x={1650} y={940} s={1.0}><Machine expression={laugh ? "smirk" : "worried"} armPose="crossed" /></Place>
      </Layer>
      {count && <Pop text={count} x={1360} y={180} size={130} color="#fff" bg="#d62839" at={4} mono />}
    </Cam>
  );
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const shots: Shot[] = [
  // "The video goes up at 6:02 a.m."
  { from: 0, to: 92, el: (d) => (
    <Cam dur={d} z={[1.1, 1.0]}>
      <PhoneUI time="6:02 AM" views={0} title="uploading..." />
      <Pop text="6:02 AM" x={320} y={200} size={90} color="#fff" at={30} mono />
    </Cam>
  ) },
  // "Academy's number 200 scrubs fish tanks for a living."
  { from: 92, to: 224, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]} origin="50% 60%">
      <PhoneUI time="6:03 AM" views={12} title="Academy's #200 scrubs fish tanks for a living 😂" />
    </Cam>
  ) },
  // "By lunch, it has 40,000 views."
  { from: 224, to: 313, el: (d) => <Views dur={d} /> },
  // "By dinner, everyone you've ever met has seen it."
  { from: 313, to: 436, el: (d) => <ManyPhones dur={d} /> },
  // "In the hallway, people make bubble sounds when you walk past."
  { from: 436, to: 562, el: (d) => <BubbleHall dur={d} /> },
  // "Someone has stuffed a wet sponge into your locker."
  { from: 562, to: 655, el: (d) => <Locker dur={d} /> },
  // "A note on it says, say hi to Doris."
  { from: 655, to: 751, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <AbsoluteFill style={{ background: "#5d7287" }} />
      <div style={{ position: "absolute", left: 560, top: 230, width: 800, height: 560, background: "#fff7a8", transform: "rotate(-4deg)", border: `6px solid ${INK}`, boxShadow: "16px 16px 0 rgba(0,0,0,0.3)", fontFamily: "DejaVu Sans, Arial", fontSize: 96, fontWeight: 900, color: "#1b1b25", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", lineHeight: 1.15 }}>
        SAY HI<br />TO DORIS 🦈
      </div>
    </Cam>
  ) },
  // "In the cafeteria, a whole table holds their breath and points at you."
  { from: 751, to: 878, el: (d) => <CafeTable dur={d} laugh={false} /> },
  // "And then they all burst out laughing at the same time."
  { from: 878, to: 993, el: (d) => <CafeTable dur={d} laugh /> },
  // "At three o'clock, the coach calls you into his office."
  { from: 993, to: 1092, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Hallway />
      <Layer>
        <rect x={1300} y={340} width={300} height={480} fill="#8a5a2b" stroke={INK} strokeWidth={8} />
        <rect x={1340} y={380} width={220} height={60} fill="#fff" stroke={INK} strokeWidth={4} />
        <text x={1450} y={423} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={34} fill={INK}>COACH</text>
        <Place x={1450} y={1000} s={0.95}><Coach expression="stern" armPose="point" rightHand={undefined} flip /></Place>
        <Place x={600} y={1000} s={0.95}><HeroSchool expression="worried" /></Place>
      </Layer>
      <Pop text="3:00 PM" x={400} y={170} size={100} color={INK} at={4} mono />
    </Cam>
  ) },
  // "He doesn't look at you. He looks at the window."
  { from: 1092, to: 1187, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Office />
      <Layer><Place x={900} y={1120} s={1.6}><Coach expression="stern" lookX={1} rightHand={undefined} armPose="crossed" /></Place></Layer>
      <Desk />
    </Cam>
  ) },
  // "The scholarship committee saw the video, he says."
  { from: 1187, to: 1283, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><Office /></Blur>
      <Head cx={760} cy={480} s={2.6}><Coach expression="stern" talk lookX={0.9} rightHand={undefined} /></Head>
      <Paper x={1220} y={560} w={560} h={420} title="COMMITTEE" rows={["re: student #200", "video — review", "status: ???"]} size={34} rot={4} />
    </Cam>
  ) },
  // "They're asking questions."
  { from: 1283, to: 1331, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Blur><Office /></Blur>
      <Head cx={760} cy={480} s={2.6}><Coach expression="worried" talk lookX={0.9} rightHand={undefined} /></Head>
      <Pop text="?" x={1300} y={300} size={160} color="#fff" bg="#1f4e8c" at={4} />
      <Pop text="?" x={1560} y={560} size={120} color="#fff" bg="#1f4e8c" at={14} />
    </Cam>
  ) },
  // "Maybe, maybe this just isn't the place for you."
  { from: 1331, to: 1442, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Office />
      <Layer><Place x={1300} y={1180} s={1.8}><Coach expression="stern" talk lookX={1} rightHand={undefined} /></Place></Layer>
      <Layer><Place x={420} y={1250} s={1.9}><HeroSchool expression="sad" lookX={1} /></Place></Layer>
    </Cam>
  ) },
  // "You wait for him to say something else."
  { from: 1442, to: 1507, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><Office /></Blur>
      <Head cx={960} cy={480} s={2.8}><HeroSchool expression="sad" /></Head>
    </Cam>
  ) },
  // "He doesn't."
  { from: 1507, to: 1545, el: (d) => (
    <Cam dur={d} z={[1.06, 1.0]}>
      <Office />
      <Layer><Place x={1400} y={1100} s={1.5} flip><Coach expression="stern" lookX={-1} rightHand={undefined} armPose="crossed" /></Place></Layer>
      <Desk />
    </Cam>
  ) },
  // "The locker room is empty."
  { from: 1545, to: 1597, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <LockerRoom />
      <Layer>
        <Place x={960} y={980} s={0.9}><HeroSchool expression="sad" /></Place>
        <g transform="translate(700 760) scale(1.2)"><Goggles r={46} kind="taped" onForehead={false} /></g>
      </Layer>
    </Cam>
  ) },
  // "Then it isn't."
  { from: 1597, to: 1637, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <LockerRoom dark={0.3} />
      <Layer>
        <rect x={1600} y={300} width={260} height={530} fill="#ffe9a8" />
        <Place x={1730} y={830} s={1.0}><Ryder expression="smirk" /></Place>
      </Layer>
    </Cam>
  ) },
  // "Four of them."
  { from: 1637, to: 1674, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <LockerRoom dark={0.35} />
      <Layer>
        {([[Sprinter, 520], [Fish, 820], [Ryder, 1120], [Machine, 1420]] as [Who, number][]).map(([C, x], i) => <Place key={i} x={x} y={1050} s={1.15}><C expression={i === 2 ? "smirk" : "stern"} armPose={i % 2 ? "crossed" : "hips"} /></Place>)}
      </Layer>
      <Pop text="4" x={960} y={140} size={140} color="#fff" at={2} />
    </Cam>
  ) },
  // "They block the door."
  { from: 1674, to: 1724, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <LockerRoom dark={0.35} />
      <Layer>
        <rect x={1500} y={300} width={300} height={530} fill="#5a3a1b" stroke={INK} strokeWidth={8} />
        <Place x={1480} y={1000} s={1.15}><Machine expression="stern" armPose="crossed" /></Place>
        <Place x={1720} y={1000} s={1.1}><Fish expression="stern" armPose="crossed" /></Place>
        <Place x={420} y={1000} s={1.0}><HeroSchool expression="worried" lookX={1} /></Place>
      </Layer>
    </Cam>
  ) },
  // "Ryder picks your goggles up off the bench."
  { from: 1724, to: 1798, el: (d) => <PickGoggles dur={d} /> },
  // "He looks at the crack."
  { from: 1798, to: 1843, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><LockerRoom dark={0.3} /></Blur>
      <Layer><g transform="translate(960 560) scale(5)"><Goggles r={46} kind="taped" onForehead={false} /></g></Layer>
    </Cam>
  ) },
  // "Then he bends them slowly until the lens snaps in two."
  { from: 1843, to: 1980, el: (d) => <Snap dur={d} /> },
  // "Fish boy, he says. Show us the trick."
  { from: 1980, to: 2097, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><LockerRoom dark={0.35} /></Blur>
      <Head cx={960} cy={470} s={2.8} rot={6}><Ryder expression="smirk" talk lookX={-0.4} /></Head>
      <Pop text="FISH BOY" x={1500} y={220} size={90} color="#fff" bg="#d62839" at={2} rot={6} />
    </Cam>
  ) },
  // "Two of them grab your arms."
  { from: 2097, to: 2153, el: (d) => {
    return (
      <Cam dur={d} z={[1.0, 1.06]}>
        <LockerRoom dark={0.35} />
        <Layer>
          <Place x={960} y={1000} s={1.05}><HeroSchool expression="worried" armPose="spread" /></Place>
          <Place x={640} y={1000} s={1.05}><Sprinter expression="smirk" armPose="point" flip /></Place>
          <Place x={1290} y={1000} s={1.05}><Fish expression="smirk" armPose="point" /></Place>
        </Layer>
      </Cam>
    );
  } },
  // "The machine fills the sink."
  { from: 2153, to: 2213, el: (d) => <FillSink dur={d} /> },
  // "They push your face into the water."
  { from: 2213, to: 2286, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <SinkScene dur={d} laugh />
      <Flash at={[4]} color="#bde8ff" />
    </Cam>
  ) },
  // "One, Ryder counts."
  { from: 2286, to: 2360, el: (d) => <SinkScene dur={d} laugh count="1" /> },
  // "Everyone laughs."
  { from: 2360, to: 2419, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <LockerRoom dark={0.3} />
      <Layer>
        {([[Sprinter, 420], [Fish, 760], [Ryder, 1120], [Machine, 1480]] as [Who, number][]).map(([C, x], i) => <Place key={i} x={x} y={1200} s={1.5}><C expression="laugh" seed={i * 13} /></Place>)}
      </Layer>
    </Cam>
  ) },
  // "30, still laughing."
  { from: 2419, to: 2497, el: (d) => <SinkScene dur={d} laugh count="30" /> },
  // "60."
  { from: 2497, to: 2538, el: () => <CountNum text="60" /> },
  // "You don't kick. You don't struggle."
  { from: 2538, to: 2615, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <LockerRoom dark={0.5} />
      <Layer>
        <Place x={960} y={1300} s={1.6} rot={-10}><HeroSchool expression="calm" armPose="down" /></Place>
      </Layer>
      <Pop text="NO KICK" x={480} y={240} size={70} color="#fff" at={2} />
      <Pop text="NO STRUGGLE" x={1440} y={240} size={70} color="#fff" at={30} />
    </Cam>
  ) },
  // "Cold water on your face."
  { from: 2615, to: 2689, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#1c4f72" }} />
      <RisingBubbles />
      <Pop text="COLD WATER" x={960} y={540} size={120} color="#0b2438" bg="#bde8ff" at={6} />
    </Cam>
  ) },
  // "Your heart slows down."
  { from: 2689, to: 2745, el: (d) => <SlowHeart dur={d} /> },
  // "You just wait."
  { from: 2745, to: 2815, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#0b1a30" }} />
      <Layer><Place x={960} y={1500} s={2.6}><HeroSchool expression="calm" /></Place></Layer>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(76,201,240,0.18), rgba(0,0,0,0) 55%)" }} />
    </Cam>
  ) },
  // "90."
  { from: 2815, to: 2854, el: () => <CountNum text="90" color="#ffd166" /> },
  // "Nobody is laughing anymore."
  { from: 2854, to: 2930, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <LockerRoom dark={0.35} />
      <Layer>
        {([[Sprinter, 420], [Fish, 760], [Ryder, 1120], [Machine, 1480]] as [Who, number][]).map(([C, x], i) => <Place key={i} x={x} y={1200} s={1.5}><C expression="worried" seed={i * 13} lookX={-0.6} /></Place>)}
      </Layer>
    </Cam>
  ) },
  // "120."
  { from: 2930, to: 2972, el: () => <CountNum text="120" color="#ff4d4d" /> },
  // "The sprinter lets go of your arm first."
  { from: 2972, to: 3044, el: (d) => <SinkScene dur={d} laugh={false} lettingGo /> },
  // "Dude, dude, stop."
  { from: 3044, to: 3107, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><LockerRoom dark={0.35} /></Blur>
      <Head cx={960} cy={480} s={2.8}><Sprinter expression="scared" talk lookX={1} /></Head>
      <Pop text="DUDE, STOP." x={1480} y={220} size={80} color="#fff" bg="#2a9d8f" at={36} rot={4} />
    </Cam>
  ) },
  // "Ryder pulls you up by your hair."
  { from: 3107, to: 3174, el: (d) => <PullUp dur={d} /> },
  // "You breathe in once, slowly, like you've just woken up."
  { from: 3174, to: 3300, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><LockerRoom dark={0.3} /></Blur>
      <WakeUp />
    </Cam>
  ) },
  // "For one second, he looks scared."
  { from: 3300, to: 3379, el: (d) => (
    <Cam dur={d} z={[1.0, 1.14]}>
      <Blur><LockerRoom dark={0.35} /></Blur>
      <Head cx={960} cy={480} s={3.0}><Ryder expression="scared" /></Head>
    </Cam>
  ) },
  // "Then he laughs too loudly."
  { from: 3379, to: 3431, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Blur><LockerRoom dark={0.35} /></Blur>
      <Head cx={960} cy={480} s={3.0} rot={-6}><Ryder expression="laugh" /></Head>
      <Pop text="HA. HA." x={1480} y={220} size={90} color="#fff" bg="#d62839" at={4} />
    </Cam>
  ) },
  // "Throws your bag out the window into the rain, and they leave."
  { from: 3431, to: 3560, el: (d) => <BagOut dur={d} /> },
  // "That night, the aquarium calls."
  { from: 3560, to: 3632, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#141a2e" }} />
      <Ringing />
      <Pop text="CITY AQUARIUM" x={960} y={140} size={70} color="#fff" bg="#2a9d8f" at={4} />
      <Pop text="📞 calling..." x={960} y={950} size={60} color="#fff" at={8} />
    </Cam>
  ) },
  // "The manager has seen the video too."
  { from: 3632, to: 3699, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#24365e" }} />
      <Head cx={960} cy={480} s={2.7}><Manager expression="worried" talk armPose="phone" leftHand={<Phone recording={false} />} rightHand={undefined} /></Head>
    </Cam>
  ) },
  // "So has the insurance company."
  { from: 3699, to: 3760, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Paper x={460} y={100} w={1000} h={860} title="SAFE-COVER INSURANCE" rows={["re: night cleaning", "breath-hold diving", "RISK: UNACCEPTABLE"]} highlight={2} size={50} />
    </Cam>
  ) },
  // "No more breath-hold diving."
  { from: 3760, to: 3815, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Paper x={460} y={100} w={1000} h={860} title="SAFE-COVER INSURANCE" rows={["re: night cleaning", "breath-hold diving", "RISK: UNACCEPTABLE"]} highlight={2} size={50} />
      <Stamp text="DENIED" x={960} y={760} at={4} size={130} />
    </Cam>
  ) },
  // "I'm sorry, kid, it's over."
  { from: 3815, to: 3884, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#24365e" }} />
      <Head cx={960} cy={480} s={2.7}><Manager expression="sad" talk armPose="phone" leftHand={<Phone recording={false} />} rightHand={undefined} /></Head>
      <Pop text="IT'S OVER." x={1450} y={240} size={80} color="#fff" bg="#2b3a55" at={40} />
    </Cam>
  ) },
  // "You sit at the bus stop in the rain."
  { from: 3884, to: 3950, el: (d) => (
    <Cam dur={d} z={[1.06, 1.0]}>
      <BusStop />
      <Layer><Place x={960} y={900} s={0.9}><Hero expression="sad" /></Place></Layer>
      <Rain />
    </Cam>
  ) },
  // "The last bus left 40 minutes ago."
  { from: 3950, to: 4031, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <BusStop />
      <Layer><Place x={960} y={900} s={0.9}><Hero expression="sad" /></Place></Layer>
      <div style={{ position: "absolute", left: 1340, top: 380, width: 480, height: 200, background: "#0a0c14", border: "8px solid #596273", color: "#ffb703", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 44, padding: 20, boxSizing: "border-box" }}>LAST BUS<br />LEFT 23:10</div>
      <Pop text="−40 MIN" x={1580} y={650} size={70} color="#fff" bg="#d62839" at={22} />
      <Rain />
    </Cam>
  ) },
  // "In your hand, two halves of a pair of goggles."
  { from: 4031, to: 4131, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <AbsoluteFill style={{ background: "#1a2238" }} />
      <Layer>
        <Hands y={700} />
        <g transform="translate(960 640) scale(2.2)"><HalfGoggles spread={60} /></g>
      </Layer>
      <Rain opacity={0.35} />
    </Cam>
  ) },
  // "No scholarship, no job, no Doris."
  { from: 4131, to: 4248, el: (d) => <Losses dur={d} /> },
  // "20 days until the finals."
  { from: 4248, to: 4325, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#0e1631" }} />
      <Pop text="20 DAYS" x={960} y={480} size={220} color="#fff" at={2} mono />
      <Pop text="UNTIL THE FINALS" x={960} y={680} size={70} color="#ffd166" at={14} />
      <Rain opacity={0.3} />
    </Cam>
  ) },
  // "And for the first time in three years, you don't have a single place where nobody laughs at you."
  { from: 4325, to: PART4_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.25]} origin="50% 70%">
      <BusStop />
      <Layer><Place x={960} y={900} s={0.9}><Hero expression="sad" /></Place></Layer>
      <Rain />
      <Fade dur={d} outF={40} />
    </Cam>
  ) },
];

// ---------------------------------------------------------------- shot components
const RisingBubbles: React.FC = () => {
  const f = useCurrentFrame();
  return <Layer>{Array.from({ length: 30 }).map((_, i) => <circle key={i} cx={random(`cb${i}`) * W} cy={(random(`cy${i}`) * H - f * 3 + H * 4) % H} r={4 + random(`cr${i}`) * 10} fill="none" stroke="#e8f8ff" strokeWidth={3} opacity={0.6} />)}</Layer>;
};
const WakeUp: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      <Head cx={960} cy={500} s={2.9}><HeroSchool expression={f < 50 ? "calm" : "neutral"} /></Head>
      <Layer>{Array.from({ length: 8 }).map((_, i) => <circle key={i} cx={900 + (i % 3) * 40} cy={720 + ((f * 2 + i * 30) % 160)} r={6} fill="#7fd0ff" opacity={0.8} />)}</Layer>
    </>
  );
};
const Ringing: React.FC = () => {
  const f = useCurrentFrame();
  return <Layer><g transform={`translate(960 540) rotate(${Math.sin(f * 1.3) * 5}) scale(6)`}><Phone recording={false} /></g></Layer>;
};
const Views: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [0, 40], [312, 40000], { extrapolateRight: "clamp" }) / 10) * 10;
  return (
    <Cam dur={dur} z={[1.0, 1.1]} origin="50% 70%">
      <PhoneUI time="12:30 PM" views={v} title="Academy's #200 scrubs fish tanks for a living 😂" likes />
      <Pop text="40,000" x={1560} y={300} size={120} color="#fff" bg="#d62839" at={40} mono />
    </Cam>
  );
};

const ManyPhones: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.15, 1.0]}>
      <AbsoluteFill style={{ background: "#141a2e" }} />
      <Layer>
        {Array.from({ length: 40 }).map((_, i) => {
          const at = i * 2;
          if (f < at) return null;
          const x = 80 + (i % 10) * 190;
          const y = 140 + Math.floor(i / 10) * 250;
          return (
            <g key={i} transform={`translate(${x} ${y}) rotate(${(random(`p${i}`) - 0.5) * 16})`}>
              <rect x={-60} y={-100} width={120} height={200} rx={16} fill="#22252e" stroke={INK} strokeWidth={5} />
              <rect x={-50} y={-86} width={100} height={110} fill="#174a6e" />
              <circle cx={0} cy={-30} r={14} fill="#f6e7d8" />
              <text x={0} y={60} textAnchor="middle" fontSize={30}>😂</text>
            </g>
          );
        })}
      </Layer>
    </Cam>
  );
};

const BubbleHall: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.05]} x={[40, -40]}>
      <Hallway />
      <Layer>
        <Crowd n={5} y={990} s={0.85} x0={60} x1={700} seed="bh" expression="laugh" phones={0.4} />
        <Crowd n={5} y={990} s={0.85} x0={1220} x1={1880} seed="bh2" expression="smirk" talk />
        <Place x={640 + f * 4.5} y={1010} s={0.95}><HeroSchool walk={1} expression="sad" /></Place>
      </Layer>
      {["BLUB", "BLUB BLUB", "blub~", "BLUB"].map((t, i) => <Pop key={i} text={t} x={[300, 1500, 820, 1700][i]} y={[260, 300, 200, 560][i]} size={70} color="#fff" bg="#4cc9f0" at={10 + i * 22} rot={(i % 2 ? 1 : -1) * 8} />)}
    </Cam>
  );
};

const Locker: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const open = ease(f, 6, 20);
  return (
    <Cam dur={dur} z={[1.0, 1.15]}>
      <AbsoluteFill style={{ background: "#c9d3dc" }} />
      <Layer>
        <rect x={660} y={60} width={600} height={960} fill="#2c3e50" stroke={INK} strokeWidth={8} />
        <g transform="translate(960 640) scale(4)">
          <rect x={-22} y={-16} width={44} height={30} rx={6} fill="#ffd84a" stroke={INK} strokeWidth={3} />
          <rect x={-22} y={4} width={44} height={10} rx={3} fill="#3fb96b" stroke={INK} strokeWidth={3} />
        </g>
        {Array.from({ length: 6 }).map((_, i) => <circle key={i} cx={880 + i * 30} cy={740 + ((f * 4 + i * 40) % 240)} r={7} fill="#7fd0ff" />)}
        <g transform={`translate(660 60) scale(${1 - open * 0.85} 1)`}>
          <rect x={0} y={0} width={600} height={960} fill="#4d7ea8" stroke={INK} strokeWidth={8} />
          {[60, 90, 120].map((y) => <line key={y} x1={150} y1={y} x2={450} y2={y} stroke={INK} strokeWidth={5} opacity={0.5} />)}
          <text x={300} y={300} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={90} fill="#fff">200</text>
        </g>
      </Layer>
    </Cam>
  );
};

const CafeTable: React.FC<{ dur: number; laugh: boolean }> = ({ dur, laugh }) => {
  const people: [Who, number][] = [[StudentA, 380], [StudentB, 640], [Sprinter, 900], [StudentC, 1160], [Fish, 1420], [StudentB, 1660]];
  return (
    <Cam dur={dur} z={laugh ? [1.08, 1.0] : [1.0, 1.08]}>
      <Cafeteria />
      <Layer>
        {people.map(([C, x], i) => (
          <Place key={i} x={x} y={1040} s={0.95}>
            <C expression={laugh ? "laugh" : "worried"} armPose={laugh ? "down" : "point"} seed={i * 9} leftHand={undefined} />
          </Place>
        ))}
      </Layer>
      <Table />
      {!laugh && <Pop text="(holding breath)" x={960} y={150} size={56} color={INK} bg="#fff" at={14} />}
      {laugh && <Pop text="HAHAHA" x={960} y={170} size={130} color="#fff" bg="#e76f51" at={2} rot={-4} />}
    </Cam>
  );
};

const PickGoggles: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 10, 40);
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <LockerRoom dark={0.3} />
      <Layer>
        <Place x={1100} y={1060} s={1.3}><Ryder expression="smirk" armPose={t > 0.5 ? "raise" : "reach"} /></Place>
        <g transform={`translate(${900 + t * 200} ${790 - t * 330}) scale(1.4)`}><Goggles r={46} kind="taped" onForehead={false} /></g>
      </Layer>
    </Cam>
  );
};

const Snap: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const bend = ease(f, 0, 86) * 30;
  const snapped = f >= 88;
  const spread = snapped ? ease(f, 88, 100) * 80 : 0;
  return (
    <Cam dur={dur} z={[1.0, 1.2]}>
      <Blur><LockerRoom dark={0.4} /></Blur>
      <Layer>
        <g transform="translate(960 560) scale(2.4)">
          {!snapped ? (
            <g>
              <g transform={`rotate(${-bend} -10 0)`}><path d="M -180 0 L -10 0" stroke="#2b2b36" strokeWidth={10} /><ellipse cx={-90} cy={0} rx={60} ry={42} fill="#8fd3e8" stroke={INK} strokeWidth={8} /></g>
              <g transform={`rotate(${bend} 10 0)`}><path d="M 180 0 L 10 0" stroke="#2b2b36" strokeWidth={10} /><ellipse cx={90} cy={0} rx={60} ry={42} fill="#8fd3e8" stroke={INK} strokeWidth={8} /></g>
              <rect x={-14} y={-24} width={28} height={48} fill="#111" stroke={INK} strokeWidth={4} />
            </g>
          ) : <HalfGoggles spread={spread} />}
          <circle cx={-230} cy={30} r={46} fill="#f3d3b8" stroke={INK} strokeWidth={8} />
          <circle cx={230} cy={30} r={46} fill="#f3d3b8" stroke={INK} strokeWidth={8} />
        </g>
      </Layer>
      {snapped && <Flash at={[88]} color="#ffffff" />}
      {snapped && <Pop text="SNAP" x={960} y={180} size={130} color="#fff" bg="#d62839" at={88} />}
    </Cam>
  );
};

const FillSink: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <LockerRoom dark={0.35} />
      <Layer>
        <Place x={1300} y={1060} s={1.2}><Machine expression="stern" armPose="reach" /></Place>
        <Sink x={760} y={640} s={1.4} water={ease(f, 0, dur, 0.1, 1)} />
        <rect x={866} y={560} width={14} height={90} fill="#7fd0ff" opacity={0.85} />
      </Layer>
    </Cam>
  );
};

const SlowHeart: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const period = interpolate(f, [0, dur], [18, 40]);
  const beat = Math.max(0, 1 - ((f % period) / period) * 5);
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#071a1f" }} />
      <Layer>
        <g transform={`translate(960 540) scale(${3 * (1 + beat * 0.12)})`}>
          <path d="M 0 40 C -90 -20 -60 -90 0 -50 C 60 -90 90 -20 0 40 Z" fill="#e63946" stroke={INK} strokeWidth={6} />
        </g>
      </Layer>
      <Pop text={`${Math.round(interpolate(f, [0, dur], [80, 52]))} BPM`} x={960} y={900} size={80} color="#2ef2a0" mono at={0} />
    </Cam>
  );
};

const PullUp: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 6, 26);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <LockerRoom dark={0.3} />
      <Layer>
        <Place x={720} y={980} s={1.0} rot={-50 + t * 50}><HeroSchool expression="calm" /></Place>
        <Sink x={430} y={740} s={1.0} />
        <Place x={1000} y={940} s={1.05}><Ryder expression="stern" armPose="raise" /></Place>
        {Array.from({ length: 10 }).map((_, i) => <circle key={i} cx={560 + i * 14} cy={600 + ((f * 6 + i * 23) % 200)} r={6} fill="#7fd0ff" opacity={t} />)}
      </Layer>
    </Cam>
  );
};

const BagOut: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 10, 34);
  const leave = ease(f, 60, dur);
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <LockerRoom dark={0.35} />
      <Layer>
        <rect x={1450} y={120} width={360} height={260} fill="#5b6c80" stroke="#6b5b4b" strokeWidth={14} />
        <Place x={1180 + leave * 900} y={1000} s={1.05}><Ryder expression="laugh" armPose={t < 1 ? "throw" : "down"} t0={10} walk={leave > 0 ? 1 : 0} /></Place>
        <Place x={900 + leave * 1100} y={1000} s={1.0}><Machine expression="smirk" walk={leave > 0 ? 1 : 0} /></Place>
        {t < 1 && <g transform={`translate(${1250 + t * 380} ${560 - Math.sin(t * Math.PI) * 300 - t * 300})`}><Bag /></g>}
        <Place x={380} y={1000} s={1.0}><HeroSchool expression="neutral" /></Place>
      </Layer>
      <div style={{ position: "absolute", left: 1450, top: 120, width: 360, height: 260, overflow: "hidden" }}><div style={{ position: "absolute", left: -1450, top: -120, width: W, height: H }}><Rain density={120} /></div></div>
    </Cam>
  );
};

const Losses: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.06]}>
    <AbsoluteFill style={{ background: "#141a2e" }} />
    {[["SCHOLARSHIP", 7, 420], ["JOB", 38, 1000], ["DORIS", 74, 1520]].map(([t, at, x]) => (
      <React.Fragment key={t as string}>
        <Pop text={t as string} x={x as number} y={540} size={80} color="#fff" bg="#2b3a55" at={at as number} />
        <Stamp text="NO" x={x as number} y={540} at={(at as number) + 6} size={120} />
      </React.Fragment>
    ))}
    <Rain opacity={0.3} />
  </Cam>
);

export const Part4: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.5} />
    <Audio src={staticFile("audio/part4.mp3")} />
  </AbsoluteFill>
);
