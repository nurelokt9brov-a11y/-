import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, staticFile, delayRender, continueRender } from "remotion";

// Generic short: shots laid on cut points with ~7-frame cross-dissolves, one-word pop captions
// from Whisper word timestamps, optional white flashes, fade-out at the end.

export type ShotFC = React.FC<{ f: number; dur: number }>;
export type Word = { w: string; s: number; e: number };

const fontFamily = "MontserratLocal";
if (typeof document !== "undefined") {
  const handle = delayRender("Loading Montserrat");
  const face = new FontFace(fontFamily, `url(${staticFile("fonts/Montserrat-latin.woff2")}) format("woff2")`, { weight: "100 900" });
  face
    .load()
    .then((f) => {
      document.fonts.add(f);
      continueRender(handle);
    })
    .catch(() => continueRender(handle));
}

const OVERLAP = 4;

const OUTLINE = [
  ...Array.from({ length: 24 }, (_, i) => {
    const a = (i / 24) * Math.PI * 2;
    return `${(Math.cos(a) * 7).toFixed(1)}px ${(Math.sin(a) * 7).toFixed(1)}px 0 #16121c`;
  }),
  "0 10px 16px rgba(0,0,0,0.5)",
].join(", ");

export const mergeWords = (raw: Word[]) => {
  const out: Word[] = [];
  for (const w of raw) {
    if (out.length && /^[,.\-]/.test(w.w)) {
      out[out.length - 1].w += w.w;
      out[out.length - 1].e = w.e;
    } else out.push({ ...w });
  }
  return out;
};

const Captions: React.FC<{ words: Word[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const i = words.findIndex((w, k) => t >= w.s && t < Math.min(words[k + 1]?.s ?? Infinity, w.e + 0.6));
  if (i < 0) return null;
  const w = words[i];
  const s = spring({ frame: frame - Math.round(w.s * fps), fps, config: { damping: 14, stiffness: 260 } });
  return (
    <div
      style={{
        position: "absolute",
        top: "67%",
        width: "100%",
        textAlign: "center",
        fontFamily,
        fontWeight: 900,
        fontSize: 92,
        color: "#fff",
        letterSpacing: 1,
        textShadow: OUTLINE,
        transform: `scale(${0.82 + 0.18 * s})`,
      }}
    >
      {w.w}
    </div>
  );
};

const ShotLayer: React.FC<{ C: ShotFC; dur: number; fadeIn: boolean }> = ({ C, dur, fadeIn }) => {
  const f = useCurrentFrame();
  const o = fadeIn ? interpolate(f, [0, OVERLAP * 2 - 1], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) }) : 1;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <C f={f} dur={dur} />
    </AbsoluteFill>
  );
};

export const Short: React.FC<{ shots: ShotFC[]; cuts: number[]; duration: number; words: Word[]; flashes?: number[] }> = ({ shots, cuts, duration, words, flashes = [] }) => {
  const frame = useCurrentFrame();
  const fadeOut = interpolate(frame, [duration - 18, duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const flash = Math.max(0, ...flashes.map((x) => interpolate(frame, [x, x + 2, x + 10], [0, 0.85, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        {shots.map((C, i) => {
          const from = Math.max(0, cuts[i] - OVERLAP);
          const end = i + 1 < shots.length ? cuts[i + 1] + OVERLAP : duration;
          const dur = end - from;
          return (
            <Sequence key={i} from={from} durationInFrames={dur} layout="none">
              <ShotLayer C={C} dur={dur} fadeIn={i > 0} />
            </Sequence>
          );
        })}
        <AbsoluteFill style={{ backgroundColor: "#fff", opacity: flash }} />
      </AbsoluteFill>
      <Captions words={words} />
    </AbsoluteFill>
  );
};
