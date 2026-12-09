import React from "react";
import { AbsoluteFill } from "remotion";
import { HeroFinal, Ryder } from "./characters/cast";
import { AcademyPool, Bubbles, Layer, Underwater } from "./episode/scenes";
import { Head } from "./episode/kit";

// YouTube thumbnail: calm hero in the dark water vs. Ryder laughing at the bright pool.
const BIG = { fontFamily: "Inter Display, Inter, DejaVu Sans", fontWeight: 900 as const, WebkitTextStroke: "14px #111", paintOrder: "stroke fill" as const };
// white "sticker" outline + soft drop shadow around the characters
const STICKER = "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 18px 24px rgba(0,0,0,0.55))";

export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {/* right: bright pool, slightly blurred so Ryder pops */}
    <AbsoluteFill style={{ filter: "blur(5px) saturate(1.25)", transform: "scale(1.05)" }}><AcademyPool /></AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(circle at 78% 40%, rgba(255,230,120,0.55), transparent 45%)" }} />
    <AbsoluteFill style={{ filter: STICKER }}>
      <Head cx={1480} cy={430} s={2.6} rot={-8} flip><Ryder expression="laugh" armPose="point" still /></Head>
    </AbsoluteFill>
    {/* comic "HA HA" */}
    <div style={{ position: "absolute", right: 50, top: 40, fontSize: 110, color: "#ff3b3b", transform: "rotate(10deg)", ...BIG, WebkitTextStroke: "10px #fff", filter: "drop-shadow(0 8px 10px rgba(0,0,0,0.4))" }}>HA HA</div>

    {/* left: dark water, calm hero — cut on a slight diagonal */}
    <AbsoluteFill style={{ clipPath: "polygon(0 0, 58% 0, 50% 100%, 0 100%)" }}>
      <Underwater darkness={0.45} />
      {/* light shafts + cyan glow behind the hero */}
      <AbsoluteFill style={{ background: "repeating-linear-gradient(100deg, rgba(160,230,255,0) 0px, rgba(160,230,255,0) 90px, rgba(160,230,255,0.12) 110px, rgba(160,230,255,0) 150px)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 30% 45%, rgba(70,220,255,0.65), rgba(70,220,255,0.15) 30%, transparent 50%)" }} />
      <AbsoluteFill style={{ filter: STICKER }}>
        <Head cx={560} cy={470} s={3.4} rot={-6}><HeroFinal expression="calm" gogglesOnEyes still /></Head>
      </AbsoluteFill>
      <Bubbles x={640} y={420} count={18} seed="th" spread={40} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 35% 50%, transparent 45%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>

    <Layer>
      {/* jagged white split line */}
      <path d="M 1114 0 L 1080 220 L 1120 330 L 1030 560 L 1070 680 L 960 1080" stroke="#fff" strokeWidth={18} fill="none" strokeLinejoin="round" style={{ filter: "drop-shadow(0 0 14px rgba(255,255,255,0.9))" }} />
      {/* hand-drawn red arrow with white outline pointing at the taped goggles */}
      <g style={{ filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.5))" }}>
        <path d="M 1010 170 C 930 150, 860 200, 800 300" stroke="#fff" strokeWidth={38} fill="none" strokeLinecap="round" />
        <path d="M 762 250 L 796 318 L 866 290" stroke="#fff" strokeWidth={38} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M 1010 170 C 930 150, 860 200, 800 300" stroke="#ff2a2a" strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M 762 250 L 796 318 L 866 290" stroke="#ff2a2a" strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </Layer>

    {/* big yellow text with gradient + hard shadow */}
    <div style={{ position: "absolute", left: 50, bottom: 40, fontSize: 250, transform: "rotate(-4deg)", ...BIG, color: "#ffe01a", textShadow: "0 14px 0 #111, 0 24px 30px rgba(0,0,0,0.6)" }}>3 MIN</div>
    {/* overall vignette */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, transparent 60%, rgba(0,0,0,0.35) 100%)" }} />
  </AbsoluteFill>
);
