import React from "react";
import { AbsoluteFill, random } from "remotion";
import { Ryder } from "./characters/cast";
import { Layer } from "./episode/scenes";
import { Head } from "./episode/kit";

// Episode 1 thumbnail v4: one giant strained face holding his breath, 2-word hook, rival sinking.
const W = 1920;
const H = 1080;
const INK = "#111318";
const SKIN = "#f2c6a0";
const BIG = "Anton, Impact, Inter Display, sans-serif";

const textStyle = (size: number, color: string, stroke = 20): React.CSSProperties => ({
  fontFamily: BIG, fontSize: size, lineHeight: 0.92, color, letterSpacing: 2,
  WebkitTextStroke: `${stroke}px ${INK}`, paintOrder: "stroke fill",
  filter: "drop-shadow(0 12px 0 rgba(0,0,0,0.55)) drop-shadow(0 0 30px rgba(0,0,0,0.5))",
});

const wobbly = (cx: number, cy: number, rx: number, ry: number) => {
  const pts: string[] = [];
  for (let i = 0; i <= 44; i++) {
    const a = (i / 40) * Math.PI * 2 - 0.4;
    const k = 1 + Math.sin(a * 2 + 0.5) * 0.04 + (i > 40 ? (i - 40) * 0.025 : 0);
    pts.push(`${(cx + Math.cos(a) * rx * k).toFixed(1)},${(cy + Math.sin(a) * ry * k).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")}`;
};

// Hero face, drawn big and custom: puffed cheeks, bulging veined eyes behind taped goggles.
const BigFace: React.FC = () => {
  const head = (
    <g>
      {/* shoulders (wetsuit) */}
      <path d="M -560 760 Q -520 470 -170 420 L 170 420 Q 520 470 560 760 Z" />
      <rect x={-120} y={300} width={240} height={180} />
      {/* skull + puffed cheeks */}
      <ellipse cx={0} cy={0} rx={330} ry={350} />
      <circle cx={-215} cy={140} r={175} />
      <circle cx={215} cy={140} r={175} />
      <ellipse cx={0} cy={220} rx={260} ry={150} />
    </g>
  );
  const hair = "M -320 -150 L -390 -300 L -280 -280 L -300 -450 L -170 -360 L -150 -540 L -40 -400 L 40 -570 L 110 -400 L 230 -520 L 230 -360 L 370 -410 L 300 -270 L 400 -240 L 320 -150 Q 0 -330 -320 -150 Z";
  const veins = (cx: number) => [0, 1, 2, 3, 4, 5].map((i) => {
    const a = (i / 6) * Math.PI * 2 + 0.3;
    const x1 = cx + Math.cos(a) * 92, y1 = -30 + Math.sin(a) * 92;
    const x2 = cx + Math.cos(a) * 40, y2 = -30 + Math.sin(a) * 40;
    const mx = (x1 + x2) / 2 + Math.sin(i * 3) * 10, my = (y1 + y2) / 2 + Math.cos(i * 2) * 10;
    return <path key={i} d={`M ${x1} ${y1} Q ${mx} ${my} ${x2} ${y2}`} stroke="#e0313a" strokeWidth={5} fill="none" strokeLinecap="round" />;
  });
  const eye = (side: number) => {
    const cx = side * 165;
    return (
      <g key={side}>
        {/* frame + lens */}
        <ellipse cx={cx} cy={-30} rx={150} ry={124} fill="#2a2d36" stroke={INK} strokeWidth={14} />
        <ellipse cx={cx} cy={-30} rx={124} ry={100} fill="#bfe8ff" />
        {/* bulging eyeball */}
        <circle cx={cx} cy={-30} r={98} fill="#fff" stroke={INK} strokeWidth={8} />
        {veins(cx)}
        <circle cx={cx - side * 6} cy={-26} r={22} fill={INK} />
        <circle cx={cx - side * 6 + 7} cy={-34} r={7} fill="#fff" />
        {/* lens tint + glare */}
        <ellipse cx={cx} cy={-30} rx={124} ry={100} fill="#5fc8ff" opacity={0.18} />
        <path d={`M ${cx - 70} ${-80} Q ${cx - 30} ${-110} ${cx + 20} ${-104}`} stroke="#fff" strokeWidth={14} fill="none" strokeLinecap="round" opacity={0.85} />
      </g>
    );
  };
  return (
    <g>
      {/* outline pass */}
      <g fill={INK} stroke={INK} strokeWidth={36} strokeLinejoin="round">{head}<path d={hair} /></g>
      {/* fill pass */}
      <g fill={SKIN}>{head}</g>
      <path d="M -560 760 Q -520 470 -170 420 L 170 420 Q 520 470 560 760 Z" fill="#17181f" />
      <path d="M -150 420 Q 0 470 150 420" stroke="#0d0e12" strokeWidth={14} fill="none" />
      <rect x={-12} y={440} width={24} height={340} fill="#1fd1c4" />
      {/* red, strained face: blush on cheeks + forehead */}
      <ellipse cx={-235} cy={170} rx={130} ry={100} fill="#ff4d5a" opacity={0.45} />
      <ellipse cx={235} cy={170} rx={130} ry={100} fill="#ff4d5a" opacity={0.45} />
      <ellipse cx={0} cy={-150} rx={260} ry={90} fill="#ff6b6b" opacity={0.25} />
      {/* hair */}
      <path d={hair} fill="#1b1e2a" />
      <path d="M -200 -330 L -120 -400 M 60 -400 L 140 -470 M 220 -320 L 290 -370" stroke="#3a4157" strokeWidth={10} strokeLinecap="round" />
      {/* strap */}
      <path d="M -345 -40 L -300 -32 M 300 -32 L 345 -40" stroke="#1a1c22" strokeWidth={46} strokeLinecap="round" />
      {/* angry brows, pushed down onto the goggles */}
      <path d="M -290 -200 L -70 -140" stroke={INK} strokeWidth={34} strokeLinecap="round" />
      <path d="M 290 -200 L 70 -140" stroke={INK} strokeWidth={34} strokeLinecap="round" />
      {eye(-1)}
      {eye(1)}
      {/* taped bridge */}
      <g transform="rotate(-8)">
        <rect x={-46} y={-78} width={92} height={78} rx={8} fill="#b9bcc4" stroke={INK} strokeWidth={9} />
        <path d="M -40 -60 L 40 -60 M -40 -38 L 40 -38 M -40 -16 L 40 -16" stroke="#8b8f99" strokeWidth={5} />
      </g>
      <g transform="rotate(14)">
        <rect x={-40} y={-70} width={80} height={44} rx={6} fill="#cfd2d8" stroke={INK} strokeWidth={8} opacity={0.95} />
      </g>
      {/* nose */}
      <path d="M -10 70 Q 28 110 -4 130" stroke={INK} strokeWidth={13} fill="none" strokeLinecap="round" />
      {/* mouth: lips pressed hard, puffed */}
      <path d="M -70 255 Q -35 236 0 252 Q 35 236 70 255" stroke={INK} strokeWidth={18} fill="none" strokeLinecap="round" />
      <path d="M -88 262 L -70 255 M 70 255 L 88 262" stroke={INK} strokeWidth={10} strokeLinecap="round" />
      {/* chin dimples of strain */}
      <path d="M -40 320 q 40 18 80 0" stroke="#c8906a" strokeWidth={8} fill="none" strokeLinecap="round" />
    </g>
  );
};

const BubbleStream: React.FC<{ x: number; y: number; n: number; seed: string; drift?: number; big?: number }> = ({ x, y, n, seed, drift = 1, big = 1 }) => (
  <g>
    {Array.from({ length: n }).map((_, i) => {
      const t = i / n;
      const bx = x + drift * t * 260 + (random(`${seed}x${i}`) - 0.5) * 70;
      const by = y - t * 700 - random(`${seed}y${i}`) * 30;
      const r = (8 + random(`${seed}r${i}`) * 22) * big * (0.6 + t);
      return (
        <g key={i}>
          <circle cx={bx} cy={by} r={r} fill="rgba(220,245,255,0.15)" stroke="#f2fbff" strokeWidth={5} />
          <path d={`M ${bx - r * 0.5} ${by - r * 0.2} q ${r * 0.2} ${-r * 0.4} ${r * 0.55} ${-r * 0.45}`} stroke="#fff" strokeWidth={4} fill="none" strokeLinecap="round" />
        </g>
      );
    })}
  </g>
);

export const Thumbnail4: React.FC = () => (
  <AbsoluteFill style={{ background: "#04122b" }}>
    {/* bright, saturated underwater */}
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #4fd2ff 0%, #128bd6 22%, #0a4f9c 55%, #061f4f 100%)" }} />
    <Layer>
      {/* storm surface + lightning seen from below */}
      <path d={`M 0 0 L ${W} 0 L ${W} 90 ${Array.from({ length: 25 }).map((_, i) => `L ${W - i * 80} ${80 + Math.sin(i * 1.3) * 22}`).join(" ")} L 0 90 Z`} fill="#d9f6ff" opacity={0.55} />
      <g style={{ filter: "drop-shadow(0 0 18px #fff) drop-shadow(0 0 50px #9fe6ff)" }}>
        <path d="M 1700 -10 L 1640 70 L 1690 84 L 1610 190" stroke="#fff" strokeWidth={10} fill="none" strokeLinejoin="round" strokeLinecap="round" />
      </g>
      {[0, 1, 2, 3, 4, 5, 6].map((i) => {
        const cx = 120 + i * 290;
        const w = 70 + (i % 3) * 45;
        return <polygon key={i} points={`${cx - w * 0.3},0 ${cx + w * 0.3},0 ${cx + w + 220},${H} ${cx - w + 120},${H}`} fill="#bff0ff" opacity={0.12} />;
      })}
      {Array.from({ length: 90 }).map((_, i) => (
        <circle key={i} cx={random(`m${i}`) * W} cy={random(`n${i}`) * H} r={2 + random(`o${i}`) * 4} fill="#dff6ff" opacity={0.35} />
      ))}
    </Layer>
    {/* glow behind the face */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 66% 52%, rgba(160,240,255,0.85), rgba(80,200,255,0.25) 28%, transparent 46%)" }} />

    {/* rival, sinking into the dark, bottom left */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 24% 88%, rgba(0,0,0,0.0), rgba(0,0,0,0) 10%, transparent 30%)" }} />
    <AbsoluteFill style={{ filter: "drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(0 14px 20px rgba(0,0,0,0.6))" }}>
      <Head cx={360} cy={850} s={1.35} rot={-18}>
        <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" expression="scared" armPose="raise" still />
      </Head>
    </AbsoluteFill>
    <Layer>
      <BubbleStream x={380} y={790} n={7} seed="ry" drift={0.4} big={0.7} />
      <g style={{ filter: "drop-shadow(0 6px 8px rgba(0,0,0,0.6))" }}>
        <path d={wobbly(370, 820, 230, 250)} stroke="#fff" strokeWidth={28} fill="none" strokeLinecap="round" />
        <path d={wobbly(370, 820, 230, 250)} stroke="#ff2233" strokeWidth={15} fill="none" strokeLinecap="round" />
      </g>
    </Layer>

    {/* the face */}
    <Layer>
      <g transform="translate(1270 560) rotate(-5) scale(0.98)" style={{ filter: "drop-shadow(0 0 0 #fff) drop-shadow(0 24px 30px rgba(0,0,0,0.55))" }}>
        <BigFace />
      </g>
      <BubbleStream x={1365} y={805} n={3} seed="hm" drift={0.5} big={0.5} />
      <BubbleStream x={1700} y={720} n={10} seed="hf" drift={0.35} />
    </Layer>

    {/* hook text */}
    <div style={{ position: "absolute", left: 60, top: 26, transform: "rotate(-4deg)", transformOrigin: "left top" }}>
      <div style={textStyle(150, "#ffffff", 22)}>NO AIR FOR</div>
      <div style={{ display: "flex", alignItems: "flex-end", gap: 18 }}>
        <div style={textStyle(330, "#ffe02e", 26)}>3:00</div>
      </div>
    </div>
    {/* red arrow from text to rival */}
    <Layer>
      <g style={{ filter: "drop-shadow(0 8px 0 rgba(0,0,0,0.5))" }}>
        <path d="M 720 470 Q 760 560 640 650" stroke="#fff" strokeWidth={40} fill="none" strokeLinecap="round" />
        <path d="M 720 470 Q 760 560 640 650" stroke="#ff2233" strokeWidth={24} fill="none" strokeLinecap="round" />
        <path d="M 600 600 L 625 675 L 700 665" stroke="#fff" strokeWidth={40} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M 600 600 L 625 675 L 700 665" stroke="#ff2233" strokeWidth={24} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </g>
    </Layer>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 55% 50%, transparent 60%, rgba(0,0,10,0.55) 100%)" }} />
  </AbsoluteFill>
);
