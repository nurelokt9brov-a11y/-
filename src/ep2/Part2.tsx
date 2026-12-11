import React from "react";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words2.json";

const L = 0.3; // audio lead
const Bib: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, background: "#f1f1ee", borderRadius: 4, border: "2px solid #333" }} />
);
const Names = ["D. MORENO", "J. PARK", "A. REYES", "T. COLE", "M. BRANDT", "S. OKAFOR", "…", "38. L. VANCE", "39. R. DIAZ"];
const ListPatch = (
  <div style={{ position: "absolute", left: 352, top: 196, width: 505, height: 625, background: "#dfe5e8", transform: "rotate(-2.5deg)", boxShadow: "0 6px 20px rgba(0,0,0,0.5)", padding: "26px 40px", fontFamily: "DejaVu Serif, serif", color: "#1c2330", filter: "brightness(0.85)" }}>
    <div style={{ fontSize: 46, fontWeight: 700, textAlign: "center", marginBottom: 14 }}>TEAM LIST</div>
    {Names.map((n, i) => <div key={i} style={{ fontSize: 30, lineHeight: 1.45 }}>{i < 6 ? `${i + 1}. ${n}` : n}</div>)}
    <div style={{ fontSize: 34, lineHeight: 1.5, color: "#c0141c", fontWeight: 700 }}>40. TURTLE</div>
  </div>
);

const shots: Shot[] = [
  { src: "2-1.jpg", from: 0, to: 6.8, crop: 1.13, move: { s0: 1.0, s1: 1.1 } },
  { src: "2-2.jpg", from: 6.8, to: 14.6, move: { s0: 1.0, s1: 1.1 } },
  { src: "2-2.jpg", from: 14.6, to: 19.2, move: { s0: 1.75, s1: 1.9, x0: -720, x1: -760, y0: -230, y1: -250 }, fx: ["shake"] },
  { src: "2-4_alt.jpg", from: 19.2, to: 23.9, crop: 1.13, move: { s0: 1.0, s1: 1.12 }, fx: ["flash"] },
  { src: "2-6.jpg", from: 23.9, to: 36.2, move: { s0: 1.0, s1: 1.18, y0: 0, y1: 40 }, overlay: <><Bib x={1279} y={479} w={104} h={56} /><Bib x={624} y={166} w={58} h={30} /></> },
  { src: "2-4_alt.jpg", from: 36.2, to: 41.2, crop: 1.13, move: { s0: 1.35, s1: 1.55, y0: 60, y1: 80 } },
  { src: "2-7.jpg", from: 41.2, to: 48.0, crop: 1.13, move: { s0: 1.0, s1: 1.18, x0: 0, x1: 120 }, overlay: ListPatch, grade: "saturate(0.9)" },
];

export const EP2_PART2_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part2: React.FC = () => (
  <PartPlayer part={2} shots={shots} words={data.words} dur={data.dur + 1.3} extra={<>
    <BigText text="RIDGEVIEW HIGH" at={0.4} size={130} y={-330} color="#ffffff" />
    <BigText text="TURTLE" at={16.2 + L} size={260} y={-180} />
    <BigText text="DAX: 51 SEC" at={31.9 + L} size={150} y={-300} color="#ffffff" dur={4.3} />
    <BigText text="YOU: 78 SEC" at={34.7 + L} size={150} y={-110} color="#ff3b3b" />
    <BigText text="40 / 40" at={45.9 + L} size={260} y={-150} color="#ff3b3b" />
  </>} />
);
