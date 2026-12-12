import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words7.json";

const L = 0.3;
const FinishPatch = (
  <div style={{ position: "absolute", left: 1017 - 62, top: 494 - 20, width: 124, height: 40, background: "#d9242c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton, Impact, sans-serif", fontSize: 30, color: "#fff", letterSpacing: 2 }}>FINISH</div>
);

const RaceBib: React.FC = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 10], [0.6, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#05070d", alignItems: "center", justifyContent: "center" }}>
      <Img src={staticFile("ep2/shots/7-1.jpg")} style={{ position: "absolute", width: 1920, height: 1080, objectFit: "cover", filter: "blur(22px) brightness(0.4)" }} />
      <div style={{ transform: `scale(${s}) rotate(-4deg)`, marginTop: -120, width: 760, height: 520, background: "#f4f4ef", borderRadius: 18, boxShadow: "0 30px 70px rgba(0,0,0,0.7)", border: "6px solid #d9242c", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", position: "relative" }}>
        {[[40, 40], [680, 40], [40, 440], [680, 440]].map(([x, y], i) => <div key={i} style={{ position: "absolute", left: x, top: y, width: 34, height: 34, borderRadius: 17, background: "#bbb", border: "3px solid #888" }} />)}
        <div style={{ fontFamily: "Anton, Impact, sans-serif", fontSize: 60, color: "#d9242c", letterSpacing: 6 }}>RIDGEVIEW · 10 KM</div>
        <div style={{ fontFamily: "Anton, Impact, sans-serif", fontSize: 300, lineHeight: 1, color: "#111" }}>40</div>
      </div>
    </AbsoluteFill>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 15], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#05070d", alignItems: "center", justifyContent: "center", opacity: o }}>
      <Img src={staticFile("ep2/shots/1-4.jpg")} style={{ position: "absolute", width: 1920, height: 1080, objectFit: "cover", filter: "blur(10px) brightness(0.35)" }} />
      <div style={{ position: "relative", fontFamily: "Anton, Impact, sans-serif", fontSize: 200, color: "#ffe02e", letterSpacing: 6, WebkitTextStroke: "14px #0b0d14", paintOrder: "stroke fill", marginTop: -80 }}>NIGHT 365</div>
      <div style={{ position: "relative", fontFamily: "Inter, sans-serif", fontWeight: 800, fontSize: 64, color: "#fff", letterSpacing: 10, marginTop: 10 }}>SUBSCRIBE FOR MORE</div>
      <div style={{ position: "relative", fontFamily: "Inter, sans-serif", fontWeight: 600, fontSize: 40, color: "#cfd8e6", marginTop: 30 }}>Run safe: reflective vest, a light, and tell someone your route.</div>
    </AbsoluteFill>
  );
};

const shots: Shot[] = [
  { src: "1-1.jpg", from: 0, to: 1.9, move: { s0: 1.2, s1: 1.3 }, fx: ["rain"], overlay: FinishPatch, grade: "saturate(0.9) contrast(1.1) brightness(0.9)" },
  { src: "7-1.jpg", from: 1.9, to: 6.6, move: { s0: 1.0, s1: 1.12 }, fx: ["rain"] },
  { src: "7-1.jpg", from: 6.6, to: 8.9, move: { s0: 1.8, s1: 1.9, x0: 210, x1: 220, y0: -430, y1: -440 } },
  { src: "7-1.jpg", from: 8.9, to: 11.6, node: <RaceBib />, move: { s0: 1, s1: 1.04 } },
  { src: "7-3.jpg", from: 11.6, to: 21.3, move: { s0: 1.35, s1: 1.15, x0: 300, x1: -120, y0: -120, y1: 60 }, fx: ["rain"] },
  { src: "7-3.jpg", from: 21.3, to: 23.1, move: { s0: 1.6, s1: 1.65, x0: -384, x1: -390, y0: 330, y1: 330 } },
  { src: "1-1.jpg", from: 23.1, to: 29.9, move: { s0: 1.05, s1: 1.2 }, fx: ["rain"], overlay: FinishPatch, grade: "saturate(0.9) contrast(1.1) brightness(0.9)" },
  { src: "7-5.jpg", from: 29.9, to: 36.4, move: { s0: 1.0, s1: 1.18, y0: 0, y1: 50 }, fx: ["rain"] },
  { src: "1-3.jpg", from: 36.4, to: 40.6, move: { s0: 1.0, s1: 1.12 }, fx: ["rain"] },
  { src: "1-3.jpg", from: 40.6, to: 44.4, move: { s0: 1.8, s1: 1.95, x0: -72, x1: -80, y0: 200, y1: 210 }, fx: ["rain"] },
  { src: "7-7.jpg", from: 44.4, to: 51.0, crop: 1.12, move: { s0: 1.0, s1: 1.25, y0: 0, y1: 80 }, fx: ["flash"] },
  { src: "7-8.jpg", from: 51.0, to: 54.3, move: { s0: 1.25, s1: 1.1 }, fx: ["flash", "shake", "rain"] },
  { src: "7-8.jpg", from: 54.3, to: 58.4, move: { s0: 1.08, s1: 1.0 }, fx: ["rain"] },
  { src: "7-9.jpg", from: 58.4, to: 62.3, move: { s0: 1.0, s1: 1.15, y0: 0, y1: 60 }, fx: ["rain"] },
  { src: "7-10.jpg", from: 62.3, to: 66.3, crop: 1.12, move: { s0: 1.0, s1: 1.08 }, fx: ["rain"] },
  { src: "7-10.jpg", from: 66.3, to: 71.3, crop: 1.12, move: { s0: 1.45, s1: 1.55, x0: -380, x1: -400, y0: 160, y1: 170 }, fx: ["rain"] },
  { src: "7-9.jpg", from: 71.3, to: 75.6, move: { s0: 1.7, s1: 1.8, x0: 0, x1: 0, y0: 420, y1: 440 } },
  { src: "7-8.jpg", from: 75.6, to: 79.7, move: { s0: 1.0, s1: 1.12 } },
  { src: "1-4.jpg", from: 79.7, to: 83.0, move: { s0: 1.0, s1: 1.1 }, fx: ["stars"] },
  { src: "1-4.jpg", from: 83.0, to: 88.0, node: <EndCard />, move: { s0: 1, s1: 1 } },
];

export const EP2_PART7_FRAMES = Math.round(88.0 * FPS);
export const Ep2Part7: React.FC = () => (
  <PartPlayer part={7} shots={shots} words={data.words} dur={88} ambience={[{ file: "rain.mp3", vol: 0.22, from: 0, to: 71.5 }]} extra={<>
    <BigText text="RACE DAY" at={0.2} size={200} y={-300} color="#ffffff" dur={1.9} />
    <BigText text="79 / 80" at={23.3 + L} size={220} y={-300} color="#ff3b3b" dur={3.0} />
    <BigText text="30TH" at={29.9 + L} size={220} y={-300} dur={2.4} />
    <BigText text="400 M TO GO" at={36.4 + L} size={170} y={-310} color="#ffffff" dur={3.0} />
    <BigText text="NIGHT 366" at={44.5 + L} size={240} y={-290} dur={3.4} />
    <BigText text="1ST" at={51.1 + L} size={320} y={-250} dur={3.0} />
    <BigText text="HONK! HONK!" at={66.9 + L} size={200} y={-290} dur={2.4} />
  </>} />
);
