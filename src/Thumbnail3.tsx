import React from "react";
import { AbsoluteFill } from "remotion";
import { Fish, HeroFinal, Ryder, Sprinter } from "./characters/cast";
import { AcademyPool, Bubbles, Layer, Underwater } from "./episode/scenes";
import { Head, Place } from "./episode/kit";

// Episode 1 thumbnail v3: "they laughed" (bright pool) vs "3:00 under a storm" (dark water).
const FONT = "Inter Display, Inter, DejaVu Sans";
const STICKER = "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 18px 26px rgba(0,0,0,0.6))";
const SPLIT = "polygon(0 0, 44% 0, 37% 100%, 0 100%)";

const wobbly = (cx: number, cy: number, rx: number, ry: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = (i / 40) * Math.PI * 2 - 0.4;
    const k = 1 + Math.sin(a * 2 + 0.5) * 0.04 + (i > 40 ? (i - 40) * 0.025 : 0);
    pts.push(`${(cx + Math.cos(a) * rx * k).toFixed(1)},${(cy + Math.sin(a) * ry * k).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")}`;
};

export const Thumbnail3: React.FC = () => (
  <AbsoluteFill style={{ background: "#050b16" }}>
    {/* RIGHT: storm, dark water */}
    <Underwater lookUp darkness={0.45} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(200,235,255,0.45) 0%, transparent 30%)" }} />
    <Layer>
      <g style={{ filter: "drop-shadow(0 0 18px #bfe9ff) drop-shadow(0 0 40px #7fd0ff)" }}>
        <path d="M 1560 -10 L 1515 70 L 1555 82 L 1490 190 L 1535 200 L 1470 300" stroke="#fff" strokeWidth={9} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      </g>
    </Layer>
    {/* the champion, sinking far behind */}
    <AbsoluteFill style={{ filter: "brightness(0.8) saturate(0.85)" }}>
      <Head cx={1690} cy={760} s={0.85} rot={155}>
        <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" expression="calm" armPose="raise" still />
      </Head>
    </AbsoluteFill>
    <Bubbles x={1700} y={720} count={8} seed="r3" spread={16} />
    <Layer>
      <g style={{ filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.6))" }}>
        <path d={wobbly(1665, 670, 190, 240)} stroke="#fff" strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d={wobbly(1665, 670, 190, 240)} stroke="#ff2a2a" strokeWidth={14} fill="none" strokeLinecap="round" />
      </g>
    </Layer>
    {/* the hero: huge, calm, taped goggles */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 57% 55%, rgba(70,220,255,0.6), rgba(70,220,255,0.12) 26%, transparent 42%)" }} />
    <AbsoluteFill style={{ filter: STICKER }}>
      <Head cx={1100} cy={560} s={3.5} rot={-6}><HeroFinal expression="determined" gogglesOnEyes still /></Head>
    </AbsoluteFill>
    <Bubbles x={1190} y={470} count={16} seed="h3" spread={40} />

    {/* LEFT: bright pool, everyone laughing and pointing */}
    <AbsoluteFill style={{ clipPath: SPLIT }}>
      <AbsoluteFill style={{ filter: "saturate(1.2)" }}><AcademyPool /></AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 20% 40%, rgba(255,230,120,0.45), transparent 50%)" }} />
      <AbsoluteFill style={{ filter: STICKER }}>
        <Place x={140} y={1250} s={1.25}><Sprinter expression="laugh" armPose="point" still /></Place>
        <Place x={520} y={1330} s={1.35}><Fish expression="laugh" armPose="point" still /></Place>
        <Head cx={330} cy={430} s={2.3} rot={-6}><Ryder expression="laugh" armPose="point" still /></Head>
      </AbsoluteFill>
    </AbsoluteFill>

    {/* jagged glowing split */}
    <Layer>
      <path d="M 845 0 L 820 260 L 860 380 L 770 640 L 805 780 L 710 1080" stroke="#fff" strokeWidth={18} fill="none" strokeLinejoin="round" style={{ filter: "drop-shadow(0 0 16px rgba(255,255,255,0.9))" }} />
    </Layer>

    {/* labels */}
    <div style={{ position: "absolute", left: 40, top: 40, transform: "rotate(-6deg)", fontFamily: FONT, fontWeight: 900, fontSize: 88, color: "#fff", background: "#e01e37", padding: "2px 26px 8px", border: "8px solid #fff", borderRadius: 14, boxShadow: "0 12px 0 rgba(0,0,0,0.45)" }}>200 / 200</div>
    <div style={{ position: "absolute", right: 50, top: 40, display: "flex", alignItems: "center", gap: 20, background: "rgba(5,12,24,0.8)", border: "6px solid #d8f3ff", borderRadius: 26, padding: "4px 30px 10px 24px", transform: "rotate(3deg)", boxShadow: "0 0 40px rgba(120,220,255,0.75), 0 14px 30px rgba(0,0,0,0.6)" }}>
      <div style={{ width: 40, height: 40, borderRadius: 20, background: "#ff2a2a", boxShadow: "0 0 18px #ff2a2a" }} />
      <div style={{ fontFamily: "JetBrains Mono, DejaVu Sans Mono, monospace", fontWeight: 800, fontSize: 160, lineHeight: 1, color: "#e9fbff", textShadow: "0 0 24px #7fe0ff, 0 0 50px #39b8ff" }}>3:00</div>
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(0,0,0,0.5) 100%)" }} />
  </AbsoluteFill>
);
