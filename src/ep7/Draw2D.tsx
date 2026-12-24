// Ep7 as a DRAWN 2D video (remark 42): characters from art/ep7 (emotions sheet), drawn sets,
// cuts every ≤1.4 s (remark 49), effects+sound only on scene changes (remark 47) with camera moves up/down, whip-pans, zoom punches, flashes (remarks 41).
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, Easing, useCurrentFrame, staticFile, delayRender, continueRender } from "remotion";
import P from "./art2d.json";
import WJ from "../../public/ep7/words.json";

export const FPS2D = 60;
const WORDS: { w: string; s: number; e: number }[] = (WJ as any).words;
export const EP7_2D_SECONDS = Math.ceil(((WJ as any).dur + 0.8) * 10) / 10;
export const EP7_2D_FRAMES = Math.round(EP7_2D_SECONDS * FPS2D);
const W = (i: number) => (i <= 0 ? 0 : WORDS[Math.min(i, WORDS.length - 1)].s - 0.04);
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e = Easing.inOut(Easing.sin)) => interpolate(t, a, b, { ...cl, easing: e });
const eo = Easing.out(Easing.cubic);
export const INK = "#1b1726";

// ================= character =================
export type Look = { coat: string; shade: string; deco: "suit" | "btns" | "tie" | "none"; trim?: string; tie?: string; hat: "top" | "bowler" | "hair" | "cap" | "none" | "helmet" | "plume" | "bandana" | "tricorn" | "souwester"; hatCol: string; stache?: boolean; w?: number };
export type Emo = "smug" | "happy" | "angry" | "shock" | "laugh" | "nervous" | "greedy" | "sad";
export const LUSTIG: Look = { coat: "#6f7480", shade: "#5c616c", deco: "suit", hat: "top", hatCol: "#1d1a24", stache: true };
export const POISSON: Look = { coat: "#9a6a3e", shade: "#85582f", deco: "btns", trim: "#e8c56a", hat: "bowler", hatCol: "#4a3222", w: 1.08 };
export const D1: Look = { coat: "#3f8a4f", shade: "#337540", deco: "btns", trim: "#e8e1d0", hat: "bowler", hatCol: "#2a2a2a" };
export const D2: Look = { coat: "#b8323c", shade: "#9c2832", deco: "tie", tie: "#1d1a24", hat: "hair", hatCol: "#5a3420", stache: true };
export const D3: Look = { coat: "#3a6fd0", shade: "#2f5db4", deco: "tie", tie: "#f2b630", hat: "cap", hatCol: "#2b3a6a" };
export const D4: Look = { coat: "#7a3fa8", shade: "#66338e", deco: "btns", trim: "#f2b630", hat: "hair", hatCol: "#2a1d16" };
export const D5: Look = { coat: "#e07a2f", shade: "#c46624", deco: "tie", tie: "#2f56c4", hat: "bowler", hatCol: "#3a2618" };
export const POLICE: Look = { coat: "#1f3a8a", shade: "#182f72", deco: "btns", trim: "#f2c230", hat: "cap", hatCol: "#14204a", stache: true };
export const BOSS: Look = { coat: "#2b2b33", shade: "#202028", deco: "tie", tie: "#e8e1d0", hat: "bowler", hatCol: "#121216", w: 1.15 };

export type Arms = "down" | "hip" | "up" | "fists" | "face" | "hold" | "point" | "clasp" | "shh" | "give" | "wave";
// hand targets in drawing coords [rx, ry, bulgeR, lx, ly, bulgeL]; R = screen-left arm (shoulder 128,330), L = screen-right (292,330)
export const HANDS: Record<Arms, number[]> = {
  down: [104, 608, -30, 316, 608, 30], hip: [106, 604, -34, 296, 514, 60], up: [58, 112, -30, 362, 112, 30], fists: [114, 470, -50, 306, 470, 50],
  face: [140, 236, -60, 282, 236, 60], hold: [150, 440, -50, 272, 440, 50], point: [-40, 300, 10, 316, 600, 30], clasp: [204, 522, -70, 218, 522, 70],
  shh: [205, 250, -70, 316, 600, 30], give: [104, 600, -30, 430, 400, 30], wave: [104, 604, -30, 380, 90, 40],
};
const handOnTop = (a: Arms) => a === "face" || a === "shh" || a === "up" || a === "wave";
const armPath = (sx: number, sy: number, hx: number, hy: number, b: number) => { const mx = (sx + hx) / 2, my = (sy + hy) / 2; const dx = hy - sy, dy = -(hx - sx), L = Math.hypot(dx, dy) || 1; return `M${sx} ${sy} Q${mx + (dx / L) * b} ${my + (dy / L) * b} ${hx} ${hy}`; };

export type CharP = { crouch?: number; handL?: number[]; handR?: number[]; tilt?: number; vol?: boolean; armsB?: Arms; am?: number; lk: Look; emo: Emo; arms?: Arms; x: number; y: number; s?: number; talk?: number; blink?: boolean; walk?: number; lean?: number; flip?: boolean; prop?: React.ReactNode; propL?: React.ReactNode; shoes?: "holes" | "shine"; legs?: number; legWob?: number; brow?: string; browCol?: string; browK?: number; glasses?: boolean; noArmL?: boolean; noArmR?: boolean };
export const Char: React.FC<CharP> = ({ crouch = 0, handL, handR, tilt = 0, vol, armsB, am = 0, lk, emo, arms = "down", x, y, s = 0.5, talk = 0, blink, walk, lean = 0, flip, prop, propL, shoes, legs = 1, legWob = 0, brow, browCol = "#8ff4ff", browK = 1, glasses, noArmL, noArmR }) => {
  const w = lk.w ?? 1; const LX = 346 * (legs - 1); const yk = (y: number) => 866 - (866 - y) * legs;
  let [rx, ry, rb, lx, ly, lb] = armsB ? HANDS[arms].map((v, i) => v + (HANDS[armsB][i] - v) * am) : HANDS[arms];
  if (handR) [rx, ry, rb] = handR; if (handL) [lx, ly, lb] = handL;
  const ph = walk ?? 0; const sw = walk !== undefined ? Math.sin(ph) : 0;
  if (walk !== undefined && arms === "down") { rx += sw * 60; lx -= sw * 60; ry -= Math.abs(sw) * 20; ly -= Math.abs(sw) * 20; }
  const legA = walk !== undefined ? sw * 22 : 0; const bob = walk !== undefined ? -Math.abs(Math.cos(ph)) * 14 : 0;
  const arm = (sx: number, sy: number, hx: number, hy: number, b: number, p?: React.ReactNode) => <g><path d={armPath(sx, sy, hx, hy, b)} stroke={INK} strokeWidth={10} fill="none" strokeLinecap="round" /><circle cx={hx} cy={hy} r={13} fill={INK} />{p && <g transform={`translate(${hx},${hy})`}>{p}</g>}</g>;
  const deco = lk.deco === "suit" ? P.suit : lk.deco === "btns" ? P.btns.replace(/TRIM/g, lk.trim ?? "#f2b630") : lk.deco === "tie" ? P.tie.replace(/TIECOL/g, lk.tie ?? "#c8323c") : "";
  const eyes = blink && !["happy", "laugh", "sad"].includes(emo) ? `<path d="M148 196 L178 196" stroke-width="7"/><path d="M236 196 L266 196" stroke-width="7"/>` : (P.eyes as any)[emo];
  const mouth = talk > 0.05 ? `<ellipse cx="211" cy="246" rx="${14 + talk * 6}" ry="${5 + talk * 16}" fill="#4a1a20" stroke-width="6"/>` : (P.mouth as any)[emo];
  const face = eyes + (lk.stache ? `<g transform="translate(0,16)">${mouth}</g><g transform="translate(208,232) scale(0.85) translate(-208,-244)">${P.stache}</g>` : mouth);
  const hat = lk.hat === "none" ? "" : (P.hats as any)[lk.hat].replace(/HATCOL/g, lk.hatCol);
  const top = handOnTop(arms);
  const arms2 = <>{!noArmR && arm(128, 330, rx, ry, rb, prop)}{!noArmL && arm(292, 330, lx, ly, lb, propL)}</>;
  const shoe = (tx: number, ty: number, d: number) => !shoes ? null : <g>
    <path d={`M${tx - d * 8} ${ty - 16} C${tx + d * 30} ${ty - 20} ${tx + d * 40} ${ty - 4} ${tx + d * 36} ${ty + 6} L${tx - d * 22} ${ty + 6} C${tx - d * 26} ${ty - 4} ${tx - d * 22} ${ty - 14} ${tx - d * 8} ${ty - 16} Z`} fill={shoes === "shine" ? "#16141a" : "#4a3626"} stroke={INK} strokeWidth={6} />
    {shoes === "shine" ? <path d={`M${tx + d * 4} ${ty - 10} L${tx + d * 22} ${ty - 9}`} stroke="#ffffff" strokeWidth={4} opacity={0.7} /> : <><ellipse cx={tx + d * 16} cy={ty - 6} rx={7} ry={5} fill="#e8dcc0" stroke={INK} strokeWidth={3} /><ellipse cx={tx - d * 4} cy={ty + 1} rx={5} ry={3} fill="#e8dcc0" stroke="none" /></>}
  </g>;
  return (
    <g transform={`translate(${x},${y + bob * s}) scale(${(flip ? -1 : 1) * s},${s}) translate(-211,-866)`} stroke={INK} strokeLinecap="round" strokeLinejoin="round" fill="none">
      <ellipse cx={211} cy={872} rx={130} ry={16} fill="#000" opacity={0.14} stroke="none" />
      {crouch > 0.01 ? <>
        <path d={`M182 ${520 + 250 * crouch} L${182 - 80 * crouch} ${690 + 20 * crouch} L176 860 L150 866`} stroke="#2c2a48" strokeWidth={11} />{shoe(158, 862, -1)}
        <path d={`M232 ${520 + 250 * crouch} L${232 + 40 * crouch} ${700 + 150 * crouch} L${236 + 70 * crouch} 858 L${262 + 70 * crouch} 862`} stroke="#2c2a48" strokeWidth={11} />{shoe(252 + 70 * crouch, 860, 1)}
      </> : <>
      <g transform={`rotate(${legA} 182 ${yk(520)})`}><path d={`M182 ${yk(520)} C${178 - legWob} ${yk(620)} ${186 + legWob} ${yk(720)} 176 860 L150 866`} stroke="#2c2a48" strokeWidth={11} />{shoe(158, 862, -1)}</g>
      <g transform={`rotate(${-legA} 232 ${yk(520)})`}><path d={`M232 ${yk(520)} C${240 + legWob} ${yk(630)} ${226 - legWob} ${yk(740)} 236 858 L262 862`} stroke="#2c2a48" strokeWidth={11} />{shoe(252, 860, 1)}</g></>}
      <g transform={`translate(0,${250 * crouch - (crouch > 0.01 ? 0 : LX)}) rotate(${lean} 211 530)`}>
        <g transform={`translate(211,0) scale(${w},1) translate(-211,0)`} dangerouslySetInnerHTML={{ __html: `<path d="M128 300 C126 262 168 252 208 252 C252 252 292 262 292 306 C298 380 300 470 286 516 C272 548 146 552 132 516 C116 470 122 380 128 300 Z" fill="${lk.coat}" stroke-width="10"/><path d="M250 262 C286 270 292 300 292 320 C298 392 300 470 286 516 C276 538 250 544 236 545 C262 500 268 380 250 262 Z" fill="${lk.shade}" stroke="none"/>${deco}` }} />
        {!top && arms2}
        <g transform={`rotate(${lean * 0.4 + tilt} 211 290)`}><g dangerouslySetInnerHTML={{ __html: P.head + (vol ? HEADVOL : "") + face + hat + (glasses ? GLASSES : "") }} />
          </g>
        {top && arms2}
        {brow && (() => { const fs = brow.length > 5 ? 46 : 54; const w = brow.length * fs * 0.62 + 34; return <g transform={`rotate(${-lean} 211 34) translate(211,34) scale(${browK})`}>
            <rect x={-w / 2} y={-fs * 0.62} width={w} height={fs * 1.24} rx={fs * 0.5} fill="#1b1726" stroke={browCol} strokeWidth={5} style={{ filter: `drop-shadow(0 0 10px ${browCol})` }} />
            <text y={fs * 0.36} fontSize={fs} fontFamily="CapFont" textAnchor="middle" fill={browCol} stroke="none" style={{ filter: `drop-shadow(0 0 5px ${browCol})` }}>{brow}</text></g>; })()}
      </g>
    </g>
  );
};

const GLASSES = `<g fill="rgba(220,240,255,0.25)" stroke-width="6"><circle cx="163" cy="198" r="30"/><circle cx="251" cy="198" r="30"/><path d="M193 196 Q207 186 221 196" fill="none"/></g>`;
const HEADD = "M88 194 C84 120 144 92 212 92 C282 92 336 122 334 192 C334 256 284 290 210 290 C138 290 90 262 88 194 Z";
const HEADVOL = `<defs><radialGradient id="hv" cx="0.36" cy="0.3" r="0.8"><stop offset="0" stop-color="#ffffff" stop-opacity="0.55"/><stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/><stop offset="0.8" stop-color="#7a6a78" stop-opacity="0.28"/><stop offset="1" stop-color="#4a3a50" stop-opacity="0.45"/></radialGradient></defs><path d="${HEADD}" fill="url(#hv)" stroke="none"/><ellipse cx="150" cy="140" rx="30" ry="16" fill="#fff" opacity="0.55" stroke="none" transform="rotate(-25 150 140)"/>`;
// ================= props =================
export const PaperProp: React.FC<{ text: string; s?: number; r?: number }> = ({ text, s = 1, r = -8 }) => <g transform={`rotate(${r}) scale(${s})`}><rect x={-60} y={-150} width={120} height={160} rx={6} fill="#fbf4e2" stroke={INK} strokeWidth={6} /><text x={0} y={-112} fontSize={text.length > 6 ? 17 : 24} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Georgia, serif" stroke="none">{text}</text>{[0, 1, 2, 3].map((i) => <rect key={i} x={-44} y={-90 + i * 18} width={88 - (i % 2) * 20} height={5} fill={INK} stroke="none" />)}<circle cx={30} cy={-14} r={12} fill="#b8323c" stroke="none" /></g>;
export const SuitcaseProp: React.FC = () => <g><rect x={-60} y={10} width={120} height={84} rx={10} fill="#8a5426" stroke={INK} strokeWidth={6} /><path d="M-20 12 L-20 -2 L20 -2 L20 12" stroke={INK} strokeWidth={7} fill="none" /><rect x={-50} y={44} width={100} height={8} fill="#6a3e1a" stroke="none" /><rect x={-42} y={20} width={12} height={10} fill="#e8c56a" stroke={INK} strokeWidth={3} /><rect x={30} y={20} width={12} height={10} fill="#e8c56a" stroke={INK} strokeWidth={3} /></g>;
export const CashProp: React.FC = () => <g transform="rotate(-10)">{[0, 1, 2].map((i) => <g key={i} transform={`translate(${i * 6},${-i * 16})`}><rect x={-50} y={-14} width={100} height={30} rx={4} fill="#7cc566" stroke={INK} strokeWidth={5} /><rect x={-10} y={-14} width={20} height={30} fill="#f2e6c0" stroke={INK} strokeWidth={3} /></g>)}</g>;

// ================= sets (drawn) =================
const Sky: React.FC<{ w: number; h: number; top?: string; bot?: string }> = ({ w, h, top = "#2f8cf0", bot = "#bfe6ff" }) => <><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={top} /><stop offset="1" stopColor={bot} /></linearGradient></defs><rect x={-2000} y={-2000} width={w + 4000} height={h + 2000} fill="url(#sky)" /></>;
const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => <g transform={`translate(${x},${y}) scale(${s})`} fill="#ededed" stroke="#d6e6f5" strokeWidth={4}><path d="M-120 30 C-150 30 -150 -20 -110 -20 C-110 -70 -40 -80 -20 -40 C0 -90 90 -80 90 -20 C140 -30 150 30 110 30 Z" /></g>;
const Facade: React.FC<{ x: number; y: number; w: number; h: number; c?: string }> = ({ x, y, w, h, c = "#f2dcb0" }) => { const cols = Math.max(2, Math.floor(w / 70)), rows = Math.max(3, Math.floor(h / 110)); return <g><rect x={x} y={y} width={w} height={h} fill={c} stroke={INK} strokeWidth={6} /><path d={`M${x - 14} ${y} L${x + 30} ${y - 90} L${x + w - 30} ${y - 90} L${x + w + 14} ${y} Z`} fill="#4f6a9e" stroke={INK} strokeWidth={6} />{Array.from({ length: cols }, (_, i) => <rect key={`d${i}`} x={x + 30 + i * (w - 60) / cols} y={y - 66} width={26} height={34} fill="#cfe4ff" stroke={INK} strokeWidth={4} />)}{Array.from({ length: rows - 1 }, (_, r) => Array.from({ length: cols }, (_, i) => { const wx = x + 22 + i * (w - 44) / cols, wy = y + 26 + r * (h - 40) / rows; return <g key={`${r}_${i}`}><rect x={wx} y={wy} width={30} height={56} fill="#3a6f9e" stroke={INK} strokeWidth={4} /><rect x={wx + 4} y={wy + 4} width={10} height={30} fill="#bfe0ff" stroke="none" />{r % 2 === 1 && <><rect x={wx - 6} y={wy + 50} width={42} height={8} fill={INK} stroke="none" /><circle cx={wx + 8} cy={wy + 48} r={6} fill="#e0384a" stroke="none" /><circle cx={wx + 22} cy={wy + 48} r={6} fill="#4fa83a" stroke="none" /></>}</g>; }))}<rect x={x} y={y + h - 90} width={w} height={90} fill="#1f6b4f" stroke={INK} strokeWidth={6} /><path d={`M${x} ${y + h - 90} L${x + w} ${y + h - 90} L${x + w - 10} ${y + h - 60} L${x + 10} ${y + h - 60} Z`} fill="#d9a13a" stroke={INK} strokeWidth={4} /></g>; };
const Tree: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`} stroke={INK} strokeWidth={6}><rect x={-12} y={-140} width={24} height={140} fill="#6a4a30" /><circle cx={0} cy={-190} r={90} fill="#4fae3a" /><circle cx={-60} cy={-150} r={60} fill="#5fbf46" /><circle cx={60} cy={-150} r={60} fill="#45a032" /></g>;
const Lamp: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`} stroke={INK} strokeWidth={5}><rect x={-6} y={-300} width={12} height={300} fill="#24382e" /><path d="M-22 -300 L22 -300 L16 -340 L-16 -340 Z" fill="#fff1b8" /><path d="M-26 -340 L26 -340 L0 -364 Z" fill="#24382e" /></g>;
// Eiffel tower drawn: curved legs with cross-hatched lattice, platforms, arch
const Tower: React.FC<{ x: number; base: number; h: number; rust?: number }> = ({ x, base, h, rust = 0 }) => {
  const k = h / 1800; const pts = (sd: number) => { const o: string[] = []; for (let i = 0; i <= 20; i++) { const y = i / 20; const wx = 40 + 460 * Math.pow(1 - y, 2.4); o.push(`${x + sd * wx * k},${base - y * 1700 * k}`); } return o; };
  const L = pts(-1), R = pts(1); const inner = (sd: number) => { const o: string[] = []; for (let i = 0; i <= 8; i++) { const y = i / 8 * 0.36; const wx = 40 + 460 * Math.pow(1 - y, 2.4) - 150 * (1 - y / 0.36); o.push(`${x + sd * Math.max(20, wx) * k},${base - y * 1700 * k}`); } return o; };
  const hatch: string[] = []; for (let i = 0; i < 20; i++) { const [ax, ay] = L[i].split(",").map(Number), [bx, by] = R[i].split(",").map(Number), [cx, cy] = L[i + 1].split(",").map(Number), [dx, dy] = R[i + 1].split(",").map(Number); hatch.push(`M${ax} ${ay} L${dx} ${dy} M${bx} ${by} L${cx} ${cy} M${ax} ${ay} L${bx} ${by}`); }
  const iron = "#a55f34";
  return <g stroke={INK} strokeLinejoin="round">
    <path d={`M${L.join(" L")} L${R.slice().reverse().join(" L")} Z`} fill="none" stroke={iron} strokeWidth={0} />
    <path d={hatch.join(" ")} stroke={iron} strokeWidth={7 * Math.max(0.6, k)} fill="none" />
    <path d={`M${L.join(" L")}`} stroke={INK} strokeWidth={16 * Math.max(0.5, k)} fill="none" /><path d={`M${R.join(" L")}`} stroke={INK} strokeWidth={16 * Math.max(0.5, k)} fill="none" />
    <path d={`M${L.join(" L")}`} stroke={iron} strokeWidth={8 * Math.max(0.5, k)} fill="none" /><path d={`M${R.join(" L")}`} stroke={iron} strokeWidth={8 * Math.max(0.5, k)} fill="none" />
    <path d={`M${inner(-1).join(" L")}`} stroke={iron} strokeWidth={10 * k} fill="none" /><path d={`M${inner(1).join(" L")}`} stroke={iron} strokeWidth={10 * k} fill="none" />
    <path d={`M${x - 330 * k} ${base - 40 * k} Q${x} ${base - 560 * k} ${x + 330 * k} ${base - 40 * k}`} stroke={iron} strokeWidth={16 * k} fill="none" />
    {[0.36, 0.62].map((y, i) => { const wx = (40 + 460 * Math.pow(1 - y, 2.4)) * k + 40 * k; return <rect key={i} x={x - wx} y={base - y * 1700 * k - 30 * k} width={wx * 2} height={46 * k} fill="#7a4a2a" strokeWidth={6} />; })}
    <rect x={x - 40 * k} y={base - 1730 * k} width={80 * k} height={60 * k} fill="#e9d6a8" strokeWidth={5} /><path d={`M${x} ${base - 1730 * k} L${x} ${base - 1830 * k}`} stroke={INK} strokeWidth={8 * k} />
    {rust > 0 && Array.from({ length: 26 }, (_, i) => { const y = ((i * 37) % 100) / 100 * 0.8; const wx = (40 + 460 * Math.pow(1 - y, 2.4)) * k; return <circle key={i} cx={x + (((i * 53) % 100) / 50 - 1) * wx * 0.8} cy={base - y * 1700 * k} r={(10 + (i % 4) * 6) * k * 2} fill="#d2691e" opacity={0.75 * rust} stroke="none" />; })}
  </g>;
};
const ParisSet: React.FC<{ t: number; sign?: string; title?: string }> = ({ t, sign, title }) => <g>
  <Sky w={2400} h={2100} />
  <Cloud x={300 + t * 8} y={250} s={1.4} /><Cloud x={1700 + t * 6} y={420} s={1.1} /><Cloud x={1100 + t * 10} y={120} s={0.9} />
  <Tower x={1200} base={1500} h={1450} />
  {[0, 1, 2, 3].map((i) => <Facade key={`l${i}`} x={-400 + i * 260} y={1080 + (i % 2) * 40} w={250} h={460 - (i % 2) * 40} />)}
  {[0, 1, 2, 3].map((i) => <Facade key={`r${i}`} x={1640 + i * 260} y={1100 - (i % 2) * 30} w={250} h={440 + (i % 2) * 30} c="#f6e2bf" />)}
  <rect x={-2000} y={1500} width={6400} height={5000} fill="#5fb23a" />
  <path d="M1000 1500 L1400 1500 L3400 6000 L-1000 6000 Z" fill="#e2cf9c" stroke={INK} strokeWidth={6} />
  {[0, 1, 2].map((i) => <React.Fragment key={i}><Tree x={720 - i * 260} y={1640 + i * 200} s={0.8 + i * 0.3} /><Tree x={1680 + i * 260} y={1640 + i * 200} s={0.8 + i * 0.3} /><Lamp x={880 - i * 170} y={1700 + i * 260} s={0.8 + i * 0.25} /><Lamp x={1520 + i * 170} y={1700 + i * 260} s={0.8 + i * 0.25} /></React.Fragment>)}
  {sign && <g transform="translate(1500,2350)" stroke={INK} strokeWidth={6}><rect x={-8} y={-260} width={16} height={260} fill="#6a4a30" /><path d="M-120 -280 L150 -280 L200 -240 L150 -200 L-120 -200 Z" fill="#f2e6c0" /><text x={10} y={-226} fontSize={44} fontWeight={900} textAnchor="middle" fill={INK} stroke="none" fontFamily="Arial Black, Arial">{sign}</text></g>}
  {title && <text x={1200} y={700} fontSize={130} fontWeight={900} textAnchor="middle" fill="#ededed" stroke={INK} strokeWidth={14} paintOrder="stroke" fontFamily="Arial Black, Arial">{title}</text>}
</g>;
const CafeSet: React.FC = () => <g stroke={INK}>
  <rect x={-3000} y={-3000} width={8000} height={4600} fill="#f2dcb0" strokeWidth={0} />
  {[0, 1, 2, 3].map((i) => <g key={i}><rect x={-200 + i * 520} y={-300} width={150} height={240} fill="#3a6f9e" strokeWidth={6} /><rect x={-200 + i * 520} y={-70} width={150} height={10} fill={INK} /></g>)}
  <rect x={-1000} y={300} width={3600} height={1000} fill="#17775a" strokeWidth={8} />
  {[0, 1, 2, 3].map((i) => <g key={i}><rect x={-150 + i * 520} y={420} width={400} height={760} fill="#9a6238" strokeWidth={8} />{[560, 780].map((y) => <g key={y}><rect x={-140 + i * 520} y={y} width={380} height={12} fill="#5a3a22" strokeWidth={0} />{[0, 1, 2, 3, 4, 5].map((b) => <rect key={b} x={-120 + i * 520 + b * 60} y={y - 70} width={26} height={70} rx={8} fill={["#1f9a52", "#c0283a", "#f0b030"][(b + i) % 3]} strokeWidth={4} />)}</g>)}<rect x={-150 + i * 520} y={420} width={400} height={760} fill="#bfe0ff" opacity={0.18} strokeWidth={0} /></g>)}
  <rect x={560} y={330} width={480} height={70} fill="#17775a" strokeWidth={6} /><text x={800} y={384} fontSize={54} fontWeight={900} textAnchor="middle" fill="#e8c06a" strokeWidth={0} fontFamily="Georgia, serif">C A F É</text>
  {Array.from({ length: 22 }, (_, i) => <path key={i} d={`M${-1000 + i * 170} 160 L${-830 + i * 170} 160 L${-830 + i * 170} 300 Q${-915 + i * 170} 340 ${-1000 + i * 170} 300 Z`} fill={i % 2 ? "#f3ece0" : "#d12a36"} strokeWidth={5} />)}
  <rect x={-3000} y={1180} width={8000} height={4000} fill="#cfc6b6" strokeWidth={0} />
  {Array.from({ length: 14 }, (_, i) => <path key={i} d={`M${-1000 + i * 280} 1180 L${-1400 + i * 400} 2400`} stroke="#a89f90" strokeWidth={5} />)}
  {[1350, 1600, 1900].map((y) => <path key={y} d={`M-1000 ${y} L2600 ${y}`} stroke="#a89f90" strokeWidth={5} />)}
</g>;
const Bistro: React.FC<{ x: number; y: number; s?: number; cup?: boolean }> = ({ x, y, s = 1, cup }) => <g transform={`translate(${x},${y}) scale(${s})`} stroke={INK} strokeWidth={6}><ellipse cx={0} cy={-300} rx={170} ry={34} fill="#f1eee8" /><rect x={-10} y={-290} width={20} height={280} fill="#1d1d20" /><ellipse cx={0} cy={0} rx={90} ry={16} fill="#1d1d20" />{cup && <g><ellipse cx={50} cy={-322} rx={40} ry={9} fill="#ededed" /><path d="M30 -360 L70 -360 L64 -324 L36 -324 Z" fill="#ededed" /><ellipse cx={50} cy={-360} rx={20} ry={5} fill="#3a2214" /></g>}</g>;
const Chair: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`} stroke={INK} strokeWidth={6} fill="none"><path d="M-70 -200 C-80 -420 80 -420 70 -200" strokeWidth={10} stroke="#3a2618" /><rect x={-90} y={-210} width={180} height={26} rx={10} fill="#c99a5b" /><path d="M-80 -186 L-90 0 M80 -186 L90 0 M-40 -186 L-30 0 M40 -186 L30 0" stroke="#3a2618" strokeWidth={9} /></g>;
const HotelSet: React.FC = () => <g stroke={INK}>
  <defs><pattern id="dam" width="120" height="160" patternUnits="userSpaceOnUse"><rect width="120" height="160" fill="#a3203a" /><path d="M60 10 C100 50 100 110 60 150 C20 110 20 50 60 10 Z" fill="#c23a4c" /><ellipse cx="60" cy="80" rx="12" ry="26" fill="#e0b050" /></pattern></defs>
  <rect x={-3000} y={-3000} width={8000} height={4100} fill="url(#dam)" strokeWidth={0} />
  {[-600, 0, 1000, 1600, 2600].map((x) => <rect key={x} x={x} y={-1000} width={80} height={2100} fill="#f1e3c4" strokeWidth={6} />)}
  <rect x={480} y={-560} width={560} height={420} fill="#d4a548" strokeWidth={8} /><rect x={520} y={-520} width={480} height={340} fill="#f6dfb0" strokeWidth={4} /><path d="M520 -260 Q700 -360 1000 -300 L1000 -180 L520 -180 Z" fill="#6f9a4a" strokeWidth={0} /><path d="M740 -200 L760 -440 L780 -200" stroke="#3a2e26" strokeWidth={6} fill="none" />
  {[-900, 1900].map((x) => <g key={x}><rect x={x} y={-700} width={500} height={1000} fill="#bfe0f6" strokeWidth={8} /><path d={`M${x - 40} -720 Q${x + 60} -200 ${x + 20} 320 L${x - 60} 320 Z`} fill="#8d1e2a" strokeWidth={6} /><path d={`M${x + 540} -720 Q${x + 440} -200 ${x + 480} 320 L${x + 560} 320 Z`} fill="#8d1e2a" strokeWidth={6} /></g>)}
  <rect x={-1200} y={700} width={4400} height={400} fill="#5a3520" strokeWidth={6} />
  {Array.from({ length: 16 }, (_, i) => <rect key={i} x={-1150 + i * 280} y={740} width={220} height={320} fill="#6a4128" strokeWidth={5} />)}
  <g transform="translate(760,-860)"><path d="M0 -300 L0 0" strokeWidth={6} /><ellipse cx={0} cy={40} rx={320} ry={60} fill="none" stroke="#d4a548" strokeWidth={18} />{Array.from({ length: 9 }, (_, i) => <g key={i}><circle cx={-280 + i * 70} cy={20 + Math.sin(i / 8 * Math.PI) * 50} r={20} fill="#fff1c4" strokeWidth={4} /></g>)}<circle cx={0} cy={90} r={40} fill="#d4a548" strokeWidth={6} /></g>
  <rect x={-3000} y={1100} width={8000} height={4000} fill="#b0703a" strokeWidth={0} />
  {Array.from({ length: 30 }, (_, i) => <path key={i} d={`M${-1200 + i * 160} 1100 l80 1400`} stroke="#8a5428" strokeWidth={6} />)}
</g>;
const HotelTable: React.FC = () => <g stroke={INK}><rect x={-700} y={1250} width={2900} height={80} rx={10} fill="#f4efe3" strokeWidth={8} /><rect x={-700} y={1330} width={2900} height={420} fill="#ebe4d4" strokeWidth={8} />{Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${-640 + i * 240} 1330 L${-660 + i * 240} 1750`} stroke="#d8cfbc" strokeWidth={6} />)}{[100, 760, 1420].map((x) => <g key={x} transform={`translate(${x},1250)`}><rect x={-12} y={-150} width={24} height={150} fill="#d4a548" strokeWidth={5} />{[-50, 0, 50].map((c) => <g key={c}><rect x={c - 8} y={-210} width={16} height={60} fill="#f6efe0" strokeWidth={4} /><path d={`M${c} -210 q-10 -24 0 -40 q10 16 0 40`} fill="#ffcf5a" strokeWidth={3} /></g>)}<path d="M-60 -150 L60 -150" strokeWidth={8} stroke="#d4a548" /></g>)}{[-400, 430, 1090, 1750].map((x) => <g key={x}><ellipse cx={x} cy={1262} rx={90} ry={16} fill="#ededed" strokeWidth={5} /><path d={`M${x + 120} 1250 l-14 -70 l28 0 z`} fill="#c8e8ff" strokeWidth={4} /><rect x={x + 106} y={-0 + 1205} width={28} height={20} fill="#7a1022" strokeWidth={0} /></g>)}</g>;
const OfficeSet: React.FC = () => <g stroke={INK}><rect x={-1000} y={-1000} width={3600} height={2600} fill="#3a2418" strokeWidth={0} />{Array.from({ length: 12 }, (_, i) => <rect key={i} x={-1000 + i * 300} y={-900} width={240} height={1500} fill="#4a2e1e" strokeWidth={6} />)}<rect x={600} y={-500} width={420} height={600} fill="#2a5a8a" strokeWidth={8} /><path d="M600 -200 L1020 -200 M810 -500 L810 100" strokeWidth={8} /><rect x={-1000} y={1180} width={3600} height={1500} fill="#2a1a12" strokeWidth={0} /><rect x={-200} y={1150} width={1800} height={90} fill="#6a3a1e" strokeWidth={8} /><rect x={-200} y={1240} width={1800} height={500} fill="#5a2e16" strokeWidth={8} /><g transform="translate(1250,1150)"><rect x={-40} y={-40} width={80} height={40} fill="#c8a24a" strokeWidth={5} /><path d="M-30 -40 q30 -60 60 0" fill="#a8d0ff" strokeWidth={4} /></g></g>;

// full-screen inserts (drawn close-ups)
const Insert: React.FC<{ kind: "sold" | "news" | "official" | "secret" | "cash" | "sale" | "rust"; t: number }> = ({ kind, t }) => {
  if (kind === "news") return <g><rect x={-3000} y={-3000} width={7000} height={8000} fill="#c9a26a" /><g transform="translate(540,960) rotate(-4)"><rect x={-470} y={-650} width={940} height={1300} fill="#f1ead6" stroke={INK} strokeWidth={10} /><text x={0} y={-520} fontSize={110} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Georgia, serif">LE JOURNAL</text><rect x={-420} y={-480} width={840} height={8} fill={INK} /><text x={0} y={-360} fontSize={96} fontWeight={900} textAnchor="middle" fill="#b8323c" fontFamily="Georgia, serif">TOWER</text><text x={0} y={-250} fontSize={96} fontWeight={900} textAnchor="middle" fill="#b8323c" fontFamily="Georgia, serif">RUSTING!</text><g transform="translate(0,560) scale(0.55)"><Tower x={0} base={0} h={1300} rust={1} /></g>{Array.from({ length: 9 }, (_, i) => <React.Fragment key={i}><rect x={-420} y={-160 + i * 50} width={300} height={14} fill={INK} /><rect x={120} y={-160 + i * 50} width={300} height={14} fill={INK} /></React.Fragment>)}</g></g>;
  if (kind === "cash") return <g><rect x={-3000} y={-3000} width={7000} height={8000} fill="#a3203a" /><g transform={`translate(${540 + ip(t, [0, 0.3], [-300, 0], eo)},960) scale(4.5)`}><CashProp /></g></g>;
  if (kind === "rust") return <g><Sky w={1080} h={1920} top="#3f8ae0" bot="#d8ecff" /><g transform="translate(540,3300) scale(1)"><Tower x={0} base={0} h={4200} rust={1} /></g></g>;
  const txt = { sold: "SOLD", official: "OFFICIAL", secret: "TOP SECRET", sale: "FOR SALE" }[kind];
  const stamp = ip(t, [0.05, 0.18], [3, 1], eo); const op = ip(t, [0.05, 0.1], [0, 1]);
  return <g><rect x={-3000} y={-3000} width={7000} height={8000} fill={kind === "secret" ? "#2a1410" : "#6a4a30"} /><g transform="translate(540,960) rotate(3)"><rect x={-420} y={-600} width={840} height={1200} fill="#fbf4e2" stroke={INK} strokeWidth={10} /><text x={0} y={-460} fontSize={70} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Georgia, serif">RÉPUBLIQUE FRANÇAISE</text>{Array.from({ length: 10 }, (_, i) => <rect key={i} x={-360} y={-360 + i * 60} width={720 - (i % 3) * 120} height={16} fill={INK} />)}<g transform={`translate(0,380) rotate(-12) scale(${stamp})`} opacity={op}><rect x={-330} y={-90} width={660} height={180} rx={20} fill="none" stroke="#c8202c" strokeWidth={16} /><text x={0} y={36} fontSize={txt!.length > 8 ? 96 : 120} fontWeight={900} textAnchor="middle" fill="#c8202c" fontFamily="Arial Black, Arial">{txt}</text></g></g></g>;
};

// ================= shots =================
type Cam = [number, number, number]; // cx, cy, zoom
type Ctx = { t: number; u: number; lt: number; blink: (k: number) => boolean; talk: (a: number, b: number) => number };
type Shot = { w: number; scene: "paris" | "cafe" | "hotel" | "office" | "insert"; ins?: Parameters<typeof Insert>[0]["kind"]; sign?: string; title?: string; cams: [Cam, Cam][]; actors?: (c: Ctx) => React.ReactNode };
const GROUND = 2050; // Paris foreground ground line for characters
const twoShot = (c: Ctx, bow = 0, emoP: Emo = "happy") => <>
  <Char lk={LUSTIG} emo="smug" arms="give" x={1020} y={GROUND} s={0.9} blink={c.blink(1)} propL={undefined} prop={<PaperProp text="SOLD" s={1.4} />} />
  <Char lk={POISSON} emo={emoP} arms="clasp" x={1420} y={GROUND} s={0.85} lean={-bow * 18} blink={c.blink(2)} talk={c.talk(W(11), W(14))} flip />
</>;
const cafeL = (c: Ctx, lower: number, emo: Emo) => <>
  <Chair x={760} y={1700} s={1.3} />
  <Char lk={LUSTIG} emo={emo} arms="hold" x={760} y={1640 + 160} s={1.05} blink={c.blink(3)} />
  <g transform={`translate(760,${1080 + lower * 420}) rotate(${-3 + lower * 8})`}><rect x={-330} y={-230} width={660} height={460} fill="#f1ead6" stroke={INK} strokeWidth={8} /><text x={0} y={-160} fontSize={70} fontWeight={900} textAnchor="middle" fill={INK} fontFamily="Georgia, serif">LE JOURNAL</text><text x={0} y={-80} fontSize={52} fontWeight={900} textAnchor="middle" fill="#b8323c" fontFamily="Georgia, serif">TOWER RUSTING!</text>{Array.from({ length: 6 }, (_, i) => <React.Fragment key={i}><rect x={-290} y={-20 + i * 36} width={220} height={12} fill={INK} /><rect x={70} y={-20 + i * 36} width={220} height={12} fill={INK} /></React.Fragment>)}<circle cx={-300} cy={150} r={16} fill={INK} /><circle cx={300} cy={150} r={16} fill={INK} /></g>
  <Bistro x={1250} y={1980} s={1.2} cup />
</>;
const DEAL = [POISSON, D1, D2, D3, D4, D5];
const tableRow = (c: Ctx, o: { lean?: number; emos?: Emo[]; lArms?: Arms; lEmo?: Emo; lTalk?: number; lProp?: React.ReactNode; pArms?: Arms; pEmo?: Emo; pProp?: React.ReactNode } = {}) => { const lean = o.lean ?? 0; const xs = [-380, 120, 380, 1140, 1400, 1900]; return <>
  {DEAL.map((lk, i) => { const x = xs[i]; const toward = x < 760 ? 1 : -1; const emo = i === 0 ? (o.pEmo ?? o.emos?.[0] ?? "greedy") : (o.emos?.[i] ?? "smug"); return <Char key={i} lk={lk} emo={emo} arms={i === 0 ? (o.pArms ?? "clasp") : "down"} x={x} y={1420} s={0.95} lean={toward * lean * 16} blink={c.blink(5 + i)} flip={toward < 0} prop={i === 0 ? o.pProp : undefined} />; })}
  <Char lk={LUSTIG} emo={o.lEmo ?? "smug"} arms={o.lArms ?? "hip"} x={760} y={1420} s={1.0} blink={c.blink(4)} talk={o.lTalk ?? 0} prop={o.lProp} />
  <HotelTable />
</>; };
// camera presets per scene: [cx, cy, zoom]
const PW: Cam = [1200, 1100, 0.45], PTOP: Cam = [1200, 330, 0.9], PBASE: Cam = [1200, 1400, 0.6];
const SHOTS: Shot[] = [
  { w: 0, scene: "paris", cams: [[PTOP, [1200, 1000, 0.55]], [[1200, 1300, 0.55], [1200, 1700, 0.75]]], actors: (c) => twoShot(c) },
  { w: 2, scene: "paris", cams: [[[1020, 1500, 1.6], [1020, 1440, 1.75]], [[1020, 1900, 1.4], [1020, 1560, 1.4]]], actors: (c) => twoShot(c) },
  { w: 4, scene: "insert", ins: "sold", cams: [[[540, 960, 1.0], [540, 960, 1.1]]] },
  { w: 6, scene: "paris", cams: [[[1200, 1500, 0.8], [1200, 500, 0.6]], [[1200, 300, 1.3], [1200, 500, 1.0]]], actors: (c) => twoShot(c) },
  { w: 8, scene: "paris", cams: [[[1420, 1480, 1.7], [1420, 1460, 1.9]]], actors: (c) => twoShot(c) },
  { w: 11, scene: "paris", cams: [[[1220, 1650, 0.95], [1220, 1600, 1.05]], [[1420, 1520, 1.8], [1400, 1560, 1.6]]], actors: (c) => twoShot(c, ip(c.t, [W(11), W(11) + 0.25], [0, 1], eo)) },
  { w: 14, scene: "cafe", cams: [[[800, 1100, 0.6], [780, 1150, 0.72]], [[760, 1100, 1.2], [760, 1150, 1.1]]], actors: (c) => cafeL(c, 0, "smug") },
  { w: 17, scene: "insert", ins: "news", cams: [[[540, 700, 1.0], [540, 1150, 1.0]]] },
  { w: 20, scene: "insert", ins: "rust", cams: [[[540, 1600, 1.0], [540, 900, 1.15]], [[540, 400, 1.4], [540, 700, 1.3]]] },
  { w: 24, scene: "paris", cams: [[[600, 1250, 0.6], [1800, 1250, 0.6]], [[1200, 1700, 0.5], [1200, 1300, 0.5]]], actors: (c) => <>{[[D1, 300, 1.6], [D3, 1900, -1.3], [D5, 700, 1.1]].map(([lk, x0, v]: any, i) => <Char key={i} lk={lk} emo="smug" x={x0 + v * 120 * c.t} y={1860 + i * 60} s={0.55} walk={c.t * 9 + i} flip={v < 0} blink={c.blink(8 + i)} />)}</> },
  { w: 27, scene: "cafe", cams: [[[760, 760, 1.9], [760, 800, 2.1]]], actors: (c) => cafeL(c, 0.18, "nervous") },
  { w: 31, scene: "cafe", cams: [[[760, 900, 1.3], [760, 860, 1.6]]], actors: (c) => cafeL(c, ip(c.t, [W(31), W(31) + 0.3], [0, 1], eo), "smug") },
  { w: 33, scene: "insert", ins: "official", cams: [[[540, 960, 1.0], [540, 960, 1.12]], [[540, 1300, 1.6], [540, 1250, 1.75]]] },
  { w: 40, scene: "hotel", cams: [[[760, 500, 1.5], [760, 540, 1.7]], [[760, 900, 0.9], [760, 750, 1.0]]], actors: (c) => tableRow(c, { lEmo: "smug", lArms: "hip", lTalk: c.talk(W(40), W(44)) }) },
  { w: 44, scene: "hotel", cams: [[[-300, 700, 0.9], [1900, 700, 0.9]], [[1900, 700, 1.3], [-200, 700, 1.3]]], actors: (c) => tableRow(c, { emos: ["greedy", "shock", "smug", "nervous", "laugh", "smug"] }) },
  { w: 48, scene: "hotel", cams: [[[760, -900, 1.0], [760, 400, 0.5]], [[760, 700, 0.42], [760, 760, 0.48]]], actors: (c) => tableRow(c) },
  { w: 52, scene: "hotel", cams: [[[760, 600, 1.8], [760, 560, 2.0]]], actors: (c) => tableRow(c, { lEmo: "smug", lArms: "shh", lTalk: c.talk(W(52), W(55)) }) },
  { w: 55, scene: "insert", ins: "secret", cams: [[[540, 960, 1.0], [540, 960, 1.1]]] },
  { w: 56, scene: "hotel", cams: [[[760, 800, 0.55], [760, 760, 0.65]], [[400, 750, 1.1], [1100, 750, 1.1]]], actors: (c) => tableRow(c, { lean: ip(c.t, [W(56), W(56) + 0.25], [0, 1], eo), lTalk: c.talk(W(56), W(60)) }) },
  { w: 60, scene: "hotel", cams: [[[120, 640, 2.0], [120, 600, 2.2]], [[1400, 640, 2.0], [1400, 600, 2.2]]], actors: (c) => tableRow(c, { lean: 1, emos: ["shock", "shock", "shock", "shock", "shock", "shock"] }) },
  { w: 63, scene: "hotel", cams: [[[760, 560, 2.2], [760, 540, 2.5]]], actors: (c) => tableRow(c, { lean: 1, lEmo: "smug", lArms: "shh", emos: ["shock", "shock", "shock", "shock", "shock", "shock"] }) },
  { w: 66, scene: "hotel", cams: [[[-380, 640, 1.9], [-380, 600, 2.1]]], actors: (c) => tableRow(c, { pEmo: "greedy" }) },
  { w: 71, scene: "hotel", cams: [[[-380, 560, 3.0], [-380, 540, 3.4]]], actors: (c) => tableRow(c, { pEmo: "greedy", pArms: "fists" }) },
  { w: 73, scene: "hotel", cams: [[[760, 620, 1.8], [760, 600, 2.0]], [[400, 900, 0.9], [300, 860, 1.0]]], actors: (c) => tableRow(c, { lEmo: "smug", lArms: "give", lTalk: c.talk(W(73), W(78)) }) },
  { w: 79, scene: "insert", ins: "cash", cams: [[[540, 960, 1.0], [540, 960, 1.1]]] },
  { w: 80, scene: "paris", cams: [[[1200, 1400, 0.7], [1200, 400, 0.55]], [[1200, 260, 1.4], [1200, 320, 1.2]]] },
  { w: 85, scene: "paris", cams: [[[1100, 1520, 1.5], [1100, 1480, 1.7]], [[1100, 1820, 1.1], [1100, 1700, 1.0]]], actors: (c) => <Char lk={LUSTIG} emo="laugh" arms="down" x={1100} y={GROUND} s={0.95} blink={c.blink(1)} prop={<SuitcaseProp />} /> },
  { w: 92, scene: "paris", sign: "VIENNA →", cams: [[[1300, 1700, 0.6], [1500, 1650, 0.62]], [[1500, 2000, 0.9], [1700, 1900, 0.95]]], actors: (c) => <Char lk={LUSTIG} emo="happy" x={1100 + (c.t - W(92)) * 260} y={GROUND + 200} s={0.75} walk={c.t * 10} blink={c.blink(1)} prop={<SuitcaseProp />} /> },
  { w: 96, scene: "hotel", cams: [[[-380, 640, 1.9], [-380, 620, 2.1]], [[-380, 400, 2.6], [-380, 460, 2.4]]], actors: (c) => tableRow(c, { pEmo: "nervous", pArms: "down" }) },
  { w: 101, scene: "hotel", cams: [[[-380, 600, 2.2], [-380, 580, 2.5]]], actors: (c) => tableRow(c, { pEmo: "sad", pArms: "face" }) },
  { w: 104, scene: "paris", title: "1 MONTH LATER", cams: [[[1200, 1300, 0.45], [1200, 900, 0.5]], [[1200, 400, 0.8], [1200, 600, 0.7]]] },
  { w: 109, scene: "paris", cams: [[[1200, 1700, 0.8], [1200, 1600, 1.0]]], actors: (c) => <Char lk={LUSTIG} emo="smug" x={1200} y={GROUND - 200 + (c.t - W(109)) * 160} s={0.7 + (c.t - W(109)) * 0.25} walk={c.t * 9} blink={c.blink(1)} prop={<SuitcaseProp />} /> },
  { w: 112, scene: "paris", cams: [[[1100, 1500, 1.6], [1100, 1460, 1.8]], [[1100, 1250, 2.2], [1100, 1300, 2.0]]], actors: (c) => <Char lk={LUSTIG} emo={c.t > W(115) ? "laugh" : "smug"} arms="give" x={1100} y={GROUND} s={0.95} blink={c.blink(1)} talk={c.talk(W(112), W(115))} propL={<PaperProp text="SALE" s={1.6} r={10} />} /> },
  { w: 117, scene: "paris", cams: [[[1300, 1460, 1.9], [1300, 1420, 2.2]]], actors: (c) => <Char lk={D3} emo="shock" arms="up" x={1300} y={GROUND} s={0.9} /> },
  { w: 122, scene: "paris", cams: [[[1300, 1480, 1.7], [1300, 1440, 1.9]], [[1300, 1700, 1.0], [1300, 1650, 1.1]]], actors: (c) => <Char lk={POLICE} emo="angry" arms="wave" x={1300} y={GROUND} s={0.95} talk={c.talk(W(122), W(124))} blink={c.blink(7)} /> },
  { w: 124, scene: "paris", cams: [[[900, 1750, 0.75], [1700, 1750, 0.75]], [[1500, 1650, 1.2], [1900, 1650, 1.2]]], actors: (c) => { const dx = (c.t - W(124)) * 520; return <><Char lk={LUSTIG} emo="shock" x={800 + dx} y={GROUND} s={0.8} walk={c.t * 22} lean={10} prop={<SuitcaseProp />} /><Char lk={POLICE} emo="angry" arms="wave" x={300 + dx * 0.97} y={GROUND} s={0.8} walk={c.t * 22 + 1} lean={8} talk={0.6} /></>; } },
  { w: 130, scene: "office", cams: [[[800, 640, 1.6], [800, 600, 1.8]], [[800, 900, 0.8], [800, 860, 0.9]]], actors: (c) => <><Char lk={BOSS} emo={c.t > W(131) ? "angry" : "smug"} arms="fists" x={800} y={1500} s={1.0} blink={c.blink(6)} /><Char lk={LUSTIG} emo="laugh" arms="give" x={1500} y={1500} s={0.95} flip propL={<CashProp />} /></> },
  { w: 133, scene: "paris", cams: [[[1200, 1500, 0.6], [1200, 600, 0.5]], [[1200, 300, 1.2], [1200, 420, 1.0]]] },
  { w: 138, scene: "paris", cams: [[[1100, 1460, 1.9], [1100, 1420, 2.3]], [[1100, 1600, 1.3], [1100, 1460, 1.9]]], actors: (c) => <Char lk={LUSTIG} emo="smug" arms="give" x={1100} y={GROUND} s={0.95} blink={c.blink(1)} talk={c.talk(W(138), W(141))} propL={<PaperProp text="SALE" s={1.6} r={10} />} /> },
];
// split into cuts ≤ 0.85 s, each cut cycles the shot's camera moves and gets an entry effect
type Fx = "whip" | "zoom" | "flash" | "shake" | "none";
const FXS: Fx[] = ["zoom", "whip", "zoom", "none", "flash", "zoom", "none", "whip"];
const CUTS = (() => { const o: { s: Shot; a: number; b: number; cam: [Cam, Cam]; fx: Fx; dir: number }[] = []; let n = 0;
  SHOTS.forEach((s, i) => { const a = W(s.w), b = i + 1 < SHOTS.length ? W(SHOTS[i + 1].w) : EP7_2D_SECONDS; const k = Math.max(1, Math.ceil((b - a) / 1.4)); for (let j = 0; j < k; j++) { o.push({ s, a: a + (b - a) * j / k, b: a + (b - a) * (j + 1) / k, cam: s.cams[j % s.cams.length], fx: i === 0 || j > 0 ? "none" : FXS[i % FXS.length], dir: n % 2 ? 1 : -1 }); n++; } });
  return o; })();
export const EP7_CUT_TIMES = CUTS.map((c) => c.a);

// ================= audio =================
const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const f = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const i = WORDS.findIndex((w, k) => t >= w.s && t < (WORDS[k + 1]?.s ?? w.e + 0.3)); if (i < 0) return null; const c = WORDS[i]; const k = ip(t, [c.s, c.s + 0.07], [0.8, 1], eo); return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1560 }}><div style={{ fontFamily: "CapFont", fontSize: 104, color: "#fff", WebkitTextStroke: "13px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 0 rgba(0,0,0,0.35)", transform: `scale(${k})` }}>{c.w.replace(/[.,…?!]+$/, "").toLowerCase()}</div></AbsoluteFill>; };

export const Ep7Drawn: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / FPS2D;
  const cut = CUTS.find((c) => t >= c.a && t < c.b) ?? CUTS[CUTS.length - 1];
  const u = (t - cut.a) / (cut.b - cut.a), lt = t - cut.a;
  const ctx: Ctx = { t, u, lt, blink: (k) => (Math.floor(t * 30) + k * 41) % 97 < 4, talk: (a, b) => (t > a && t < b ? 0.3 + 0.5 * Math.abs(Math.sin((t - a) * 15)) : 0) };
  const [c0, c1] = cut.cam; const e = Easing.inOut(Easing.cubic)(u);
  let cx = c0[0] + (c1[0] - c0[0]) * e, cy = c0[1] + (c1[1] - c0[1]) * e, z = c0[2] + (c1[2] - c0[2]) * e, rot = 0, blur = 0, flash = 0;
  if (cut.fx === "whip") { const k = ip(lt, [0, 0.18], [1, 0], eo); cx += cut.dir * 600 * k / z; blur = 40 * k; }
  if (cut.fx === "zoom") { z *= 1 + 0.22 * ip(lt, [0, 0.2], [1, 0], eo); }
  if (cut.fx === "shake") { const k = ip(lt, [0, 0.25], [1, 0]); cx += Math.sin(lt * 34) * 9 * k / z; cy += Math.cos(lt * 27) * 7 * k / z; rot = Math.sin(lt * 22) * 0.7 * k; }
  if (cut.fx === "flash") flash = ip(lt, [0, 0.12], [0.45, 0]);
  const scene = cut.s.scene === "paris" ? <ParisSet t={t} sign={cut.s.sign} title={cut.s.title} /> : cut.s.scene === "cafe" ? <CafeSet /> : cut.s.scene === "hotel" ? <HotelSet /> : cut.s.scene === "office" ? <OfficeSet /> : <Insert kind={cut.s.ins!} t={lt} />;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ filter: "brightness(0.9) saturate(1.08)" }}>
        <defs><filter id="mb" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={`${blur} ${blur * 0.15}`} /></filter></defs>
        <g filter={blur > 0.5 ? "url(#mb)" : undefined}>
          <g transform={`translate(540,960) rotate(${rot}) scale(${z}) translate(${-cx},${-cy})`}>
            {scene}
            {cut.s.actors?.(ctx)}
          </g>
        </g>
        <rect width={1080} height={1920} fill="url(#vig)" />
        <defs><radialGradient id="vig" cx="0.5" cy="0.5" r="0.75"><stop offset="0.6" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={0.28} /></radialGradient></defs>
      </svg>
      <AbsoluteFill style={{ background: "#fff3d6", opacity: flash }} />
      <Caption t={t} />
      <Audio src={staticFile("ep7/voice.wav")} />
      <Audio src={staticFile("ep7/bed.wav")} volume={0.9} />
      {CUTS.slice(1).filter((c) => c.fx === "whip" || c.fx === "flash").map((c, i) => <Sequence key={i} from={Math.round(c.a * FPS2D)} durationInFrames={30}><Audio src={staticFile(c.fx === "flash" ? "ep7/sfx_pop.wav" : c.fx === "zoom" ? "ep7/sfx_punch.wav" : "ep7/sfx_whoosh.wav")} volume={0.16} /></Sequence>)}
    </AbsoluteFill>
  );
};
