import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Coach, Fish, Fisherman, HeroFinal, Judge, Lifeguard, Machine, Ryder, Sprinter, StudentA, StudentB, StudentC } from "../characters/cast";
import { AcademyPool, BigNumber, Boat, Bubbles, Cam, Flash, Layer, Rain, Sand, StormSea, StormSky, Underwater, Vignette } from "./scenes";

// PART 1 — HOOK. Cuts are placed on word timings of the ElevenLabs voiceover (public/audio/part1.mp3).
export const PART1_FRAMES = 1094;

const HEAD_Y = 337; // head centre above the feet for tall = 1 characters

const Hero: React.FC = () => <HeroFinal expression="calm" gogglesOnEyes />;

// Place a character so that its head centre lands on (cx, cy).
const Head: React.FC<{ cx: number; cy: number; s: number; headY?: number; rot?: number; children: React.ReactNode }> = ({ cx, cy, s, headY = HEAD_Y, rot = 0, children }) => (
  <Layer>
    <g transform={`translate(${cx} ${cy}) rotate(${rot}) scale(${s}) translate(0 ${headY})`}>{children}</g>
  </Layer>
);

const Floating: React.FC<{ cx: number; cy: number; s: number }> = ({ cx, cy, s }) => {
  const f = useCurrentFrame();
  return <Head cx={cx} cy={cy + Math.sin(f / 22) * 8} s={s} rot={-8 + Math.sin(f / 30) * 3}><Hero /></Head>;
};

const BlurredBeach: React.FC = () => (
  <AbsoluteFill style={{ filter: "blur(9px)", transform: "scale(1.05)" }}>
    <StormSky />
    <StormSea horizon={560} bottom={860} />
    <Sand top={860} />
  </AbsoluteFill>
);

const Timer: React.FC<{ from: number; to: number; dur: number; size: number; x?: number; y?: number }> = ({ from, to, dur, size, x, y }) => {
  const f = useCurrentFrame();
  const sec = Math.floor(interpolate(f, [0, dur], [from, to], { extrapolateRight: "clamp" }));
  const text = `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`;
  return <BigNumber text={text} size={size} x={x} y={y} color="#d8f3ff" />;
};

// ---------------------------------------------------------------- shots
const shots: { from: number; to: number; el: (dur: number) => React.ReactNode }[] = [
  // "3 minutes." — wide, the hero tiny in deep water
  { from: 0, to: 36, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Underwater />
      <Floating cx={960} cy={500} s={0.55} />
      <Bubbles x={985} y={470} count={10} seed="s1" />
      <Timer from={178} to={179} dur={d} size={90} x={1660} y={140} />
    </Cam>
  ) },
  // big timer lands on "minutes"
  { from: 36, to: 65, el: (d) => (
    <Cam dur={d} z={[1.0, 1.04]}>
      <AbsoluteFill style={{ filter: "blur(10px)" }}><Underwater /></AbsoluteFill>
      <BigNumber text="3:00" size={300} color="#d8f3ff" />
    </Cam>
  ) },
  // "That's how long you've been underwater." — medium, slow push
  { from: 65, to: 141, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Underwater />
      <Floating cx={960} cy={430} s={1.25} />
      <Bubbles x={1000} y={470} count={16} seed="s3" />
    </Cam>
  ) },
  // "On the beach," — storm beach, people facing the sea (the camera is the sea)
  { from: 141, to: 180, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <StormSky />
      <StormSea horizon={520} bottom={800} />
      <Sand top={800} />
      <Layer>
        {[
          [260, <StudentB key="a" expression="worried" />], [520, <Coach key="b" expression="scared" rightHand={undefined} />],
          [780, <StudentC key="c" expression="sad" tears />], [1040, <Fisherman key="d" expression="worried" />],
          [1300, <StudentA key="e" expression="scared" />], [1560, <Judge key="f" expression="worried" rightHand={undefined} />],
        ].map(([x, p], i) => <g key={i} transform={`translate(${x as number} ${1000 + (i % 2) * 20}) scale(0.62)`}>{p as React.ReactNode}</g>)}
      </Layer>
      <Rain />
    </Cam>
  ) },
  // "someone is already crying."
  { from: 180, to: 249, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} origin="50% 40%">
      <BlurredBeach />
      <Head cx={960} cy={470} s={2.5}><StudentC expression="sad" tears /></Head>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Someone else is calling an ambulance."
  { from: 249, to: 340, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]} x={[30, -30]}>
      <BlurredBeach />
      <Head cx={900} cy={480} s={2.5}><StudentA expression="worried" leftHand={undefined} /></Head>
      <Layer>
        <g transform="translate(1050 520) rotate(12)">
          <rect x={-34} y={-62} width={68} height={124} rx={12} fill="#22252e" stroke="#1b1b25" strokeWidth={8} />
          <rect x={-26} y={-50} width={52} height={96} rx={4} fill="#7fd0ff" />
          <circle cx={-20} cy={70} r={34} fill="#f1d0b5" stroke="#1b1b25" strokeWidth={8} />
        </g>
      </Layer>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "The lifeguards gave up after 90 seconds."
  { from: 340, to: 425, el: (d) => (
    <Cam dur={d} z={[1.05, 1.0]}>
      <StormSky />
      <StormSea horizon={420} big />
      <BoatRocking />
      <BigNumber text="1:30" size={130} x={1560} y={190} color="#ffd6d6" at={43} />
      <Rain />
    </Cam>
  ) },
  // "Nobody stays down that long." — lifeguard close-up
  { from: 425, to: 482, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ filter: "blur(9px)" }}><StormSky /><StormSea horizon={420} big /></AbsoluteFill>
      <Head cx={960} cy={480} s={2.5} headY={345}><Lifeguard expression="worried" rightHand={undefined} /></Head>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Nobody comes back from that." — wide sea, lightning on "that"
  { from: 482, to: 549, el: (d) => (
    <Cam dur={d} z={[1.08, 1.0]}>
      <StormSky flashAt={[35]} />
      <StormSea horizon={380} big />
      <Rain />
    </Cam>
  ) },
  // "The water is black." — looking up at the surface from below
  { from: 549, to: 610, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <Underwater lookUp darkness={0.25} />
      <Floating cx={960} cy={760} s={0.7} />
    </Cam>
  ) },
  // "The storm is right above you." — lightning lights the surface
  { from: 610, to: 673, el: (d) => (
    <Cam dur={d} z={[1.06, 1.12]}>
      <Underwater lookUp darkness={0.25} flashAt={[4, 30]} />
      <Floating cx={960} cy={760} s={0.7} />
    </Cam>
  ) },
  // "Your goggles are held together with tape." — extreme close-up on the tape
  { from: 673, to: 754, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Underwater darkness={0.1} />
      <Head cx={960} cy={560} s={4.6}><Hero /></Head>
      <Bubbles x={1080} y={760} count={8} seed="s12" />
    </Cam>
  ) },
  // "And you are completely calm."
  { from: 754, to: 830, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Underwater darkness={0.15} />
      <Head cx={960} cy={500} s={2.9}><Hero /></Head>
      <Bubbles x={985} y={580} count={12} seed="s13" spread={20} />
    </Cam>
  ) },
  // "Because for 3 years, darkness has been the only place" — tiny in the dark
  { from: 830, to: 917, el: (d) => <DarkWide dur={d} /> },
  // "where nobody laughs at you." — close-up, fading into the dark
  { from: 917, to: 989, el: (d) => <FadeClose dur={d} /> },
  // white flash — "21 DAYS EARLIER"
  { from: 989, to: 1009, el: () => <DaysEarlier /> },
  // "the whole academy is laughing." — bright pool, everyone laughing
  { from: 1009, to: PART1_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} origin="50% 70%">
      <AcademyPool />
      <Layer>
        {[
          [200, <StudentA key="a" expression="laugh" />], [450, <Sprinter key="b" expression="laugh" />],
          [720, <Fish key="c" expression="laugh" />], [980, <Ryder key="d" expression="laugh" />],
          [1240, <Machine key="e" expression="smirk" />], [1480, <Coach key="f" expression="smile" />],
          [1720, <StudentB key="g" expression="laugh" />],
        ].map(([x, p], i) => <g key={i} transform={`translate(${x as number} ${1050}) scale(0.68)`}>{p as React.ReactNode}</g>)}
      </Layer>
      <Flash at={[0]} color="#ffffff" />
    </Cam>
  ) },
];

const BoatRocking: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Layer>
      <g transform={`translate(960 ${700 + Math.sin(f / 9) * 14}) rotate(${Math.sin(f / 11) * 6})`}>
        <Boat>
          <g transform="translate(-60 10) scale(0.75)"><Lifeguard expression="worried" rightHand={undefined} /></g>
          <g transform="translate(90 10) scale(0.72)"><Lifeguard expression="sad" rightHand={undefined} skin="#e0b48f" hairStyle="cap" hairAccent="#e63946" /></g>
        </Boat>
      </g>
      {/* foreground wave hides the waterline */}
      <path d={`M 0 ${760 + Math.sin(f / 8) * 10} Q 480 ${720 + Math.sin(f / 7) * 14} 960 ${770} T 1920 ${750 + Math.sin(f / 9) * 10} L 1920 1080 L 0 1080 Z`} fill="#2a4351" />
    </Layer>
  );
};

const DarkWide: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const dark = interpolate(f, [0, dur], [0.25, 0.7], { extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.12, 1.0]}>
      <Underwater darkness={dark} />
      <Floating cx={960} cy={520} s={0.35} />
      <Bubbles x={968} y={510} count={6} seed="s14" spread={10} />
    </Cam>
  );
};

const FadeClose: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const fade = interpolate(f, [dur * 0.45, dur], [0, 0.85], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.05, 1.18]}>
      <Underwater darkness={0.55} />
      <Head cx={960} cy={520} s={2.9}><Hero /></Head>
      <Bubbles x={985} y={600} count={6} seed="s15" spread={16} />
      <AbsoluteFill style={{ background: "#060c18", opacity: fade }} />
    </Cam>
  );
};

const DaysEarlier: React.FC = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 5, 20], [1.25, 1.0, 0.97], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#f4fbff", alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `scale(${s})`, fontFamily: "DejaVu Sans, Arial", fontWeight: 900, fontSize: 120, letterSpacing: 10, color: "#1f4e8c" }}>
        21 DAYS EARLIER
      </div>
    </AbsoluteFill>
  );
};

export const Part1: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.45} />
    <Audio src={staticFile("audio/part1.mp3")} />
  </AbsoluteFill>
);
