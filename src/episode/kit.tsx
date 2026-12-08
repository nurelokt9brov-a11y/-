import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";
import { INK, Person, PersonProps } from "../characters/Person";
import { H, Layer, W } from "./scenes";

// Reusable staging pieces for parts 2–9.

export const FONT = "DejaVu Sans, Arial, sans-serif";
export const HEAD_Y = 337;
export type Who = React.FC<Partial<PersonProps>>;

export const ease = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });

// Character with its feet at (x, y).
export const Place: React.FC<{ x: number; y: number; s?: number; flip?: boolean; rot?: number; children: React.ReactNode }> = ({ x, y, s = 1, flip, rot = 0, children }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${flip ? -s : s} ${s})`}>{children}</g>
);

// Character with its head centre at (cx, cy) — for close-ups.
export const Head: React.FC<{ cx: number; cy: number; s: number; headY?: number; rot?: number; flip?: boolean; children: React.ReactNode }> = ({ cx, cy, s, headY = HEAD_Y, rot = 0, flip, children }) => (
  <Layer>
    <g transform={`translate(${cx} ${cy}) rotate(${rot}) scale(${flip ? -s : s} ${s}) translate(0 ${headY})`}>{children}</g>
  </Layer>
);

export const Blur: React.FC<{ px?: number; children: React.ReactNode }> = ({ px = 9, children }) => (
  <AbsoluteFill style={{ filter: `blur(${px}px)`, transform: "scale(1.04)" }}>{children}</AbsoluteFill>
);

export const Fade: React.FC<{ dur: number; color?: string; inF?: number; outF?: number }> = ({ dur, color = "#0a1628", inF = 0, outF = 0 }) => {
  const f = useCurrentFrame();
  const o = Math.max(inF ? interpolate(f, [0, inF], [1, 0], { extrapolateRight: "clamp" }) : 0, outF ? interpolate(f, [dur - outF, dur], [0, 1], { extrapolateLeft: "clamp" }) : 0);
  return <AbsoluteFill style={{ background: color, opacity: o }} />;
};

// Slanted name banner: "THE SPRINTER".
export const NameCard: React.FC<{ title: string; sub?: string; color: string; at?: number; side?: "left" | "right" }> = ({ title, sub, color, at = 0, side = "left" }) => {
  const f = useCurrentFrame();
  const t = ease(f, at, at + 9);
  const dx = (1 - t) * (side === "left" ? -900 : 900);
  return (
    <div style={{ position: "absolute", [side]: 90, bottom: 120, transform: `translateX(${dx}px) skewX(-8deg)`, fontFamily: FONT }}>
      <div style={{ background: color, color: "#fff", padding: "14px 36px", fontSize: 92, fontWeight: 900, letterSpacing: 4, border: `6px solid ${INK}`, boxShadow: `10px 10px 0 ${INK}` }}>{title}</div>
      {sub && <div style={{ marginTop: 16, display: "inline-block", background: "#fff", color: INK, padding: "8px 24px", fontSize: 40, fontWeight: 800, border: `5px solid ${INK}` }}>{sub}</div>}
    </div>
  );
};

// Pop-in label anywhere (in-world numbers / captions).
export const Pop: React.FC<{ text: string; x: number; y: number; size?: number; color?: string; bg?: string; at?: number; rot?: number; mono?: boolean }> = ({ text, x, y, size = 80, color = "#fff", bg, at = 0, rot = 0, mono }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [at, at + 5, at + 9], [1.5, 0.94, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const o = interpolate(f, [at, at + 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) rotate(${rot}deg) scale(${s})`, opacity: o, fontFamily: mono ? "DejaVu Sans Mono, monospace" : FONT, fontWeight: 900, fontSize: size, color, whiteSpace: "nowrap",
      ...(bg ? { background: bg, padding: `${size * 0.12}px ${size * 0.35}px`, border: `${Math.max(4, size * 0.06)}px solid ${INK}`, borderRadius: size * 0.12 } : { textShadow: `0 ${size * 0.07}px 0 ${INK}, 0 0 30px rgba(0,0,0,0.25)` }) }}>
      {text}
    </div>
  );
};

// Red rubber stamp.
export const Stamp: React.FC<{ text: string; x: number; y: number; at: number; size?: number; color?: string; rot?: number }> = ({ text, x, y, at, size = 70, color = "#d62839", rot = -12 }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [at, at + 4, at + 7], [2.2, 0.92, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const o = interpolate(f, [at, at + 2], [0, 0.92], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${s})`, opacity: o, color, border: `${size * 0.1}px solid ${color}`, borderRadius: 12, padding: `${size * 0.08}px ${size * 0.3}px`, fontFamily: FONT, fontWeight: 900, fontSize: size, letterSpacing: 4, whiteSpace: "nowrap" }}>
      {text}
    </div>
  );
};

// A swimmer seen from the side, lying in the water, stroking.
export const Swimmer: React.FC<{ who: Who; x: number; y: number; s?: number; dir?: 1 | -1; water?: string; props?: Partial<PersonProps> }> = ({ who: C, x, y, s = 0.5, dir = 1, water = "#3cc0e0", props }) => {
  const f = useCurrentFrame();
  const bob = Math.sin(f / 6 + x) * 3;
  return (
    <g>
      <g transform={`translate(${x} ${y + bob}) scale(${dir * s} ${s}) translate(-170 0) rotate(90)`}>
        <C armPose="swim" kick gogglesOnEyes expression="determined" {...props} />
      </g>
      <rect x={x - 230 * s - 40} y={y + 6} width={460 * s + 80} height={70 * s + 30} fill={water} opacity={0.72} />
      {[0, 1, 2, 3, 4].map((i) => (
        <circle key={i} cx={x + dir * (150 * s - i * 40 * s) + Math.sin(f / 3 + i) * 6} cy={y + 2 - Math.abs(Math.sin(f / 4 + i)) * 14} r={5 + (i % 3) * 3} fill="#fff" opacity={0.8} />
      ))}
    </g>
  );
};

// Top-down race view: lanes left→right. Each racer has a lane and a progress function.
export const RaceTop: React.FC<{ racers: { who: Who; lane: number; at: (f: number) => number; dir?: (f: number) => 1 | -1; props?: Partial<PersonProps> }[]; lanes?: number; wall?: boolean }> = ({ racers, lanes = 6, wall = true }) => {
  const f = useCurrentFrame();
  const top = 120;
  const lh = (H - top - 60) / lanes;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "#2fb3d6" }} />
      <Layer>
        {Array.from({ length: lanes }).map((_, i) => (
          <g key={i}>
            <rect x={0} y={top + i * lh + lh / 2 - 3} width={W} height={6} fill="#1f4e8c" opacity={0.35} />
            {i > 0 && Array.from({ length: 70 }).map((__, k) => <circle key={k} cx={k * 28} cy={top + i * lh + Math.sin(f / 12 + k / 3) * 2} r={7} fill={k % 8 < 2 ? "#e63946" : k % 8 < 4 ? "#fff" : "#1f4e8c"} />)}
          </g>
        ))}
        {Array.from({ length: 8 }).map((_, i) => (
          <path key={`c${i}`} d={`M ${((i * 330 + f * 3) % 2300) - 200} ${top + 40 + i * 110} q 50 -10 100 0 q 50 10 100 0`} stroke="#bff0ff" strokeWidth={4} fill="none" opacity={0.6} />
        ))}
        {wall && <rect x={0} y={0} width={W} height={top} fill="#f3f6f7" />}
        {wall && <rect x={0} y={top - 10} width={W} height={10} fill="#1f4e8c" />}
        {racers.map((r, i) => (
          <Swimmer key={i} who={r.who} x={140 + r.at(f) * (W - 300)} y={top + r.lane * lh + lh / 2 - 6} s={0.6} water="#2fb3d6" dir={r.dir ? r.dir(f) : 1} props={r.props} />
        ))}
      </Layer>
    </AbsoluteFill>
  );
};

// Side-on cut through the pool edge: deck above, water below, camera at water level.
export const PoolEdge: React.FC<{ waterY?: number }> = ({ waterY = 700 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #e4f5fc 0%, #c3e8f6 60%, #b6e1f2 100%)" }} />
      <Layer>
        {Array.from({ length: 7 }).map((_, i) => <rect key={i} x={i * 300 - 60} y={40} width={200} height={300} rx={10} fill="#f8fdff" stroke="#9cc4d6" strokeWidth={6} />)}
        <rect x={0} y={waterY - 40} width={W} height={40} fill="#f3f6f7" />
        <rect x={0} y={waterY - 6} width={W} height={10} fill="#1f4e8c" />
      </Layer>
    </AbsoluteFill>
  );
};

export const WaterFront: React.FC<{ y: number; color?: string; opacity?: number }> = ({ y, color = "#3cc0e0", opacity = 0.85 }) => {
  const f = useCurrentFrame();
  const pts = Array.from({ length: 26 }).map((_, i) => `${i * 80 - 40},${y + Math.sin(f / 8 + i * 0.7) * 8}`).join(" ");
  return (
    <Layer>
      <polygon points={`${pts} ${W + 40},${H + 10} -40,${H + 10}`} fill={color} opacity={opacity} />
      <polyline points={pts} stroke="#e6fbff" strokeWidth={6} fill="none" opacity={0.9} />
    </Layer>
  );
};

// Crowd of generated students (stands / hallway).
const SKINS = ["#f6e0cc", "#e8c3a0", "#c98e66", "#8d5a3b", "#f1d0b5", "#6b4430", "#d9a77c"];
const TOPS = ["#4cc9f0", "#f4a261", "#9b5de5", "#2a9d8f", "#e76f51", "#ffd166", "#06d6a0", "#ef476f", "#118ab2"];
const HAIRS: PersonProps["hairStyle"][] = ["messy", "sidepart", "curly", "buzz", "swoop", "bald", "beanie", "cap"];
export const Crowd: React.FC<{ n: number; y: number; s?: number; x0?: number; x1?: number; seed?: string; expression?: PersonProps["expression"]; talk?: boolean; rows?: number; phones?: number }> = ({ n, y, s = 0.5, x0 = 60, x1 = W - 60, seed = "c", expression = "neutral", talk, rows = 1, phones = 0 }) => (
  <>
    {Array.from({ length: n * rows }).map((_, i) => {
      const row = Math.floor(i / n);
      const k = i % n;
      const r = (t: string) => random(`${seed}${t}${i}`);
      const x = x0 + ((k + 0.5 + (row % 2) * 0.5) / n) * (x1 - x0) + (r("x") - 0.5) * 30;
      const ss = s * (1 - row * 0.12) * (0.92 + r("s") * 0.14);
      const hs = HAIRS[Math.floor(r("h") * HAIRS.length)];
      return (
        <Place key={i} x={x} y={y - row * 120 * s} s={ss}>
          <Person seed={i * 7} skin={SKINS[Math.floor(r("k") * SKINS.length)]} hair={["#2a2230", "#7b3f1d", "#f2c94c", "#140d0b", "#555"][Math.floor(r("hc") * 5)]} hairStyle={hs}
            hairAccent={TOPS[Math.floor(r("a") * TOPS.length)]} top={r("t") > 0.5 ? "hoodie" : "tshirt"} topColor={TOPS[Math.floor(r("tc") * TOPS.length)]} bottom="pants" bottomColor="#3a3f55" shoes="#fff"
            tall={0.92 + r("tl") * 0.16} bulk={0.85 + r("b") * 0.35} expression={expression} talk={talk && r("tk") > 0.4} armPose={r("p") < phones ? "phone" : "down"}
            leftHand={r("p") < phones ? <PhoneSmall /> : undefined} />
        </Place>
      );
    })}
  </>
);

export const PhoneSmall: React.FC = () => (
  <g transform="translate(-6 -14)">
    <rect x={-14} y={-24} width={28} height={48} rx={5} fill="#22252e" stroke={INK} strokeWidth={4} />
    <circle cx={5} cy={-15} r={4} fill="#ff2a3d" />
  </g>
);

// Paper with ruled lines and text rows.
export const Paper: React.FC<{ x: number; y: number; w: number; h: number; title: string; rows: string[]; highlight?: number; rot?: number; titleColor?: string; size?: number; reveal?: number }> = ({ x, y, w, h, title, rows, highlight = -1, rot = 0, titleColor = "#1f4e8c", size = 34, reveal = 999 }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, transform: `rotate(${rot}deg)`, background: "#fffdf6", border: `6px solid ${INK}`, borderRadius: 10, boxShadow: "14px 16px 0 rgba(27,27,37,0.25)", fontFamily: FONT, padding: "26px 36px", boxSizing: "border-box", overflow: "hidden" }}>
    <div style={{ fontSize: size * 1.3, fontWeight: 900, color: titleColor, borderBottom: `5px solid ${titleColor}`, paddingBottom: 10, marginBottom: 10 }}>{title}</div>
    {rows.slice(0, reveal).map((r, i) => (
      <div key={i} style={{ fontSize: size, fontWeight: i === highlight ? 900 : 600, color: i === highlight ? "#fff" : INK, background: i === highlight ? "#d62839" : "transparent", padding: "4px 10px", borderBottom: "2px solid #e2ddd0", fontFamily: "DejaVu Sans Mono, monospace" }}>{r}</div>
    ))}
  </div>
);

// Dark corridor / indoor background.
export const Hallway: React.FC<{ tint?: string; lockers?: string }> = ({ tint = "#dfe7ee", lockers = "#4d7ea8" }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${tint} 0%, #c9d3dc 70%, #aeb9c4 100%)` }} />
    <Layer>
      {Array.from({ length: 14 }).map((_, i) => (
        <g key={i}>
          <rect x={i * 140} y={260} width={130} height={560} fill={lockers} stroke={INK} strokeWidth={5} />
          {[300, 320, 340].map((yy) => <line key={yy} x1={i * 140 + 30} y1={yy} x2={i * 140 + 100} y2={yy} stroke={INK} strokeWidth={3} opacity={0.5} />)}
          <rect x={i * 140 + 100} y={520} width={10} height={40} rx={3} fill="#cfd4da" />
        </g>
      ))}
      <rect x={0} y={820} width={W} height={H - 820} fill="#b8b3a8" />
      {Array.from({ length: 6 }).map((_, i) => <rect key={`l${i}`} x={160 + i * 320} y={40} width={200} height={26} rx={6} fill="#fffbe6" />)}
    </Layer>
  </AbsoluteFill>
);

// Simple towel.
export const Towel: React.FC<{ color?: string }> = ({ color = "#f4a261" }) => (
  <g>
    <path d="M -60 -20 Q 0 -34 60 -20 L 56 22 Q 0 10 -56 22 Z" fill={color} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d="M -50 -8 Q 0 -20 50 -8 M -50 4 Q 0 -8 50 4" stroke="#fff" strokeWidth={4} fill="none" opacity={0.7} />
  </g>
);

export const Bag: React.FC = () => (
  <g transform="translate(0 30)">
    <path d="M -20 -40 Q 0 -70 20 -40" stroke={INK} strokeWidth={6} fill="none" />
    <rect x={-50} y={-40} width={100} height={60} rx={14} fill="#3d5a80" stroke={INK} strokeWidth={5} />
    <line x1={-50} y1={-14} x2={50} y2={-14} stroke={INK} strokeWidth={3} />
  </g>
);
