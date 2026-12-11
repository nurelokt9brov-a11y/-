import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, random, Sequence, staticFile, useCurrentFrame, Easing } from "remotion";

// Episode 2 engine: still AI images brought to life (camera moves, weather fx, captions, overlays).
export const FPS = 30;
const W = 1920;
const H = 1080;
const BIG = "Anton, Impact, sans-serif";

export type Fx = "rain" | "stars" | "snow" | "flash" | "shake" | "dust";
export type Move = { s0: number; s1: number; x0?: number; x1?: number; y0?: number; y1?: number };
export type Shot = {
  src: string; // file in public/ep2/shots
  from: number; // seconds (part-local)
  to: number;
  move?: Move;
  fx?: Fx[];
  crop?: number; // extra base zoom (e.g. to hide letterbox bars)
  overlay?: React.ReactNode; // drawn inside the moving layer (1920x1080 coords)
  top?: React.ReactNode; // drawn on top, static
  grade?: string; // css filter
  node?: React.ReactNode; // custom content instead of the image
};
export type Word = { w: string; s: number; e: number };

const ease = Easing.inOut(Easing.cubic);

const Rain: React.FC<{ n?: number; o?: number }> = ({ n = 220, o = 0.45 }) => {
  const f = useCurrentFrame();
  return (
    <svg width={W} height={H} style={{ position: "absolute" }}>
      {Array.from({ length: n }).map((_, i) => {
        const sp = 38 + random(`rs${i}`) * 30;
        const len = 30 + random(`rl${i}`) * 50;
        const x0 = random(`rx${i}`) * (W + 300);
        const y = ((random(`ry${i}`) * (H + 200) + f * sp) % (H + 200)) - 100;
        const x = x0 - (y + 100) * 0.18;
        return <line key={i} x1={x} y1={y} x2={x - len * 0.18} y2={y + len} stroke="#dfefff" strokeWidth={1.6 + random(`rw${i}`) * 1.4} opacity={o * (0.5 + random(`ro${i}`) * 0.5)} />;
      })}
    </svg>
  );
};

const Snow: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={W} height={H} style={{ position: "absolute" }}>
      {Array.from({ length: 160 }).map((_, i) => {
        const sp = 1.5 + random(`ss${i}`) * 3;
        const y = (random(`sy${i}`) * (H + 40) + f * sp) % (H + 40) - 20;
        const x = random(`sx${i}`) * W + Math.sin(f / 20 + i) * 20;
        return <circle key={i} cx={x} cy={y} r={2 + random(`sr${i}`) * 4} fill="#fff" opacity={0.8} />;
      })}
    </svg>
  );
};

const Twinkle: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={W} height={H} style={{ position: "absolute" }}>
      {Array.from({ length: 50 }).map((_, i) => {
        const o = 0.5 + 0.5 * Math.sin(f / (6 + random(`tf${i}`) * 10) + i * 3);
        return <circle key={i} cx={random(`tx${i}`) * W} cy={random(`ty${i}`) * H * 0.45} r={1.5 + random(`tr${i}`) * 2} fill="#fff" opacity={o * 0.9} />;
      })}
    </svg>
  );
};

const ShotView: React.FC<{ shot: Shot; dur: number }> = ({ shot, dur }) => {
  const f = useCurrentFrame();
  const m = shot.move ?? { s0: 1.02, s1: 1.1 };
  const t = ease(Math.min(1, Math.max(0, f / Math.max(1, dur))));
  const s = (m.s0 + (m.s1 - m.s0) * t) * (shot.crop ?? 1);
  const x = (m.x0 ?? 0) + ((m.x1 ?? 0) - (m.x0 ?? 0)) * t;
  const y = (m.y0 ?? 0) + ((m.y1 ?? 0) - (m.y0 ?? 0)) * t;
  const fx = shot.fx ?? [];
  const shake = fx.includes("shake") ? { sx: Math.sin(f * 2.1) * 6, sy: Math.cos(f * 2.7) * 5 } : { sx: 0, sy: 0 };
  const fade = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity: fade, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${x + shake.sx}px, ${y + shake.sy}px) scale(${s})`, transformOrigin: "50% 50%" }}>
        {shot.node ?? <Img src={staticFile(`ep2/shots/${shot.src}`)} style={{ width: W, height: H, objectFit: "cover", filter: shot.grade ?? "saturate(1.1) contrast(1.05)" }} />}
        {shot.overlay}
      </AbsoluteFill>
      {fx.includes("stars") && <Twinkle />}
      {fx.includes("rain") && <Rain />}
      {fx.includes("snow") && <Snow />}
      {fx.includes("flash") && <AbsoluteFill style={{ background: "#fff", opacity: interpolate(f, [0, 3, 12], [0.8, 0.5, 0], { extrapolateRight: "clamp" }) }} />}
      {shot.top}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 60%, rgba(0,0,0,0.45) 100%)" }} />
    </AbsoluteFill>
  );
};

// Captions: 1–3 word chunks, broken at punctuation, current word highlighted.
const chunk = (words: Word[]) => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  for (const w of words) {
    cur.push(w);
    if (cur.length >= 3 || /[.,!?;:]$/.test(w.w)) { out.push(cur); cur = []; }
  }
  if (cur.length) out.push(cur);
  return out;
};

export const Captions: React.FC<{ words: Word[]; offset?: number }> = ({ words, offset = 0 }) => {
  const f = useCurrentFrame();
  const t = f / FPS - offset;
  const chunks = chunk(words);
  const c = chunks.find((ch, i) => t >= ch[0].s - 0.05 && t < (chunks[i + 1]?.[0].s ?? ch[ch.length - 1].e + 0.4));
  if (!c) return null;
  const pop = interpolate(t - c[0].s, [0, 0.12], [0.85, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 110 }}>
      <div style={{ display: "flex", gap: 22, transform: `scale(${pop})` }}>
        {c.map((w, i) => {
          const on = t >= w.s - 0.03;
          return (
            <span key={i} style={{
              fontFamily: BIG, fontSize: 92, letterSpacing: 2, textTransform: "uppercase",
              color: on ? "#ffe02e" : "#ffffff", WebkitTextStroke: "14px #0b0d14", paintOrder: "stroke fill",
              filter: "drop-shadow(0 8px 0 rgba(0,0,0,0.6))",
            }}>{w.w.replace(/[",]/g, "")}</span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const BigText: React.FC<{ text: string; at: number; color?: string; size?: number; y?: number; rot?: number; dur?: number }> = ({ text, at, color = "#ffe02e", size = 200, y = 0, rot = -4, dur = 2.6 }) => {
  const f = useCurrentFrame();
  const local = f - at * FPS;
  if (local < 0 || local > dur * FPS) return null;
  const out = interpolate(local, [dur * FPS - 6, dur * FPS], [1, 0], { extrapolateLeft: "clamp" });
  const s = interpolate(local, [0, 6, 10], [1.6, 0.95, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", transform: `translateY(${y}px)`, opacity: out }}>
      <div style={{ fontFamily: BIG, fontSize: size, color, letterSpacing: 4, transform: `scale(${s}) rotate(${rot}deg)`, WebkitTextStroke: "18px #0b0d14", paintOrder: "stroke fill", filter: "drop-shadow(0 12px 0 rgba(0,0,0,0.6))" }}>{text}</div>
    </AbsoluteFill>
  );
};

export const PartPlayer: React.FC<{ part: number; shots: Shot[]; words: Word[]; dur: number; ambience?: { file: string; vol: number; from?: number; to?: number }[]; extra?: React.ReactNode; lead?: number }> = ({ part, shots, words, dur, ambience = [], extra, lead = 0.3 }) => (
  <AbsoluteFill style={{ background: "#000" }}>
    {shots.map((s, i) => {
      const from = Math.round((s.from + (i === 0 ? 0 : lead)) * FPS);
      const to = Math.round((s.to + lead) * FPS);
      return (
        <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from + 8)}>
          <ShotView shot={s} dur={to - from} />
        </Sequence>
      );
    })}
    {extra}
    <Captions words={words} offset={lead} />
    <Sequence from={Math.round(lead * FPS)}><Audio src={staticFile(`ep2/part${part}.mp3`)} /></Sequence>
    {ambience.map((a, i) => (
      <Sequence key={i} from={Math.round((a.from ?? 0) * FPS)} durationInFrames={Math.round(((a.to ?? dur + 1) - (a.from ?? 0)) * FPS)}>
        <Audio src={staticFile(`ep2/sfx/${a.file}`)} volume={a.vol} loop />
      </Sequence>
    ))}
  </AbsoluteFill>
);
