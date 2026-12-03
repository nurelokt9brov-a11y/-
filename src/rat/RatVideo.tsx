import React from "react";
import { AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, staticFile, delayRender, continueRender } from "remotion";
import * as Shots from "./shots";
import rawWords from "./words.json";

// "The Rat Effect": Hanoi, 1902. 14 shots, ~7-frame cross-dissolves, one-word captions
// timed from Whisper word timestamps (see scripts/words.py).

// Montserrat (OFL) is bundled in public/fonts: the render browser cannot fetch Google Fonts here.
const fontFamily = "MontserratLocal";
if (typeof document !== "undefined") {
  const handle = delayRender("Loading Montserrat");
  const face = new FontFace(fontFamily, `url(${staticFile("fonts/Montserrat-latin.woff2")}) format("woff2")`, { weight: "100 900" });
  face.load().then((f) => {
    document.fonts.add(f);
    continueRender(handle);
  }).catch(() => continueRender(handle));
}

export const FPS = 30;
// shot boundaries in frames (cut points), last = end of picture
export const CUTS = [0, 156, 243, 339, 420, 525, 696, 849, 1017, 1083, 1176, 1263, 1443, 1584, 1731];
export const RAT_DURATION = 1746;
const OVERLAP = 4; // frames each side of a cut -> ~7-frame dissolve

type W = { w: string; s: number; e: number };
const words: W[] = (() => {
  const out: W[] = [];
  for (const w of rawWords as W[]) {
    if (out.length && /^[,.]/.test(w.w)) {
      out[out.length - 1].w += w.w;
      out[out.length - 1].e = w.e;
    } else out.push({ ...w });
  }
  return out;
})();

// thick dark outline from many offset shadows (reliable in the headless renderer) + soft drop shadow
const OUTLINE = [
  ...Array.from({ length: 24 }, (_, i) => {
    const a = (i / 24) * Math.PI * 2;
    return `${(Math.cos(a) * 7).toFixed(1)}px ${(Math.sin(a) * 7).toFixed(1)}px 0 #16121c`;
  }),
  "0 10px 16px rgba(0,0,0,0.5)",
].join(", ");

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const i = words.findIndex((w, k) => t >= w.s && t < (words[k + 1]?.s ?? w.e + 0.4));
  if (i < 0) return null;
  const w = words[i];
  const local = frame - Math.round(w.s * fps);
  const s = spring({ frame: local, fps, config: { damping: 14, stiffness: 260 } });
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

export const RatVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const list = Object.keys(Shots)
    .filter((k) => /^S\d\d$/.test(k))
    .sort();
  const fadeOut = interpolate(frame, [RAT_DURATION - 18, RAT_DURATION], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // white "idea" flash in shot 7 (local frame 30 of a sequence that starts at CUTS[6] - OVERLAP)
  const ideaF = CUTS[6] - OVERLAP + 30;
  const flash = interpolate(frame, [ideaF, ideaF + 2, ideaF + 10], [0, 0.85, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ opacity: fadeOut }}>
        {list.map((name, i) => {
          const C = (Shots as unknown as Record<string, React.FC<{ f: number; dur: number }>>)[name];
          const from = Math.max(0, CUTS[i] - OVERLAP);
          const end = i + 1 < CUTS.length - 1 ? CUTS[i + 1] + OVERLAP : RAT_DURATION;
          const dur = end - from;
          return (
            <Sequence key={name} from={from} durationInFrames={dur} layout="none">
              <ShotLayer C={C} dur={dur} fadeIn={i > 0} />
            </Sequence>
          );
        })}
        <AbsoluteFill style={{ backgroundColor: "#fff", opacity: flash }} />
      </AbsoluteFill>
      <Captions />
    </AbsoluteFill>
  );
};

const ShotLayer: React.FC<{ C: React.FC<{ f: number; dur: number }>; dur: number; fadeIn: boolean }> = ({ C, dur, fadeIn }) => {
  const f = useCurrentFrame();
  const o = fadeIn ? interpolate(f, [0, OVERLAP * 2 - 1], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.quad) }) : 1;
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <C f={f} dur={dur} />
    </AbsoluteFill>
  );
};
