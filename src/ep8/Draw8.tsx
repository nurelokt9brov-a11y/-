// Ep8 "What If Lustig Sold the Statue of Liberty?" — 1080p 60 fps.
// Realistic 3D plates behind (remark 45), big drawn characters that always act (44) and change faces every ~1 s (46),
// a new angle every ≤1.4 s with plain cuts inside a scene and an effect + quiet whoosh only when the place changes (41, 47, 49).
import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, interpolate, Easing, delayRender, continueRender } from "remotion";
import WJ from "../../public/ep8/words.json";
import { Char, LUSTIG, POLICE, BOSS, Look, Emo, Arms, SuitcaseProp, CashProp, PaperProp, INK } from "../ep7/Draw2D";

export const FPS8 = 60;
const WORDS: { w: string; s: number; e: number }[] = (WJ as any).words;
export const EP8_SECONDS = Math.ceil(((WJ as any).dur + 0.9) * 10) / 10;
export const EP8_FRAMES = Math.round(EP8_SECONDS * FPS8);
const W = (i: number) => (i <= 0 ? 0 : WORDS[Math.min(i, WORDS.length - 1)].s - 0.04);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic), back = Easing.out(Easing.back(2));
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });

const BANKER: Look = { coat: "#3f5f8f", shade: "#34507a", deco: "btns", trim: "#e8c56a", hat: "bowler", hatCol: "#26262c", w: 1.12 };
const RICH: Look[] = [
  { coat: "#3f8a4f", shade: "#337540", deco: "tie", tie: "#f2b630", hat: "top", hatCol: "#222" },
  { coat: "#8a3a3a", shade: "#743030", deco: "btns", trim: "#e8e1d0", hat: "hair", hatCol: "#5a3420", stache: true },
  { coat: "#6a4a8a", shade: "#5a3e76", deco: "tie", tie: "#e8e1d0", hat: "bowler", hatCol: "#2a1d16" },
  { coat: "#a8743a", shade: "#8e6230", deco: "tie", tie: "#2f56c4", hat: "top", hatCol: "#3a2618", w: 1.1 },
];

// emotion schedule: [wordIndex, emo][] → emo at time t (changes about every second, remark 46)
const emoAt = (t: number, k: [number, Emo][]) => { let e = k[0][1]; for (const [i, em] of k) if (t >= W(i)) e = em; return e; };
const blinkAt = (f: number, seed: number) => ((f + seed * 37) % 131) < 6;
const pop = (t: number, a: number) => ip(t, [a, a + 0.18], [0, 1], back);

// ---------------- small drawn effects ----------------
const Sweat: React.FC<{ x: number; y: number; s: number; t: number }> = ({ x, y, s, t }) => <g>{[0, 1, 2].map((i) => { const k = ((t * 1.3 + i / 3) % 1); return <path key={i} transform={`translate(${x + (i - 1) * 70 * s},${y + k * 160 * s}) scale(${s})`} d="M0 -26 C10 -8 16 2 16 10 C16 20 8 26 0 26 C-8 26 -16 20 -16 10 C-16 2 -10 -8 0 -26 Z" fill="#7cc8f0" stroke={INK} strokeWidth={5} opacity={1 - k * 0.6} />; })}</g>;
const Bulb: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => <g transform={`translate(${x},${y}) scale(${k})`} stroke={INK} strokeWidth={7}>{Array.from({ length: 8 }, (_, i) => { const a = i * Math.PI / 4; return <path key={i} d={`M${Math.cos(a) * 95} ${Math.sin(a) * 95} L${Math.cos(a) * 130} ${Math.sin(a) * 130}`} stroke="#ffd34a" strokeWidth={12} />; })}<circle r={70} fill="#ffe27a" /><rect x={-30} y={62} width={60} height={38} rx={8} fill="#9a9aa6" /></g>;
const Puff: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => k <= 0 || k >= 1 ? null : <g opacity={1 - k}>{Array.from({ length: 9 }, (_, i) => { const a = i * 0.7; const r = 60 + k * 260; return <circle key={i} cx={x + Math.cos(a) * r} cy={y + Math.sin(a) * r * 0.8} r={80 * (1 - k * 0.4)} fill="#e8e2d6" stroke={INK} strokeWidth={6} />; })}</g>;
const Pockets: React.FC<{ x: number; y: number; s: number; k: number }> = ({ x, y, s, k }) => k <= 0 ? null : <g>{[140, 282].map((px, i) => <path key={i} transform={`translate(${x + (px - 211) * s * (i ? 1.12 : 1.12)},${y + (470 - 866) * s}) scale(${s * k})`} d="M-26 0 L26 0 L20 60 C10 74 -10 74 -20 60 Z" fill="#f2ece0" stroke={INK} strokeWidth={6} />)}</g>;
const Bills: React.FC<{ t: number; a: number }> = ({ t, a }) => t < a ? null : <g>{Array.from({ length: 14 }, (_, i) => { const k = t - a; const x = 540 + Math.sin(i * 2.3) * 480; const y = -100 + k * (380 + (i % 4) * 90) + (i % 5) * -60; return <g key={i} transform={`translate(${x},${y}) rotate(${Math.sin(k * 3 + i) * 40})`}><rect x={-60} y={-26} width={120} height={52} rx={5} fill="#7cc566" stroke={INK} strokeWidth={5} /><circle r={14} fill="#f2e6c0" stroke={INK} strokeWidth={3} /></g>; })}</g>;
const Title: React.FC<{ text: string; k: number; y?: number; size?: number; color?: string }> = ({ text, k, y = 640, size = 150, color = "#ffe9b0" }) => k <= 0 ? null : <text x={540} y={y} fontSize={size} fontFamily="CapFont" textAnchor="middle" fill={color} stroke={INK} strokeWidth={18} paintOrder="stroke" transform={`translate(540,${y}) scale(${k}) translate(-540,${-y})`}>{text}</text>;
const Doc: React.FC<{ t: number }> = ({ t }) => { const st = ip(t, [W(51), W(51) + 0.12], [2.4, 1], eo); const so = ip(t, [W(51), W(51) + 0.05], [0, 1]);
  return <g transform="translate(540,880) scale(0.8) rotate(-4)">
    <rect x={-380} y={-520} width={760} height={1040} rx={10} fill="#f6efdc" stroke={INK} strokeWidth={10} />
    <text y={-420} fontSize={46} fontFamily="Georgia, serif" fontWeight={900} textAnchor="middle" fill={INK}>UNITED STATES</text>
    <text y={-368} fontSize={34} fontFamily="Georgia, serif" textAnchor="middle" fill={INK}>DEPARTMENT OF PUBLIC PROPERTY</text>
    <rect x={-300} y={-340} width={600} height={6} fill={INK} />
    <text y={-200} fontSize={72} fontFamily="Georgia, serif" fontWeight={900} textAnchor="middle" fill="#7a1a1a" opacity={ip(t, [W(46), W(46) + 0.15], [0, 1])}>STATUE OF LIBERTY</text>
    <text y={-90} fontSize={110} fontFamily="Georgia, serif" fontWeight={900} textAnchor="middle" fill={INK} opacity={ip(t, [W(47), W(47) + 0.15], [0, 1])}>FOR SALE</text>
    <text y={20} fontSize={40} fontFamily="Georgia, serif" fontStyle="italic" textAnchor="middle" fill={INK} opacity={ip(t, [W(49), W(49) + 0.15], [0, 1])}>too expensive to repair</text>
    {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={-300} y={90 + i * 46} width={600 - (i % 2) * 140} height={12} fill="#8a8070" />)}
    <g opacity={so} transform={`translate(160,380) rotate(-14) scale(${st})`}><rect x={-200} y={-70} width={400} height={140} rx={16} fill="none" stroke="#c0262c" strokeWidth={16} /><text y={30} fontSize={86} fontFamily="CapFont" textAnchor="middle" fill="#c0262c">OFFICIAL</text></g>
  </g>; };

// ---------------- shots ----------------
type Ctx = { t: number; f: number; a: number; b: number };
type Shot = { w: number; plate: number; fx: [number, number]; draw: (c: Ctx) => React.ReactNode; title?: (t: number) => React.ReactNode; tone?: string };
const L = LUSTIG;
const SHOTS: Shot[] = [
  { w: 0, plate: 0, fx: [540, 760], draw: ({ t, f }) => <Char lk={L} vol emo={emoAt(t, [[0, "smug"], [5, "laugh"]])} arms="hold" armsB="up" am={ip(t, [W(5), W(5) + 0.3], [0, 0.35])} x={560} y={2230} s={1.75} lean={Math.sin(t * 2.4) * 3} blink={blinkAt(f, 1)} prop={<g transform="translate(40,-40) scale(1.6)"><PaperProp text="SOLD" /></g>} /> },
  { w: 9, plate: 1, fx: [600, 700], draw: ({ t, f }) => <Char lk={L} vol emo={emoAt(t, [[9, "greedy"], [13, "happy"]])} arms="point" x={800} y={2350} s={1.45} lean={-6} blink={blinkAt(f, 2)} flip /> },
  { w: 16, plate: 0, fx: [540, 900], draw: ({ t, f }) => <Char lk={L} vol emo="smug" arms="down" x={ip(t, [W(16), W(18)], [760, 640], Easing.linear)} y={1720} s={0.62} walk={t * 7} blink={blinkAt(f, 3)} prop={<g transform="translate(0,-10) scale(1.2)"><SuitcaseProp /></g>} />, title: (t) => <Title text="NEW YORK, 1926" k={pop(t, W(16))} y={560} size={110} /> },
  { w: 18, plate: 0, fx: [620, 760], draw: ({ t, f }) => { const shrug = ip(t, [W(27), W(27) + 0.25], [0, 1], back); const x = 660, y = 2200, s = 1.7;
      return <><Char lk={L} vol emo={emoAt(t, [[18, "happy"], [22, "smug"], [27, "nervous"]])} arms={shrug > 0.01 ? "hip" : "down"} armsB="up" am={shrug * 0.55} x={x} y={y} s={s} walk={shrug > 0.01 ? undefined : t * 7} lean={Math.sin(t * 2) * 2} blink={blinkAt(f, 4)} prop={shrug > 0.01 ? undefined : <g transform="translate(0,-10) scale(1.2)"><SuitcaseProp /></g>} /><Pockets x={x} y={y} s={s} k={shrug} /></>; } },
  { w: 29, plate: 0, fx: [540, 900], draw: ({ t, f }) => <Char lk={L} vol emo={emoAt(t, [[29, "happy"], [30, "laugh"]])} arms="hip" x={540} y={3150} s={3.1} lean={Math.sin(t * 9) * 2} blink={blinkAt(f, 5)} /> },
  { w: 31, plate: 1, fx: [540, 900], draw: ({ t, f }) => { const idea = pop(t, W(38)); return <><Char lk={L} vol emo={emoAt(t, [[31, "shock"], [35, "happy"], [38, "greedy"]])} arms={idea > 0 ? "fists" : "down"} x={690} y={2380} s={1.6} flip lean={ip(t, [W(31), W(33)], [0, -9])} blink={blinkAt(f, 6)} /><Bulb x={690} y={640} k={idea * 0.95} /></>; } },
  { w: 41, plate: 2, fx: [520, 900], tone: "#ffcf90", draw: ({ t, f }) => <Char lk={L} vol emo={emoAt(t, [[41, "greedy"], [43, "smug"], [45, "laugh"]])} arms="hold" armsB="fists" am={0.5 + Math.sin(t * 14) * 0.5} x={540} y={2240} s={1.55} lean={Math.sin(t * 14) * 4} blink={blinkAt(f, 7)} /> },
  { w: 46, plate: 3, fx: [540, 900], tone: "#ffcf90", draw: ({ t }) => <Doc t={t} /> },
  { w: 53, plate: 4, fx: [540, 1000], tone: "#ffcf90", draw: ({ t, f }) => <>{RICH.map((lk, i) => { const k = pop(t, W(55) + i * 0.16); const x = [150, 380, 700, 930][i]; return k <= 0 ? null : <g key={i} transform={`translate(${x},1640) scale(${k}) translate(${-x},-1640)`}><Char lk={lk} vol emo={emoAt(t, [[53, i % 2 ? "greedy" : "happy"], [60, "shock"]])} arms={i % 2 ? "clasp" : "hip"} x={x} y={1640} s={0.66} flip={i >= 2} blink={blinkAt(f, 10 + i)} lean={Math.sin(t * 3 + i) * 3} /></g>; })}
      {pop(t, W(55) + 0.65) > 0 && <g transform={`translate(540,1660) scale(${pop(t, W(55) + 0.65)}) translate(-540,-1660)`}><Char lk={BANKER} vol emo={emoAt(t, [[53, "nervous"], [60, "shock"]])} arms="clasp" x={540} y={1660} s={0.7} blink={blinkAt(f, 15)} /></g>}
      <Char lk={L} vol emo={emoAt(t, [[53, "smug"], [60, "greedy"]])} arms={t >= W(60) ? "shh" : "hip"} x={540} y={2460} s={1.15} blink={blinkAt(f, 16)} /></> },
  { w: 62, plate: 5, fx: [540, 760], tone: "#ffcf90", draw: ({ t, f }) => { const wipe = t >= W(68); return <><Char lk={BANKER} vol emo={emoAt(t, [[62, "nervous"], [66, "shock"], [68, "nervous"]])} arms={wipe ? "face" : "clasp"} x={540} y={2280} s={1.8} lean={Math.sin(t * 22) * 2.2} blink={blinkAt(f, 17)} /><Sweat x={540} y={720} s={1.3} t={t} /></>; } },
  { w: 71, plate: 5, fx: [560, 800], tone: "#ffcf90", draw: ({ t, f }) => { const lean = ip(t, [W(72), W(73)], [0, 14]); const talk = t > W(76) && t < W(83) ? Math.abs(Math.sin(t * 16)) : 0;
      return <><Char lk={BANKER} vol emo={emoAt(t, [[71, "nervous"], [79, "shock"], [82, "nervous"]])} arms="clasp" x={800} y={2150} s={1.3} flip blink={blinkAt(f, 18)} lean={Math.sin(t * 20) * 1.5} /><Sweat x={800} y={1020} s={0.9} t={t} />
        <Char lk={L} vol emo={emoAt(t, [[71, "smug"], [76, "greedy"], [80, "smug"]])} arms={t >= W(80) ? "shh" : "hip"} x={330} y={2230} s={1.45} lean={lean} talk={talk} blink={blinkAt(f, 19)} /></>; } },
  { w: 83, plate: 4, fx: [540, 1100], tone: "#ffcf90", draw: ({ t, f }) => { const give = ip(t, [W(85), W(86)], [0, 1]); return <><Char lk={BANKER} vol emo={emoAt(t, [[83, "nervous"], [86, "happy"]])} arms="down" armsB="give" am={give} x={310} y={2150} s={1.3} blink={blinkAt(f, 20)} propL={give > 0.5 ? <g transform="scale(1.4)"><CashProp /></g> : undefined} />
      <Char lk={L} vol emo={emoAt(t, [[83, "smug"], [86, "greedy"], [88, "laugh"]])} arms="hip" armsB="up" am={t >= W(88) ? 0.5 : 0} x={820} y={2200} s={1.35} flip blink={blinkAt(f, 21)} lean={Math.sin(t * 5) * 3} /><Bills t={t} a={W(88)} /></>; }, title: (t) => <Title text="$50,000" k={pop(t, W(86))} y={520} size={170} color="#a8f08a" /> },
  { w: 89, plate: 5, fx: [540, 760], tone: "#ffcf90", draw: ({ t, f }) => { const v = W(94); const gone = ip(t, [v, v + 0.15], [1, 0]); return <>{gone > 0 && <g transform={`translate(540,1300) scale(${gone},${1 + (1 - gone) * 0.4}) translate(-540,-1300)`}><Char lk={L} vol emo={emoAt(t, [[89, "smug"], [92, "happy"]])} arms="wave" x={540} y={2250} s={1.7} blink={blinkAt(f, 22)} /></g>}<Puff x={540} y={1100} k={ip(t, [v, v + 0.7], [0, 1], Easing.linear)} /></>; } },
  { w: 95, plate: 6, fx: [540, 900], draw: ({ t, f }) => <Char lk={BANKER} vol emo={emoAt(t, [[95, "happy"], [99, "laugh"], [103, "happy"]])} arms="wave" armsB="up" am={Math.max(0, Math.sin(t * 6)) * 0.4} x={ip(t, [W(95), W(101)], [380, 520])} y={2140} s={1.45} walk={t < W(101) ? t * 7 : undefined} blink={blinkAt(f, 23)} />, title: (t) => <Title text="NEXT MORNING" k={pop(t, W(96))} y={540} size={110} /> },
  { w: 103, plate: 7, fx: [540, 700], draw: ({ t, f }) => <Char lk={BANKER} vol emo="laugh" arms="point" x={850} y={2350} s={1.3} flip blink={blinkAt(f, 24)} /> },
  { w: 105, plate: 6, fx: [540, 900], draw: ({ t, f }) => { const what = t >= W(109); return <>
      <Char lk={BANKER} vol emo={emoAt(t, [[105, "happy"], [108, "shock"], [110, "sad"]])} arms={what ? "face" : "clasp"} x={300} y={2200} s={1.3} blink={blinkAt(f, 25)} />
      <Char lk={POLICE} vol emo={emoAt(t, [[105, "smug"], [109, "angry"], [110, "shock"]])} arms={what ? "up" : "hip"} x={ip(t, [W(105), W(108)], [1250, 800])} y={2250} s={1.45} flip walk={t < W(108) ? t * 7 : undefined} blink={blinkAt(f, 26)} lean={what ? Math.sin(t * 30) * 3 : 0} /></>; }, title: (t) => <Title text="WHAT?!" k={pop(t, W(111))} y={560} size={190} color="#ffffff" /> },
  { w: 112, plate: 8, fx: [540, 1000], tone: "#90a8ff", draw: ({ t, f }) => <Char lk={L} vol emo={emoAt(t, [[112, "smug"], [115, "happy"]])} arms="hip" x={540} y={ip(t, [W(112), W(118)], [1700, 2050])} s={ip(t, [W(112), W(118)], [0.8, 1.2])} walk={t * 6} blink={blinkAt(f, 27)} prop={<g transform="scale(1.2)"><SuitcaseProp /></g>} />, title: (t) => <Title text="CHICAGO" k={pop(t, W(117))} y={520} size={150} color="#9ae6ff" /> },
  { w: 118, plate: 9, fx: [540, 1000], tone: "#90a8ff", draw: ({ t, f }) => { const shake = Math.sin(t * 18) * 12; return <>
      <Char lk={L} vol emo={emoAt(t, [[118, "happy"], [121, "smug"], [123, "nervous"]])} arms="give" x={320} y={2150 + shake * 0.3} s={1.3} blink={blinkAt(f, 28)} />
      <Char lk={BOSS} vol emo={emoAt(t, [[118, "smug"], [122, "happy"], [124, "angry"]])} arms="give" x={320 + 438 * 1.3} y={2150 - shake * 0.3} s={1.3} flip blink={blinkAt(f, 29)} /></>; } },
  { w: 127, plate: 9, fx: [540, 760], tone: "#7090ff", draw: ({ t, f }) => <><Char lk={BOSS} vol emo={emoAt(t, [[127, "smug"], [130, "angry"], [134, "smug"]])} arms="fists" x={600} y={2400} s={2.0} lean={Math.sin(t * 2) * 2} blink={blinkAt(f, 30)} />{t >= W(133) && <Sweat x={240} y={1000} s={0.9} t={t} />}</>, title: (t) => <><Title text="PART 2" k={pop(t, W(137))} y={470} size={170} /><Title text="FOLLOW" k={pop(t, W(139))} y={640} size={110} color="#ff6a5a" /></> },
];

const PLATE_W = 1350, PLATE_H = 2400; // plates rendered at scale 1.25
type Cut = { s: Shot; si: number; a: number; b: number; j: number; fx: "none" | "zoom" | "whip" | "flash"; whoosh: boolean };
const CUTS: Cut[] = (() => { const o: Cut[] = []; const FX: Cut["fx"][] = ["zoom", "whip", "flash", "zoom"];
  SHOTS.forEach((s, i) => { const a = W(s.w), b = i + 1 < SHOTS.length ? W(SHOTS[i + 1].w) : EP8_SECONDS; const k = Math.max(1, Math.ceil((b - a) / 1.4));
    const moved = i > 0 && Math.floor(SHOTS[i - 1].plate / 2) !== Math.floor(s.plate / 2); // a new place (plates come in pairs per location)
    for (let j = 0; j < k; j++) o.push({ s, si: i, a: a + (b - a) * j / k, b: a + (b - a) * (j + 1) / k, j, fx: moved && j === 0 ? FX[i % FX.length] : "none", whoosh: j === 0 && moved }); });
  return o; })();
// framing per cut inside a shot: wide → closer on the face → other side, the camera always drifting up or down (remark 41)
const FRAMES: [number, number, number, number][] = [[1.0, 0, 30, -20], [1.16, 0, -40, 30], [1.08, 50, 20, -30], [1.22, -30, -20, 20]];

const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const ff = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); ff.load().then((x) => { (document as any).fonts.add(x); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1330 }}><div style={{ fontFamily: "CapFont", fontSize: 92, color: "#fff", WebkitTextStroke: "11px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 10px rgba(0,0,0,0.5)", transform: `scale(${k})` }}>{c.w.replace(/[.,…?!]+$/, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep8Drawn: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS8;
  const cut = CUTS.find((c) => t >= c.a && t < c.b) ?? CUTS[CUTS.length - 1];
  const s = cut.s; const lt = t - cut.a; const u = ip(t, [cut.a, cut.b], [0, 1], Easing.linear);
  const [z0, dx, dy0, dy1] = FRAMES[(cut.j + cut.si) % FRAMES.length];
  let z = z0 * (1 + (cut.si === 0 ? 0.14 : 0.06) * u), ox = dx, oy = dy0 + (dy1 - dy0) * io(u), blur = 0, flash = 0;
  if (cut.fx === "zoom") z *= 1 + 0.18 * ip(lt, [0, 0.22], [1, 0], eo);
  if (cut.fx === "whip") { const k = ip(lt, [0, 0.2], [1, 0], eo); ox += (cut.si % 2 ? 1 : -1) * 260 * k; blur = 30 * k; }
  if (cut.fx === "flash") flash = ip(lt, [0, 0.14], [0.45, 0]);
  const [fx, fy] = s.fx;
  const cam = `translate(${ox}px,${oy}px) translate(${fx}px,${fy}px) scale(${z}) translate(${-fx}px,${-fy}px)`;
  const ctx: Ctx = { t, f, a: cut.a, b: cut.b };
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: cam, filter: blur > 0.5 ? `blur(${blur * 0.4}px)` : undefined }}>
        <Img src={staticFile(`ep8/plates/p${s.plate}.png`)} style={{ position: "absolute", left: (1080 - PLATE_W * 0.95) / 2, top: (1920 - PLATE_H * 0.95) / 2, width: PLATE_W * 0.95, height: PLATE_H * 0.95 }} />
        <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", filter: `drop-shadow(10px 6px 16px rgba(20,10,10,0.4))` }}>
          {s.draw(ctx)}
        </svg>
        {s.tone && <AbsoluteFill style={{ background: s.tone, mixBlendMode: "multiply", opacity: 0.18 }} />}
      </AbsoluteFill>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute" }}>{s.title?.(t)}</svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.35) 100%)" }} />
      <AbsoluteFill style={{ background: "#fff3d6", opacity: flash }} />
      <Caption t={t} />
      <Audio src={staticFile("ep8/voice.wav")} />
      <Audio src={staticFile("ep8/bed.wav")} volume={0.9} />
      {CUTS.filter((c) => c.whoosh).map((c, i) => <Sequence key={i} from={Math.max(0, Math.round(c.a * FPS8) - 6)} durationInFrames={40}><Audio src={staticFile("ep8/sfx_whoosh.wav")} volume={0.14} /></Sequence>)}
    </AbsoluteFill>
  );
};
