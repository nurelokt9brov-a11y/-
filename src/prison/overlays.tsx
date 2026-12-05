import React from "react";
import { AbsoluteFill, interpolate, spring, Easing } from "remotion";

// 2D graphics over the 3D shots (60 fps timing).
const FPS = 60;
export const font = "MontserratLocal, sans-serif";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const OUT = (r = 6, c = "#16121c") =>
  [
    ...Array.from({ length: 20 }, (_, i) => {
      const a = (i / 20) * Math.PI * 2;
      return `${(Math.cos(a) * r).toFixed(1)}px ${(Math.sin(a) * r).toFixed(1)}px 0 ${c}`;
    }),
    "0 12px 18px rgba(0,0,0,0.45)",
  ].join(", ");

const pop = (f: number, at: number, d = 12, s = 220) => spring({ frame: f - at, fps: FPS, config: { damping: d, stiffness: s } });

// big number that counts up, with a label under it
export const Counter: React.FC<{ f: number; at: number; to: number; label: string; top?: number; color?: string; dur?: number; prefix?: string; suffix?: string }> = ({ f, at, to, label, top = 230, color = "#ffd34d", dur = 40, prefix = "", suffix = "" }) => {
  if (f < at) return null;
  const s = pop(f, at);
  const v = Math.round(interpolate(f, [at, at + dur], [0, to], { ...clamp, easing: Easing.out(Easing.cubic) }));
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top, width: "100%", textAlign: "center", transform: `scale(${0.5 + 0.5 * s}) rotate(${(1 - s) * -8}deg)`, opacity: Math.min(1, s * 1.5) }}>
        <div style={{ fontFamily: font, fontWeight: 900, fontSize: 210, lineHeight: 1, color, textShadow: OUT(9) }}>
          {prefix}
          {v.toLocaleString("en-US")}
          {suffix}
        </div>
        <div style={{ fontFamily: font, fontWeight: 900, fontSize: 70, color: "#fff", textShadow: OUT(7), marginTop: 6, letterSpacing: 3 }}>{label}</div>
      </div>
    </AbsoluteFill>
  );
};

export const Title: React.FC<{ f: number; at: number; text: string; top?: number; size?: number; color?: string; until?: number; sub?: string }> = ({ f, at, text, top = 300, size = 120, color = "#fff", until = 1e9, sub }) => {
  if (f < at || f > until + 12) return null;
  const s = pop(f, at, 11, 240);
  const o = interpolate(f, [until, until + 12], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o }}>
      <div style={{ position: "absolute", top, width: "100%", textAlign: "center", fontFamily: font, fontWeight: 900, fontSize: size, color, textShadow: OUT(8), transform: `scale(${0.4 + 0.6 * s})`, lineHeight: 1.05 }}>
        {text}
        {sub && <div style={{ fontSize: size * 0.42, color: "#fff", marginTop: 10 }}>{sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// rubber stamp slam: starts huge and transparent, slams down with a shake
export const Stamp: React.FC<{ f: number; at: number; text: string; top?: number; color?: string; size?: number; rot?: number }> = ({ f, at, text, top = 330, color = "#e3262b", size = 150, rot = -10 }) => {
  if (f < at) return null;
  const k = interpolate(f, [at, at + 7], [2.6, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const o = interpolate(f, [at, at + 5], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top, width: "100%", display: "flex", justifyContent: "center", opacity: o }}>
        <div
          style={{
            transform: `scale(${k}) rotate(${rot}deg)`,
            border: `16px solid ${color}`,
            borderRadius: 26,
            padding: "6px 40px",
            fontFamily: font,
            fontWeight: 900,
            fontSize: size,
            color,
            background: "rgba(255,240,235,0.18)",
            boxShadow: "0 18px 40px rgba(0,0,0,0.45)",
            textShadow: "0 4px 0 rgba(0,0,0,0.25)",
            letterSpacing: 4,
          }}
        >
          {text}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// screen shake helper (pixels) after a hit at frame `at`
export const shake = (f: number, at: number, amp = 22, len = 18) => {
  if (f < at || f > at + len) return [0, 0];
  const k = 1 - (f - at) / len;
  return [Math.sin(f * 2.7) * amp * k, Math.cos(f * 3.3) * amp * k];
};

export const Flash: React.FC<{ f: number; at: number[]; color?: string; peak?: number; len?: number }> = ({ f, at, color = "#fff", peak = 0.9, len = 14 }) => {
  const o = Math.max(0, ...at.map((a) => interpolate(f, [a, a + 2, a + len], [0, peak, 0], clamp)));
  if (o <= 0) return null;
  return <AbsoluteFill style={{ background: color, opacity: o, pointerEvents: "none" }} />;
};

// floating Z z z over a sleeper (screen coordinates)
export const Zzz: React.FC<{ f: number; x: number; y: number }> = ({ f, x, y }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    {[0, 1, 2].map((i) => {
      const ph = ((f / 60 + i * 0.55) % 1.65) / 1.65;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: x + ph * 120 + Math.sin(ph * 6) * 16,
            top: y - ph * 260,
            fontFamily: font,
            fontWeight: 900,
            fontSize: 60 + ph * 70,
            color: "#e9f2ff",
            opacity: Math.sin(ph * Math.PI),
            textShadow: OUT(6, "#1d2236"),
          }}
        >
          Z
        </div>
      );
    })}
  </AbsoluteFill>
);

// map inset: island prison -> shore, dashed route drawing on, distance label
export const MapInset: React.FC<{ f: number; at: number; progress: number }> = ({ f, at, progress }) => {
  if (f < at) return null;
  const s = pop(f, at, 13, 200);
  const L = 520;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 170, left: 90, right: 90, height: 560, transform: `scale(${s})`, transformOrigin: "50% 0%" }}>
        <svg viewBox="0 0 900 560" width="100%" height="100%">
          <defs>
            <pattern id="wv" width="60" height="30" patternUnits="userSpaceOnUse">
              <path d="M0 15 q15 -10 30 0 t30 0" stroke="#2b5a78" strokeWidth="3" fill="none" />
            </pattern>
          </defs>
          <rect x="6" y="6" width="888" height="548" rx="36" fill="#0d2a3e" stroke="#f3e6c8" strokeWidth="10" />
          <rect x="6" y="6" width="888" height="548" rx="36" fill="url(#wv)" opacity="0.6" />
          {/* shore on the right */}
          <path d="M760 6 C700 120 790 220 720 320 C670 400 760 480 730 554 L894 554 L894 6 Z" fill="#e9cf8e" stroke="#16121c" strokeWidth="8" />
          {/* island */}
          <ellipse cx="150" cy="300" rx="90" ry="70" fill="#6b6f74" stroke="#16121c" strokeWidth="8" />
          <rect x="112" y="262" width="76" height="60" fill="#c9ccd0" stroke="#16121c" strokeWidth="6" />
          <path
            d="M200 300 C330 200 520 380 720 270"
            stroke="#ff4d3d"
            strokeWidth="12"
            strokeDasharray="26 18"
            fill="none"
            strokeLinecap="round"
            style={{ strokeDashoffset: 0 }}
            pathLength={L}
            strokeDashoffset={0}
            opacity={1}
            clipPath="url(#reveal)"
          />
          <clipPath id="reveal">
            <rect x="0" y="0" width={200 + progress * 540} height="560" />
          </clipPath>
          <circle cx={200 + progress * 520} cy={300 - Math.sin(progress * Math.PI) * 40 - progress * 20} r="22" fill="#ef7a1f" stroke="#16121c" strokeWidth="6" />
          <text x="450" y="150" textAnchor="middle" fontFamily={font} fontWeight={900} fontSize="96" fill="#fff" stroke="#16121c" strokeWidth="6" paintOrder="stroke">
            2 KM
          </text>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// June calendar card with today and release day
export const Calendar: React.FC<{ f: number; at: number; circle: number }> = ({ f, at, circle }) => {
  if (f < at) return null;
  const s = pop(f, at, 12, 200);
  const days = Array.from({ length: 30 }, (_, i) => i + 1);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 150, left: 150, right: 150, transform: `scale(${s}) rotate(${(1 - s) * 10 - 3}deg)`, transformOrigin: "50% 0%" }}>
        <div style={{ background: "#fbf7ee", border: "10px solid #16121c", borderRadius: 30, overflow: "hidden", boxShadow: "0 24px 50px rgba(0,0,0,0.5)" }}>
          <div style={{ background: "#d9362b", color: "#fff", fontFamily: font, fontWeight: 900, fontSize: 70, textAlign: "center", padding: "10px 0", borderBottom: "10px solid #16121c" }}>JUNE</div>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", padding: 18, gap: 6 }}>
            {[null, null, null, ...days].map((d, i) => (
              <div key={i} style={{ position: "relative", height: 78, fontFamily: font, fontWeight: 800, fontSize: 40, color: d === 14 ? "#fff" : "#2a2530", display: "flex", alignItems: "center", justifyContent: "center", borderRadius: 16, background: d === 14 ? "#2a6fd6" : "transparent" }}>
                {d}
                {d === 15 && (
                  <svg style={{ position: "absolute", left: -14, top: -14, width: "140%", height: "140%" }} viewBox="0 0 100 100">
                    <circle cx="50" cy="50" r="42" fill="none" stroke="#e3262b" strokeWidth="9" strokeLinecap="round" pathLength={100} strokeDasharray="100" strokeDashoffset={100 - circle * 100} transform="rotate(-80 50 50)" />
                  </svg>
                )}
              </div>
            ))}
          </div>
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 18, fontFamily: font, fontWeight: 900, fontSize: 52, textShadow: OUT(6) }}>
          <span style={{ color: "#7fb6ff" }}>TODAY</span>
          <span style={{ color: "#ff5a4d", opacity: circle }}>RELEASE DAY</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// a measuring ruler for "10 cm a week"
export const Ruler: React.FC<{ f: number; at: number }> = ({ f, at }) => {
  if (f < at) return null;
  const s = pop(f, at, 12, 220);
  const fill = interpolate(f, [at + 6, at + 40], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 250, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${s})` }}>
        <div style={{ position: "relative", width: 760, height: 120, background: "#f2d27a", border: "9px solid #16121c", borderRadius: 14, boxShadow: "0 16px 30px rgba(0,0,0,0.45)" }}>
          <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${fill * 100}%`, background: "rgba(239,122,31,0.55)" }} />
          {Array.from({ length: 21 }, (_, i) => (
            <div key={i} style={{ position: "absolute", left: 20 + i * 34.5, top: 0, width: 5, height: i % 2 ? 34 : 60, background: "#16121c" }} />
          ))}
        </div>
        <div style={{ fontFamily: font, fontWeight: 900, fontSize: 92, color: "#fff", textShadow: OUT(8), marginTop: 14 }}>
          10 CM <span style={{ color: "#ffd34d" }}>/ WEEK</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
