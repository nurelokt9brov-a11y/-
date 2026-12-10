import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

// Episode 1 thumbnail v5: Leonardo base art + hook text, circle on the rival.
const INK = "#0b0d14";
const BIG = "Anton, Impact, sans-serif";
const txt = (size: number, color: string, stroke: number): React.CSSProperties => ({
  fontFamily: BIG, fontSize: size, lineHeight: 0.9, color, letterSpacing: 3,
  WebkitTextStroke: `${stroke}px ${INK}`, paintOrder: "stroke fill",
  filter: "drop-shadow(0 12px 0 rgba(0,0,0,0.6)) drop-shadow(0 0 40px rgba(0,0,0,0.7))",
});
const wobbly = (cx: number, cy: number, rx: number, ry: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = (i / 40) * Math.PI * 2 - 0.4;
    const k = 1 + Math.sin(a * 2 + 0.5) * 0.04 + (i > 40 ? (i - 40) * 0.025 : 0);
    pts.push(`${(cx + Math.cos(a) * rx * k).toFixed(1)},${(cy + Math.sin(a) * ry * k).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")}`;
};

export const Thumbnail5: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Img src={staticFile("thumb/ep1_leo.png")} style={{ width: 1920, height: 1080, objectFit: "cover", filter: "saturate(1.15) contrast(1.06)" }} />
    {/* darken top-left so the text pops */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 12% 18%, rgba(0,0,20,0.6), transparent 45%)" }} />
    <div style={{ position: "absolute", left: 56, top: 34, transform: "rotate(-4deg)", transformOrigin: "left top" }}>
      <div style={txt(150, "#ffffff", 20)}>NO AIR FOR</div>
      <div style={{ ...txt(320, "#ffe02e", 26), textShadow: "0 0 60px rgba(255,210,0,0.55)" }}>3:00</div>
    </div>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <g style={{ filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.7))" }}>
        <path d={wobbly(255, 840, 175, 190)} stroke="#fff" strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d={wobbly(255, 840, 175, 190)} stroke="#ff1f2e" strokeWidth={14} fill="none" strokeLinecap="round" />
      </g>
    </svg>
  </AbsoluteFill>
);
