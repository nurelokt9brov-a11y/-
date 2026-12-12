import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Easing, staticFile, useCurrentFrame, Sequence } from "remotion";

const HIT = 50; // frame of impact

const Gauge: React.FC = () => {
  const f = useCurrentFrame();
  const t = interpolate(f, [4, HIT - 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  const g = Math.max(1, Math.round(1 + 99 * t));
  const ang = -130 + 260 * t;
  const sh = 1 + t * 10;
  const sx = Math.sin(f * 2.3) * sh, sy = Math.cos(f * 3.1) * sh;
  const zoom = interpolate(f, [0, HIT], [1, 1.35]);
  const red = interpolate(t, [0.55, 1], [0, 1], { extrapolateLeft: "clamp" });
  const ticks = Array.from({ length: 41 }, (_, i) => i);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 50%, rgb(${40 + 80 * red},20,${60 - 30 * red}) 0%, #07050c 70%)` }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px,${sy}px) scale(${zoom})`, alignItems: "center", justifyContent: "center" }}>
        <svg width={760} height={760} viewBox="-380 -380 760 760">
          <circle r={360} fill="#2a2116" stroke="#b8893a" strokeWidth={22} />
          <circle r={330} fill="#f3ead3" />
          <path d={`M ${330 * Math.sin((50 * Math.PI) / 180) * 0.86} ${-330 * Math.cos((50 * Math.PI) / 180) * 0.86} A 284 284 0 0 1 ${284 * Math.sin((130 * Math.PI) / 180)} ${-284 * Math.cos((130 * Math.PI) / 180)}`} stroke="#d9242c" strokeWidth={26} fill="none" />
          {ticks.map((i) => {
            const a = ((-130 + i * 6.5) * Math.PI) / 180;
            const big = i % 5 === 0;
            return <line key={i} x1={300 * Math.sin(a)} y1={-300 * Math.cos(a)} x2={(big ? 250 : 272) * Math.sin(a)} y2={-(big ? 250 : 272) * Math.cos(a)} stroke="#2a2116" strokeWidth={big ? 8 : 4} />;
          })}
          {[0, 25, 50, 75, 100].map((v, i) => {
            const a = ((-130 + i * 65) * Math.PI) / 180;
            return <text key={v} x={205 * Math.sin(a)} y={-205 * Math.cos(a) + 16} textAnchor="middle" fontFamily="Anton" fontSize={46} fill="#2a2116">{v}</text>;
          })}
          <text y={150} textAnchor="middle" fontFamily="Anton" fontSize={120} fill={red > 0.5 ? "#d9242c" : "#2a2116"}>{g} G</text>
          <g transform={`rotate(${ang})`}>
            <polygon points="-14,30 14,30 4,-280 -4,-280" fill="#d9242c" />
          </g>
          <circle r={34} fill="#b8893a" stroke="#2a2116" strokeWidth={6} />
          <circle r={330} fill="none" stroke="rgba(255,255,255,0.25)" strokeWidth={6} />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Cracks: React.FC<{ p: number }> = ({ p }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
    {[
      "M960 1080 L900 900 L940 820 L860 700 L900 600",
      "M960 1080 L1040 930 L1010 860 L1120 760 L1100 690 L1210 600",
      "M960 1080 L760 980 L700 1000 L560 900 L480 930",
      "M960 1080 L1200 1010 L1300 1040 L1460 960 L1600 990",
      "M940 820 L1000 760", "M1120 760 L1180 800", "M560 900 L540 840",
    ].map((d, i) => (
      <path key={i} d={d} stroke="rgba(230,210,255,0.9)" strokeWidth={6} fill="none" strokeDasharray={1400} strokeDashoffset={1400 * (1 - p)} style={{ filter: "drop-shadow(0 0 10px #b46bff)" }} />
    ))}
  </svg>
);

const Dust: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {Array.from({ length: 60 }, (_, i) => {
        const x = (i * 97) % 1920, sp = 18 + (i % 7) * 6;
        const y = ((i * 211) % 1080) + f * sp;
        return <div key={i} style={{ position: "absolute", left: x, top: y % 1180 - 100, width: 4 + (i % 3) * 2, height: 14 + (i % 4) * 8, borderRadius: 4, background: "rgba(220,200,255,0.55)" }} />;
      })}
    </AbsoluteFill>
  );
};

const Impact: React.FC = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 70], [1.35, 1.55]);
  const sh = interpolate(f, [0, 25, 70], [28, 8, 4], { extrapolateRight: "clamp" });
  const sx = Math.sin(f * 2.7) * sh, sy = Math.cos(f * 3.3) * sh + interpolate(f, [0, 4], [40, 0], { extrapolateRight: "clamp" });
  const flash = interpolate(f, [0, 2, 10], [1, 0.8, 0], { extrapolateRight: "clamp" });
  const title = interpolate(f, [6, 12], [2.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  const tOp = interpolate(f, [6, 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sub = interpolate(f, [22, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `translate(${sx}px,${sy}px) scale(${s})`, transformOrigin: "50% 35%" }}>
        <Img src={staticFile("ep2/shots/3-6.jpg")} style={{ width: 1920, height: 1080, objectFit: "cover", filter: "saturate(0.6) contrast(1.25) brightness(0.8) hue-rotate(220deg)" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, rgba(120,40,200,0.15) 20%, rgba(20,0,40,0.85) 100%)" }} />
      <Cracks p={interpolate(f, [0, 14], [0, 1], { extrapolateRight: "clamp" })} />
      <Dust />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end", paddingBottom: 120 }}>
        <div style={{ opacity: tOp, transform: `scale(${title}) rotate(-3deg)`, fontFamily: "Anton", fontSize: 210, color: "#ffe02e", WebkitTextStroke: "16px #0b0614", paintOrder: "stroke fill", letterSpacing: 4, lineHeight: 1 }}>100x GRAVITY</div>
        <div style={{ opacity: sub, fontFamily: "Anton", fontSize: 80, color: "#fff", WebkitTextStroke: "10px #0b0614", paintOrder: "stroke fill", letterSpacing: 6, marginTop: 10 }}>FOR 10 YEARS</div>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
    </AbsoluteFill>
  );
};

export const Ep3Teaser: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Sequence durationInFrames={HIT}><Gauge /></Sequence>
    <Sequence from={HIT}><Impact /></Sequence>
    <Audio src={staticFile("ep3/sfx/teaser.wav")} />
  </AbsoluteFill>
);
