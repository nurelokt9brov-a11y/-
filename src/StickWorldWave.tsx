import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Building, Ground, Sky } from "./StickWorldShort";

// 15-second StickWorld scene: the stick figure walks down the street,
// slows to a stop and waves at the camera.

export const WAVE_FPS = 30;
export const WAVE_DURATION = 450;

// Timeline (frames at 30 fps)
const WALK_SPEED = 9; // px of world scroll per frame
const STOP_START = 228; // 7.6 s: start braking
const STOP_END = 262; // ~8.7 s: fully stopped
const RAISE_START = 290; // ~9.7 s: arm goes up
const RAISE_END = 305;
const LOWER_START = 420; // 14 s: arm comes down
const LOWER_END = 438;
const STRIDE_PX = 168.75; // world px per full walk cycle (keeps feet from sliding)

// World scroll: constant speed, then a linear brake to zero (integrated).
export const scrollAt = (f: number) => {
  if (f <= STOP_START) return WALK_SPEED * f;
  const brake = STOP_END - STOP_START;
  const d = Math.min(f - STOP_START, brake);
  return WALK_SPEED * STOP_START + WALK_SPEED * (d - (d * d) / (2 * brake));
};

const ink = "#1b1b25";
const back = "#3a3a4a";

const Limb: React.FC<{
  x: number;
  y: number;
  upper: number;
  lower: number;
  a1: number; // shoulder/hip rotation (deg)
  a2: number; // elbow/knee rotation relative to the upper segment (deg)
  color: string;
  hand?: boolean;
}> = ({ x, y, upper, lower, a1, a2, color, hand }) => {
  const s = { stroke: color, strokeWidth: 14, strokeLinecap: "round" as const };
  return (
    <g transform={`translate(${x} ${y}) rotate(${a1})`}>
      <line x1={0} y1={0} x2={0} y2={upper} {...s} />
      <g transform={`translate(0 ${upper}) rotate(${a2})`}>
        <line x1={0} y1={0} x2={0} y2={lower} {...s} />
        {hand && <circle cx={0} cy={lower + 4} r={13} fill="#fff4e0" stroke={color} strokeWidth={8} />}
      </g>
    </g>
  );
};

const StickFigure: React.FC<{ frame: number; fps: number }> = ({ frame, fps }) => {
  const scroll = scrollAt(frame);
  const phase = (scroll / STRIDE_PX) * Math.PI * 2;
  // Walk amplitude fades out while braking so the legs come together.
  const walkAmt = interpolate(frame, [STOP_START, STOP_END + 6], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.quad),
  });
  const swing = Math.sin(phase) * walkAmt;
  const bob = Math.abs(Math.cos(phase)) * -10 * walkAmt;

  // Little settle "hop" when he stops.
  const settle = spring({ frame: frame - STOP_END, fps, config: { damping: 9, stiffness: 160 } });
  const settleY = frame > STOP_END ? Math.sin(settle * Math.PI) * 6 : 0;

  // Wave: raise, wiggle the forearm, lower.
  const raise =
    interpolate(frame, [RAISE_START, RAISE_END], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.back(1.6)),
    }) *
    interpolate(frame, [LOWER_START, LOWER_END], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.inOut(Easing.quad),
    });
  const waveT = (frame - RAISE_END) / fps;
  const wiggle = frame > RAISE_END - 4 ? Math.sin(waveT * Math.PI * 2 * 2.2) : 0;

  const frontArm1 = interpolate(raise, [0, 1], [-swing * 32, -92]);
  const frontArm2 = interpolate(raise, [0, 1], [-8, -75 + wiggle * 20]);

  // Head tilts towards the viewer and the smile widens during the wave.
  const tilt = raise * (-6 + wiggle * 2);
  const smile = 12 + raise * 10;
  // Blink once while waving.
  const blink = frame >= 360 && frame < 365 ? 0.15 : 1;

  return (
    <svg width={260} height={480} viewBox="0 0 260 480" style={{ overflow: "visible" }}>
      <g transform={`translate(0 ${bob + settleY})`}>
        <Limb x={130} y={280} upper={85} lower={85} a1={-swing * 28} a2={Math.max(0, swing) * 30} color={back} />
        <Limb x={130} y={150} upper={60} lower={60} a1={swing * 32} a2={-8} color={back} />
        <line x1={130} y1={130} x2={130} y2={285} stroke={ink} strokeWidth={14} strokeLinecap="round" />
        <g transform={`rotate(${tilt} 130 130)`}>
          <circle cx={130} cy={78} r={58} fill="#fff4e0" stroke={ink} strokeWidth={12} />
          <path d="M 82 60 A 58 58 0 0 1 118 22" stroke="#ffd27a" strokeWidth={8} fill="none" />
          <ellipse cx={148} cy={70} rx={7} ry={7 * blink} fill={ink} />
          <ellipse cx={172} cy={70} rx={7} ry={7 * blink} fill={ink} />
          <path
            d={`M 143 98 Q 161 ${98 + smile} 179 96`}
            stroke={ink}
            strokeWidth={7}
            fill={raise > 0.5 ? "#c9475a" : "none"}
            strokeLinecap="round"
          />
          {raise > 0.2 && (
            <>
              <ellipse cx={137} cy={92} rx={9} ry={5} fill="#ff8a8a" opacity={0.6 * raise} />
              <ellipse cx={186} cy={90} rx={8} ry={5} fill="#ff8a8a" opacity={0.6 * raise} />
            </>
          )}
        </g>
        <Limb x={130} y={280} upper={85} lower={85} a1={swing * 28} a2={Math.max(0, -swing) * 30} color={ink} />
        <Limb x={130} y={150} upper={60 + raise * 12} lower={60 + raise * 28} a1={frontArm1} a2={frontArm2} color={ink} hand={raise > 0.05} />
      </g>
    </svg>
  );
};

// Motion lines next to the waving hand.
const WaveMarks: React.FC<{ frame: number; x: number; y: number }> = ({ frame, x, y }) => {
  const on = interpolate(frame, [RAISE_END, RAISE_END + 8, LOWER_START - 8, LOWER_START], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const pulse = 0.6 + 0.4 * Math.sin((frame / 30) * Math.PI * 2 * 2.2);
  return (
    <svg
      width={300}
      height={200}
      viewBox="0 0 300 200"
      style={{ position: "absolute", left: x, top: y, opacity: on * pulse, zIndex: 11, overflow: "visible" }}
    >
      {[0, 1, 2].map((i) => (
        <path
          key={i}
          d={`M ${200 + i * 26} ${40 + i * 10} q 18 40 0 80`}
          stroke="#fff"
          strokeWidth={8}
          fill="none"
          strokeLinecap="round"
        />
      ))}
    </svg>
  );
};

export const StickWorldWave: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const scroll = scrollAt(frame);

  // Camera: gentle drift while walking, then a push-in on the stop and wave.
  const zoom = interpolate(frame, [0, STOP_START, RAISE_END + 20, durationInFrames], [1, 1.06, 1.3, 1.36], {
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });
  const pan = interpolate(frame, [0, durationInFrames], [0, -40], { easing: Easing.inOut(Easing.cubic) });

  const titleIn = spring({ frame: frame - 12, fps, config: { damping: 12 } });
  const titleOut = interpolate(frame, [100, 125], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fade = interpolate(frame, [0, 10, durationInFrames - 15, durationInFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const charX = 410;
  const charY = 1300;

  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ opacity: fade }}>
        <AbsoluteFill style={{ transform: `scale(${zoom}) translateX(${pan}px)`, transformOrigin: "48% 72%" }}>
          <Sky />
          <div style={{ position: "absolute", inset: 0, transform: `translateX(${-scroll * 0.6}px)` }}>
            <Building x={-40} w={300} h={620} depth={90} hue={18} />
            <Building x={420} w={260} h={820} depth={80} hue={205} />
            <Building x={780} w={320} h={540} depth={95} hue={340} />
            <Building x={1180} w={280} h={700} depth={85} hue={40} />
            <Building x={1560} w={300} h={600} depth={90} hue={190} />
            <Building x={1940} w={260} h={760} depth={80} hue={260} />
            <Building x={2300} w={320} h={580} depth={95} hue={120} />
            <Building x={2700} w={280} h={680} depth={85} hue={10} />
          </div>
          <Ground scroll={scroll} />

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
            <StickFigure frame={frame} fps={fps} />
          </div>
          <WaveMarks frame={frame} x={charX + 20} y={charY - 40} />

          <AbsoluteFill
            style={{
              background: "radial-gradient(circle at 20% 20%, rgba(255,210,140,0.28), rgba(0,0,0,0) 55%)",
              mixBlendMode: "screen",
              zIndex: 20,
            }}
          />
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
            opacity: titleOut,
            transform: `scale(${titleIn}) rotate(${(1 - titleIn) * -8}deg)`,
          }}
        >
          STICKWORLD
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
