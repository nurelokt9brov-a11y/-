import React from "react";
import { AbsoluteFill } from "remotion";
import { HeroFinal, Ryder } from "./characters/cast";
import { AcademyPool, Bubbles, Layer, Underwater } from "./episode/scenes";
import { Head } from "./episode/kit";

// YouTube thumbnail: calm hero in the dark water vs. Ryder laughing at the bright pool.
const BIG = { fontFamily: "Inter Display, Inter, DejaVu Sans", fontWeight: 900 as const, WebkitTextStroke: "14px #111", paintOrder: "stroke fill" as const };

export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {/* right: bright pool, Ryder laughing */}
    <AbsoluteFill><AcademyPool /></AbsoluteFill>
    <Head cx={1480} cy={430} s={2.6} rot={-8} flip><Ryder expression="laugh" armPose="point" still /></Head>
    {/* left: dark water, calm hero — cut on a slight diagonal */}
    <AbsoluteFill style={{ clipPath: "polygon(0 0, 58% 0, 50% 100%, 0 100%)" }}>
      <Underwater darkness={0.35} />
      <Head cx={560} cy={470} s={3.4} rot={-6}><HeroFinal expression="calm" gogglesOnEyes still /></Head>
      <Bubbles x={640} y={420} count={12} seed="th" spread={30} />
    </AbsoluteFill>
    <Layer>
      <path d="M 1114 0 L 960 1080" stroke="#fff" strokeWidth={16} />
      {/* hand-drawn red arrow pointing at the taped goggles */}
      <path d="M 1010 170 C 930 150, 860 200, 800 300" stroke="#ff2a2a" strokeWidth={22} fill="none" strokeLinecap="round" />
      <path d="M 762 250 L 796 318 L 866 290" stroke="#ff2a2a" strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </Layer>
    <div style={{ position: "absolute", left: 50, bottom: 40, fontSize: 250, color: "#ffe01a", transform: "rotate(-4deg)", ...BIG }}>3 MIN</div>
  </AbsoluteFill>
);
