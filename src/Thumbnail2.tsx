import React from "react";
import { AbsoluteFill, random } from "remotion";
import { HeroAcademy } from "./characters/cast";
import { Layer, W, H } from "./episode/scenes";
import { Head } from "./episode/kit";

// Episode 2 thumbnail: the slowest kid running up the dark hill at night, under the streetlights.
const FONT = "Inter Display, Inter, DejaVu Sans";
const STICKER = "drop-shadow(7px 0 0 #fff) drop-shadow(-7px 0 0 #fff) drop-shadow(0 7px 0 #fff) drop-shadow(0 -7px 0 #fff) drop-shadow(0 18px 26px rgba(0,0,0,0.6))";

// the road climbs from bottom-left to top-right
const roadY = (x: number) => 1080 - x * 0.42;

const Streetlight: React.FC<{ x: number; on?: boolean }> = ({ x, on = true }) => {
  const y = roadY(x) - 10;
  return (
    <g>
      {on && <path d={`M ${x + 60} ${y - 380} L ${x - 90} ${y + 30} L ${x + 230} ${y + 30} Z`} fill="url(#cone)" />}
      <rect x={x - 6} y={y - 400} width={12} height={400} fill="#1a1f33" />
      <path d={`M ${x} ${y - 400} Q ${x + 30} ${y - 420} ${x + 62} ${y - 396}`} stroke="#1a1f33" strokeWidth={12} fill="none" />
      <ellipse cx={x + 62} cy={y - 388} rx={20} ry={9} fill={on ? "#fff3c4" : "#3a3f55"} />
      {on && <circle cx={x + 62} cy={y - 384} r={60} fill="url(#glow)" />}
    </g>
  );
};

export const Thumbnail2: React.FC = () => (
  <AbsoluteFill style={{ background: "#070b1c" }}>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #0b1130 0%, #1c2558 55%, #3b3a7a 100%)" }} />
    <Layer>
      <defs>
        <radialGradient id="glow"><stop offset="0%" stopColor="#fff6cf" stopOpacity={0.9} /><stop offset="100%" stopColor="#fff6cf" stopOpacity={0} /></radialGradient>
        <linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#ffe9a8" stopOpacity={0.55} /><stop offset="100%" stopColor="#ffe9a8" stopOpacity={0.05} /></linearGradient>
        <linearGradient id="lamp" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stopColor="#ffffff" stopOpacity={0.75} /><stop offset="100%" stopColor="#ffffff" stopOpacity={0} /></linearGradient>
      </defs>
      {/* stars */}
      {Array.from({ length: 90 }).map((_, i) => <circle key={i} cx={random(`sx${i}`) * W} cy={random(`sy${i}`) * 560} r={1 + random(`sr${i}`) * 2.4} fill="#fff" opacity={0.35 + random(`so${i}`) * 0.6} />)}
      <circle cx={1700} cy={150} r={70} fill="#f4f1de" opacity={0.9} />
      {/* city lights far below */}
      {Array.from({ length: 60 }).map((_, i) => <rect key={i} x={random(`cx${i}`) * 900} y={880 + random(`cy${i}`) * 160} width={6} height={6} fill="#ffd27a" opacity={0.5 + random(`co${i}`) * 0.5} />)}
      {/* water tower at the top of the hill */}
      <g transform="translate(1660 330)" fill="#10142a">
        <rect x={-14} y={0} width={10} height={170} /><rect x={50} y={0} width={10} height={170} /><rect x={110} y={0} width={10} height={170} />
        <path d="M -40 0 L 160 0 L 140 -110 L -20 -110 Z" /><path d="M -30 -110 Q 60 -170 150 -110 Z" />
      </g>
      {/* hill + road */}
      <path d={`M 0 ${H} L 0 ${roadY(0) - 60} L ${W} ${roadY(W) - 60} L ${W} ${H} Z`} fill="#141a35" />
      <path d={`M 0 ${roadY(0)} L ${W} ${roadY(W)} L ${W} ${H} L 0 ${H} Z`} fill="#222a4d" />
      <path d={`M 0 ${roadY(0) + 60} L ${W} ${roadY(W) + 60}`} stroke="#d8d8d8" strokeWidth={8} strokeDasharray="60 50" opacity={0.6} />
      <Streetlight x={380} />
      <Streetlight x={980} on={false} />
      <Streetlight x={1500} />
      {/* headlamp beam pointing up the road */}
      <path d={`M 1080 ${roadY(1080) - 380} L 1900 ${roadY(1900) - 520} L 1900 ${roadY(1900) - 150} Z`} fill="url(#lamp)" />
    </Layer>

    {/* the hero, running uphill with a reflective vest and headlamp */}
    <AbsoluteFill style={{ filter: STICKER }}>
      <Head cx={1010} cy={360} s={1.65} rot={10}>
        <HeroAcademy expression="determined" goggles={undefined} top="tank" topColor="#d8ff3a" topAccent="#ffffff" bottom="shorts" bottomColor="#23232b" shoes="#f2f2f2" walk={1} seed={0} armPose="reach" />
      </Head>
    </AbsoluteFill>
    <Layer>
      <g transform="translate(1010 360) rotate(10)">
        <rect x={-38} y={-118} width={76} height={18} rx={8} fill="#2b2b33" />
        <circle cx={0} cy={-104} r={18} fill="#fffbe6" stroke="#2b2b33" strokeWidth={6} />
      </g>
      {/* speed lines */}
      {[[640, 260, 170], [600, 400, 220], [650, 540, 150], [700, 660, 120]].map(([x, y, l], i) => <line key={`s${i}`} x1={x} y1={y} x2={x + l} y2={y - l * 0.42} stroke="#ffffff" strokeWidth={10} strokeLinecap="round" opacity={0.75} />)}
      {/* sweat drops */}
      {[[870, 300], [1150, 290], [1180, 340]].map(([x, y], i) => <path key={i} d={`M ${x} ${y} q 10 18 0 28 q -10 -10 0 -28 Z`} fill="#bfe9ff" stroke="#fff" strokeWidth={3} />)}
    </Layer>

    {/* big text */}
    <div style={{ position: "absolute", left: 60, top: 40, fontFamily: FONT, fontWeight: 900, fontSize: 190, lineHeight: 0.95, color: "#ffe01a", WebkitTextStroke: "14px #111", paintOrder: "stroke fill", transform: "rotate(-4deg)", textShadow: "0 14px 0 #111, 0 24px 30px rgba(0,0,0,0.6)" }}>
      NIGHT<br />365
    </div>
    {/* "TURTLE" sticker, crossed out */}
    <div style={{ position: "absolute", left: 90, bottom: 70, transform: "rotate(-7deg)", fontFamily: FONT, fontWeight: 900, fontSize: 84, color: "#fff", background: "#e01e37", padding: "2px 28px 8px", border: "8px solid #fff", borderRadius: 14, boxShadow: "0 14px 0 rgba(0,0,0,0.5)" }}>
      40 / 40
    </div>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 55% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
  </AbsoluteFill>
);
