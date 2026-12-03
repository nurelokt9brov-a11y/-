import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Test scene: a flat 2D stick figure walking through a pseudo-3D street.
// Light comes from the upper left, so all shadows fall to the lower right.

const SUN = { x: 230, y: 360 };

export const Sky: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        "linear-gradient(180deg, #2b3a67 0%, #ff9a5a 55%, #ffd29a 75%)",
    }}
  >
    <div
      style={{
        position: "absolute",
        left: SUN.x - 110,
        top: SUN.y - 110,
        width: 220,
        height: 220,
        borderRadius: "50%",
        background: "radial-gradient(circle, #fff6d5 0%, #ffd27a 60%, rgba(255,210,122,0) 72%)",
        boxShadow: "0 0 180px 80px rgba(255, 200, 120, 0.45)",
      }}
    />
  </AbsoluteFill>
);

// Simple shaded block building: lit face + darker side face for volume.
export const Building: React.FC<{ x: number; w: number; h: number; depth: number; hue: number }> = ({
  x,
  w,
  h,
  depth,
  hue,
}) => {
  const baseY = 1180;
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: x,
          top: baseY - h,
          width: w,
          height: h,
          background: `linear-gradient(90deg, hsl(${hue},35%,62%), hsl(${hue},30%,52%))`,
        }}
      >
        {Array.from({ length: Math.floor(h / 90) }).map((_, row) =>
          Array.from({ length: Math.floor(w / 70) }).map((__, col) => (
            <div
              key={`${row}-${col}`}
              style={{
                position: "absolute",
                left: 18 + col * 70,
                top: 24 + row * 90,
                width: 34,
                height: 48,
                background: (row + col) % 3 === 0 ? "#ffe3a3" : "hsl(220,30%,30%)",
                opacity: 0.85,
              }}
            />
          )),
        )}
      </div>
      <div
        style={{
          position: "absolute",
          left: x + w,
          top: baseY - h + depth * 0.4,
          width: depth,
          height: h - depth * 0.4,
          background: `hsl(${hue},28%,32%)`,
          transform: "skewY(-22deg)",
          transformOrigin: "left top",
        }}
      />
    </>
  );
};

// Ground plane drawn in perspective (vanishing point on the horizon), so the flat
// character sits "inside" a 3D world. Lines converge to one point; the world
// scrolls sideways, and nearer parts of the floor move faster (parallax).
const HORIZON = 1180;
const VP_X = 540;
export const Ground: React.FC<{ scroll: number }> = ({ scroll }) => {
  const bottomY = 1920;
  const camH = 700; // "camera height" -> how fast the floor recedes
  const zBottom = 1;
  const spacing = 260;
  const shift = scroll % spacing;
  const verticals = [] as React.ReactNode[];
  for (let i = -14; i <= 14; i++) {
    const X = i * spacing - shift;
    const xb = VP_X + (X * 1.6) / zBottom;
    verticals.push(
      <line key={`v${i}`} x1={VP_X} y1={HORIZON} x2={xb} y2={bottomY} stroke="rgba(255,255,255,0.16)" strokeWidth={3} />,
    );
  }
  const horizontals = [] as React.ReactNode[];
  for (let k = 1; k <= 14; k++) {
    const z = k * k * 0.12 + 0.9;
    const y = HORIZON + camH / z;
    if (y > bottomY) continue;
    horizontals.push(
      <line key={`h${k}`} x1={-200} y1={y} x2={1280} y2={y} stroke="rgba(255,255,255,0.14)" strokeWidth={3} />,
    );
  }
  return (
    <svg
      width={1080}
      height={bottomY}
      viewBox={`0 0 1080 ${bottomY}`}
      style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
    >
      <defs>
        <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#8a6f7e" />
          <stop offset="1" stopColor="#4a3c55" />
        </linearGradient>
      </defs>
      <rect x={-200} y={HORIZON} width={1480} height={bottomY - HORIZON} fill="url(#floor)" />
      {verticals}
      {horizontals}
    </svg>
  );
};

const StickFigure: React.FC<{ frame: number }> = ({ frame }) => {
  const t = frame / 30;
  const swing = Math.sin(t * Math.PI * 2 * 1.6);
  const bob = Math.abs(Math.cos(t * Math.PI * 2 * 1.6)) * -10;
  const leg = (s: number) => `rotate(${s * 28})`;
  const arm = (s: number) => `rotate(${s * 32})`;
  const stroke = { stroke: "#1b1b25", strokeWidth: 14, strokeLinecap: "round" as const };

  return (
    <svg width={260} height={480} viewBox="0 0 260 480" style={{ overflow: "visible" }}>
      <g transform={`translate(0 ${bob})`}>
        {/* back limbs, slightly darker = depth */}
        <g transform={`translate(130 280) ${leg(-swing)}`}>
          <line x1={0} y1={0} x2={0} y2={170} {...stroke} stroke="#3a3a4a" />
        </g>
        <g transform={`translate(130 150) ${arm(swing)}`}>
          <line x1={0} y1={0} x2={0} y2={120} {...stroke} stroke="#3a3a4a" />
        </g>
        {/* body */}
        <line x1={130} y1={130} x2={130} y2={285} {...stroke} />
        {/* head with rim light from the sun side */}
        <circle cx={130} cy={78} r={58} fill="#fff4e0" stroke="#1b1b25" strokeWidth={12} />
        <path d="M 82 60 A 58 58 0 0 1 118 22" stroke="#ffd27a" strokeWidth={8} fill="none" />
        <circle cx={148} cy={70} r={7} fill="#1b1b25" />
        <circle cx={172} cy={70} r={7} fill="#1b1b25" />
        <path d="M 145 98 Q 162 112 178 96" stroke="#1b1b25" strokeWidth={7} fill="none" strokeLinecap="round" />
        {/* front limbs */}
        <g transform={`translate(130 280) ${leg(swing)}`}>
          <line x1={0} y1={0} x2={0} y2={170} {...stroke} />
        </g>
        <g transform={`translate(130 150) ${arm(-swing)}`}>
          <line x1={0} y1={0} x2={0} y2={120} {...stroke} />
        </g>
      </g>
    </svg>
  );
};

export const StickWorldShort: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  // Camera: slow push-in with a gentle pan, eased.
  const zoom = interpolate(frame, [0, durationInFrames], [1, 1.18], {
    easing: Easing.inOut(Easing.cubic),
  });
  const pan = interpolate(frame, [0, durationInFrames], [0, -60], {
    easing: Easing.inOut(Easing.cubic),
  });

  const scroll = frame * 9; // world moves past the walking character
  const titleIn = spring({ frame: frame - 20, fps, config: { damping: 12 } });
  const fadeOut = interpolate(frame, [durationInFrames - 15, durationInFrames], [1, 0], {
    extrapolateLeft: "clamp",
  });

  const charX = 410;
  const charY = 1300;

  return (
    <AbsoluteFill style={{ backgroundColor: "#000", opacity: fadeOut }}>
      <AbsoluteFill
        style={{ transform: `scale(${zoom}) translateX(${pan}px)`, transformOrigin: "50% 70%" }}
      >
        <Sky />
        <div style={{ position: "absolute", inset: 0, transform: `translateX(${-scroll * 0.6}px)` }}>
          <Building x={-40} w={300} h={620} depth={90} hue={18} />
          <Building x={420} w={260} h={820} depth={80} hue={205} />
          <Building x={780} w={320} h={540} depth={95} hue={340} />
          <Building x={1180} w={280} h={700} depth={85} hue={40} />
          <Building x={1560} w={300} h={600} depth={90} hue={190} />
        </div>
        <Ground scroll={scroll} />

        {/* cast shadow: falls away from the sun (to the lower right) */}
        <div
          style={{
            position: "absolute",
            left: charX + 90,
            top: charY + 430,
            width: 300,
            height: 60,
            borderRadius: "50%",
            background: "radial-gradient(ellipse, rgba(20,10,30,0.55), rgba(20,10,30,0))",
            transform: "skewX(-35deg)",
            filter: "blur(4px)",
            zIndex: 5,
          }}
        />
        {/* contact shadow under the feet */}
        <div
          style={{
            position: "absolute",
            left: charX + 50,
            top: charY + 425,
            width: 160,
            height: 30,
            borderRadius: "50%",
            background: "rgba(10,5,20,0.6)",
            filter: "blur(3px)",
            zIndex: 6,
          }}
        />
        <div style={{ position: "absolute", left: charX, top: charY, zIndex: 10 }}>
          <StickFigure frame={frame} />
        </div>

        {/* warm light wash from the sun side */}
        <AbsoluteFill
          style={{
            background:
              "radial-gradient(circle at 20% 20%, rgba(255,210,140,0.28), rgba(0,0,0,0) 55%)",
            mixBlendMode: "screen",
            zIndex: 20,
          }}
        />
        {/* vignette */}
        <AbsoluteFill
          style={{ background: "radial-gradient(circle, rgba(0,0,0,0) 55%, rgba(0,0,0,0.45) 100%)", zIndex: 21 }}
        />
      </AbsoluteFill>

      <div
        style={{
          position: "absolute",
          top: 180,
          width: "100%",
          textAlign: "center",
          fontFamily: "Arial Black, Arial, sans-serif",
          fontSize: 120,
          fontWeight: 900,
          color: "#fff",
          letterSpacing: 4,
          textShadow: "0 8px 0 #1b1b25, 0 16px 30px rgba(0,0,0,0.4)",
          transform: `scale(${titleIn}) rotate(${(1 - titleIn) * -8}deg)`,
        }}
      >
        STICKWORLD
      </div>
    </AbsoluteFill>
  );
};
