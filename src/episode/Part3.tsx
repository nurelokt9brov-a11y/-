import React from "react";
import { AbsoluteFill, Audio, interpolate, random, Sequence, staticFile, useCurrentFrame } from "remotion";
import { INK, Person } from "../characters/Person";
import { HeroAquarium, Manager, Ryder } from "../characters/cast";
import { Doris, Phone, Sponge } from "../characters/props";
import { Bubbles, Cam, Flash, H, Layer, Underwater, Vignette, W } from "./scenes";
import { Blur, ease, Fade, FONT, Head, NameCard, Paper, Place, Pop, Stamp, Who } from "./kit";

// PART 3 — THE AQUARIUM (night). Cuts follow public/audio/part3.mp3 word timings.
export const PART3_FRAMES = 3281;

const Hero: Who = (o) => <HeroAquarium {...o} />;
const HeroWork: Who = (o) => <HeroAquarium leftHand={undefined} rightHand={<Sponge />} armPose="wave" {...o} />;

// ---------------------------------------------------------------- sea life
export const FishSchool: React.FC<{ n?: number; y?: number; spread?: number; speed?: number; seed?: string; scatter?: number; scale?: number }> = ({ n = 30, y = 540, spread = 300, speed = 2, seed = "f", scatter = -1, scale = 1 }) => {
  const f = useCurrentFrame();
  const cols = ["#ffd166", "#ef476f", "#06d6a0", "#f78c6b", "#4cc9f0", "#ffffff"];
  return (
    <Layer>
      {Array.from({ length: n }).map((_, i) => {
        const r = (k: string) => random(`${seed}${k}${i}`);
        const dir = r("d") > 0.3 ? 1 : -1;
        const sp = speed * (0.6 + r("s") * 0.8);
        let x = ((r("x") * (W + 400) + dir * f * sp) % (W + 400) + (W + 400)) % (W + 400) - 200;
        let yy = y + (r("y") - 0.5) * spread * 2 + Math.sin(f / 14 + i) * 8;
        if (scatter >= 0 && f > scatter) {
          const t = Math.min(1, (f - scatter) / 14);
          const a = r("a") * Math.PI * 2;
          x += Math.cos(a) * 500 * t;
          yy += Math.sin(a) * 400 * t;
        }
        const s = (0.6 + r("z") * 0.8) * scale;
        return (
          <g key={i} transform={`translate(${x} ${yy}) scale(${dir * s} ${s})`}>
            <path d={`M -26 0 Q 0 -18 26 0 Q 0 18 -26 0 Z M -24 0 L -40 ${-12 + Math.sin(f / 3 + i) * 4} L -40 ${12 + Math.sin(f / 3 + i) * 4} Z`} fill={cols[Math.floor(r("c") * cols.length)]} stroke={INK} strokeWidth={3} strokeLinejoin="round" />
            <circle cx={14} cy={-3} r={3} fill={INK} />
          </g>
        );
      })}
    </Layer>
  );
};

export const Shark: React.FC<{ x: number; y: number; s?: number; dir?: 1 | -1; tint?: number }> = ({ x, y, s = 0.5, dir = 1, tint = 0 }) => {
  const f = useCurrentFrame();
  const wig = Math.sin(f / 7 + x / 100) * 2;
  return (
    <g transform={`translate(${x} ${y + Math.sin(f / 25 + x) * 6}) scale(${dir * s} ${s}) skewY(${wig})`} opacity={1 - tint}>
      <Doris />
    </g>
  );
};

// Inside the big tank, looking out through the glass at the dark hall.
const TankInside: React.FC<{ dark?: number; glass?: boolean }> = ({ dark = 0.2, glass = true }) => (
  <AbsoluteFill>
    <Underwater darkness={dark} />
    <Layer>
      {/* rocks + sand at the bottom */}
      <path d={`M 0 ${H - 120} Q 300 ${H - 170} 640 ${H - 130} T 1300 ${H - 140} T ${W} ${H - 120} L ${W} ${H} L 0 ${H} Z`} fill="#c2a878" opacity={0.85} />
      {[[180, 930, 130], [520, 960, 80], [1500, 940, 150], [1760, 970, 90]].map(([x, y, r], i) => <ellipse key={i} cx={x} cy={y} rx={r} ry={r * 0.6} fill="#5b6672" stroke={INK} strokeWidth={5} />)}
      {glass && <rect x={0} y={0} width={W} height={H} fill="none" stroke="#9fd3e6" strokeWidth={24} opacity={0.4} />}
    </Layer>
  </AbsoluteFill>
);

// Outside the tank in the dark hall: a giant glass wall.
const TankFromHall: React.FC<{ dark?: number }> = ({ dark = 0 }) => (
  <AbsoluteFill style={{ background: "#0b1426" }}>
    <div style={{ position: "absolute", left: 60, top: 60, width: W - 120, height: H - 220, overflow: "hidden", border: `14px solid #2b3b55`, borderRadius: 20 }}>
      <div style={{ position: "absolute", left: -60, top: -60, width: W, height: H }}><TankInside dark={dark} glass={false} /></div>
    </div>
    <Layer>
      <rect x={0} y={H - 160} width={W} height={160} fill="#141c30" />
      <line x1={0} y1={H - 160} x2={W} y2={H - 160} stroke="#2b3b55" strokeWidth={6} />
    </Layer>
  </AbsoluteFill>
);

const CityNight: React.FC<{ lights?: number }> = ({ lights = 1 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #070d22 0%, #142350 70%, #22346a 100%)" }}>
      <Layer>
        {Array.from({ length: 60 }).map((_, i) => <circle key={i} cx={random(`s${i}`) * W} cy={random(`sy${i}`) * 400} r={1.5 + random(`sr${i}`) * 1.5} fill="#fff" opacity={0.5 + Math.sin(f / 10 + i) * 0.3} />)}
        <circle cx={1600} cy={170} r={70} fill="#f1f1e6" />
        {/* aquarium building */}
        <path d="M 360 900 L 360 470 Q 960 250 1560 470 L 1560 900 Z" fill="#1c2b4f" stroke={INK} strokeWidth={8} />
        <rect x={560} y={520} width={800} height={90} rx={12} fill={lights > 0.5 ? "#4cc9f0" : "#24365e"} stroke={INK} strokeWidth={6} />
        <text x={960} y={582} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={56} fill={lights > 0.5 ? "#fff" : "#3c4f78"} letterSpacing={8}>CITY AQUARIUM</text>
        {Array.from({ length: 8 }).map((_, i) => <rect key={i} x={430 + i * 135} y={660} width={90} height={150} rx={8} fill={lights > (i % 3) * 0.3 + 0.1 ? "#ffd166" : "#14203d"} stroke={INK} strokeWidth={5} />)}
        <rect x={0} y={900} width={W} height={180} fill="#0e1631" />
      </Layer>
    </AbsoluteFill>
  );
};

const WallClock: React.FC<{ text: string; x: number; y: number; s?: number }> = ({ text, x, y, s = 1 }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) scale(${s})`, background: "#090c14", border: `10px solid #2b3b55`, borderRadius: 18, padding: "10px 40px", color: "#ff4d4d", fontFamily: "DejaVu Sans Mono, monospace", fontWeight: 700, fontSize: 140, textShadow: "0 0 30px #ff4d4d" }}>{text}</div>
);

const ClockRun: React.FC<{ from: number; to: number; dur: number; x: number; y: number; s?: number }> = ({ from, to, dur, x, y, s }) => {
  const f = useCurrentFrame();
  const v = Math.floor(interpolate(f, [0, dur], [from, to], { extrapolateRight: "clamp" }));
  return <WallClock text={`${Math.floor(v / 60)}:${String(v % 60).padStart(2, "0")}`} x={x} y={y} s={s} />;
};

const Heart: React.FC<{ x: number; y: number; s: number; beat: number }> = ({ x, y, s, beat }) => (
  <g transform={`translate(${x} ${y}) scale(${s * (1 + beat * 0.12)})`}>
    <path d="M 0 40 C -90 -20 -60 -90 0 -50 C 60 -90 90 -20 0 40 Z" fill="#e63946" stroke={INK} strokeWidth={6} />
  </g>
);

const Monitor: React.FC<{ dur: number; bpm0: number; bpm1: number }> = ({ dur, bpm0, bpm1 }) => {
  const f = useCurrentFrame();
  const bpm = interpolate(f, [0, dur], [bpm0, bpm1]);
  const period = (60 / bpm) * 30;
  const pts: string[] = [];
  for (let x = 0; x <= 1400; x += 6) {
    const tt = (x / 1400) * 90 + f;
    const ph = (tt % period) / period;
    const yv = ph < 0.05 ? -ph * 2400 : ph < 0.1 ? -120 + (ph - 0.05) * 4400 : ph < 0.14 ? 100 - (ph - 0.1) * 2500 : 0;
    pts.push(`${260 + x},${560 + yv}`);
  }
  const beat = Math.max(0, 1 - ((f % period) / period) * 5);
  return (
    <AbsoluteFill style={{ background: "#071a1f" }}>
      <Layer>
        {Array.from({ length: 30 }).map((_, i) => <line key={i} x1={i * 70} y1={0} x2={i * 70} y2={H} stroke="#0f3b40" strokeWidth={2} />)}
        {Array.from({ length: 16 }).map((_, i) => <line key={`h${i}`} x1={0} y1={i * 70} x2={W} y2={i * 70} stroke="#0f3b40" strokeWidth={2} />)}
        <polyline points={pts.join(" ")} stroke="#2ef2a0" strokeWidth={7} fill="none" />
        <Heart x={1700} y={250} s={1.3} beat={beat} />
      </Layer>
      <div style={{ position: "absolute", left: 1520, top: 380, color: "#2ef2a0", fontFamily: "DejaVu Sans Mono, monospace", fontSize: 110, fontWeight: 700 }}>{Math.round(bpm)}</div>
      <div style={{ position: "absolute", left: 1560, top: 510, color: "#2ef2a0", fontFamily: FONT, fontSize: 40, fontWeight: 700 }}>BPM</div>
    </AbsoluteFill>
  );
};

// Body outline with blood pulled from hands / feet to the core.
const BloodShift: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 10, dur - 20);
  const limb = `rgba(230,57,70,${0.9 - t * 0.75})`;
  const core = `rgba(230,57,70,${0.5 + t * 0.5})`;
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #1c4f72, #0b1a30 80%)" }} />
      <Layer>
        <g transform="translate(960 1010) scale(2.4)">
          <circle cx={0} cy={-337} r={46} fill={core} stroke="#cdeeff" strokeWidth={6} />
          <path d="M -50 -275 L 50 -275 L 38 -150 L -38 -150 Z" fill={core} stroke="#cdeeff" strokeWidth={6} />
          {[-1, 1].map((s) => (
            <g key={s}>
              <path d={`M ${s * 50} -270 L ${s * 72} -200 L ${s * 80} -140`} stroke={limb} strokeWidth={22} fill="none" strokeLinecap="round" />
              <path d={`M ${s * 50} -270 L ${s * 72} -200 L ${s * 80} -140`} stroke="#cdeeff" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.6} />
              <path d={`M ${s * 20} -150 L ${s * 26} -8`} stroke={limb} strokeWidth={24} strokeLinecap="round" />
              <path d={`M ${s * 20} -150 L ${s * 26} -8`} stroke="#cdeeff" strokeWidth={4} strokeLinecap="round" opacity={0.6} />
            </g>
          ))}
          <Heart x={0} y={-230} s={0.35} beat={Math.max(0, Math.sin(f / 10))} />
          {Array.from({ length: 10 }).map((_, i) => {
            const k = ((f / 40 + i / 10) % 1);
            const side = i % 2 ? 1 : -1;
            const leg = i % 4 < 2;
            const x = leg ? side * 26 * (1 - k) : side * 80 * (1 - k);
            const y = leg ? -8 - k * 200 : -140 - k * 100;
            return <circle key={i} cx={x} cy={y} r={5} fill="#ff8fa3" opacity={t} />;
          })}
        </g>
      </Layer>
      <Pop text="HANDS & FEET" x={420} y={860} size={46} color="#fff" bg="#2b3a55" at={30} />
      <Pop text="→ HEART + BRAIN" x={1460} y={200} size={56} color="#fff" bg="#e63946" at={100} />
    </Cam>
  );
};

// Average person holding breath: face turning red, bar 0:30–1:30.
const AverageBreath: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 0, dur);
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#e9eef2" }} />
      <Head cx={960} cy={420} s={2.4}><Person skin={`rgb(${240},${Math.round(208 - t * 80)},${Math.round(180 - t * 90)})`} hair="#6b4a2a" hairStyle="sidepart" top="tshirt" topColor="#9aa5b1" bottom="pants" expression={t > 0.6 ? "scared" : "worried"} /></Head>
      <div style={{ position: "absolute", left: 360, top: 820, width: 1200, height: 70, background: "#fff", border: `6px solid ${INK}`, borderRadius: 35, overflow: "hidden" }}>
        <div style={{ width: `${Math.min(1, f / 60) * 100}%`, height: "100%", background: "linear-gradient(90deg, #06d6a0, #ffd166, #e63946)" }} />
      </div>
      <Pop text="0:30" x={560} y={950} size={60} color={INK} at={50} mono />
      <Pop text="1:30" x={1360} y={950} size={60} color="#e63946" at={56} mono />
      <Pop text="AVERAGE PERSON" x={960} y={110} size={60} color="#fff" bg="#2b3a55" at={0} />
    </Cam>
  );
};

const Alarm: React.FC<{ dur: number; label: string; color?: string; part: "chest" | "belly" | "head" | "all" }> = ({ dur, label, color = "#e63946", part }) => {
  const f = useCurrentFrame();
  const pulse = 0.5 + Math.abs(Math.sin(f / 4)) * 0.5;
  const pos = { chest: [960, 640], belly: [960, 780], head: [960, 300], all: [960, 560] }[part];
  return (
    <Cam dur={dur} z={[1.0, 1.1]} origin={`50% ${(pos[1] / H) * 100}%`}>
      <AbsoluteFill style={{ background: "#1a1020" }} />
      <Layer><Place x={960} y={1300} s={2.9}><Person skin="#f2d0b6" hair="#6b4a2a" hairStyle="sidepart" bottom="jammers" bottomColor="#444" expression="scared" seed={3} /></Place></Layer>
      <Layer>
        <circle cx={pos[0]} cy={pos[1]} r={110 + pulse * 40} fill={color} opacity={0.35 * pulse} />
        <circle cx={pos[0]} cy={pos[1]} r={70} fill={color} opacity={0.4} />
      </Layer>
      <Pop text={label} x={960} y={120} size={90} color="#fff" bg={color} at={2} />
      <AbsoluteFill style={{ background: color, opacity: part === "all" ? pulse * 0.18 : 0 }} />
    </Cam>
  );
};

const Brain: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const p = 1 + Math.abs(Math.sin(f / 5)) * 0.06;
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "radial-gradient(circle, #5a1c3a, #12081a 75%)" }} />
      <Layer>
        <g transform={`translate(960 520) scale(${p * 2.3})`}>
          <path d="M -120 20 C -150 -60 -90 -120 -30 -110 C 0 -140 60 -130 80 -100 C 140 -100 160 -30 130 10 C 150 60 100 100 50 90 C 20 120 -40 120 -60 90 C -120 100 -150 60 -120 20 Z" fill="#f4a6c0" stroke={INK} strokeWidth={6} />
          <path d="M -80 -60 q 30 20 0 50 M -20 -90 q 30 30 0 70 q -20 20 0 50 M 40 -80 q -30 30 10 60 M 90 -40 q -30 20 0 60" stroke={INK} strokeWidth={5} fill="none" opacity={0.6} />
        </g>
      </Layer>
      <Pop text="BREATHE!" x={480} y={240} size={90} color="#fff" bg="#e63946" at={6} rot={-8} />
      <Pop text="BREATHE!" x={1460} y={820} size={90} color="#fff" bg="#e63946" at={26} rot={6} />
      <Pop text="BREATHE!" x={1500} y={250} size={70} color="#fff" bg="#e63946" at={44} rot={10} />
    </Cam>
  );
};

const CrowdOneLit: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.12]} origin="50% 60%">
      <AbsoluteFill style={{ background: "#1a2a44" }} />
      <Layer>
        {Array.from({ length: 13 }).map((_, i) => (
          <Place key={i} x={120 + i * 140} y={1000 - (i % 2) * 40} s={0.6}>
            <g opacity={i === 6 ? 1 : 0.35}>
              {i === 6 ? <Hero expression="calm" /> : <Person seed={i * 5} skin={["#f6e0cc", "#c98e66", "#8d5a3b", "#e8c3a0"][i % 4]} hairStyle={(["messy", "sidepart", "curly", "buzz"] as const)[i % 4]} top="tshirt" topColor="#55607a" bottom="pants" expression="neutral" />}
            </g>
          </Place>
        ))}
        <circle cx={960} cy={760} r={ease(f, 40, 60) * 260} fill="#4cc9f0" opacity={0.15} />
      </Layer>
      <Pop text="EVERY HUMAN" x={960} y={160} size={80} color="#fff" at={2} />
      <Pop text="ALMOST NOBODY TRAINS IT" x={960} y={280} size={56} color="#fff" bg="#e76f51" at={36} />
    </Cam>
  );
};

const NightsCalendar: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const n = Math.min(365 * 3, Math.floor(f * 14));
  return (
    <Cam dur={dur} z={[1.05, 1.0]}>
      <TankFromHall dark={0.5} />
      <Layer>
        <Place x={420} y={760} s={0.8}><HeroWork expression="calm" gogglesOnEyes /></Place>
        <Place x={1500} y={780} s={0.8} rot={-12}><HeroWork expression="calm" gogglesOnEyes seed={9} /></Place>
      </Layer>
      <Pop text={`NIGHT ${n}`} x={960} y={160} size={110} color="#fff" mono at={0} />
    </Cam>
  );
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const shots: Shot[] = [
  // "At 11 p.m. the city aquarium closes."
  { from: 0, to: 105, el: (d) => <Closing dur={d} /> },
  // "At 11:15, you go in through the back door."
  { from: 105, to: 208, el: (d) => <BackDoor dur={d} /> },
  // "The main tank holds three million liters of water,"
  { from: 208, to: 318, el: (d) => (
    <Cam dur={d} z={[1.15, 1.0]}>
      <TankFromHall />
      <FishSchool n={40} y={420} spread={250} seed="a" />
      <Layer><Shark x={(Math.max(0, 1) * 1) * 700} y={560} s={0.45} /></Layer>
      <Pop text="3,000,000 L" x={960} y={500} size={170} color="#fff" at={47} mono />
    </Cam>
  ) },
  // "nine sharks, 12,000 fish,"
  { from: 318, to: 410, el: (d) => <Sharks dur={d} /> },
  // "and a glass wall 20 meters wide that has to be spotless by morning."
  { from: 410, to: 538, el: (d) => <GlassWall dur={d} /> },
  // "The aquarium can't afford a full-time diver."
  { from: 538, to: 613, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Paper x={460} y={120} w={1000} h={820} title="JOB: FULL-TIME DIVER" rows={["Salary: $4,800 / month", "Equipment: $9,000", "Insurance: $$$"]} size={50} />
      <Stamp text="TOO EXPENSIVE" x={960} y={720} at={22} size={90} />
    </Cam>
  ) },
  // "It can afford you."
  { from: 613, to: 668, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Blur><TankFromHall /></Blur>
      <Head cx={960} cy={470} s={2.6}><Hero expression="neutral" /></Head>
      <Pop text="$7 / HOUR" x={1500} y={200} size={80} color="#fff" bg="#2a9d8f" at={14} rot={6} />
    </Cam>
  ) },
  // "No tank, no regulator."
  { from: 668, to: 733, el: (d) => <NoGear dur={d} /> },
  // "Air bubbles scare the fish and scared fish don't eat."
  { from: 733, to: 822, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <TankInside />
      <FishSchool n={45} y={500} spread={220} seed="sc" scatter={18} />
      <Bubbles x={960} y={1000} count={40} spread={300} seed="sb" />
      <Pop text="NO FOOD" x={1500} y={200} size={80} color="#fff" bg="#e63946" at={56} />
    </Cam>
  ) },
  // "So they made a deal with a 15-year-old."
  { from: 822, to: 912, el: (d) => <Deal dur={d} /> },
  // "One breath, one sponge, one stretch of glass."
  { from: 912, to: 1009, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <TankInside />
      <FishSchool n={20} y={300} spread={150} seed="ob" />
      <Layer><Place x={960} y={900} s={1.4}><HeroWork expression="calm" gogglesOnEyes /></Place></Layer>
      <Pop text="1 BREATH" x={360} y={180} size={64} color="#fff" bg="#1f4e8c" at={2} />
      <Pop text="1 SPONGE" x={960} y={270} size={64} color={INK} bg="#ffd84a" at={25} />
      <Pop text="1 STRETCH OF GLASS" x={1500} y={180} size={56} color="#fff" bg="#2a9d8f" at={50} />
    </Cam>
  ) },
  // "Then up, then down again."
  { from: 1009, to: 1078, el: (d) => <UpDown dur={d} /> },
  // "That was three years ago."
  { from: 1078, to: 1143, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ filter: "sepia(0.7) brightness(0.9)" }}>
        <TankInside />
        <Layer><Place x={960} y={920} s={1.1}><HeroWork expression="worried" gogglesOnEyes tall={0.9} /></Place></Layer>
      </AbsoluteFill>
      <Pop text="3 YEARS AGO" x={960} y={170} size={100} color="#fff" bg="#6b4a2a" at={6} />
    </Cam>
  ) },
  // "The average person can hold their breath for 30 to 90 seconds."
  { from: 1143, to: 1256, el: (d) => <AverageBreath dur={d} /> },
  // "After that, the body starts screaming."
  { from: 1256, to: 1328, el: (d) => <Alarm dur={d} label="!!!" part="all" /> },
  // "The chest burns."
  { from: 1328, to: 1367, el: (d) => <Alarm dur={d} label="CHEST BURNS" part="chest" color="#f77f00" /> },
  // "The diaphragm twitches."
  { from: 1367, to: 1410, el: (d) => <Alarm dur={d} label="DIAPHRAGM" part="belly" color="#d62839" /> },
  // "The brain begs you to breathe."
  { from: 1410, to: 1478, el: (d) => <Brain dur={d} /> },
  // "But cold water does something strange."
  { from: 1478, to: 1550, el: (d) => <ColdFace dur={d} /> },
  // "When it touches your face, your heart slows down."
  { from: 1550, to: 1636, el: (d) => <Monitor dur={d} bpm0={88} bpm1={70} /> },
  // "10%, 20%."
  { from: 1636, to: 1689, el: (d) => (
    <AbsoluteFill>
      <Monitor dur={d} bpm0={70} bpm1={56} />
      <Pop text="−10%" x={500} y={250} size={130} color="#2ef2a0" at={0} mono />
      <Pop text="−20%" x={900} y={250} size={130} color="#2ef2a0" at={15} mono />
    </AbsoluteFill>
  ) },
  // "Your body pulls blood away from your hands and feet and saves it for your heart and brain."
  { from: 1689, to: 1828, el: (d) => <BloodShift dur={d} /> },
  // "Scientists call it the dive reflex."
  { from: 1828, to: 1895, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <Underwater darkness={0.3} />
      <NameCard title="THE DIVE REFLEX" sub="every mammal has it" color="#1f4e8c" at={14} />
      <Head cx={1300} cy={480} s={2.4}><Hero expression="calm" gogglesOnEyes /></Head>
    </Cam>
  ) },
  // "Every human has it. Almost nobody trains it."
  { from: 1895, to: 1982, el: (d) => <CrowdOneLit dur={d} /> },
  // "You have trained it every night for three years."
  { from: 1982, to: 2071, el: (d) => <NightsCalendar dur={d} /> },
  // "The first year, you made it one minute."
  { from: 2071, to: 2137, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <TankInside dark={0.4} />
      <Layer><Place x={700} y={900} s={1.0}><HeroWork expression="worried" gogglesOnEyes tall={0.92} /></Place></Layer>
      <WallClock text="1:00" x={1400} y={420} />
      <Pop text="YEAR 1" x={1400} y={170} size={70} color="#fff" at={2} />
    </Cam>
  ) },
  // "The second year, three."
  { from: 2137, to: 2216, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <TankInside dark={0.5} />
      <Layer><Place x={700} y={900} s={1.0}><HeroWork expression="calm" gogglesOnEyes tall={0.96} /></Place></Layer>
      <WallClock text="3:00" x={1400} y={420} />
      <Pop text="YEAR 2" x={1400} y={170} size={70} color="#fff" at={2} />
    </Cam>
  ) },
  // "Tonight, you sink to the bottom, sponge in hand,"
  { from: 2216, to: 2330, el: (d) => <Sink dur={d} /> },
  // "and the clock on the wall reads four minutes, five, six."
  { from: 2330, to: 2439, el: (d) => (
    <Cam dur={d} z={[1.0, 1.15]}>
      <TankFromHall dark={0.55} />
      <ClockSteps />
    </Cam>
  ) },
  // "A shark glides past your shoulder."
  { from: 2439, to: 2498, el: (d) => <SharkPass dur={d} /> },
  // "You don't even turn your head."
  { from: 2498, to: 2533, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <TankInside dark={0.55} />
      <Head cx={960} cy={500} s={3}><HeroWork expression="calm" gogglesOnEyes /></Head>
      <Bubbles x={960} y={560} count={3} seed="dt" spread={10} />
    </Cam>
  ) },
  // "She's a sand tiger, two and a half meters long."
  { from: 2533, to: 2635, el: (d) => <DorisMeasure dur={d} /> },
  // "She's been in this tank longer than you've had this job."
  { from: 2635, to: 2722, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]} x={[0, -60]}>
      <TankInside dark={0.5} />
      <Layer>
        <Shark x={900} y={420} s={0.85} />
        <Place x={1500} y={960} s={0.9}><HeroWork expression="calm" gogglesOnEyes /></Place>
      </Layer>
      <Pop text="SINCE 2011" x={600} y={850} size={70} color="#fff" bg="#2b3a55" at={20} />
    </Cam>
  ) },
  // "You named her Doris."
  { from: 2722, to: 2768, el: (d) => (
    <Cam dur={d} z={[1.0, 1.08]}>
      <TankInside dark={0.4} />
      <Layer><Shark x={1100} y={500} s={1.1} /></Layer>
      <NameCard title="DORIS" sub="sand tiger shark" color="#5b6b7a" at={4} />
    </Cam>
  ) },
  // "At six minutes and 10 seconds, you push off the bottom and float up through the dark."
  { from: 2768, to: 2928, el: (d) => <FloatUp dur={d} /> },
  // "Up there, nobody knows your name."
  { from: 2928, to: 2996, el: (d) => (
    <Cam dur={d} z={[1.0, 1.06]}>
      <CityNight lights={1} />
      <Pop text="?" x={960} y={300} size={160} color="#fff" at={20} />
    </Cam>
  ) },
  // "Down here, nobody laughs."
  { from: 2996, to: 3062, el: (d) => (
    <Cam dur={d} z={[1.0, 1.1]}>
      <TankInside dark={0.65} />
      <Layer><Shark x={500} y={300} s={0.5} dir={-1} /></Layer>
      <Head cx={960} cy={540} s={2.4}><HeroWork expression="calm" gogglesOnEyes /></Head>
      <Bubbles x={960} y={600} count={5} seed="nl" spread={10} />
    </Cam>
  ) },
  // "On the other side of the glass, someone is watching."
  { from: 3062, to: 3142, el: (d) => <Watcher dur={d} /> },
  // "A phone."
  { from: 3142, to: 3166, el: (d) => <PhoneClose dur={d} rec={false} /> },
  // "A red light."
  { from: 3166, to: 3194, el: (d) => <PhoneClose dur={d} rec /> },
  // "Recording." + the pause
  { from: 3194, to: 3244, el: (d) => <RecDot dur={d} /> },
  // "It's Ryder."
  { from: 3244, to: PART3_FRAMES, el: (d) => (
    <Cam dur={d} z={[1.0, 1.12]}>
      <AbsoluteFill style={{ background: "#0b1426" }} />
      <Head cx={960} cy={500} s={2.8}><Ryder top="hoodie" topColor="#2b2d42" bottom="pants" expression="smirk" goggles={undefined} armPose="phone" leftHand={<Phone recording />} /></Head>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, rgba(76,201,240,0.25), rgba(0,0,0,0) 60%)" }} />
      <Flash at={[0]} color="#ffffff" />
    </Cam>
  ) },
];

// ---------------------------------------------------------------- shot components
const Closing: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <CityNight lights={interpolate(f, [50, 75], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <Pop text="11:00 PM" x={960} y={170} size={110} color="#fff" at={4} mono />
    </Cam>
  );
};

const BackDoor: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#141d38" }} />
      <Layer>
        <rect x={0} y={0} width={W} height={900} fill="#1e2a4a" />
        {Array.from({ length: 12 }).map((_, i) => <line key={i} x1={0} y1={i * 80} x2={W} y2={i * 80} stroke="#18223d" strokeWidth={6} />)}
        <rect x={1180} y={420} width={260} height={480} fill={f > 60 ? "#ffd166" : "#2b3b55"} stroke={INK} strokeWidth={8} />
        <rect x={1200} y={340} width={220} height={60} rx={6} fill="#e63946" stroke={INK} strokeWidth={5} />
        <text x={1310} y={382} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={32} fill="#fff">STAFF ONLY</text>
        <circle cx={1310} cy={300} r={20} fill="#ffd166" />
        <rect x={0} y={900} width={W} height={180} fill="#0e1631" />
        <Place x={300 + Math.min(f, 70) * 13} y={920} s={0.95}><Hero walk={f < 70 ? 1 : 0} expression="neutral" /></Place>
      </Layer>
      <Pop text="11:15 PM" x={420} y={170} size={100} color="#fff" at={2} mono />
    </Cam>
  );
};

const Sharks: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <TankInside dark={0.15} />
      <Layer>
        {Array.from({ length: 9 }).map((_, i) => {
          const dir = (i % 2 ? 1 : -1) as 1 | -1;
          const x = ((random(`sh${i}`) * 2400 + dir * f * (2 + (i % 3))) % 2400 + 2400) % 2400 - 250;
          return <Shark key={i} x={x} y={150 + i * 95} s={0.18 + (i % 3) * 0.08} dir={dir} />;
        })}
      </Layer>
      <FishSchool n={60} y={600} spread={350} seed="sh" />
      <Pop text="9 SHARKS" x={480} y={160} size={90} color="#fff" bg="#5b6b7a" at={2} />
      <Pop text="12,000 FISH" x={1420} y={920} size={90} color={INK} bg="#ffd166" at={37} />
    </Cam>
  );
};

const GlassWall: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 20, 40);
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <TankFromHall />
      <FishSchool n={30} y={450} spread={250} seed="gw" />
      <Layer>
        <Place x={960} y={1000} s={0.5}><Hero expression="neutral" /></Place>
        <g opacity={t}>
          <line x1={80} y1={100} x2={80 + (W - 160) * t} y2={100} stroke="#fff" strokeWidth={8} />
          <path d="M 80 70 v 60" stroke="#fff" strokeWidth={8} />
          <path d={`M ${80 + (W - 160) * t} 70 v 60`} stroke="#fff" strokeWidth={8} />
        </g>
      </Layer>
      <Pop text="20 m" x={960} y={170} size={100} color="#fff" at={27} mono />
      <Pop text="SPOTLESS BY MORNING" x={960} y={560} size={80} color="#fff" bg="#2a9d8f" at={80} />
    </Cam>
  );
};

const NoGear: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <AbsoluteFill style={{ background: "#dfe7ee" }} />
      <Layer>
        <g transform="translate(620 540)">
          <rect x={-90} y={-260} width={180} height={480} rx={80} fill="#f4c430" stroke={INK} strokeWidth={10} />
          <rect x={-40} y={-320} width={80} height={70} rx={10} fill="#8a8f98" stroke={INK} strokeWidth={8} />
          {f > 6 && <path d="M -200 -300 L 200 260 M 200 -300 L -200 260" stroke="#e63946" strokeWidth={34} strokeLinecap="round" />}
        </g>
        <g transform="translate(1300 540)">
          <circle r={110} fill="#3a3f55" stroke={INK} strokeWidth={10} />
          <rect x={-40} y={60} width={80} height={140} rx={20} fill="#3a3f55" stroke={INK} strokeWidth={8} />
          <path d="M 110 0 Q 260 0 260 200" stroke={INK} strokeWidth={20} fill="none" />
          {f > 26 && <path d="M -200 -200 L 200 200 M 200 -200 L -200 200" stroke="#e63946" strokeWidth={34} strokeLinecap="round" />}
        </g>
      </Layer>
      <Pop text="NO TANK" x={620} y={940} size={70} color={INK} at={6} />
      <Pop text="NO REGULATOR" x={1300} y={940} size={70} color={INK} at={26} />
    </Cam>
  );
};

const Deal: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #24365e, #141d38)" }} />
      <Layer>
        <rect x={0} y={880} width={W} height={200} fill="#0e1631" />
        <Place x={700} y={900} s={1.25}><Manager talk armPose="point" rightHand={undefined} expression="worried" /></Place>
        <Place x={1220} y={900} s={1.1}><Hero expression="neutral" tall={0.94} /></Place>
      </Layer>
      <Pop text="15" x={1220} y={250} size={180} color="#fff" at={22} />
      <Pop text="YEARS OLD" x={1220} y={370} size={50} color="#fff" at={26} />
    </Cam>
  );
};

const UpDown: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const y = 600 + Math.cos((f / dur) * Math.PI * 2) * 330;
  return (
    <Cam dur={dur} z={[1.0, 1.04]}>
      <TankInside />
      <Layer>
        <rect x={0} y={0} width={W} height={60} fill="#7cc4e6" opacity={0.5} />
        <Place x={960} y={y + 300} s={0.9}><HeroWork expression="calm" gogglesOnEyes armPose="raise" /></Place>
      </Layer>
      <Pop text="UP" x={1400} y={160} size={90} color="#fff" at={2} />
      <Pop text="DOWN" x={1400} y={900} size={90} color="#fff" at={30} />
    </Cam>
  );
};

const ColdFace: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 8, 40);
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "#0b2438" }} />
      <Head cx={960} cy={480} s={2.8}><Hero expression="calm" /></Head>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(160,220,255,0.0) 0%, rgba(160,220,255,0.65) 100%)", transform: `translateY(${(1 - t) * 900}px)` }} />
      <Layer>
        {Array.from({ length: 24 }).map((_, i) => <path key={i} d={`M ${random(`ic${i}`) * W} ${random(`iy${i}`) * H} l 10 0 m -5 -5 l 0 10`} stroke="#fff" strokeWidth={3} opacity={t * 0.8} />)}
      </Layer>
      <Pop text="COLD WATER" x={960} y={140} size={80} color="#0b2438" bg="#bde8ff" at={20} />
    </Cam>
  );
};

const Sink: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, dur], [520, 980], { extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <TankInside dark={0.55} />
      <FishSchool n={16} y={300} spread={160} seed="sk" speed={1} />
      <Layer><Place x={960} y={y} s={1.0}><HeroWork expression="calm" gogglesOnEyes armPose="raise" /></Place></Layer>
      <Bubbles x={960} y={y - 330} count={4} seed="sk" spread={10} />
      <Pop text="TONIGHT" x={360} y={150} size={70} color="#fff" at={2} />
    </Cam>
  );
};

const ClockSteps: React.FC = () => {
  const f = useCurrentFrame();
  const v = f < 14 ? 3 * 60 + 50 + Math.floor(f / 1.4) : f < 50 ? 240 + Math.floor((f - 14) / 36 * 60) : f < 79 ? 300 + Math.floor((f - 50) / 29 * 60) : 360 + Math.floor((f - 79) / 30 * 2);
  const vv = Math.min(v, 362);
  return <WallClock text={`${Math.floor(vv / 60)}:${String(vv % 60).padStart(2, "0")}`} x={960} y={300} s={1.5} />;
};

const SharkPass: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, dur], [-500, 2300]);
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <TankInside dark={0.55} />
      <Head cx={1100} cy={520} s={2.6}><HeroWork expression="calm" gogglesOnEyes /></Head>
      <Layer><Shark x={x} y={800} s={1.3} /></Layer>
    </Cam>
  );
};

const DorisMeasure: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 50, 66);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <TankInside dark={0.4} />
      <Layer>
        <Shark x={960} y={560} s={1.4} />
        <g opacity={t}>
          <line x1={960 - 470} y1={820} x2={960 - 470 + 860 * t} y2={820} stroke="#fff" strokeWidth={8} />
          <path d="M 490 790 v 60" stroke="#fff" strokeWidth={8} />
          <path d={`M ${490 + 860 * t} 790 v 60`} stroke="#fff" strokeWidth={8} />
        </g>
      </Layer>
      <Pop text="SAND TIGER" x={960} y={160} size={80} color="#fff" bg="#5b6b7a" at={6} />
      <Pop text="2.5 m" x={960} y={920} size={100} color="#fff" at={56} mono />
    </Cam>
  );
};

const FloatUp: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = ease(f, 66, dur);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <TankInside dark={0.6 - t * 0.2} />
      <Layer><Place x={960} y={1000 - t * 900} s={1.0}><HeroWork expression="calm" gogglesOnEyes armPose="down" /></Place></Layer>
      <Bubbles x={960} y={700 - t * 900} count={10} seed="fu" spread={20} />
      <ClockAt f={f} />
    </Cam>
  );
};
const ClockAt: React.FC<{ f: number }> = ({ f }) => {
  const v = Math.min(370, 362 + Math.floor(f / 7.7));
  return <WallClock text={`${Math.floor(v / 60)}:${String(v % 60).padStart(2, "0")}`} x={1580} y={140} s={0.6} />;
};

const Watcher: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.1]} origin="80% 60%">
    <TankInside dark={0.6} />
    <Layer><Place x={600} y={900} s={0.9}><HeroWork expression="calm" gogglesOnEyes /></Place></Layer>
    <AbsoluteFill style={{ filter: "blur(5px)" }}>
      <Layer>
        <g opacity={0.8}><Place x={1550} y={1150} s={1.5}><Person skin="#111827" hairStyle="swoop" hair="#111827" top="hoodie" topColor="#111827" bottom="pants" bottomColor="#111827" armPose="phone" still /></Place></g>
      </Layer>
    </AbsoluteFill>
  </Cam>
);

const PhoneClose: React.FC<{ dur: number; rec: boolean }> = ({ dur, rec }) => (
  <Cam dur={dur} z={[1.0, 1.12]}>
    <AbsoluteFill style={{ background: "#0b1426" }} />
    <Layer>
      <g transform="translate(960 540) scale(6) rotate(-6)">
        <rect x={-34} y={-62} width={68} height={124} rx={12} fill="#22252e" stroke={INK} strokeWidth={4} />
        <rect x={-28} y={-52} width={56} height={98} rx={4} fill="#1c4f72" />
        <g transform="translate(-4 20) scale(0.08)"><HeroWork expression="calm" gogglesOnEyes still /></g>
        {rec && <circle cx={18} cy={-42} r={5} fill="#ff2a3d" />}
      </g>
    </Layer>
  </Cam>
);

const RecDot: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const on = Math.floor(f / 12) % 2 === 0;
  return (
    <Cam dur={dur} z={[1.0, 1.15]}>
      <AbsoluteFill style={{ background: "#0b0d14" }} />
      <Layer><circle cx={760} cy={540} r={90} fill="#ff2a3d" opacity={on ? 1 : 0.25} /></Layer>
      <div style={{ position: "absolute", left: 900, top: 450, color: "#fff", fontFamily: FONT, fontWeight: 900, fontSize: 160, letterSpacing: 10 }}>REC</div>
    </Cam>
  );
};

export const Part3: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.45} />
    <Audio src={staticFile("audio/part3.mp3")} />
  </AbsoluteFill>
);
