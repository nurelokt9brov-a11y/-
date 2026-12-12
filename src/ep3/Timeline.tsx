import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Captions, Word } from "../ep2/Engine";
import linesData from "./lines.json";

// Narration split by character lines. All times in seconds.
export type Ins = { at: number; line: string };
export const LINES = linesData as Record<string, { dur: number; env: number[] }>;
export const LINE_TEXT: Record<string, string> = {
  "dax/move": "Move, Sloth!", "dax/race": "Hey, Sloth! Race you to the bus! Oh wait, I'd die of old age.", "dax/wires": "It's wires! It's a prank! He can't even carry his own tray!",
  "dax/arm": "Arm wrestle. Right now. Prove it, Sloth.", "dax/race2": "Okay. Race you to the bus, Sloth.",
  "grandpa/bones": "Bones are lazy. They only grow when life is heavy. So... we make life heavy.", "grandpa/birthday": "Happy birthday. Now promise me. Never show anyone.",
  "grandpa/take": "You want it? Take it.", "grandpa/promised": "You promised... never show anyone.",
  "mira/marathon": "You always look like you ran a marathon. What do you even do all night?", "mira/slow": "That's you. Slow. But you never let go.",
  "mira/letwin": "You let him win.", "mira/garden": "There are men in your garden. Like... five of them.", "mira/night": "So. What do you do all night now?", "mira/lucky": "Lucky. Teach me.",
  "hero/sleep": "I sleep. Heavily.", "hero/gotyou": "I got you.", "hero/watching": "Nobody's watching.", "hero/okay": "Okay.", "hero/normal": "Sleep. Like a normal person.",
};
const WHO: Record<string, [string, string]> = { dax: ["DAX", "#ff4d5a"], grandpa: ["GRANDPA", "#ffb35c"], mira: ["MIRA", "#5fe0a0"], hero: ["YOU", "#7fc8ff"] };

export const makeTL = (narrDur: number, ins: Ins[], pad = 0.2) => {
  const segs: { a0: number; a1: number; t0: number }[] = [];
  const lines: { key: string; t0: number; dur: number }[] = [];
  let off = 0, prev = 0;
  for (const x of [...ins].sort((p, q) => p.at - q.at)) {
    segs.push({ a0: prev, a1: x.at, t0: prev + off });
    const d = LINES[x.line].dur;
    lines.push({ key: x.line, t0: x.at + off + pad, dur: d });
    off += d + pad * 2; prev = x.at;
  }
  segs.push({ a0: prev, a1: narrDur, t0: prev + off });
  const A = (a: number) => { for (let i = segs.length - 1; i >= 0; i--) if (a >= segs[i].a0) return a - segs[i].a0 + segs[i].t0; return a; };
  const total = narrDur + off;
  const mouth = (key: string, t: number) => {
    const l = lines.find((q) => q.key === key); if (!l) return 0;
    const i = Math.floor((t - l.t0) * 30); const env = LINES[key].env;
    if (i < 0 || i >= env.length) return 0;
    return env[i] > 0.12 ? 1.5 + env[i] * 0.7 : 0;
  };
  const lineAt = (t: number) => lines.find((q) => t >= q.t0 - 0.1 && t < q.t0 + q.dur + 0.2);
  return { segs, lines, A, total, mouth, lineAt };
};
export type TL = ReturnType<typeof makeTL>;

const LineCaption: React.FC<{ tl: TL; lead: number }> = ({ tl, lead }) => {
  const f = useCurrentFrame(); const t = f / 30 - lead;
  const l = tl.lineAt(t); if (!l) return null;
  const [name, col] = WHO[l.key.split("/")[0]];
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 95 }}>
      <div style={{ maxWidth: 1500, textAlign: "center", fontFamily: "Anton, Impact, sans-serif", fontSize: 70, lineHeight: 1.1, color: "#fff", WebkitTextStroke: "12px #0b0d14", paintOrder: "stroke fill", filter: "drop-shadow(0 6px 0 rgba(0,0,0,0.6))" }}>
        <span style={{ color: col }}>{name}: </span>{LINE_TEXT[l.key]}
      </div>
    </AbsoluteFill>
  );
};

export const TLAudio: React.FC<{ tl: TL; file: string; words: Word[]; lead: number }> = ({ tl, file, words, lead }) => (
  <>
    {tl.segs.map((s, i) => (
      <React.Fragment key={i}>
        <Sequence from={Math.round((lead + s.t0) * 30)} durationInFrames={Math.max(1, Math.round((s.a1 - s.a0) * 30))}><Audio src={staticFile(file)} startFrom={Math.round(s.a0 * 30)} /></Sequence>
        <Captions words={words.filter((w) => w.s >= s.a0 && w.s < s.a1)} offset={lead + s.t0 - s.a0} />
      </React.Fragment>
    ))}
    {tl.lines.map((l, i) => <Sequence key={"l" + i} from={Math.round((lead + l.t0) * 30)}><Audio src={staticFile(`ep3/${l.key}.mp3`)} volume={1.1} /></Sequence>)}
    <LineCaption tl={tl} lead={lead} />
  </>
);
