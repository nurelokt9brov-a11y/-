import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame } from "remotion";

// Shared building blocks for "Hold Your Breath" (16:9, 1920x1080).
// Look rules from the reference analysis: lifted blacks (never pure black),
// soft light, one colour mood per part, slow push-ins on most shots.

export const W = 1920;
export const H = 1080;

// ---------------------------------------------------------------- camera
export const Cam: React.FC<{
  dur: number;
  z?: [number, number];
  x?: [number, number];
  y?: [number, number];
  origin?: string;
  children: React.ReactNode;
}> = ({ dur, z = [1, 1.08], x = [0, 0], y = [0, 0], origin = "50% 50%", children }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, Math.max(1, dur)], [0, 1], { extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const s = z[0] + (z[1] - z[0]) * t;
  const tx = x[0] + (x[1] - x[0]) * t;
  const ty = y[0] + (y[1] - y[0]) * t;
  return (
    <AbsoluteFill style={{ transform: `translate(${tx}px, ${ty}px) scale(${s})`, transformOrigin: origin }}>{children}</AbsoluteFill>
  );
};

// Full-frame SVG layer in 1920x1080 coordinates.
export const Layer: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "visible", ...style }}>
    {children}
  </svg>
);

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.5 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(5,8,20,${strength}) 100%)` }} />
);

export const Flash: React.FC<{ at: number[]; color?: string }> = ({ at, color = "#eaf4ff" }) => {
  const f = useCurrentFrame();
  const o = Math.max(0, ...at.map((a) => interpolate(f, [a, a + 2, a + 10], [0, 0.85, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  return <AbsoluteFill style={{ background: color, opacity: o }} />;
};

// ---------------------------------------------------------------- underwater
export const Underwater: React.FC<{ darkness?: number; lookUp?: boolean; flashAt?: number[] }> = ({ darkness = 0, lookUp = false, flashAt = [] }) => {
  const f = useCurrentFrame();
  const flash = Math.max(0, ...flashAt.map((a) => interpolate(f, [a, a + 2, a + 14], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })));
  const rays = [0, 1, 2, 3, 4, 5].map((i) => {
    const cx = 260 + i * 300 + Math.sin(f / 40 + i) * 40;
    const w = 90 + (i % 3) * 50;
    return (
      <polygon key={i} points={`${cx - w * 0.3},-20 ${cx + w * 0.3},-20 ${cx + w + 120},${H + 40} ${cx - w + 40},${H + 40}`}
        fill="#9fe3ff" opacity={(0.06 + 0.03 * Math.sin(f / 25 + i * 1.7)) * (1 - darkness) + flash * 0.15} />
    );
  });
  const motes = Array.from({ length: 70 }).map((_, i) => {
    const x = random(`mx${i}`) * W;
    const y0 = random(`my${i}`) * H;
    const y = (y0 - f * (0.3 + random(`ms${i}`) * 0.5) + H * 10) % H;
    return <circle key={i} cx={x + Math.sin(f / 30 + i) * 6} cy={y} r={1.5 + random(`mr${i}`) * 2.5} fill="#cdeeff" opacity={0.25 * (1 - darkness * 0.7)} />;
  });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: lookUp ? "linear-gradient(180deg, #3f7fa3 0%, #1a3d5e 30%, #0d1f36 70%, #0a1628 100%)" : "linear-gradient(180deg, #1c4f72 0%, #12304d 45%, #0b1a30 100%)" }} />
      <Layer>
        {lookUp && (
          <g>
            <path d={`M 0 0 L ${W} 0 L ${W} 140 ${Array.from({ length: 25 }).map((_, i) => `L ${W - i * 80} ${130 + Math.sin(f / 12 + i * 0.9) * 18}`).join(" ")} L 0 140 Z`}
              fill="#7cc4e6" opacity={0.35 + flash * 0.5} />
            {Array.from({ length: 14 }).map((_, i) => (
              <path key={i} d={`M ${i * 150 - 40} ${60 + (i % 3) * 25} q 40 ${-14 + Math.sin(f / 10 + i) * 8} 80 0`} stroke="#e6f7ff" strokeWidth={4} fill="none" opacity={0.35 + flash * 0.5} />
            ))}
          </g>
        )}
        {rays}
        {motes}
      </Layer>
      <AbsoluteFill style={{ background: "#eaf6ff", opacity: flash * 0.35 }} />
      <AbsoluteFill style={{ background: "#060c18", opacity: darkness * 0.75 }} />
    </AbsoluteFill>
  );
};

export const Bubbles: React.FC<{ x: number; y: number; count?: number; spread?: number; seed?: string }> = ({ x, y, count = 14, spread = 30, seed = "b" }) => {
  const f = useCurrentFrame();
  return (
    <Layer>
      {Array.from({ length: count }).map((_, i) => {
        const period = 50 + random(`${seed}p${i}`) * 60;
        const phase = random(`${seed}ph${i}`) * period;
        const t = ((f + phase) % period) / period;
        const by = y - t * 420;
        const bx = x + (random(`${seed}x${i}`) - 0.5) * spread + Math.sin(t * 9 + i) * 10;
        const r = 3 + random(`${seed}r${i}`) * 9 * (0.6 + t);
        return <circle key={i} cx={bx} cy={by} r={r} fill="none" stroke="#e8f8ff" strokeWidth={2.5} opacity={0.75 * (1 - t)} />;
      })}
    </Layer>
  );
};

// ---------------------------------------------------------------- storm beach
export const Rain: React.FC<{ density?: number; opacity?: number }> = ({ density = 160, opacity = 0.4 }) => {
  const f = useCurrentFrame();
  return (
    <Layer>
      {Array.from({ length: density }).map((_, i) => {
        const x0 = random(`rx${i}`) * (W + 300);
        const sp = 38 + random(`rs${i}`) * 20;
        const y = ((random(`ry${i}`) * H + f * sp) % (H + 200)) - 100;
        const x = x0 - (y + 100) * 0.25;
        const len = 30 + random(`rl${i}`) * 40;
        return <line key={i} x1={x} y1={y} x2={x - len * 0.25} y2={y + len} stroke="#dfe8f2" strokeWidth={2} opacity={opacity} />;
      })}
    </Layer>
  );
};

const waveLine = (f: number, y: number, amp: number, len: number, speed: number, phase: number) => {
  const pts: string[] = [];
  for (let x = -40; x <= W + 40; x += 40) pts.push(`${x},${y + Math.sin(x / len + f * speed + phase) * amp}`);
  return pts.join(" ");
};

export const StormSky: React.FC<{ flashAt?: number[] }> = ({ flashAt = [] }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #353c4a 0%, #4b5463 45%, #69727f 100%)" }} />
      <Layer>
        {Array.from({ length: 9 }).map((_, i) => (
          <ellipse key={i} cx={((i * 260 + f * (0.6 + (i % 3) * 0.3)) % (W + 600)) - 300} cy={80 + (i % 4) * 70} rx={260 + (i % 3) * 80} ry={60 + (i % 2) * 30} fill="#2b313c" opacity={0.55} />
        ))}
      </Layer>
      <Flash at={flashAt} />
    </AbsoluteFill>
  );
};

export const StormSea: React.FC<{ horizon?: number; bottom?: number; big?: boolean }> = ({ horizon = 520, bottom = H + 20, big = false }) => {
  const f = useCurrentFrame();
  const rows = big ? 7 : 5;
  return (
    <Layer>
      <rect x={0} y={horizon} width={W} height={bottom - horizon} fill="#2c4656" />
      {Array.from({ length: rows }).map((_, i) => {
        const y = horizon + 12 + (i * (bottom - horizon)) / rows;
        const amp = (big ? 18 : 6) + i * (big ? 10 : 4);
        return (
          <g key={i}>
            <polygon points={`${waveLine(f, y, amp, 70 + i * 25, 0.08 + i * 0.01, i)} ${W + 40},${bottom} -40,${bottom}`} fill={i % 2 ? "#34525f" : "#2a4351"} />
            <polyline points={waveLine(f, y, amp, 70 + i * 25, 0.08 + i * 0.01, i)} stroke="#cfdde3" strokeWidth={3 + i} fill="none" opacity={0.35} />
          </g>
        );
      })}
    </Layer>
  );
};

export const Sand: React.FC<{ top?: number }> = ({ top = 800 }) => (
  <Layer>
    <path d={`M 0 ${top} Q ${W / 2} ${top - 30} ${W} ${top} L ${W} ${H} L 0 ${H} Z`} fill="#857b6c" />
    <path d={`M 0 ${top} Q ${W / 2} ${top - 30} ${W} ${top} L ${W} ${top + 26} Q ${W / 2} ${top - 4} 0 ${top + 26} Z`} fill="#6e6658" />
  </Layer>
);

export const Boat: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <g>
    {children}
    <path d="M -230 -40 L 230 -40 L 190 40 Q 0 70 -190 40 Z" fill="#f2f2f2" stroke="#1b1b25" strokeWidth={7} strokeLinejoin="round" />
    <path d="M -224 -28 L 224 -28 L 214 -6 L -214 -6 Z" fill="#ff6b35" />
    <text x={0} y={30} textAnchor="middle" fontFamily="DejaVu Sans, Arial" fontWeight={800} fontSize={34} fill="#d62839">RESCUE</text>
  </g>
);

// ---------------------------------------------------------------- academy pool (bright, part 2 mood)
export const AcademyPool: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #d9f1fb 0%, #bfe6f5 50%, #a9dcef 100%)" }} />
      <Layer>
        {/* back wall windows */}
        {Array.from({ length: 6 }).map((_, i) => (
          <g key={i}>
            <rect x={90 + i * 300} y={70} width={220} height={250} rx={10} fill="#f6fcff" stroke="#8fb8cc" strokeWidth={6} />
            <line x1={200 + i * 300} y1={70} x2={200 + i * 300} y2={320} stroke="#8fb8cc" strokeWidth={5} />
            <polygon points={`${110 + i * 300},${300} ${170 + i * 300},${90} ${210 + i * 300},${90} ${150 + i * 300},${300}`} fill="#ffffff" opacity={0.6} />
          </g>
        ))}
        <rect x={560} y={350} width={800} height={70} rx={8} fill="#1f4e8c" />
        <text x={960} y={398} textAnchor="middle" fontFamily="DejaVu Sans, Arial" fontWeight={800} fontSize={40} fill="#fff" letterSpacing={6}>BLUE HARBOR ACADEMY</text>
        {/* far deck + water */}
        <rect x={0} y={450} width={W} height={40} fill="#eef4f6" />
        <rect x={0} y={490} width={W} height={330} fill="#3cc0e0" />
        {Array.from({ length: 6 }).map((_, i) => (
          <path key={`c${i}`} d={`M ${-100 + ((i * 400 + f * 2) % 2200)} ${540 + i * 45} q 60 -12 120 0 q 60 12 120 0`} stroke="#bff0ff" strokeWidth={5} fill="none" opacity={0.7} />
        ))}
        {/* lane ropes */}
        {Array.from({ length: 5 }).map((_, i) => {
          const y = 520 + i * 70;
          return (
            <g key={`l${i}`}>
              {Array.from({ length: 64 }).map((__, k) => (
                <circle key={k} cx={k * 31} cy={y + Math.sin(f / 15 + k / 3) * 2} r={7} fill={k % 8 < 2 ? "#e63946" : k % 8 < 4 ? "#ffffff" : "#1f4e8c"} />
              ))}
            </g>
          );
        })}
        {/* near deck */}
        <rect x={0} y={820} width={W} height={260} fill="#f3f6f7" />
        {Array.from({ length: 16 }).map((_, i) => <line key={`t${i}`} x1={i * 130} y1={820} x2={i * 130 - 60} y2={H} stroke="#d5dde0" strokeWidth={3} />)}
        <line x1={0} y1={880} x2={W} y2={880} stroke="#d5dde0" strokeWidth={3} />
        <rect x={0} y={815} width={W} height={12} fill="#1f4e8c" />
      </Layer>
    </AbsoluteFill>
  );
};

// Big in-world number, the way the reference puts stats into the scene.
export const BigNumber: React.FC<{ text: string; x?: number; y?: number; size?: number; color?: string; at?: number }> = ({ text, x = W / 2, y = H / 2, size = 220, color = "#ffffff", at = 0 }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [at, at + 6, at + 10], [1.4, 0.96, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const o = interpolate(f, [at, at + 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${s})`, opacity: o, fontFamily: "DejaVu Sans Mono, monospace", fontWeight: 700, fontSize: size, color, letterSpacing: 6, textShadow: `0 0 40px ${color}88, 0 8px 0 rgba(10,20,40,0.6)` }}>
      {text}
    </div>
  );
};
