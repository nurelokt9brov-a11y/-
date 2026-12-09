import React from "react";
import { AbsoluteFill } from "remotion";
import { HeroFinal, Ryder } from "./characters/cast";
import { Bubbles, Layer, Underwater } from "./episode/scenes";
import { Head } from "./episode/kit";

// YouTube thumbnail: the storm. The hero, calm under black water, has 3:00 on the clock —
// and the champion is sinking behind him (red circle = "what is happening?").
const FONT = "Inter Display, Inter, DejaVu Sans";
const STICKER = "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 18px 26px rgba(0,0,0,0.6))";

// a slightly wobbly, hand-drawn ellipse
const wobblyEllipse = (cx: number, cy: number, rx: number, ry: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = (i / 40) * Math.PI * 2 - 0.4;
    const k = 1 + Math.sin(a * 2 + 0.5) * 0.04 + (i > 40 ? (i - 40) * 0.025 : 0);
    pts.push(`${(cx + Math.cos(a) * rx * k).toFixed(1)},${(cy + Math.sin(a) * ry * k).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")}`;
};

export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ background: "#050b16" }}>
    <Underwater lookUp darkness={0.4} />
    {/* storm surface + lightning */}
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(200,235,255,0.55) 0%, rgba(120,190,230,0.2) 14%, transparent 35%)" }} />
    <Layer>
      <g style={{ filter: "drop-shadow(0 0 18px #bfe9ff) drop-shadow(0 0 40px #7fd0ff)" }}>
        <path d="M 1180 -10 L 1130 80 L 1175 95 L 1100 210 L 1150 222 L 1060 360" stroke="#ffffff" strokeWidth={10} fill="none" strokeLinejoin="round" strokeLinecap="round" />
        <path d="M 1130 80 L 1060 130" stroke="#ffffff" strokeWidth={6} fill="none" strokeLinecap="round" />
      </g>
    </Layer>
    {/* light shafts */}
    <AbsoluteFill style={{ background: "repeating-linear-gradient(105deg, rgba(160,230,255,0) 0px, rgba(160,230,255,0) 120px, rgba(160,230,255,0.10) 150px, rgba(160,230,255,0) 200px)" }} />

    {/* Ryder sinking in the background */}
    <AbsoluteFill style={{ filter: "brightness(0.75) saturate(0.8) drop-shadow(0 0 30px rgba(0,0,0,0.6))" }}>
      <Head cx={1460} cy={690} s={1.15} rot={155}>
        <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" expression="calm" armPose="raise" still />
      </Head>
    </AbsoluteFill>
    <Bubbles x={1470} y={640} count={10} seed="rb" spread={20} />

    {/* cyan glow behind the hero */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 31% 50%, rgba(70,220,255,0.6), rgba(70,220,255,0.12) 28%, transparent 46%)" }} />
    <AbsoluteFill style={{ filter: STICKER }}>
      <Head cx={590} cy={500} s={3.7} rot={-7}><HeroFinal expression="determined" gogglesOnEyes still /></Head>
    </AbsoluteFill>
    <Bubbles x={680} y={430} count={16} seed="hb" spread={40} />

    {/* red hand-drawn circle around Ryder */}
    <Layer>
      <g style={{ filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.6))" }}>
        <path d={wobblyEllipse(1425, 565, 270, 330)} stroke="#fff" strokeWidth={30} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d={wobblyEllipse(1425, 565, 270, 330)} stroke="#ff2a2a" strokeWidth={16} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </Layer>

    {/* glowing stopwatch */}
    <div style={{ position: "absolute", left: 60, top: 50, display: "flex", alignItems: "center", gap: 22, background: "rgba(5,12,24,0.78)", border: "6px solid #d8f3ff", borderRadius: 26, padding: "6px 34px 10px 28px", transform: "rotate(-3deg)", boxShadow: "0 0 40px rgba(120,220,255,0.7), 0 14px 30px rgba(0,0,0,0.6)" }}>
      <div style={{ width: 42, height: 42, borderRadius: 21, background: "#ff2a2a", boxShadow: "0 0 18px #ff2a2a" }} />
      <div style={{ fontFamily: "JetBrains Mono, DejaVu Sans Mono, monospace", fontWeight: 800, fontSize: 170, lineHeight: 1, color: "#e9fbff", textShadow: "0 0 24px #7fe0ff, 0 0 50px #39b8ff" }}>3:00</div>
    </div>

    {/* underdog tag */}
    <div style={{ position: "absolute", left: 70, bottom: 60, transform: "rotate(-6deg)", fontFamily: FONT, fontWeight: 900, fontSize: 92, color: "#fff", background: "#e01e37", padding: "4px 30px 10px", border: "8px solid #fff", borderRadius: 14, boxShadow: "0 14px 0 rgba(0,0,0,0.5)" }}>RANK #200</div>

    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 45% 50%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
  </AbsoluteFill>
);
