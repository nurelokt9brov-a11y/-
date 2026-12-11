import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words3.json";

const L = 0.3;
// the party video, playing inside a phone, views counting up
const PhoneVideo: React.FC = () => {
  const f = useCurrentFrame();
  const views = Math.round(interpolate(f, [0, 9 * FPS], [120, 82000], { extrapolateRight: "clamp", easing: (t) => t * t }));
  const prog = interpolate(f, [0, 10 * FPS], [0.05, 0.9], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#07090e" }}>
      <Img src={staticFile("ep2/shots/3-3.jpg")} style={{ position: "absolute", width: 1920, height: 1080, objectFit: "cover", filter: "blur(30px) brightness(0.35)" }} />
      <div style={{ position: "absolute", left: 260, top: 60, width: 1400, height: 800, background: "#0c0d10", borderRadius: 70, border: "6px solid #2b2e36", boxShadow: "0 30px 80px rgba(0,0,0,0.7)" }}>
        <div style={{ position: "absolute", left: 60, top: 40, width: 1280, height: 640, overflow: "hidden", borderRadius: 18 }}>
          <Img src={staticFile("ep2/shots/3-3.jpg")} style={{ width: 1280, height: 731, objectFit: "cover", transform: `scale(${1 + f / 900})` }} />
          <div style={{ position: "absolute", left: 0, bottom: 0, height: 10, width: `${prog * 100}%`, background: "#ff2a2a" }} />
          <div style={{ position: "absolute", right: 24, top: 20, fontFamily: "Inter, sans-serif", fontWeight: 800, fontSize: 40, color: "#fff", textShadow: "0 2px 6px #000" }}>😂😂😂</div>
        </div>
        <div style={{ position: "absolute", left: 70, top: 700, fontFamily: "Inter, sans-serif", color: "#fff", display: "flex", gap: 40, alignItems: "center", fontSize: 44, fontWeight: 800 }}>
          <span>▶ {views.toLocaleString("en-US")} views</span>
          <span style={{ color: "#ff4d6d" }}>♥ {Math.round(views / 9).toLocaleString("en-US")}</span>
          <span style={{ color: "#aab" }}>"the TURTLE 🐢 lol"</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const shots: Shot[] = [
  { src: "2-1.jpg", from: 0, to: 4.7, crop: 1.13, move: { s0: 1.4, s1: 1.25 }, grade: "saturate(0.8) brightness(0.9)" },
  { src: "3-2.jpg", from: 4.7, to: 8.0, move: { s0: 1.7, s1: 1.8, x0: 640, x1: 600, y0: -40, y1: -60 } },
  { src: "3-2.jpg", from: 8.0, to: 10.7, move: { s0: 1.25, s1: 1.4, x0: 300, x1: 380, y0: 120, y1: 140 }, fx: ["shake", "flash"] },
  { src: "3-2.jpg", from: 10.7, to: 13.5, move: { s0: 2.0, s1: 2.15, x0: -940, x1: -1000, y0: 420, y1: 450 } },
  { src: "3-3.jpg", from: 13.5, to: 23.7, node: <PhoneVideo />, move: { s0: 1, s1: 1.04 } },
  { src: "3-4.jpg", from: 23.7, to: 32.4, crop: 1.13, move: { s0: 1.0, s1: 1.35, x0: 0, x1: 0, y0: 0, y1: 60 } },
  { src: "3-6.jpg", from: 32.4, to: 38.6, move: { s0: 1.0, s1: 1.14 }, fx: ["shake"] },
];

export const EP2_PART3_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part3: React.FC = () => (
  <PartPlayer part={3} shots={shots} words={data.words} dur={data.dur + 1.3} extra={<>
    <BigText text="82,000 VIEWS" at={23.7 + L} size={150} y={-320} color="#ffffff" />
    <BigText text="3:00 AM" at={30.2 + L} size={200} y={-300} color="#7fd6ff" />
  </>} />
);
