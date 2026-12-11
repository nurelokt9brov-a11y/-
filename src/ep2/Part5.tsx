import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words5.json";

const L = 0.3;
const Led: React.FC<{ cx: number; cy: number; w: number; h: number }> = ({ cx, cy, w, h }) => (
  <div style={{ position: "absolute", left: cx - w / 2, top: cy - h / 2, width: w, height: h, background: "#160a04", borderRadius: 6, display: "flex", alignItems: "center", justifyContent: "center", gap: h * 0.5, fontFamily: "JetBrains Mono, monospace", fontWeight: 800, fontSize: h * 0.62, color: "#ffa21f", textShadow: "0 0 10px #ff8a00, 0 0 22px #ff6a00", letterSpacing: 4 }}>
    <span>9</span><span>NIGHT LINE</span>
  </div>
);

const Heart: React.FC = () => {
  const f = useCurrentFrame();
  const bpm = Math.round(interpolate(f, [15, 3.2 * FPS], [78, 49], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const beat = 1 + 0.08 * Math.max(0, Math.sin((f / FPS) * Math.PI * 2 * (bpm / 60)));
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <Img src={staticFile("ep2/shots/5-7.jpg")} style={{ position: "absolute", width: 1920, height: 1080, objectFit: "cover", filter: "blur(22px) brightness(0.35)" }} />
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <g transform={`translate(560 430) scale(${beat * 7.5})`} style={{ filter: "drop-shadow(0 0 6px #ff2a4a)" }}>
          <path d="M 0 12 C -14 2 -22 -6 -22 -14 C -22 -22 -15 -27 -9 -27 C -4 -27 -1 -24 0 -21 C 1 -24 4 -27 9 -27 C 15 -27 22 -22 22 -14 C 22 -6 14 2 0 12 Z" fill="#ff2a4a" stroke="#0b0d14" strokeWidth={1.6} />
        </g>
      </svg>
      <div style={{ position: "absolute", left: 830, top: 170, fontFamily: "Anton, Impact, sans-serif", lineHeight: 0.95 }}>
        <div style={{ fontSize: 360, color: bpm < 60 ? "#5dff8a" : "#ff4d5a", WebkitTextStroke: "16px #0b0d14", paintOrder: "stroke fill" }}>{bpm}</div>
        <div style={{ fontSize: 86, letterSpacing: 6, color: "#fff", WebkitTextStroke: "10px #0b0d14", paintOrder: "stroke fill" }}>BPM · RESTING</div>
      </div>
    </AbsoluteFill>
  );
};

const shots: Shot[] = [
  { src: "5-1b.jpg", from: 0, to: 7.8, crop: 1.12, move: { s0: 1.0, s1: 1.12 }, overlay: <Led cx={1351} cy={242} w={433} h={82} /> },
  { src: "5-1a.jpg", from: 7.8, to: 9.1, crop: 1.12, move: { s0: 1.7, s1: 1.8, x0: -600, x1: -630, y0: 480, y1: 500 }, overlay: <Led cx={1313} cy={255} w={383} h={72} /> },
  { src: "5-3.jpg", from: 9.1, to: 14.7, crop: 1.12, move: { s0: 1.3, s1: 1.2, x0: -60, x1: -40 } },
  { src: "5-3.jpg", from: 14.7, to: 16.4, crop: 1.12, move: { s0: 1.0, s1: 1.05 } },
  { src: "5-4.jpg", from: 16.4, to: 19.5, move: { s0: 1.0, s1: 1.12 }, fx: ["shake"], overlay: <Led cx={406} cy={285} w={393} h={72} /> },
  { src: "3-4.jpg", from: 19.5, to: 27.1, crop: 1.13, move: { s0: 1.3, s1: 1.12 }, grade: "saturate(0.8) brightness(0.85)" },
  { src: "4-1.jpg", from: 27.1, to: 30.5, crop: 1.12, move: { s0: 1.1, s1: 1.2 }, fx: ["stars"] },
  { src: "5-6.jpg", from: 30.5, to: 35.5, move: { s0: 1.0, s1: 1.14 }, fx: ["snow"] },
  { src: "1-5.jpg", from: 35.5, to: 39.8, move: { s0: 1.0, s1: 1.1 }, grade: "saturate(0.6) brightness(0.9)" },
  { src: "5-7.jpg", from: 39.8, to: 41.6, move: { s0: 1.0, s1: 1.5, x0: 0, x1: 420, y0: 0, y1: -60 } },
  { src: "5-7.jpg", from: 41.6, to: 47.8, node: <Heart />, move: { s0: 1, s1: 1.03 } },
];

export const EP2_PART5_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part5: React.FC = () => (
  <PartPlayer part={5} shots={shots} words={data.words} dur={data.dur + 1.3} extra={<>
    <BigText text="3:15 AM" at={3.7 + L} size={180} y={-320} color="#7fd6ff" dur={3.0} />
    <BigText text="ROUTE 9" at={7.9 + L} size={200} y={-300} dur={1.4} />
    <BigText text="HONK! HONK!" at={17.0 + L} size={200} y={-280} dur={2.4} />
    <BigText text="NIGHT 100" at={27.1 + L} size={200} y={-300} color="#ffffff" dur={3.2} />
    <BigText text="NIGHT 150" at={30.5 + L} size={200} y={-300} color="#ffffff" dur={2.2} />
    <BigText text="HONK × 5" at={33.4 + L} size={200} y={-300} dur={2.0} />
  </>} />
);
