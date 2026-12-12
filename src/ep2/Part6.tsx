import React from "react";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words6.json";

const L = 0.3;
const Bib: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, background: "#f1f1ee", borderRadius: 4, border: "2px solid #333" }} />
);
const bibs = <><Bib x={1279} y={479} w={104} h={56} /><Bib x={624} y={166} w={58} h={30} /></>;

const shots: Shot[] = [
  { src: "6-1_alt.jpg", from: 0, to: 6.3, move: { s0: 1.7, s1: 1.8, x0: -650, x1: -680, y0: -130, y1: -150 } },
  { src: "1-3.jpg", from: 6.3, to: 10.1, move: { s0: 1.1, s1: 1.25, y0: 0, y1: 40 }, fx: ["rain"] },
  { src: "2-4_alt.jpg", from: 10.1, to: 16.0, crop: 1.13, move: { s0: 1.0, s1: 1.1 } },
  { src: "6-3.jpg", from: 16.0, to: 20.5, move: { s0: 1.0, s1: 1.12 } },
  { src: "6-3.jpg", from: 20.5, to: 23.9, move: { s0: 1.6, s1: 1.7, x0: 520, x1: 560, y0: 60, y1: 60 } },
  { src: "6-5.jpg", from: 23.9, to: 28.6, move: { s0: 1.7, s1: 1.85, x0: -660, x1: -700, y0: 40, y1: 40 }, fx: ["flash", "shake"] },
  { src: "2-6.jpg", from: 28.6, to: 37.0, move: { s0: 1.0, s1: 1.2, y0: 0, y1: 40 }, overlay: bibs },
  { src: "6-3.jpg", from: 37.0, to: 42.0, move: { s0: 1.7, s1: 1.8, x0: -560, x1: -600, y0: 40, y1: 40 } },
  { src: "6-7.jpg", from: 42.0, to: 47.0, move: { s0: 1.0, s1: 1.3, x0: 0, x1: 130, y0: 0, y1: 140 } },
  { src: "6-7.jpg", from: 47.0, to: 50.1, move: { s0: 1.05, s1: 1.0 } },
  { src: "1-5.jpg", from: 50.1, to: 57.1, move: { s0: 1.0, s1: 1.15 }, grade: "sepia(0.35) saturate(1.3) hue-rotate(-12deg) brightness(0.9)" },
];

export const EP2_PART6_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part6: React.FC = () => (
  <PartPlayer part={6} shots={shots} words={data.words} dur={data.dur + 1.3} extra={<>
    <BigText text="STATE CHAMPIONSHIP" at={0.6} size={130} y={-330} color="#ffffff" dur={3.0} />
    <BigText text="10 KM" at={3.7 + L} size={220} y={-300} dur={2.5} />
    <BigText text="1 RUNNER PER SCHOOL" at={8.2 + L} size={120} y={-320} color="#ffffff" dur={1.9} />
    <BigText text="5 KM TIME TRIAL" at={13.0 + L} size={150} y={-320} dur={3.0} />
    <BigText text="+100 M" at={26.4 + L} size={200} y={-300} color="#ff3b3b" dur={2.2} />
    <BigText text="96 SEC / LAP" at={30.8 + L} size={170} y={-310} color="#ffffff" dur={3.4} />
    <BigText text="GAP: 80 M" at={34.5 + L} size={180} y={-300} dur={2.4} />
    <BigText text="GAP: 50 M" at={37.0 + L} size={180} y={-300} dur={2.8} />
    <BigText text="BY 2 SECONDS" at={47.0 + L} size={170} y={-300} color="#ff3b3b" dur={3.0} />
  </>} />
);
