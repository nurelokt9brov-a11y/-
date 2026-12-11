import React from "react";
import { PartPlayer, Shot, FPS } from "./Engine";
import data from "./words1.json";

const FinishPatch = (
  <div style={{ position: "absolute", left: 1017 - 62, top: 494 - 20, width: 124, height: 40, background: "#d9242c", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "Anton, Impact, sans-serif", fontSize: 30, color: "#fff", letterSpacing: 2 }}>FINISH</div>
);

const shots: Shot[] = [
  { src: "1-1.jpg", from: 0, to: 6.0, move: { s0: 1.0, s1: 1.14 }, fx: ["rain"], overlay: FinishPatch, grade: "saturate(0.9) contrast(1.1) brightness(0.92)" },
  { src: "1-1.jpg", from: 6.0, to: 10.0, move: { s0: 1.7, s1: 1.85, x0: 620, x1: 560, y0: -60, y1: -80 }, fx: ["rain", "shake"], overlay: FinishPatch, grade: "saturate(0.9) contrast(1.1) brightness(0.92)" },
  { src: "1-3.jpg", from: 10.0, to: 17.5, move: { s0: 1.04, s1: 1.22, y0: 0, y1: 40 }, fx: ["rain"] },
  { src: "1-4.jpg", from: 17.5, to: 26.7, move: { s0: 1.0, s1: 1.16, y0: 0, y1: 30 }, fx: ["stars"] },
  { src: "1-5.jpg", from: 26.7, to: 30.8, move: { s0: 1.18, s1: 1.02 }, grade: "saturate(0.85) contrast(1.05)" },
];

export const EP2_PART1_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part1: React.FC = () => (
  <PartPlayer part={1} shots={shots} words={data.words} dur={data.dur + 1.3} ambience={[{ file: "rain.mp3", vol: 0.22, from: 0, to: 17.8 }]} />
);
