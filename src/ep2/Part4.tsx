import React from "react";
import { PartPlayer, Shot, FPS, BigText } from "./Engine";
import data from "./words4.json";

const L = 0.3;
const shots: Shot[] = [
  { src: "4-1.jpg", from: 0, to: 6.7, crop: 1.12, move: { s0: 1.0, s1: 1.14, y0: 0, y1: 30 }, fx: ["stars"] },
  { src: "4-2b.jpg", from: 6.7, to: 9.0, move: { s0: 1.05, s1: 1.15 } },
  { src: "4-2a.jpg", from: 9.0, to: 16.3, move: { s0: 1.0, s1: 1.3, y0: 0, y1: 90 } },
  { src: "1-4.jpg", from: 16.3, to: 23.4, move: { s0: 1.15, s1: 1.3, y0: 0, y1: 40 }, fx: ["stars"] },
  { src: "4-4.jpg", from: 23.4, to: 29.0, move: { s0: 1.0, s1: 1.15, x0: 0, x1: -60 } },
  { src: "4-5a.jpg", from: 29.0, to: 37.0, crop: 1.12, move: { s0: 1.0, s1: 1.12 }, fx: ["stars"] },
  { src: "4-5b.jpg", from: 37.0, to: 44.6, move: { s0: 1.3, s1: 1.05, y0: 60, y1: 0 }, fx: ["stars"] },
];

export const EP2_PART4_FRAMES = Math.round((data.dur + 1.3) * FPS);
export const Ep2Part4: React.FC = () => (
  <PartPlayer part={4} shots={shots} words={data.words} dur={data.dur + 1.3} extra={<>
    <BigText text="NIGHT 2: 60%" at={24.8 + L} size={150} y={-300} color="#ffffff" dur={2.2} />
    <BigText text="NIGHT 3: 65%" at={27.1 + L} size={150} y={-300} color="#ffffff" dur={1.9} />
    <BigText text="NIGHT 9" at={29.0 + L} size={220} y={-300} dur={2.4} />
    <BigText text="3:40 AM" at={31.6 + L} size={180} y={-300} color="#7fd6ff" dur={2.6} />
  </>} />
);
