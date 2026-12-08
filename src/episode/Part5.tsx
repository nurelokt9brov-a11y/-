import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK } from "../characters/Person";
import { HeroStreet } from "../characters/cast";
import { Cam, H, Layer, Rain, Vignette, W } from "./scenes";
import { Blur, ease, FONT, Head, Place, Pop, Who } from "./kit";
import { Poster } from "./Part2";
import { HalfGoggles, Hands } from "./Part4";

// PART 5 — "FINE." Cuts follow public/audio/part5.mp3 word timings.
export const PART5_FRAMES = 870;

const Hero: Who = (o) => <HeroStreet expression="sad" {...o} />;

const Room: React.FC<{ lamp?: number }> = ({ lamp = 1 }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #2a2438 0%, #1d1a2a 100%)" }} />
    <div style={{ position: "absolute", left: 1300, top: 140, width: 420, height: 340, background: "#1b2440", border: "14px solid #4a3f5c", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: -1300, top: -140, width: W, height: H }}><Rain density={90} opacity={0.4} /></div>
    </div>
    <Layer>
      <rect x={0} y={820} width={W} height={260} fill="#3a2f45" />
      <circle cx={420} cy={260} r={380} fill="#ffd166" opacity={0.08 * lamp} />
      <path d="M 360 260 L 480 260 L 450 190 L 390 190 Z" fill="#ffd166" stroke={INK} strokeWidth={5} opacity={lamp} />
    </Layer>
  </AbsoluteFill>
);

const TableTop: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #8a6240, #4a3020 85%)" }}>
    <Layer>
      {Array.from({ length: 9 }).map((_, i) => <path key={i} d={`M 0 ${120 * i + 40} Q 960 ${120 * i + 70} ${W} ${120 * i + 30}`} stroke="#5a3a20" strokeWidth={4} fill="none" opacity={0.5} />)}
      <circle cx={960} cy={420} r={600} fill="#ffd166" opacity={0.08} />
      {children}
    </Layer>
  </AbsoluteFill>
);

const TapeRoll: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <circle r={90} fill="#141414" stroke={INK} strokeWidth={8} />
    <circle r={46} fill="#8a6240" stroke={INK} strokeWidth={6} />
    <path d="M 80 40 L 220 80 L 210 110 L 70 70 Z" fill="#141414" stroke={INK} strokeWidth={5} />
  </g>
);

const Wrapping: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const wraps = f < 26 ? 1 : f < 55 ? 2 : 3;
  const join = ease(f, 0, 14);
  return (
    <Cam dur={dur} z={[1.0, 1.25]}>
      <TableTop>
        <g transform="translate(960 560) scale(2.6)">
          <HalfGoggles spread={(1 - join) * 40} />
          {Array.from({ length: wraps }).map((_, i) => <rect key={i} x={-30 + i * 6} y={-34 + (i % 2) * 2} width={40} height={68} rx={4} fill="#111" stroke="#333" strokeWidth={3} transform={`rotate(${(i - 1) * 8} 0 0)`} />)}
        </g>
        <g transform={`translate(${960 + Math.sin(f / 4) * 60} ${700 + Math.cos(f / 4) * 60})`}><TapeRoll x={0} y={0} s={0.6} /></g>
      </TableTop>
      <Pop text="1" x={460} y={240} size={130} color="#fff" at={0} />
      <Pop text="2" x={960} y={200} size={130} color="#fff" at={26} />
      <Pop text="3" x={1460} y={240} size={130} color="#fff" at={55} />
    </Cam>
  );
};

const Taped: React.FC<{ dur: number; label: string; drop?: boolean; tilt?: number }> = ({ dur, label, drop, tilt = 0 }) => {
  const f = useCurrentFrame();
  const dy = drop ? (f * 6) % 300 : 0;
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <TableTop>
        <g transform={`translate(960 700) rotate(${tilt}) scale(9)`}><Goggles r={46} kind="taped" /></g>
        {drop && <path d={`M 811 ${540 + dy} q -24 40 0 56 q 24 -16 0 -56 Z`} fill="#7fd0ff" stroke={INK} strokeWidth={4} opacity={1 - dy / 300} />}
      </TableTop>
      <Pop text={label} x={960} y={900} size={90} color="#fff" bg={INK} at={4} />
    </Cam>
  );
};

type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };
const shots: Shot[] = [
  // "You get home at midnight, soaking wet."
  { from: 0, to: 110, el: (d) => <Arrive dur={d} /> },
  // "You put the two halves of the goggles on the table."
  { from: 110, to: 207, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <TableTop>
        <Hands y={860} />
        <Halves />
      </TableTop>
    </Cam>
  ) },
  // "You find a roll of black tape."
  { from: 207, to: 279, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <TableTop><TapeRoll x={960} y={520} s={2.2} /></TableTop>
    </Cam>
  ) },
  // "One wrap, two, three."
  { from: 279, to: 374, el: (d) => <Wrapping dur={d} /> },
  // "They're ugly now."
  { from: 374, to: 419, el: (d) => <Taped dur={d} label="UGLY" /> },
  // "They're crooked."
  { from: 419, to: 453, el: (d) => <Taped dur={d} label="CROOKED" tilt={-9} /> },
  // "They still hold water out."
  { from: 453, to: 527, el: (d) => <Taped dur={d} label="STILL WATERTIGHT" drop /> },
  // "On the wall, there's a poster for the finals."
  { from: 527, to: 608, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]} x={[60, -20]}>
      <Room />
      <div style={{ position: "absolute", inset: 0, transform: "scale(0.62) translate(-300px, -60px)" }}><Poster at={9999} /></div>
      <Layer><Place x={1520} y={1020} s={0.95}><Hero expression="sad" lookX={-1} /></Place></Layer>
    </Cam>
  ) },
  // "Open water, two kilometers, real sea."
  { from: 608, to: 731, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <Room lamp={0.6} />
      <Poster at={70} />
      <Pop text="2 KM" x={1600} y={300} size={110} color="#fff" bg="#1f4e8c" at={36} rot={6} />
    </Cam>
  ) },
  // "You look at it for a long time."
  { from: 731, to: 798, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <Blur><Room /></Blur>
      <Head cx={960} cy={500} s={2.8}><Hero expression="sad" lookX={-0.4} /></Head>
    </Cam>
  ) },
  // "Fine, you say."
  { from: 798, to: PART5_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.05, 1.2]}>
      <Blur><Room /></Blur>
      <Head cx={960} cy={500} s={3.0}><Hero expression="determined" goggles="taped" /></Head>
      <Pop text="FINE." x={1500} y={250} size={130} color="#fff" bg="#e76f51" at={2} rot={-4} />
    </Cam>
  ) },
];

const Halves: React.FC = () => {
  const f = useCurrentFrame();
  return <g transform="translate(960 520) scale(2.4)"><HalfGoggles spread={interpolate(f, [0, 40], [140, 70], { extrapolateRight: "clamp" })} /></g>;
};

const Arrive: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <Room />
      <Layer>
        <rect x={160} y={320} width={260} height={500} fill={f < 20 ? "#4a4060" : "#1b2440"} stroke={INK} strokeWidth={8} />
        <Place x={300 + Math.min(f, 60) * 9} y={1000} s={1.0}><Hero walk={f < 60 ? 0.8 : 0} expression="sad" /></Place>
        {Array.from({ length: 8 }).map((_, i) => <circle key={i} cx={260 + Math.min(f, 60) * 9 + (i % 4) * 26} cy={720 + ((f * 5 + i * 37) % 280)} r={6} fill="#7fd0ff" opacity={0.8} />)}
      </Layer>
      <div style={{ position: "absolute", left: 760, top: 110, color: "#ff4d4d", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 90, fontWeight: 700, textShadow: "0 0 20px #ff4d4d" }}>00:00</div>
    </Cam>
  );
};

export const Part5: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.5} />
    <Audio src={staticFile("audio/part5.mp3")} />
  </AbsoluteFill>
);
