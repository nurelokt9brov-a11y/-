import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK } from "../characters/Person";
import { HeroFinal, Lifeguard, Ryder, Starter, StudentA, StudentB, StudentC, Coach, Judge, Fisherman, Sprinter, Fish } from "../characters/cast";
import { BigNumber, Boat, Bubbles, Cam, Flash, H, Layer, Rain, Sand, StormSea, StormSky, Underwater, Vignette, W } from "./scenes";
import { Blur, ease, FONT, Head, Place, Pop, Swimmer, WaterFront, Who } from "./kit";
import { Pillars } from "./Part6";

// PART 8 — THE STORM. Cuts follow public/audio/part8.mp3 timings.
export const PART8_FRAMES = 2550;

const Hero: Who = (o) => <HeroFinal expression="calm" gogglesOnEyes {...o} />;
const RyderW: Who = (o) => <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" gogglesOnEyes {...o} />;
const SEA = "#2a4351";

// ---------------------------------------------------------------- pieces
const Timer: React.FC<{ from: number; to: number; dur: number; size: number; x?: number; y?: number }> = ({ from, to, dur, size, x, y }) => {
  const f = useCurrentFrame();
  const sec = Math.floor(interpolate(f, [0, dur], [from, to], { extrapolateRight: "clamp" }));
  return <BigNumber text={`${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`} size={size} x={x} y={y} color="#d8f3ff" />;
};

// Brown, sandy, churned-up water.
const Murk: React.FC<{ dark?: number; flashAt?: number[] }> = ({ dark = 0.3, flashAt = [] }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Underwater darkness={dark} flashAt={flashAt} />
      <AbsoluteFill style={{ background: "#5a4326", opacity: 0.55 }} />
      <Layer>
        {Array.from({ length: 70 }).map((_, i) => {
          const x = (i * 283 + f * (1.5 + (i % 4))) % (W + 40) - 20;
          const y = (i * 157 + Math.sin(f / 20 + i) * 30) % H;
          return <circle key={i} cx={x} cy={y} r={2 + (i % 3) * 2} fill="#c8a878" opacity={0.35} />;
        })}
      </Layer>
    </AbsoluteFill>
  );
};

// Head bobbing at a stormy waterline.
const Bobbing: React.FC<{ who: Who; x: number; y: number; s: number; props?: any; amp?: number; under?: (f: number) => number }> = ({ who: C, x, y, s, props, amp = 18, under }) => {
  const f = useCurrentFrame();
  const dy = Math.sin(f / 9 + x) * amp + (under ? under(f) : 0);
  return (
    <>
      <Head cx={x} cy={y + dy} s={s}><C {...props} /></Head>
      <Layer>
        <path d={`M 0 ${y + 40 * s + Math.sin(f / 7) * 10} Q ${W / 4} ${y + 10 * s + Math.sin(f / 6) * 16} ${W / 2} ${y + 50 * s} T ${W} ${y + 30 * s + Math.sin(f / 8) * 10} L ${W} ${H} L 0 ${H} Z`} fill={SEA} opacity={0.94} />
      </Layer>
    </>
  );
};

const Buoy: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => {
  const f = useCurrentFrame();
  return (
    <Layer>
      <g transform={`translate(${x} ${y + Math.sin(f / 10) * 12 * s}) rotate(${Math.sin(f / 13) * 10}) scale(${s})`}>
        <circle cx={0} cy={0} r={70} fill="#ff7b00" stroke={INK} strokeWidth={8} />
        <rect x={-70} y={-12} width={140} height={24} fill="#fff" stroke={INK} strokeWidth={5} />
        <rect x={-6} y={-150} width={12} height={90} fill="#444" />
        <path d="M 6 -150 L 70 -130 L 6 -110 Z" fill="#ffd166" stroke={INK} strokeWidth={4} />
      </g>
    </Layer>
  );
};

// Rain smashing the surface: tiny splash rings everywhere.
const Boiling: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #31495a, #1c2e3a)" }} />
      <Layer>
        {Array.from({ length: 140 }).map((_, i) => {
          const t = ((f + i * 7) % 14) / 14;
          const x = (i * 137) % W;
          const y = 120 + ((i * 89) % (H - 120));
          return (
            <g key={i}>
              <ellipse cx={x} cy={y} rx={10 + t * 60} ry={4 + t * 18} fill="none" stroke="#e8f4fa" strokeWidth={6} opacity={(1 - t) * 0.95} />
              {t < 0.3 && <g><line x1={x} y1={y - 50} x2={x} y2={y - 6} stroke="#ffffff" strokeWidth={5} /><circle cx={x - 14} cy={y - 18 - t * 40} r={5} fill="#fff" /><circle cx={x + 14} cy={y - 18 - t * 40} r={5} fill="#fff" /></g>}
            </g>
          );
        })}
      </Layer>
    </AbsoluteFill>
  );
};

const RoughWide: React.FC<{ flashAt?: number[]; heads?: boolean; buoy?: boolean }> = ({ flashAt = [], heads, buoy }) => (
  <AbsoluteFill>
    <StormSky flashAt={flashAt} />
    <StormSea horizon={420} big />
    {buoy && <Buoy x={1300} y={620} s={0.7} />}
    {heads && <Heads />}
    <Rain />
  </AbsoluteFill>
);

const Heads: React.FC<{ turn?: number }> = ({ turn = 0 }) => {
  const f = useCurrentFrame();
  return (
    <Layer>
      {Array.from({ length: 9 }).map((_, i) => {
        const x = 260 + i * 170 - turn * f * (1.2 + (i % 3) * 0.4);
        const y = 640 + (i % 3) * 40 + Math.sin(f / 8 + i) * 10;
        return <g key={i}><circle cx={x} cy={y} r={20} fill={["#06d6a0", "#ef476f", "#ffd166", "#4cc9f0"][i % 4]} stroke={INK} strokeWidth={5} /><path d={`M ${x - 40} ${y + 14} Q ${x} ${y + 2} ${x + 40} ${y + 14}`} stroke="#cfdde3" strokeWidth={5} fill="none" /></g>;
      })}
    </Layer>
  );
};

// Everyone swims for shore (left). Ryder (blond) keeps going right.
const Scatter: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #2d4656, #1a2c37)" }} />
      <Layer>
        {Array.from({ length: 8 }).map((_, i) => (
          <polyline key={i} points={Array.from({ length: 26 }).map((_, k) => `${k * 80 - 40},${120 + i * 130 + Math.sin(k + f / 6 + i) * 14}`).join(" ")} stroke="#cfdde3" strokeWidth={4} fill="none" opacity={0.3} />
        ))}
        <rect x={0} y={0} width={150} height={H} fill="#d9c49a" />
        <text x={75} y={H / 2} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={44} fill="#6b5a3a" transform={`rotate(-90 75 ${H / 2})`}>SHORE</text>
      </Layer>
      <Layer>
        {[1, 2, 3, 4, 5, 6, 7].map((i) => (
          <g key={i}><Swimmer who={(o) => <HeroFinal {...o} skin={["#f6e0cc", "#c98e66", "#8d5a3b", "#e8c3a0"][i % 4]} hairStyle="swimcap" hairAccent={["#06d6a0", "#ef476f", "#ffd166", "#4cc9f0"][i % 4]} topAccent="#555" />} x={1300 - i * 60 - f * 4} y={150 + i * 115} s={0.33} dir={-1} water={SEA} /></g>
        ))}
        <Swimmer who={RyderW} x={1200 + f * 3} y={520} s={0.38} water={SEA} />
      </Layer>
      <Pop text="RYDER" x={1300 + f * 3} y={420} size={60} color="#fff" bg="#d62839" at={62} />
      <Rain />
    </Cam>
  );
};

const Cramp: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const lift = Math.sin(f / 14) * 120;
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <StormSky />
      <AbsoluteFill style={{ background: SEA, top: 600 }} />
      <Bobbing who={RyderW} x={960} y={520 - lift * 0.6} s={1.6} amp={6} props={{ expression: f > 80 ? "scared" : "worried" }} />
      {f > 80 && <Pop text="CRAMP!" x={1400} y={300} size={110} color="#fff" bg="#d62839" at={80} rot={-6} />}
      <Rain />
    </Cam>
  );
};

const UnderAgain: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.08]}>
    <StormSky />
    <AbsoluteFill style={{ background: SEA, top: 600 }} />
    <Bobbing who={RyderW} x={960} y={560} s={1.3} amp={4} props={{ expression: "scared" }} under={(f) => {
      // under (0-6), up (16-26), under (55+)
      const k = f < 16 ? ease(f, 0, 8, 0, 230) : f < 55 ? ease(f, 16, 26, 230, 0) : ease(f, 55, 66, 0, 260);
      return k;
    }} />
    <Rain />
  </Cam>
);

const NoComeUp: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.05]}>
    <StormSky />
    <AbsoluteFill style={{ background: SEA, top: 600 }} />
    <Layer><path d="M 0 640 Q 480 600 960 650 T 1920 630 L 1920 1080 L 0 1080 Z" fill={SEA} /></Layer>
    <Bubbles x={960} y={700} count={5} seed="nc" spread={30} />
    <Rain />
  </Cam>
);

const BoatRocking: React.FC<{ look?: boolean }> = ({ look }) => {
  const f = useCurrentFrame();
  return (
    <Layer>
      <g transform={`translate(960 ${700 + Math.sin(f / 9) * 14}) rotate(${Math.sin(f / 11) * 6})`}>
        <Boat>
          <g transform="translate(-60 10) scale(0.75)"><Lifeguard expression={look ? "sad" : "worried"} lookX={look ? 1 : 0} rightHand={undefined} /></g>
          <g transform="translate(90 10) scale(0.72)"><Lifeguard expression={look ? "sad" : "worried"} lookX={look ? -1 : 0} rightHand={undefined} skin="#e0b48f" hairStyle="cap" hairAccent="#e63946" /></g>
        </Boat>
      </g>
      <path d={`M 0 ${760 + Math.sin(f / 8) * 10} Q 480 ${720 + Math.sin(f / 7) * 14} 960 ${770} T 1920 ${750 + Math.sin(f / 9) * 10} L 1920 1080 L 0 1080 Z`} fill={SEA} />
    </Layer>
  );
};

const DiversIn: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <Murk dark={0.2} />
      <Layer>
        {[760, 1160].map((x, i) => (
          <g key={x} transform={`translate(${x} ${interpolate(f, [0, dur], [-100, 560]) + i * 40}) rotate(180) scale(0.7) translate(0 -337)`}>
            <Lifeguard expression="determined" gogglesOnEyes armPose="raise" kick rightHand={undefined} />
          </g>
        ))}
      </Layer>
      <Bubbles x={760} y={200} count={12} seed="d1" />
      <Bubbles x={1160} y={240} count={12} seed="d2" />
      <Flash at={[0]} color="#ffffff" />
    </Cam>
  );
};

const ShakeHeads: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const sh = Math.sin(f / 4) * 10;
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <StormSky />
      <AbsoluteFill style={{ background: SEA, top: 560 }} />
      <Bobbing who={(o) => <Lifeguard {...o} />} x={720} y={520} s={1.3} amp={5} props={{ expression: "sad", rightHand: undefined }} />
      <Layer><g transform={`rotate(${sh} 1200 520)`} /></Layer>
      <Head cx={1200} cy={510 + Math.sin(f / 9) * 5} s={1.3} rot={sh}><Lifeguard expression="sad" rightHand={undefined} skin="#e0b48f" hairStyle="cap" hairAccent="#e63946" /></Head>
      <Layer><path d={`M 0 ${590 + Math.sin(f / 7) * 8} Q 480 560 960 600 T 1920 580 L 1920 1080 L 0 1080 Z`} fill={SEA} /></Layer>
      <Rain />
    </Cam>
  );
};

const NoHand: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const vis = interpolate(f, [0, dur * 0.8], [0.9, 0.05], { extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <Murk dark={0.3} />
      <Layer>
        <g opacity={vis}>
          <rect x={860} y={620} width={110} height={500} rx={40} fill="#15161c" stroke={INK} strokeWidth={8} />
          <circle cx={915} cy={600} r={90} fill="#f1d0b5" stroke={INK} strokeWidth={8} />
          {[-50, -18, 16, 48].map((dx) => <rect key={dx} x={915 + dx - 16} y={470} width={32} height={110} rx={16} fill="#f1d0b5" stroke={INK} strokeWidth={7} />)}
        </g>
      </Layer>
      <AbsoluteFill style={{ background: "#4a3720", opacity: 1 - vis }} />
    </Cam>
  );
};

const Flashback: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ filter: "sepia(0.55) saturate(0.8) brightness(1.05)" }}>
        <Pillars offset={300 + f * 2} dark={0.15} numbers={false} />
        <Layer>
          <g transform={`translate(${1200 - f * 4} 360) scale(0.55)`}><g transform="translate(-170 0) rotate(90)"><HeroFinal armPose="down" gogglesOnEyes expression="calm" /></g></g>
          {[0, 1, 2].map((i) => {
            const x = ((W - ((f * 6 + i * 640) % (W + 400))) + 200);
            return <path key={i} d={`M ${x} ${700 + i * 60} l -160 0 m 0 0 l 40 -26 m -40 26 l 40 26`} stroke="#fff" strokeWidth={10} fill="none" opacity={0.65} strokeLinecap="round" />;
          })}
        </Layer>
      </AbsoluteFill>
      <div style={{ position: "absolute", left: 60, top: 50, fontFamily: FONT, fontWeight: 900, fontSize: 52, color: "#fff4dc", letterSpacing: 4, opacity: 0.9 }}>UNDER THE PIER · EVERY MORNING</div>
    </Cam>
  );
};

const LeftDown: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const a1 = ease(f, 0, 12), a2 = ease(f, 19, 31);
  return (
    <AbsoluteFill style={{ background: "#0d1a24" }}>
      <Layer>
        <path d={`M 1300 380 L ${1300 - 640 * a1} 380`} stroke="#fff" strokeWidth={36} strokeLinecap="round" fill="none" />
        {a1 > 0.95 && <path d="M 700 330 L 640 380 L 700 430" stroke="#fff" strokeWidth={36} strokeLinecap="round" strokeLinejoin="round" fill="none" />}
        {a2 > 0 && <path d={`M 660 380 L 660 ${380 + 460 * a2}`} stroke="#2ef2a0" strokeWidth={36} strokeLinecap="round" fill="none" />}
        {a2 > 0.95 && <path d="M 610 780 L 660 840 L 710 780" stroke="#2ef2a0" strokeWidth={36} strokeLinecap="round" strokeLinejoin="round" fill="none" />}
        <text x={1000} y={330} fontFamily={FONT} fontWeight={900} fontSize={90} fill="#fff" textAnchor="middle" opacity={a1}>LEFT</text>
        <text x={760} y={700} fontFamily={FONT} fontWeight={900} fontSize={90} fill="#2ef2a0" opacity={a2}>DOWN</text>
      </Layer>
    </AbsoluteFill>
  );
};

const OneBreath: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const sc = 2.4 + ease(f, 0, 25, 0, 0.12) - ease(f, 30, 44, 0, 0.12);
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <Blur><StormSky /><StormSea horizon={420} big /></Blur>
      <Head cx={960} cy={500} s={sc}><Hero /></Head>
      <Layer><path d={`M 0 ${800 + Math.sin(f / 7) * 12} Q 480 770 960 810 T 1920 790 L 1920 1080 L 0 1080 Z`} fill={SEA} /></Layer>
      <Pop text="1 BREATH" x={1500} y={240} size={80} color="#fff" bg="#2a9d8f" at={6} />
      <Rain opacity={0.45} />
    </Cam>
  );
};

// Hero lets the current carry him: left, then down, into the brown dark.
const Drift: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, dur * 0.55], [1500, 900], { extrapolateRight: "clamp" });
  const y = interpolate(f, [dur * 0.4, dur], [330, 700], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <Murk dark={interpolate(f, [0, dur], [0.15, 0.45])} />
      <Layer><g transform={`translate(${x} ${y}) rotate(${interpolate(f, [dur * 0.4, dur], [0, 40], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}) scale(-0.6 0.6)`}><g transform="translate(-170 0) rotate(90)"><Hero armPose="down" /></g></g></Layer>
      <Layer><path d={`M 1700 330 L 900 330 Q 760 330 760 470 L 760 760`} stroke="#fff" strokeWidth={6} strokeDasharray="20 18" fill="none" opacity={0.35} /></Layer>
      <Bubbles x={x - 80} y={y - 20} count={6} seed="dr" spread={10} />
    </Cam>
  );
};

const DarkTimer: React.FC<{ dur: number; t: number }> = ({ dur, t }) => (
  <Cam dur={dur} z={[1.0, 1.04]}>
    <Blur px={10}><Murk dark={0.45} /></Blur>
    <Timer from={t} to={t + 1} dur={dur} size={300} />
  </Cam>
);

const BeachRun: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const cast: [Who, any][] = [[StudentB, { expression: "scared" }], [Coach, { expression: "scared", rightHand: undefined }], [Judge, { expression: "worried", rightHand: undefined }], [StudentA, { expression: "scared" }], [Sprinter, { expression: "worried" }], [Fish, { expression: "worried" }]];
  return (
    <Cam dur={dur} z={[1.0, 1.04]}>
      <StormSky />
      <StormSea horizon={460} bottom={760} />
      <Sand top={760} />
      <Layer>
        {cast.map(([C, p], i) => (
          <Place key={i} x={-200 + i * 330 + f * 5} y={1000 + (i % 2) * 30} s={0.58} flip><C {...p} walk={2.4} talk /></Place>
        ))}
      </Layer>
      <Pop text="RYDER!" x={560} y={260} size={90} color={INK} bg="#fff" at={8} rot={-5} />
      <Bubble at={58} />
      <Rain />
    </Cam>
  );
};

const Bubble: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const s = ease(f, at, at + 6, 0.4, 1);
  return (
    <Layer>
      <g transform={`translate(1380 250) scale(${s}) rotate(4)`}>
        <rect x={-210} y={-90} width={420} height={180} rx={36} fill="#fff" stroke={INK} strokeWidth={8} />
        <path d="M -40 88 L -80 150 L 20 88" fill="#fff" stroke={INK} strokeWidth={8} strokeLinejoin="round" />
        <g transform="translate(-60 0)"><Goggles r={70} kind="taped" onForehead={false} /></g>
        <text x={120} y={30} fontFamily={FONT} fontWeight={900} fontSize={90} fill={INK} textAnchor="middle">!!</text>
      </g>
    </Layer>
  );
};

const Reach: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const grab = f > 94;
  const rx = interpolate(f, [0, dur], [1250, 1160]);
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <Murk dark={0.55} flashAt={[30]} />
      <Layer>
        <g transform={`translate(${rx} 640) rotate(${-110 + Math.sin(f / 20) * 6}) scale(0.7)`}><g transform="translate(-170 0) rotate(90)"><RyderW expression="scared" armPose="spread" still /></g></g>
        <g transform={`translate(${560 + ease(f, 0, 90, 0, 220)} 520) scale(0.75)`}><g transform="translate(-170 0) rotate(90)"><Hero armPose="raise" kick /></g></g>
      </Layer>
      <Pop text="FABRIC" x={1450} y={220} size={56} color="#fff" bg="rgba(0,0,0,0.55)" at={2} />
      <Pop text="A WETSUIT" x={1450} y={310} size={56} color="#fff" bg="rgba(0,0,0,0.55)" at={65} />
      <Pop text="A WRIST" x={1450} y={400} size={56} color="#2ef2a0" bg="rgba(0,0,0,0.7)" at={96} />
      {grab && <Flash at={[95]} color="#ffffff" />}
    </Cam>
  );
};

const KickUp: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, dur], [760, 420]);
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <Murk dark={interpolate(f, [0, dur], [0.5, 0.15])} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 0%, rgba(255,255,255,0.35), transparent 60%)" }} />
      <Layer>
        <g transform={`translate(960 ${y}) rotate(-90) scale(0.7)`}><g transform="translate(-170 0) rotate(90)"><Hero armPose="raise" kick /></g></g>
        <g transform={`translate(1010 ${y + 300}) rotate(-80) scale(0.68)`}><g transform="translate(-170 0) rotate(90)"><RyderW expression="sad" armPose="raise" still /></g></g>
      </Layer>
      <Bubbles x={960} y={y - 120} count={14} seed="ku" />
    </Cam>
  );
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const shots: Shot[] = [
  // "At the halfway buoy,"
  { from: 0, to: 40, el: (d) => (
    <Cam dur={d} z={[1.0, 1.05]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #4b5d73, #6f7f8f 50%, #3d5a80 50%)" }} />
      <StormSea horizon={540} />
      <Buoy x={1150} y={640} />
      <Heads />
    </Cam>
  ) },
  // "the storm arrives all at once."
  { from: 40, to: 103, el: (d) => <Cam dur={d} z={[1.08, 1.0]}><RoughWide flashAt={[14]} heads buoy /></Cam> },
  // "The waves are two meters high."
  { from: 103, to: 182, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <RoughWide />
      <Layer>
        <line x1={1500} y1={420} x2={1500} y2={760} stroke="#fff" strokeWidth={8} />
        <line x1={1460} y1={420} x2={1540} y2={420} stroke="#fff" strokeWidth={8} />
        <line x1={1460} y1={760} x2={1540} y2={760} stroke="#fff" strokeWidth={8} />
      </Layer>
      <Pop text="2 m" x={1660} y={590} size={110} color="#fff" bg="#d62839" at={14} mono />
    </Cam>
  ) },
  // "Rain hits the water so hard, it looks like it's boiling."
  { from: 182, to: 284, el: (d) => <Cam dur={d} z={[1.0, 1.1]}><Boiling /></Cam> },
  // "The race is over, everyone knows it."
  { from: 284, to: 390, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <StormSky />
      <StormSea horizon={460} bottom={760} />
      <Sand top={760} />
      <Layer>
        <Place x={700} y={1010} s={0.8}><Starter expression="worried" rightHand={undefined} /></Place>
        <Place x={1100} y={1010} s={0.8}><Judge expression="worried" rightHand={undefined} lookX={-1} /></Place>
      </Layer>
      <Pop text="RACE OVER" x={960} y={220} size={100} color="#fff" bg="#d62839" at={22} />
      <Rain />
    </Cam>
  ) },
  // "The horn sounds again and again."
  { from: 390, to: 455, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <StormSky />
      <StormSea horizon={460} bottom={760} />
      <Sand top={760} />
      <Layer><Place x={960} y={1040} s={1.15}><Starter expression="scared" rightHand={undefined} armPose="raise" /></Place></Layer>
      <Pop text="HORN!" x={560} y={260} size={100} color="#fff" bg="#d62839" at={0} rot={-6} />
      <Pop text="HORN!" x={1380} y={330} size={100} color="#fff" bg="#d62839" at={22} rot={5} />
      <Pop text="HORN!" x={800} y={480} size={100} color="#fff" bg="#d62839" at={42} rot={-3} />
      <Rain />
    </Cam>
  ) },
  // "Everyone turns for the shore, except Ryder."
  { from: 455, to: 551, el: (d) => <Scatter dur={d} /> },
  // "A wave lifts him, drops him, and his leg locks into a cramp."
  { from: 551, to: 680, el: (d) => <Cramp dur={d} /> },
  // "He goes under, he comes up, he goes under."
  { from: 680, to: 774, el: (d) => <UnderAgain dur={d} /> },
  // "He doesn't come up."
  { from: 774, to: 812, el: (d) => <NoComeUp dur={d} /> },
  // "The lifeguard boat is there in 40 seconds."
  { from: 812, to: 870, el: (d) => (
    <Cam dur={d} z={[1.05, 1.0]}>
      <StormSky />
      <StormSea horizon={420} big />
      <BoatRocking />
      <BigNumber text="0:40" size={130} x={1560} y={190} color="#ffd6d6" at={16} />
      <Rain />
    </Cam>
  ) },
  // "Two safety divers go in."
  { from: 870, to: 932, el: (d) => <DiversIn dur={d} /> },
  // "They come back up, shaking their heads."
  { from: 932, to: 998, el: (d) => <ShakeHeads dur={d} /> },
  // "The water is brown with sand."
  { from: 998, to: 1060, el: (d) => <Cam dur={d} z={[1.0, 1.08]}><Murk dark={0.15} /></Cam> },
  // "You can't see your own hand."
  { from: 1060, to: 1116, el: (d) => <NoHand dur={d} /> },
  // "You can't see either."
  { from: 1116, to: 1160, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <RoughWide />
      <Bobbing who={Hero} x={960} y={600} s={0.9} amp={14} />
      <Rain />
    </Cam>
  ) },
  // "You don't need to."
  { from: 1160, to: 1195, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><StormSky /><StormSea horizon={420} big /></Blur>
      <Head cx={960} cy={520} s={2.9}><Hero expression="determined" /></Head>
      <Layer><path d="M 0 860 Q 480 830 960 870 T 1920 850 L 1920 1080 L 0 1080 Z" fill={SEA} /></Layer>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Under the pier, the current pulled you the same way every morning."
  { from: 1195, to: 1302, el: (d) => <Flashback dur={d} /> },
  // "Left, then down."
  { from: 1302, to: 1355, el: (d) => <LeftDown dur={d} /> },
  // "You close your eyes."
  { from: 1355, to: 1394, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><StormSky /><StormSea horizon={420} big /></Blur>
      <Head cx={960} cy={540} s={3.6}><HeroFinal expression="calm" /></Head>
      <Rain opacity={0.4} />
    </Cam>
  ) },
  // "You take one breath."
  { from: 1394, to: 1438, el: (d) => <OneBreath dur={d} /> },
  // "You let the sea take you where it took him."
  { from: 1438, to: 1515, el: (d) => <Drift dur={d} /> },
  // "One minute."
  { from: 1515, to: 1548, el: (d) => <DarkTimer dur={d} t={60} /> },
  // "On the beach, people are running along the sand, shouting two names now instead of one."
  { from: 1548, to: 1691, el: (d) => <BeachRun dur={d} /> },
  // "Two minutes."
  { from: 1691, to: 1721, el: (d) => <DarkTimer dur={d} t={120} /> },
  // "The lifeguards stop looking at the water and start looking at each other."
  { from: 1721, to: 1834, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]} origin="50% 60%">
      <StormSky />
      <StormSea horizon={420} big />
      <LookBoat />
      <Rain />
    </Cam>
  ) },
  // "Three minutes."
  { from: 1834, to: 1867, el: (d) => <DarkTimer dur={d} t={180} /> },
  // "Somebody is crying."
  { from: 1867, to: 1912, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]} origin="50% 40%">
      <Blur><StormSky /><StormSea horizon={560} bottom={860} /><Sand top={860} /></Blur>
      <Head cx={960} cy={470} s={2.5}><StudentC expression="sad" tears /></Head>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Somebody is calling an ambulance."
  { from: 1912, to: 1969, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]} x={[30, -30]}>
      <Blur><StormSky /><StormSea horizon={560} bottom={860} /><Sand top={860} /></Blur>
      <Head cx={960} cy={480} s={2.5}><StudentA expression="worried" armPose="phone" leftHand={undefined} talk /></Head>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Nobody stays down that long."
  { from: 1969, to: 2028, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><StormSky /><StormSea horizon={420} big /></Blur>
      <Head cx={960} cy={480} s={2.5} headY={345}><Lifeguard expression="worried" rightHand={undefined} talk /></Head>
      <Rain opacity={0.45} />
    </Cam>
  ) },
  // "Nobody comes back from that."
  { from: 2028, to: 2083, el: (d) => <Cam dur={d} z={[1.08, 1.0]}><StormSky flashAt={[30]} /><StormSea horizon={380} big /><Rain /></Cam> },
  // "The water is black."
  { from: 2083, to: 2144, el: (d) => <Cam dur={d} z={[1.0, 1.06]}><Underwater lookUp darkness={0.35} /><Floating cx={960} cy={760} s={0.7} /></Cam> },
  // "The storm is right above you."
  { from: 2144, to: 2202, el: (d) => <Cam dur={d} z={[1.06, 1.12]}><Underwater lookUp darkness={0.3} flashAt={[4, 30]} /><Floating cx={960} cy={760} s={0.7} /></Cam> },
  // "Your goggles are held together with tape"
  { from: 2202, to: 2268, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Murk dark={0.3} />
      <Head cx={960} cy={560} s={4.6}><Hero /></Head>
      <Bubbles x={1080} y={760} count={8} seed="tp" />
    </Cam>
  ) },
  // "and you are completely calm."
  { from: 2268, to: 2342, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <Murk dark={0.35} />
      <Head cx={960} cy={500} s={2.9}><Hero /></Head>
      <Bubbles x={985} y={580} count={10} seed="cm" spread={20} />
    </Cam>
  ) },
  // "Your hand touches fabric, a wetsuit, a wrist."
  { from: 2342, to: 2469, el: (d) => <Reach dur={d} /> },
  // "You don't open your eyes, you just kick."
  { from: 2469, to: PART8_FRAMES, el: (d) => <KickUp dur={d} /> },
];

const LookBoat: React.FC = () => {
  const f = useCurrentFrame();
  return <BoatRocking look={f > 25} />;
};

const Floating: React.FC<{ cx: number; cy: number; s: number }> = ({ cx, cy, s }) => {
  const f = useCurrentFrame();
  return <Head cx={cx} cy={cy + Math.sin(f / 22) * 8} s={s} rot={-8 + Math.sin(f / 30) * 3}><Hero /></Head>;
};

export const Part8: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.45} />
    <Audio src={staticFile("audio/part8.mp3")} />
  </AbsoluteFill>
);
