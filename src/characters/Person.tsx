import React from "react";
import { useCurrentFrame } from "remotion";

// StickWorld character builder.
// Local coordinates: feet on y = 0, body centred on x = 0, everything above is negative y.
// Style: round head, shaped torso, thick "stick" limbs, dark outline.

export const INK = "#1b1b25";

export type HairStyle =
  | "messy"
  | "swoop"
  | "buzz"
  | "curly"
  | "swimcap"
  | "cap"
  | "beanie"
  | "sidepart"
  | "visor"
  | "bald";

export type Expression =
  | "neutral"
  | "calm"
  | "smirk"
  | "determined"
  | "sad"
  | "smile"
  | "stern"
  | "kind"
  | "worried"
  | "scared"
  | "laugh";

export type Top = "none" | "tank" | "tshirt" | "polo" | "raincoat" | "shirt" | "wetsuit" | "hoodie";
export type Bottom = "jammers" | "shorts" | "pants" | "wetsuit";

export type PersonProps = {
  skin: string;
  hair?: string;
  hairStyle?: HairStyle;
  hairAccent?: string; // cap / beanie / swim cap colour
  tall?: number; // leg + torso length multiplier
  bulk?: number; // shoulder width multiplier
  limb?: number; // limb thickness multiplier
  armSpan?: number; // arm length multiplier
  top?: Top;
  topColor?: string;
  topAccent?: string;
  bottom?: Bottom;
  bottomColor?: string;
  shoes?: string; // undefined = bare feet
  expression?: Expression;
  goggles?: "taped" | "new";
  beard?: string;
  mustache?: string;
  glasses?: boolean;
  whistle?: boolean;
  lanyard?: string;
  freckles?: boolean;
  bandage?: boolean;
  tears?: boolean;
  gogglesOnEyes?: boolean;
  leftHand?: React.ReactNode; // drawn at the left hand (viewer's left)
  rightHand?: React.ReactNode;
  armPose?: "down" | "crossed" | "hips" | "point" | "raise" | "wave" | "phone" | "swim" | "spread" | "reach" | "throw";
  // --- live motion (all driven by the current frame) ---
  seed?: number; // de-syncs breathing / blinking between characters
  still?: boolean; // no idle motion at all
  talk?: boolean; // lip flap
  walk?: number; // walk cycle speed (0 = standing)
  kick?: boolean; // flutter kick (swimming)
  lookX?: number; // -1..1 pupils left/right
  t0?: number; // frame offset for one-shot poses (throw)
  label?: string; // chest print
};

const Face: React.FC<{ r: number; e: Expression; skin: string; blink?: boolean; talk?: number; lookX?: number }> = ({ r, e, blink, talk = 0, lookX = 0 }) => {
  const ex = r * 0.36;
  const ey = -r * 0.02;
  const eyeR = r * 0.11;
  const brow = (side: number) => {
    const x = side * ex;
    const y = ey - r * 0.27;
    const w = r * 0.18;
    // brow angle by expression (inner end raised/lowered)
    const tilt: Record<Expression, number> = {
      neutral: 0, calm: 0, smirk: side * -0.12, determined: -0.32, sad: 0.32, smile: 0.05,
      stern: -0.38, kind: 0.12, worried: 0.38, scared: 0.45, laugh: 0.1,
    };
    const t = tilt[e] * r;
    const inner = x - side * w;
    const outer = x + side * w;
    return <line x1={inner} y1={y - t * 0.5} x2={outer} y2={y + t * 0.5} stroke={INK} strokeWidth={r * 0.07} strokeLinecap="round" />;
  };
  const eye = (side: number) => {
    const x = side * ex;
    if (e === "calm") {
      // closed, relaxed eyes
      return <path d={`M ${x - eyeR * 1.3} ${ey} Q ${x} ${ey + eyeR * 1.2} ${x + eyeR * 1.3} ${ey}`} stroke={INK} strokeWidth={r * 0.06} fill="none" strokeLinecap="round" />;
    }
    if (e === "laugh") {
      // squeezed happy eyes
      return <path d={`M ${x - eyeR * 1.3} ${ey + eyeR * 0.4} Q ${x} ${ey - eyeR * 1.4} ${x + eyeR * 1.3} ${ey + eyeR * 0.4}`} stroke={INK} strokeWidth={r * 0.065} fill="none" strokeLinecap="round" />;
    }
    const big = e === "scared" ? 1.35 : 1;
    if (blink) return <path d={`M ${x - eyeR * 1.2} ${ey + eyeR * 0.3} Q ${x} ${ey + eyeR * 0.8} ${x + eyeR * 1.2} ${ey + eyeR * 0.3}`} stroke={INK} strokeWidth={r * 0.06} fill="none" strokeLinecap="round" />;
    const lx = lookX * eyeR * 0.7;
    return (
      <g>
        <ellipse cx={x + lx} cy={ey} rx={eyeR * big} ry={eyeR * 1.25 * big} fill={INK} />
        <circle cx={x + lx + eyeR * 0.35} cy={ey - eyeR * 0.45} r={eyeR * 0.32} fill="#fff" />
      </g>
    );
  };
  const my = r * 0.42;
  const mouths: Record<Expression, string> = {
    neutral: `M ${-r * 0.16} ${my} L ${r * 0.16} ${my}`,
    calm: `M ${-r * 0.14} ${my} Q 0 ${my + r * 0.06} ${r * 0.14} ${my}`,
    smirk: `M ${-r * 0.18} ${my + r * 0.02} Q ${r * 0.05} ${my + r * 0.08} ${r * 0.22} ${my - r * 0.1}`,
    determined: `M ${-r * 0.18} ${my + r * 0.02} L ${r * 0.18} ${my - r * 0.02}`,
    sad: `M ${-r * 0.17} ${my + r * 0.06} Q 0 ${my - r * 0.1} ${r * 0.17} ${my + r * 0.06}`,
    smile: `M ${-r * 0.22} ${my - r * 0.04} Q 0 ${my + r * 0.2} ${r * 0.22} ${my - r * 0.04}`,
    stern: `M ${-r * 0.2} ${my + r * 0.03} Q 0 ${my - r * 0.03} ${r * 0.2} ${my + r * 0.03}`,
    kind: `M ${-r * 0.18} ${my - r * 0.02} Q 0 ${my + r * 0.14} ${r * 0.18} ${my - r * 0.02}`,
    worried: `M ${-r * 0.16} ${my + r * 0.04} Q 0 ${my - r * 0.06} ${r * 0.16} ${my + r * 0.04}`,
    scared: `M ${-r * 0.1} ${my} Q 0 ${my - r * 0.14} ${r * 0.1} ${my} Q 0 ${my + r * 0.12} ${-r * 0.1} ${my}`,
    laugh: `M ${-r * 0.3} ${my - r * 0.08} L ${r * 0.3} ${my - r * 0.08} Q ${r * 0.26} ${my + r * 0.32} 0 ${my + r * 0.34} Q ${-r * 0.26} ${my + r * 0.32} ${-r * 0.3} ${my - r * 0.08} Z`,
  };
  return (
    <g>
      {brow(-1)}
      {brow(1)}
      {eye(-1)}
      {eye(1)}
      {talk > 0.15 ? (
        <ellipse cx={0} cy={my + r * 0.02} rx={r * (0.13 + talk * 0.06)} ry={r * 0.05 + talk * r * 0.13} fill={INK} />
      ) : <path d={mouths[e]} stroke={INK} strokeWidth={r * 0.065} fill={e === "scared" || e === "laugh" ? INK : "none"} strokeLinecap="round" strokeLinejoin="round" />}
    </g>
  );
};

const Hair: React.FC<{ r: number; style: HairStyle; color: string; accent: string }> = ({ r, style, color, accent }) => {
  const sw = r * 0.08;
  switch (style) {
    case "messy": // short dark tufts sticking up
      return (
        <path
          d={`M ${-r * 0.95} ${-r * 0.25} Q ${-r * 0.95} ${-r * 0.95} ${-r * 0.35} ${-r * 1.02}
              L ${-r * 0.42} ${-r * 1.28} L ${-r * 0.1} ${-r * 1.05} L ${r * 0.05} ${-r * 1.32}
              L ${r * 0.28} ${-r * 1.04} L ${r * 0.6} ${-r * 1.2} L ${r * 0.62} ${-r * 0.88}
              Q ${r * 0.98} ${-r * 0.72} ${r * 0.95} ${-r * 0.25}
              Q ${r * 0.6} ${-r * 0.62} ${r * 0.1} ${-r * 0.55} Q ${-r * 0.4} ${-r * 0.62} ${-r * 0.95} ${-r * 0.25} Z`}
          fill={color} stroke={INK} strokeWidth={sw} strokeLinejoin="round"
        />
      );
    case "swoop": // big styled blond swoop to one side
      return (
        <path
          d={`M ${-r * 0.98} ${-r * 0.15} Q ${-r * 1.1} ${-r * 1.0} ${-r * 0.2} ${-r * 1.18}
              Q ${r * 0.9} ${-r * 1.45} ${r * 1.25} ${-r * 0.75} Q ${r * 0.95} ${-r * 0.85} ${r * 0.85} ${-r * 0.6}
              Q ${r * 0.98} ${-r * 0.4} ${r * 0.96} ${-r * 0.2}
              Q ${r * 0.4} ${-r * 0.75} ${-r * 0.3} ${-r * 0.5} Q ${-r * 0.7} ${-r * 0.4} ${-r * 0.98} ${-r * 0.15} Z`}
          fill={color} stroke={INK} strokeWidth={sw} strokeLinejoin="round"
        />
      );
    case "buzz":
      return (
        <path d={`M ${-r * 0.97} ${-r * 0.25} A ${r} ${r} 0 0 1 ${r * 0.97} ${-r * 0.25} Q 0 ${-r * 0.62} ${-r * 0.97} ${-r * 0.25} Z`}
          fill={color} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
      );
    case "curly": {
      const bumps = [] as React.ReactNode[];
      for (let i = 0; i < 9; i++) {
        const a = Math.PI * (1.05 + (i / 8) * 0.9);
        bumps.push(<circle key={i} cx={Math.cos(a) * r * 0.92} cy={Math.sin(a) * r * 0.92} r={r * 0.24} fill={color} stroke={INK} strokeWidth={sw} />);
      }
      return (
        <g>
          {bumps}
          <path d={`M ${-r * 0.9} ${-r * 0.3} A ${r * 0.95} ${r * 0.95} 0 0 1 ${r * 0.9} ${-r * 0.3} Z`} fill={color} />
        </g>
      );
    }
    case "swimcap":
      return (
        <g>
          <path d={`M ${-r * 1.0} ${-r * 0.1} A ${r * 1.02} ${r * 1.08} 0 0 1 ${r * 1.0} ${-r * 0.1} Q 0 ${-r * 0.42} ${-r * 1.0} ${-r * 0.1} Z`}
            fill={accent} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
          <path d={`M ${-r * 0.35} ${-r * 0.75} q ${r * 0.18} ${-r * 0.18} ${r * 0.36} 0 q ${r * 0.18} ${r * 0.18} ${r * 0.36} 0`} stroke="#fff" strokeWidth={sw * 0.9} fill="none" strokeLinecap="round" />
        </g>
      );
    case "cap":
      return (
        <g>
          <path d={`M ${-r * 0.98} ${-r * 0.3} A ${r} ${r} 0 0 1 ${r * 0.98} ${-r * 0.3} Z`} fill={accent} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
          <path d={`M ${r * 0.2} ${-r * 0.32} Q ${r * 1.0} ${-r * 0.4} ${r * 1.45} ${-r * 0.2} L ${r * 0.9} ${-r * 0.22} Z`} fill={accent} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
          <circle cx={0} cy={-r * 0.98} r={r * 0.08} fill={INK} />
        </g>
      );
    case "beanie":
      return (
        <g>
          <path d={`M ${-r * 0.98} ${-r * 0.32} A ${r} ${r * 1.02} 0 0 1 ${r * 0.98} ${-r * 0.32} Z`} fill={accent} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
          <rect x={-r * 1.02} y={-r * 0.5} width={r * 2.04} height={r * 0.28} rx={r * 0.08} fill={accent} stroke={INK} strokeWidth={sw} />
          <path d={`M ${-r * 0.5} ${-r * 0.5} v ${r * 0.28} M 0 ${-r * 0.5} v ${r * 0.28} M ${r * 0.5} ${-r * 0.5} v ${r * 0.28}`} stroke={INK} strokeWidth={sw * 0.5} opacity={0.4} />
          {/* white hair poking out at the sides */}
          <path d={`M ${-r * 1.0} ${-r * 0.22} q ${-r * 0.08} ${r * 0.25} ${r * 0.08} ${r * 0.35} M ${r * 1.0} ${-r * 0.22} q ${r * 0.08} ${r * 0.25} ${-r * 0.08} ${r * 0.35}`} stroke={color} strokeWidth={sw * 1.6} fill="none" strokeLinecap="round" />
        </g>
      );
    case "sidepart":
      return (
        <path
          d={`M ${-r * 0.97} ${-r * 0.15} Q ${-r * 1.05} ${-r * 1.05} ${r * 0.05} ${-r * 1.08} Q ${r * 1.05} ${-r * 1.05} ${r * 0.97} ${-r * 0.15}
              Q ${r * 0.85} ${-r * 0.55} ${r * 0.25} ${-r * 0.7} L ${-r * 0.2} ${-r * 0.62} Q ${-r * 0.75} ${-r * 0.55} ${-r * 0.97} ${-r * 0.15} Z`}
          fill={color} stroke={INK} strokeWidth={sw} strokeLinejoin="round"
        />
      );
    case "visor":
      return (
        <g>
          <path d={`M ${-r * 0.97} ${-r * 0.25} Q ${-r * 0.9} ${-r * 0.95} 0 ${-r * 1.02} Q ${r * 0.9} ${-r * 0.95} ${r * 0.97} ${-r * 0.25} Q 0 ${-r * 0.6} ${-r * 0.97} ${-r * 0.25} Z`} fill={color} stroke={INK} strokeWidth={sw} />
          <rect x={-r * 1.02} y={-r * 0.55} width={r * 2.04} height={r * 0.2} rx={r * 0.06} fill={accent} stroke={INK} strokeWidth={sw} />
          <path d={`M ${-r * 0.2} ${-r * 0.42} Q ${r * 0.8} ${-r * 0.5} ${r * 1.35} ${-r * 0.28} L ${r * 0.8} ${-r * 0.3} Z`} fill={accent} stroke={INK} strokeWidth={sw} strokeLinejoin="round" />
        </g>
      );
    default:
      return null;
  }
};

export const Goggles: React.FC<{ r: number; kind: "taped" | "new"; onForehead?: boolean }> = ({ r, kind, onForehead = true }) => {
  const y = onForehead ? -r * 0.52 : -r * 0.02;
  const lens = kind === "taped" ? "#8fd3e8" : "#5ad1ff";
  const sw = r * 0.06;
  return (
    <g>
      <line x1={-r * 1.0} y1={y} x2={r * 1.0} y2={y} stroke={kind === "taped" ? "#2b2b36" : "#ff4d6d"} strokeWidth={r * 0.1} />
      {[-1, 1].map((s) => (
        <g key={s}>
          <ellipse cx={s * r * 0.36} cy={y} rx={r * 0.27} ry={r * 0.19} fill={lens} fillOpacity={onForehead ? 1 : 0.45} stroke={INK} strokeWidth={sw} />
          <ellipse cx={s * r * 0.36 - r * 0.07} cy={y - r * 0.06} rx={r * 0.07} ry={r * 0.04} fill="#fff" opacity={0.8} />
        </g>
      ))}
      {kind === "taped" && (
        <g>
          {/* crack through the left lens */}
          <path d={`M ${-r * 0.55} ${y - r * 0.12} L ${-r * 0.4} ${y - r * 0.02} L ${-r * 0.32} ${y - r * 0.1} L ${-r * 0.18} ${y + r * 0.1}`} stroke={INK} strokeWidth={sw * 0.6} fill="none" />
          {/* black tape on the bridge, wrapped three times */}
          <rect x={-r * 0.14} y={y - r * 0.13} width={r * 0.28} height={r * 0.26} rx={r * 0.03} fill="#111" stroke={INK} strokeWidth={sw * 0.6} />
          <path d={`M ${-r * 0.06} ${y - r * 0.13} v ${r * 0.26} M ${r * 0.04} ${y - r * 0.13} v ${r * 0.26}`} stroke="#444" strokeWidth={sw * 0.5} />
        </g>
      )}
    </g>
  );
};

export const Person: React.FC<PersonProps> = (p) => {
  const tall = p.tall ?? 1;
  const bulk = p.bulk ?? 1;
  const limbW = 15 * (p.limb ?? 1);
  const span = p.armSpan ?? 1;
  const R = 46;
  const legLen = 150 * tall;
  const torsoH = 125 * Math.sqrt(tall);
  const shW = 56 * bulk;
  const hipW = 40 * Math.max(0.85, bulk * 0.85);
  const hipY = -legLen;
  const shY = hipY - torsoH;
  const headY = shY - 16 - R;
  const top = p.top ?? "none";
  const bottom = p.bottom ?? "jammers";
  const torsoFill = top === "none" ? p.skin : p.topColor ?? "#ccc";
  const sleeveColor = top === "tshirt" || top === "polo" || top === "raincoat" || top === "shirt" || top === "wetsuit" || top === "hoodie" ? p.topColor : undefined;
  const legColor = bottom === "pants" || bottom === "wetsuit" ? p.bottomColor ?? "#334" : p.skin;
  const armLen = 128 * span * Math.sqrt(tall);
  const pose = p.armPose ?? "down";

  // ---- live motion
  const frame = useCurrentFrame();
  const fr = p.still ? 0 : frame;
  const seed = p.seed ?? [...(p.skin + (p.hair ?? "") + (p.topColor ?? ""))].reduce((a, c) => a + c.charCodeAt(0), 0) % 97;
  const walk = p.walk ?? 0;
  const ph = fr * 0.26 * Math.max(walk, 0.0001) + seed;
  const laughing = p.expression === "laugh";
  const breath = Math.sin(fr / 19 + seed) * 2.4;
  const bob = p.still ? 0 : breath + (laughing ? -Math.abs(Math.sin(fr / 3.1 + seed)) * 7 : 0) + (walk ? -Math.abs(Math.sin(ph)) * 7 : 0);
  const tilt = p.still ? 0 : laughing ? Math.sin(fr / 3.1 + seed) * 5 - 4 : Math.sin(fr / 47 + seed) * 2 + (p.talk ? Math.sin(fr / 9 + seed) * 2.5 : 0);
  const blinkCycle = (fr + seed * 37) % 117;
  const blink = !p.still && (blinkCycle < 3 || (seed % 3 === 0 && blinkCycle > 9 && blinkCycle < 12));
  const talkAmt = p.talk && !p.still ? Math.max(0, Math.sin(fr * 0.85 + seed) * 0.6 + Math.sin(fr * 1.9 + seed * 2) * 0.5) : 0;
  const sway = (k: number) => (p.still ? 0 : Math.sin(fr / 23 + seed + k) * 3);
  const swing = (side: number) => (walk ? Math.sin(ph + (side > 0 ? Math.PI : 0)) : 0);

  // hands
  const down = (side: number): [[number, number], [number, number]] => {
    const sw = -swing(side) * 34 * Math.min(1, walk);
    return [[side * (shW + 14 * span) + sw * 0.5, shY + armLen * 0.5 + sway(side)], [side * (shW + 22 * span) + sw, shY + armLen + sway(side + 1)]];
  };
  const poseArm = (side: number): [[number, number], [number, number]] => {
    switch (pose) {
      case "hips": return [[side * (shW + 38), shY + 60], [side * (shW + 6), hipY - 8]];
      case "crossed": return side < 0 ? [[-shW - 10, shY + 70], [shW * 0.45, shY + 62]] : [[shW + 10, shY + 76], [-shW * 0.45, shY + 70]];
      case "raise": return [[side * (shW + 34), shY - 58 + sway(side) * 2], [side * (shW + 18 + sway(side) * 4), shY - armLen + 6]];
      case "spread": return [[side * (shW + armLen * 0.5), shY + 6 + sway(side)], [side * (shW + armLen), shY + 4 + sway(side) * 1.5]];
      case "point": return side > 0 ? [[shW + armLen * 0.5, shY + 14], [shW + armLen * 0.98, shY + 4 + sway(2)]] : down(side);
      case "reach": return [[side * (shW + 18), shY + armLen * 0.35], [side * (shW * 0.3) , shY + armLen * 0.6]];
      case "wave": {
        if (side < 0) return down(side);
        const w = Math.sin(fr / 4) * 26;
        return [[shW + 46, shY - 40], [shW + 40 + w, shY - armLen + 10]];
      }
      case "phone": return side < 0 ? [[-shW - 30, shY + 50], [-R * 1.05, headY + R * 0.25]] : down(side);
      case "throw": {
        if (side < 0) return down(side);
        const t = Math.min(1, Math.max(0, (fr - (p.t0 ?? 0)) / 10));
        const a = -2.6 + t * 2.4; // from behind the head to forward
        return [[shW + Math.cos(a) * armLen * 0.5 + 10, shY + Math.sin(a) * armLen * 0.5], [shW + Math.cos(a) * armLen + 10, shY + Math.sin(a) * armLen]];
      }
      case "swim": {
        const a = fr * 0.2 + seed + (side > 0 ? Math.PI : 0);
        const hx = side * shW * 0.4 + Math.cos(a) * armLen * 0.95;
        const hy = shY + 10 - Math.sin(a) * armLen * 0.95;
        return [[(side * (shW - 4) + hx) / 2 + Math.sin(a) * 14, (shY + 10 + hy) / 2], [hx, hy]];
      }
      default: return down(side);
    }
  };
  const [elbowL, handL] = poseArm(-1);
  const [elbowR, handR] = poseArm(1);

  const arm = (side: number, elbow: [number, number], hand: [number, number], key: string) => {
    const sx = side * (shW - limbW * 0.3);
    const sy = shY + limbW * 0.6;
    const d = `M ${sx} ${sy} L ${elbow[0]} ${elbow[1]} L ${hand[0]} ${hand[1]}`;
    return (
      <g key={key}>
        <path d={d} stroke={INK} strokeWidth={limbW + 7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d={d} stroke={p.skin} strokeWidth={limbW} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        {sleeveColor && (
          <path
            d={`M ${sx} ${sy} L ${sx + (elbow[0] - sx) * (top === "tshirt" || top === "polo" ? 0.45 : 1)} ${sy + (elbow[1] - sy) * (top === "tshirt" || top === "polo" ? 0.45 : 1)}${top === "raincoat" || top === "shirt" || top === "wetsuit" || top === "hoodie" ? ` L ${elbow[0] + (hand[0] - elbow[0]) * 0.85} ${elbow[1] + (hand[1] - elbow[1]) * 0.85}` : ""}`}
            stroke={sleeveColor} strokeWidth={limbW + 6} fill="none" strokeLinecap="round" strokeLinejoin="round"
          />
        )}
        <circle cx={hand[0]} cy={hand[1]} r={limbW * 0.75} fill={p.skin} stroke={INK} strokeWidth={4} />
      </g>
    );
  };

  const leg = (side: number) => {
    const x0 = side * hipW * 0.5;
    const kickX = p.kick ? Math.sin(fr * 0.55 + (side > 0 ? Math.PI : 0)) * 22 : 0;
    const x1 = side * hipW * 0.62 + swing(side) * 40 * Math.min(1, walk) + kickX;
    const lift = walk ? Math.max(0, -Math.cos(ph + (side > 0 ? Math.PI : 0))) * 16 : 0;
    const y1 = -8 - lift;
    const hy = hipY + bob;
    return (
      <g key={`leg${side}`}>
        <line x1={x0} y1={hy} x2={x1} y2={y1} stroke={INK} strokeWidth={limbW + 9} strokeLinecap="round" />
        <line x1={x0} y1={hy} x2={x1} y2={y1} stroke={legColor} strokeWidth={limbW + 2} strokeLinecap="round" />
        <ellipse cx={x1 + side * 10} cy={y1 + 2} rx={22} ry={10} fill={p.shoes ?? p.skin} stroke={INK} strokeWidth={4} />
      </g>
    );
  };

  const torsoPath = `M ${-shW} ${shY + 8} Q ${-shW} ${shY} ${-shW + 10} ${shY} L ${shW - 10} ${shY} Q ${shW} ${shY} ${shW} ${shY + 8}
    L ${hipW} ${hipY + 6} Q ${hipW} ${hipY + 14} ${hipW - 8} ${hipY + 14} L ${-hipW + 8} ${hipY + 14} Q ${-hipW} ${hipY + 14} ${-hipW} ${hipY + 6} Z`;

  return (
    <g>
      {/* contact shadow */}
      <ellipse cx={0} cy={2} rx={70 * Math.max(1, bulk * 0.9)} ry={12} fill="rgba(20,10,30,0.28)" />
      {[-1, 1].map(leg)}
      <g transform={`translate(0 ${bob})`}>
      {/* swim shorts / shorts over the top of the legs */}
      {(bottom === "jammers" || bottom === "shorts") && (
        <path
          d={`M ${-hipW - 4} ${hipY - 6} L ${hipW + 4} ${hipY - 6} L ${hipW * 0.95 + (bottom === "shorts" ? 6 : 2)} ${hipY + (bottom === "jammers" ? 70 : 58)}
              L ${4} ${hipY + (bottom === "jammers" ? 70 : 58)} L 0 ${hipY + 22} L ${-4} ${hipY + (bottom === "jammers" ? 70 : 58)}
              L ${-hipW * 0.95 - (bottom === "shorts" ? 6 : 2)} ${hipY + (bottom === "jammers" ? 70 : 58)} Z`}
          fill={p.bottomColor ?? "#222"} stroke={INK} strokeWidth={5} strokeLinejoin="round"
        />
      )}
      {pose !== "crossed" && arm(-1, elbowL, handL, "al")}
      {pose !== "crossed" && arm(1, elbowR, handR, "ar")}
      {/* torso */}
      <path d={torsoPath} fill={torsoFill} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
      {top === "none" && (
        <g opacity={0.35}>
          <path d={`M ${-shW * 0.45} ${shY + 34} q ${shW * 0.22} ${12} ${shW * 0.42} 0 M ${shW * 0.03} ${shY + 34} q ${shW * 0.22} ${12} ${shW * 0.42} 0`} stroke={INK} strokeWidth={3} fill="none" />
          <line x1={0} y1={shY + 50} x2={0} y2={hipY - 14} stroke={INK} strokeWidth={2.5} />
        </g>
      )}
      {top === "tank" && (
        <path d={`M ${-shW * 0.35} ${shY} Q 0 ${shY + 34} ${shW * 0.35} ${shY}`} fill={p.skin} stroke={INK} strokeWidth={4} />
      )}
      {(top === "polo" || top === "shirt") && (
        <g>
          <path d={`M ${-16} ${shY} L 0 ${shY + 22} L 16 ${shY} L 10 ${shY - 6} L 0 ${shY + 8} L -10 ${shY - 6} Z`} fill={p.topAccent ?? "#fff"} stroke={INK} strokeWidth={3} />
          {top === "shirt" && p.topAccent && <path d={`M -6 ${shY + 18} L 6 ${shY + 18} L 9 ${shY + 80} L 0 ${shY + 92} L -9 ${shY + 80} Z`} fill={p.topAccent} stroke={INK} strokeWidth={3} />}
        </g>
      )}
      {top === "raincoat" && (
        <g>
          <line x1={0} y1={shY + 4} x2={0} y2={hipY + 12} stroke={INK} strokeWidth={4} />
          {[0.25, 0.5, 0.75].map((k) => <circle key={k} cx={8} cy={shY + torsoH * k} r={4} fill={INK} />)}
        </g>
      )}
      {top === "wetsuit" && (
        <path d={`M -4 ${shY + 2} L -4 ${shY + torsoH * 0.55}`} stroke={p.topAccent ?? "#3ad"} strokeWidth={5} />
      )}
      {top === "hoodie" && (
        <path d={`M ${-shW * 0.55} ${shY + 2} Q 0 ${shY + 40} ${shW * 0.55} ${shY + 2}`} fill="none" stroke={INK} strokeWidth={4} />
      )}
      {p.label && (
        <text x={0} y={shY + torsoH * 0.55} textAnchor="middle" fontFamily="DejaVu Sans, Arial" fontWeight={700} fontSize={20} fill={p.topAccent ?? "#fff"}>
          {p.label}
        </text>
      )}
      {p.lanyard && (
        <g>
          <path d={`M -18 ${shY + 2} L 0 ${shY + 56} L 18 ${shY + 2}`} stroke={p.lanyard} strokeWidth={5} fill="none" />
          <rect x={-14} y={shY + 54} width={28} height={36} rx={4} fill="#fff" stroke={INK} strokeWidth={3} />
          <rect x={-9} y={shY + 60} width={18} height={10} fill={p.lanyard} />
        </g>
      )}
      {p.whistle && (
        <g>
          <path d={`M -18 ${shY + 2} Q 0 ${shY + 50} 18 ${shY + 2}`} stroke="#e23" strokeWidth={4} fill="none" />
          <rect x={-8} y={shY + 36} width={22} height={12} rx={5} fill="#cfd4da" stroke={INK} strokeWidth={3} />
        </g>
      )}
      {pose === "crossed" && (
        <g>
          {arm(-1, elbowL, handL, "al")}
          {arm(1, elbowR, handR, "ar")}
        </g>
      )}
      {/* neck + head */}
      <rect x={-11} y={shY - 18} width={22} height={22} fill={p.skin} stroke={INK} strokeWidth={5} />
      <g transform={`rotate(${tilt} 0 ${shY}) translate(0 ${headY})`}>
        {p.beard && (
          <path d={`M ${-R * 0.92} ${R * 0.05} Q ${-R * 0.9} ${R * 1.25} 0 ${R * 1.32} Q ${R * 0.9} ${R * 1.25} ${R * 0.92} ${R * 0.05} Z`} fill={p.beard} stroke={INK} strokeWidth={R * 0.08} />
        )}
        <circle cx={0} cy={0} r={R} fill={p.skin} stroke={INK} strokeWidth={R * 0.12} />
        {p.beard && (
          <path d={`M ${-R * 0.8} ${R * 0.25} Q ${-R * 0.6} ${R * 1.15} 0 ${R * 1.2} Q ${R * 0.6} ${R * 1.15} ${R * 0.8} ${R * 0.25} Q ${R * 0.4} ${R * 0.55} 0 ${R * 0.55} Q ${-R * 0.4} ${R * 0.55} ${-R * 0.8} ${R * 0.25} Z`} fill={p.beard} />
        )}
        {p.freckles && [-1, 1].map((s) => [0, 1, 2].map((k) => <circle key={`${s}${k}`} cx={s * (R * 0.42 + k * 5)} cy={R * 0.22 + (k % 2) * 5} r={2.2} fill="#b0643c" opacity={0.7} />))}
        <Face r={R} e={p.expression ?? "neutral"} skin={p.skin} blink={blink && !p.gogglesOnEyes} talk={talkAmt} lookX={p.lookX ?? 0} />
        {p.mustache && (
          <path d={`M ${-R * 0.32} ${R * 0.36} Q ${-R * 0.1} ${R * 0.22} 0 ${R * 0.32} Q ${R * 0.1} ${R * 0.22} ${R * 0.32} ${R * 0.36} Q ${R * 0.1} ${R * 0.42} 0 ${R * 0.36} Q ${-R * 0.1} ${R * 0.42} ${-R * 0.32} ${R * 0.36} Z`} fill={p.mustache} stroke={INK} strokeWidth={R * 0.04} />
        )}
        {p.glasses && (
          <g fill="none" stroke={INK} strokeWidth={R * 0.06}>
            <rect x={-R * 0.6} y={-R * 0.2} width={R * 0.48} height={R * 0.36} rx={R * 0.08} />
            <rect x={R * 0.12} y={-R * 0.2} width={R * 0.48} height={R * 0.36} rx={R * 0.08} />
            <line x1={-R * 0.12} y1={-R * 0.08} x2={R * 0.12} y2={-R * 0.08} />
          </g>
        )}
        {p.tears && [-1, 1].map((side) => (
          <path key={`t${side}`} d={`M ${side * R * 0.36} ${R * 0.14} q ${-R * 0.07} ${R * 0.16} 0 ${R * 0.24} q ${R * 0.07} ${-R * 0.08} 0 ${-R * 0.24} Z`} fill="#7fd0ff" stroke={INK} strokeWidth={R * 0.03} />
        ))}
        {p.bandage && (
          <g transform={`translate(${R * 0.5} ${-R * 0.45}) rotate(-25)`}>
            <rect x={-R * 0.22} y={-R * 0.08} width={R * 0.44} height={R * 0.16} rx={R * 0.05} fill="#f3d2a6" stroke={INK} strokeWidth={R * 0.04} />
          </g>
        )}
        <Hair r={R} style={p.hairStyle ?? "bald"} color={p.hair ?? "#222"} accent={p.hairAccent ?? "#333"} />
        {p.goggles && <Goggles r={R} kind={p.goggles} onForehead={!p.gogglesOnEyes} />}
      </g>
      {p.leftHand && <g transform={`translate(${handL[0]} ${handL[1]})`}>{p.leftHand}</g>}
      {p.rightHand && <g transform={`translate(${handR[0]} ${handR[1]})`}>{p.rightHand}</g>}
      </g>
    </g>
  );
};
