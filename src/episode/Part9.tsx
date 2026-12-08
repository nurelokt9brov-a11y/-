import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Goggles, INK } from "../characters/Person";
import { Coach, Fish, Fisherman, HeroAcademy, HeroFinal, Lifeguard, Machine, Ryder, RyderFinal, Sprinter, StudentA, StudentB, StudentC } from "../characters/cast";
import { GogglesBox, Thermos } from "../characters/props";
import { AcademyPool, BigNumber, Boat, Bubbles, Cam, Flash, H, Layer, Rain, Sand, StormSea, StormSky, Underwater, Vignette, W } from "./scenes";
import { Blur, Crowd, ease, FONT, Hallway, Head, Paper, Place, Pop, Stamp, Swimmer, WaterFront, Who } from "./kit";
import { DawnSea, PierSide } from "./Part6";

// PART 9 — AFTER THE STORM. Cuts follow public/audio/part9.mp3 timings (+ 3 s end card).
export const PART9_FRAMES = 2955;
const VO_END = 2865;

const Hero: Who = (o) => <HeroFinal expression="calm" gogglesOnEyes {...o} />;
const RyderW: Who = (o) => <Ryder top="wetsuit" topColor="#15161c" bottom="wetsuit" bottomColor="#15161c" {...o} />;
const SEA = "#2a4351";

// ---------------------------------------------------------------- pieces
const Wave: React.FC<{ y: number; color?: string; amp?: number }> = ({ y, color = SEA, amp = 12 }) => {
  const f = useCurrentFrame();
  return <Layer><path d={`M 0 ${y + Math.sin(f / 7) * amp} Q 480 ${y - 30 + Math.sin(f / 6) * amp} 960 ${y + 10} T 1920 ${y - 10 + Math.sin(f / 8) * amp} L 1920 1080 L 0 1080 Z`} fill={color} /></Layer>;
};

const Surface: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const up = ease(f, 0, 16, 300, 0);
  const bob = Math.sin(f / 9) * 10;
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <StormSky />
      <AbsoluteFill style={{ background: SEA, top: 620 }} />
      <Head cx={1060} cy={520 + up + bob} s={1.5} rot={14}><RyderW expression="sad" gogglesOnEyes /></Head>
      <Head cx={820} cy={540 + up + bob} s={1.5}><Hero expression="determined" /></Head>
      <Wave y={680} />
      <Flash at={[16]} color="#ffffff" />
      <Rain opacity={0.35} />
    </Cam>
  );
};

const BoatNear: React.FC<{ dur: number; far?: boolean; pull?: boolean }> = ({ dur, far, pull }) => {
  const f = useCurrentFrame();
  const s = far ? 0.55 : 1.0;
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <StormSky />
      <StormSea horizon={420} big />
      <Layer>
        <g transform={`translate(${far ? 1300 : 960} ${(far ? 560 : 700) + Math.sin(f / 9) * 10}) rotate(${Math.sin(f / 11) * 4}) scale(${s})`}>
          <Boat>
            <g transform="translate(-60 10) scale(0.75)"><Lifeguard expression="determined" armPose={pull ? "reach" : "point"} rightHand={undefined} /></g>
            <g transform="translate(90 10) scale(0.72)"><Lifeguard expression="determined" armPose={pull ? "reach" : "down"} rightHand={undefined} skin="#e0b48f" hairStyle="cap" hairAccent="#e63946" /></g>
          </Boat>
        </g>
        {pull && <g transform={`translate(960 ${760 - ease(f, 0, 40, 0, 120)}) scale(0.9) translate(0 337)`}><RyderW expression="calm" still /></g>}
      </Layer>
      {far && <Layer><Head cx={520} cy={720} s={0.8}><Hero /></Head></Layer>}
      <Wave y={far ? 780 : 800} />
      {far && <Pop text="10 m" x={920} y={500} size={90} color="#fff" bg="#d62839" at={14} mono />}
      <Rain />
    </Cam>
  );
};

// Non-graphic CPR: lifeguard from the side, hands moving; Ryder only as a shape below frame.
const Cpr: React.FC<{ dur: number; count?: number; from?: number }> = ({ dur, count, from = 0 }) => {
  const f = useCurrentFrame();
  const push = Math.abs(Math.sin(f / 4)) * 16;
  const n = count !== undefined ? count : Math.min(15, from + Math.floor(f / 7));
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <Blur><StormSky /><StormSea horizon={420} big /></Blur>
      <Head cx={900} cy={360 + push * 0.6} s={2.3} rot={18}><Lifeguard expression="determined" armPose="reach" rightHand={undefined} /></Head>
      <AbsoluteFill style={{ background: "#e9ecef", top: 860 }} />
      <Layer><rect x={0} y={850} width={W} height={20} fill="#ff6b35" /><text x={300} y={960} fontFamily={FONT} fontWeight={900} fontSize={60} fill="#ff6b35" opacity={0.6}>RESCUE</text></Layer>
      {count !== undefined && <BigNumber text={String(count)} size={260} x={1520} y={360} color="#fff" />}
      <Rain opacity={0.3} />
    </Cam>
  );
};

const Coughs: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const jolt = f > 8 && f < 30 ? Math.sin(f * 2) * 8 : 0;
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <Blur><StormSky /></Blur>
      <AbsoluteFill style={{ background: "#e9ecef", top: 760 }} />
      <Head cx={960} cy={560 + jolt} s={2.6} rot={-12}><RyderW expression={f > 10 ? "scared" : "calm"} talk={f > 10 && f < 40} /></Head>
      <Layer>
        {f > 10 && Array.from({ length: 10 }).map((_, i) => {
          const t = (f - 10) / 20;
          return <circle key={i} cx={1050 + i * 22 * t * 3} cy={610 - Math.sin(i) * 60 * t + t * t * 120} r={10 - i * 0.6} fill="#9fd8ef" opacity={Math.max(0, 1 - t * 0.6)} />;
        })}
      </Layer>
      <Pop text="COUGH!" x={1480} y={260} size={100} color="#fff" bg="#2a9d8f" at={10} rot={-6} />
      <Rain opacity={0.3} />
    </Cam>
  );
};

const Shake: React.FC<{ dur: number; reach?: boolean }> = ({ dur, reach }) => {
  const f = useCurrentFrame();
  const rot = reach ? 0 : Math.sin(f / 3) * 14 * (f < 30 ? 1 : 0.3);
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <StormSky />
      <AbsoluteFill style={{ background: SEA, top: 640 }} />
      <Head cx={960} cy={560} s={2.0} rot={rot}><Hero expression="determined" /></Head>
      {reach && (
        <Layer>
          <g transform={`translate(${1700 - ease(f, 0, 30, 0, 380)} 470) rotate(-90)`}>
            <rect x={-40} y={-20} width={80} height={600} rx={36} fill="#e0b48f" stroke={INK} strokeWidth={8} />
            <circle cx={0} cy={-20} r={56} fill="#e0b48f" stroke={INK} strokeWidth={8} />
          </g>
          <rect x={1700 - ease(f, 0, 30, 0, 380) + 40} y={430} width={600} height={80} fill="#d62839" stroke={INK} strokeWidth={8} />
        </Layer>
      )}
      <Wave y={740} />
      <Rain opacity={0.3} />
    </Cam>
  );
};

const FinishFar: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.1]}>
    <StormSky />
    <StormSea horizon={480} bottom={820} />
    <Sand top={820} />
    <Layer>
      <rect x={760} y={640} width={20} height={200} fill="#444" />
      <rect x={1140} y={640} width={20} height={200} fill="#444" />
      <rect x={740} y={600} width={440} height={70} fill="#d62839" stroke={INK} strokeWidth={6} />
      <text x={960} y={652} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={50} fill="#fff">FINISH</text>
    </Layer>
    <Pop text="NOT OVER" x={960} y={260} size={100} color="#fff" bg={INK} at={20} />
    <Rain opacity={0.3} />
  </Cam>
);

const Alone: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const clear = interpolate(f, [dur * 0.3, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea sun={0.6} horizon={520} />
      <AbsoluteFill style={{ opacity: 1 - clear }}><StormSky /><StormSea horizon={520} /></AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(255,240,200,0.6), transparent 50%)", opacity: clear }} />
      <Layer><Swimmer who={Hero} x={1500 - f * 4} y={700} s={0.42} dir={-1} water={clear > 0.5 ? "#3d5a80" : SEA} /></Layer>
      <div style={{ position: "absolute", left: 60, top: 50, fontFamily: FONT, fontWeight: 900, fontSize: 60, color: "#fff", opacity: f > 10 ? 1 : 0 }}>LAST 1 KM · ALONE</div>
      <AbsoluteFill style={{ opacity: Math.max(0, 1 - clear * 3) }}><Rain opacity={0.35} /></AbsoluteFill>
    </Cam>
  );
};

const WalkOut: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const y = interpolate(f, [0, 90], [1180, 1000], { extrapolateRight: "clamp" });
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea sun={0.7} horizon={400} />
      <Sand top={860} />
      <Layer>
        <Place x={900 + f * 0.8} y={y} s={0.95}><HeroFinal expression="calm" walk={1.4} /></Place>
        <g transform="translate(1520 860)">
          <rect x={-8} y={-300} width={16} height={300} fill="#444" />
          <rect x={-170} y={-400} width={340} height={120} rx={12} fill="#111827" stroke="#2b3b55" strokeWidth={8} />
          <text x={0} y={-318} textAnchor="middle" fontFamily="DejaVu Sans Mono, monospace" fontWeight={700} fontSize={80} fill={f > 124 ? "#ffd166" : "#2ef2a0"}>{`51:${String(Math.min(2, Math.floor(f / 40))).padStart(2, "0")}`}</text>
        </g>
      </Layer>
      <WaterFront y={900} color="#3d5a80" />
      <Pop text="51 MINUTES" x={1520} y={300} size={70} color="#fff" bg="#d62839" at={124} />
    </Cam>
  );
};

const LastPlace: React.FC<{ dur: number; again?: boolean }> = ({ dur, again }) => (
  <AbsoluteFill style={{ background: "#0b0f1a", alignItems: "center", justifyContent: "center" }}>
    <div style={{ width: 1300, background: "#111827", border: "10px solid #2b3b55", borderRadius: 16, padding: 30, fontFamily: "DejaVu Sans Mono, monospace" }}>
      <div style={{ color: "#ffd166", fontSize: 64, fontWeight: 700, marginBottom: 20 }}>OPEN WATER · 2 KM</div>
      {[["18. T. VEGA", "38:40"], ["19. S. PARK", "39:12"], ["20. YOU", "51:02"]].map(([n, v], i) => (
        <div key={i} style={{ display: "flex", justifyContent: "space-between", fontSize: 58, fontWeight: 700, color: i === 2 ? "#0b0f1a" : "#e6edf5", background: i === 2 ? "#2ef2a0" : "transparent", padding: "6px 18px" }}><span>{n}</span><span>{v}</span></div>
      ))}
      <div style={{ color: "#8892a6", fontSize: 40, marginTop: 14 }}>RYDER · DNF (RESCUED)</div>
    </div>
    {again && <Stamp text="LAST. AGAIN." x={1300} y={820} at={2} size={90} />}
  </AbsoluteFill>
);

const Standing: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <DawnSea sun={0.7} horizon={360} />
      <Sand top={600} />
      <Layer>
        <Crowd n={11} y={800} s={0.55} seed="b1" expression="smile" />
        <Crowd n={9} y={1000} s={0.65} seed="b2" expression="smile" x0={60} x1={1860} />
        {[StudentA, StudentB, StudentC].map((C, i) => (
          <Place key={i} x={420 + i * 540} y={1180} s={0.85}><C expression="smile" armPose={f % 20 < 10 ? "raise" : "wave"} /></Place>
        ))}
      </Layer>
    </Cam>
  );
};

const CHAT: [string, string][] = [
  ["kai_22", "HE WENT BACK IN FOR HIM"],
  ["mira.swims", "respect."],
  ["dave_o", "3 MINUTES?!?"],
  ["lifeguard_jo", "that was insane"],
  ["noodle", "who IS this kid"],
  ["tess", "taped goggles. legend."],
  ["rob_b", "RESPECT"],
];
const Chat: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [0, 40], [48200, 50000], { extrapolateRight: "clamp" }) / 10) * 10;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg, #1f2a44, #0e1526)", alignItems: "center", justifyContent: "flex-start", flexDirection: "row", paddingLeft: 220 }}>
      <div style={{ width: 760, height: 980, background: "#0b0f1a", border: `10px solid ${INK}`, borderRadius: 50, padding: 30, boxSizing: "border-box", fontFamily: FONT, overflow: "hidden" }}>
        <div style={{ display: "flex", gap: 14, marginBottom: 24 }}>
          <div style={{ background: "#d62839", color: "#fff", fontWeight: 900, fontSize: 36, padding: "4px 16px", borderRadius: 8 }}>● LIVE</div>
          <div style={{ background: "#333", color: "#fff", fontWeight: 800, fontSize: 36, padding: "4px 16px", borderRadius: 8 }}>👁 {v.toLocaleString("en-US")}</div>
        </div>
        {CHAT.map(([u, m], i) => (
          <div key={i} style={{ opacity: f > 10 + i * 16 ? 1 : 0, transform: `translateY(${f > 10 + i * 16 ? 0 : 20}px)`, margin: "14px 0", fontSize: 38, color: "#e6edf5" }}>
            <span style={{ color: ["#4cc9f0", "#ffd166", "#06d6a0", "#ef476f"][i % 4], fontWeight: 800 }}>{u}</span>  {m}
          </div>
        ))}
      </div>
      <div style={{ position: "absolute", right: 120, top: 460, fontFamily: FONT, fontWeight: 900, fontSize: 64, color: "#fff", opacity: f > 100 ? 1 : 0, textAlign: "center" }}>BUBBLE SOUNDS:<br /><span style={{ color: "#2ef2a0", fontSize: 140 }}>0</span></div>
    </AbsoluteFill>
  );
};

const CoachLook: React.FC<{ dur: number; close?: boolean }> = ({ dur, close }) => {
  const f = useCurrentFrame();
  const nod = close ? ease(f, 50, 60, 0, 8) - ease(f, 62, 72, 0, 8) : 0;
  return (
    <Cam dur={dur} z={close ? [1.0, 1.1] : [1.0, 1.05]}>
      <Blur px={close ? 9 : 0}><DawnSea sun={0.7} horizon={400} /><Sand top={800} /></Blur>
      {close
        ? <Head cx={960} cy={480 + nod} s={2.7}><Coach expression="stern" rightHand={undefined} /></Head>
        : <Layer>
            <rect x={600} y={560} width={16} height={330} fill="#444" /><rect x={1300} y={560} width={16} height={330} fill="#444" />
            <rect x={580} y={520} width={760} height={70} fill="#d62839" stroke={INK} strokeWidth={6} />
            <text x={960} y={572} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={50} fill="#fff">FINISH</text>
            <Place x={960} y={1000} s={1.0}><Coach expression="stern" rightHand={undefined} armPose="crossed" /></Place>
          </Layer>}
    </Cam>
  );
};

const Blanket: React.FC<{ cx: number; cy: number; s: number }> = ({ cx, cy, s }) => (
  <Layer>
    <g transform={`translate(${cx} ${cy}) scale(${s})`}>
      <path d="M -70 40 Q 0 20 70 40 L 120 400 L -120 400 Z" fill="#b5443c" stroke={INK} strokeWidth={6} />
      {[0, 1, 2, 3].map((i) => <line key={i} x1={-100 + i * 8} y1={110 + i * 80} x2={100 - i * 8} y2={110 + i * 80} stroke="#e9c46a" strokeWidth={8} />)}
    </g>
  </Layer>
);

const EveningPier: React.FC<{ dur: number; ryderX?: (f: number) => number; heroSit?: boolean; text?: string }> = ({ dur, ryderX, text }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill>
      <PierSide deckY={600} />
      <Layer>
        <Place x={700} y={572} s={0.8}><HeroFinal expression="neutral" goggles="taped" /></Place>
        {ryderX && (
          <>
            <Place x={ryderX(f)} y={572} s={0.85}><RyderFinal walk={ryderX(f) > 1100 ? 1.2 : 0} rightHand={undefined} /></Place>
            <Blanket cx={ryderX(f)} cy={572 - 300 * 0.85} s={0.85} />
          </>
        )}
      </Layer>
      {text && <Pop text={text} x={960} y={160} size={80} color="#fff" bg="#e76f51" at={0} />}
    </Cam>
  );
};

const RyderClose: React.FC<{ dur: number; shake?: boolean; offer?: boolean }> = ({ dur, shake, offer }) => {
  const f = useCurrentFrame();
  const j = shake || offer ? Math.sin(f * 2.3) * 4 : 0;
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <Blur><AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill></Blur>
      <Head cx={960 + j} cy={430} s={2.4}><RyderFinal armPose="down" rightHand={undefined} /></Head>
      <Blanket cx={960 + j} cy={430 + 337 * 2.4 - 315 * 2.4} s={2.4} />
      {offer && <Layer><g transform={`translate(${960 + j} ${interpolate(f, [0, 20], [1200, 900], { extrapolateRight: "clamp" })}) scale(5)`}><GogglesBox /></g></Layer>}
      {shake && <Layer><g transform={`translate(${960 + j * 2} 980)`}><path d="M -160 -20 l -20 -20 M -160 10 l -30 0 M 160 -20 l 20 -20 M 160 10 l 30 0" stroke="#fff" strokeWidth={6} /></g></Layer>}
    </Cam>
  );
};

const BoxOpen: React.FC<{ dur: number; tag?: boolean }> = ({ dur, tag }) => {
  const f = useCurrentFrame();
  const lid = ease(f, 0, 14, 0, -70);
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, #f4a97f, #5a3a50)" }} />
      <Layer>
        <rect x={560} y={420} width={800} height={420} rx={16} fill="#1d3557" stroke={INK} strokeWidth={10} />
        <rect x={600} y={460} width={720} height={340} rx={10} fill="#f1e9da" />
        <g transform={`translate(560 420) rotate(${lid})`}><rect x={0} y={-30} width={800} height={60} rx={10} fill="#274472" stroke={INK} strokeWidth={10} /></g>
        <g transform="translate(960 630)"><Goggles r={210} kind="new" onForehead={false} /></g>
        {tag && (
          <g transform={`translate(1380 450) rotate(${12 + Math.sin(f / 8) * 4})`}>
            <line x1={-120} y1={0} x2={0} y2={0} stroke={INK} strokeWidth={4} />
            <rect x={0} y={-50} width={220} height={100} rx={12} fill="#fff" stroke={INK} strokeWidth={6} />
            <text x={110} y={22} textAnchor="middle" fontFamily={FONT} fontWeight={900} fontSize={60} fill="#d62839">$40</text>
          </g>
        )}
      </Layer>
      <Pop text={tag ? "THE EXPENSIVE KIND" : "NEW GOGGLES"} x={960} y={200} size={80} color="#fff" bg={INK} at={6} />
    </Cam>
  );
};

const LongLook: React.FC<{ dur: number }> = ({ dur }) => (
  <Cam dur={dur} z={[1.0, 1.15]}>
    <Blur><AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill></Blur>
    <Head cx={960} cy={520} s={3.0}><HeroFinal expression="neutral" goggles="taped" lookX={-0.3} /></Head>
  </Cam>
);

const TapedOn: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const on = f > 30;
  return (
    <Cam dur={dur} z={[1.0, 1.12]}>
      <Blur><AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill></Blur>
      <Head cx={960} cy={520} s={3.6}><HeroFinal expression={on ? "determined" : "neutral"} gogglesOnEyes={on} /></Head>
      {on && <Flash at={[31]} color="#ffffff" />}
    </Cam>
  );
};

const Dive: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const t = Math.min(1, f / 40);
  const x = 700 + t * 420;
  const y = 572 - Math.sin(t * Math.PI) * 180 + t * t * 260;
  return (
    <Cam dur={dur} z={[1.0, 1.05]}>
      <AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill>
      <PierSide deckY={600} />
      <Layer>
        {f < 44 && <g transform={`translate(${x} ${y}) rotate(${t * 150})`}><g transform="scale(0.8)"><HeroFinal expression="determined" gogglesOnEyes armPose="raise" /></g></g>}
        {f >= 40 && f < 70 && Array.from({ length: 10 }).map((_, i) => <circle key={i} cx={1130 + (i - 5) * 22 * ((f - 40) / 10)} cy={830 - Math.sin(i) * 40 * ((f - 40) / 10) + ((f - 40) ** 2) * 0.3} r={9} fill="#fff" opacity={1 - (f - 40) / 30} />)}
      </Layer>
      {f >= 44 && <Bubbles x={1130} y={880} count={8} seed="dv" />}
    </Cam>
  );
};

const PourTea: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.0, 1.08]}>
      <AbsoluteFill style={{ filter: "hue-rotate(-12deg) saturate(1.2)" }}><DawnSea flat sun={0.1} horizon={560} /></AbsoluteFill>
      <PierSide deckY={600} />
      <Layer>
        <Place x={420} y={572} s={0.95}><Fisherman expression="kind" lookX={1} rightHand={undefined} leftHand={undefined} armPose="reach" /></Place>
        <g transform="translate(420 300) scale(2.4) rotate(70)"><Thermos /></g>
        <path d={`M 470 300 Q 480 ${330 + Math.sin(f / 3) * 4} 470 360`} stroke="#c58b4e" strokeWidth={8} fill="none" />
        <rect x={440} y={360} width={60} height={60} rx={8} fill="#f1f1f1" stroke={INK} strokeWidth={5} />
        <Bubbles x={1200} y={760} count={6} seed="pt" spread={40} />
      </Layer>
      <WaterFront y={640} color="#3d5a80" opacity={0.5} />
    </Cam>
  );
};

const BigWatch: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const sec = 3 * 60 + 12 + Math.floor(f / 30);
  const ang = (f / 30) * 6;
  return (
    <Cam dur={dur} z={[1.0, 1.1]}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, #f4a97f, #5a3a50)" }} />
      <Layer>
        <g transform="translate(960 560)">
          <rect x={-40} y={-360} width={80} height={60} rx={10} fill="#c9d1d9" stroke={INK} strokeWidth={10} />
          <circle r={300} fill="#f4f4f4" stroke={INK} strokeWidth={16} />
          {Array.from({ length: 12 }).map((_, i) => <line key={i} x1={0} y1={-270} x2={0} y2={-240} stroke={INK} strokeWidth={8} transform={`rotate(${i * 30})`} />)}
          <line x1={0} y1={0} x2={0} y2={-230} stroke="#e23" strokeWidth={12} strokeLinecap="round" transform={`rotate(${72 + ang})`} />
          <circle r={18} fill={INK} />
          <text y={130} textAnchor="middle" fontFamily="DejaVu Sans Mono, monospace" fontWeight={700} fontSize={80} fill={INK}>{`${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, "0")}`}</text>
        </g>
      </Layer>
    </Cam>
  );
};

const WallRank: React.FC<{ dur: number; title?: string; rows?: string[]; hi?: number; gold?: boolean; drop?: boolean }> = ({ dur, title = "MONTHLY RANKING", rows = [], hi = -1, gold, drop }) => {
  const f = useCurrentFrame();
  const y = drop ? ease(f, 0, 14, -1000, 90) : 90;
  return (
    <Cam dur={dur} z={[1.0, 1.06]}>
      <Hallway />
      <Paper x={510} y={y} w={900} h={900} title={title} rows={rows} highlight={hi} size={56} titleColor={gold ? "#b8860b" : "#1f4e8c"} />
      {gold && <Flash at={[0]} color="#fff6c8" />}
      {gold && <Stamp text="#1" x={1520} y={330} at={14} size={150} color="#b8860b" rot={-10} />}
    </Cam>
  );
};

const DarkPeace: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  return (
    <Cam dur={dur} z={[1.1, 1.0]}>
      <Underwater darkness={0.6} />
      <Head cx={960} cy={520 + Math.sin(f / 22) * 8} s={0.5} rot={-8 + Math.sin(f / 30) * 3}><HeroAcademy expression="calm" gogglesOnEyes /></Head>
      <Bubbles x={968} y={510} count={6} seed="dp" spread={10} />
      <Pop text="3 YEARS" x={960} y={180} size={70} color="#cfe3ee" at={22} />
    </Cam>
  );
};

const Anywhere: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const cast: [Who, number][] = [[Sprinter, 300], [Fish, 560], [Machine, 1360], [RyderFinal, 1620]];
  return (
    <Cam dur={dur} z={[1.12, 1.0]} origin="50% 70%">
      <AcademyPool />
      <Layer>
        {cast.map(([C, x], i) => <Place key={i} x={x} y={1040} s={0.68}><C expression="smile" rightHand={undefined} lookX={x < 960 ? 1 : -1} /></Place>)}
        <Place x={960} y={1060} s={0.8}><HeroAcademy expression="smile" /></Place>
      </Layer>
      <Flash at={[0]} color="#ffffff" />
    </Cam>
  );
};

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const o = ease(f, 0, 15);
  return (
    <AbsoluteFill style={{ background: "#0a1628", alignItems: "center", justifyContent: "center", fontFamily: FONT, opacity: o }}>
      <div style={{ fontSize: 120, fontWeight: 900, color: "#fff", letterSpacing: 6 }}>HOLD YOUR BREATH</div>
      <div style={{ fontSize: 50, fontWeight: 800, color: "#4cc9f0", marginTop: 30, letterSpacing: 12 }}>STICKWORLD</div>
      <div style={{ fontSize: 30, color: "#ffd166", marginTop: 60 }}>⚠ Never train breath-holding alone.</div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shots
type Shot = { from: number; to: number; el: (d: number) => React.ReactNode };

const RANK_BASE = ["1.  RYDER", "2.  THE SPRINTER", "3.  THE FISH", "...", "199. P. HUGHES", "200. YOU"];

const shots: Shot[] = [
  { from: 0, to: 150, el: (d) => <Surface dur={d} /> },
  { from: 150, to: 220, el: (d) => <BoatNear dur={d} far /> },
  { from: 220, to: 270, el: (d) => <BoatNear dur={d} pull /> },
  { from: 270, to: 337, el: (d) => <Cpr dur={d} /> },
  { from: 337, to: 373, el: (d) => <Cpr dur={d} count={5} /> },
  { from: 373, to: 400, el: (d) => <Cpr dur={d} count={10} /> },
  { from: 400, to: 471, el: (d) => <Coughs dur={d} /> },
  { from: 471, to: 527, el: (d) => <Shake dur={d} reach /> },
  { from: 527, to: 568, el: (d) => <Shake dur={d} /> },
  { from: 568, to: 650, el: (d) => <FinishFar dur={d} /> },
  { from: 650, to: 828, el: (d) => <Alone dur={d} /> },
  { from: 828, to: 1011, el: (d) => <WalkOut dur={d} /> },
  { from: 1011, to: 1053, el: (d) => <LastPlace dur={d} /> },
  { from: 1053, to: 1091, el: (d) => <LastPlace dur={d} again /> },
  { from: 1091, to: 1169, el: (d) => <Standing dur={d} /> },
  { from: 1169, to: 1339, el: (d) => <Chat dur={d} /> },
  { from: 1339, to: 1410, el: (d) => <CoachLook dur={d} /> },
  { from: 1410, to: 1498, el: (d) => <CoachLook dur={d} close /> },
  { from: 1498, to: 1579, el: (d) => <EveningPier dur={d} ryderX={(f) => interpolate(f, [0, 60], [1700, 1180], { extrapolateRight: "clamp" })} text="THAT EVENING" /> },
  { from: 1579, to: 1625, el: (d) => <RyderClose dur={d} /> },
  { from: 1625, to: 1670, el: (d) => <RyderClose dur={d} shake /> },
  { from: 1670, to: 1732, el: (d) => <RyderClose dur={d} offer /> },
  { from: 1732, to: 1773, el: (d) => <BoxOpen dur={d} /> },
  { from: 1773, to: 1830, el: (d) => <BoxOpen dur={d} tag /> },
  { from: 1830, to: 1908, el: (d) => <LongLook dur={d} /> },
  { from: 1908, to: 1985, el: (d) => <TapedOn dur={d} /> },
  { from: 1985, to: 2085, el: (d) => <Dive dur={d} /> },
  { from: 2085, to: 2200, el: (d) => <PourTea dur={d} /> },
  { from: 2200, to: 2289, el: (d) => <BigWatch dur={d} /> },
  { from: 2289, to: 2403, el: (d) => <WallRank dur={d} rows={RANK_BASE} drop /> },
  { from: 2403, to: 2471, el: (d) => <WallRank dur={d} title="50 m FREESTYLE" rows={["1.  RYDER", "2.  THE SPRINTER", "...", "200. YOU"]} hi={3} /> },
  { from: 2471, to: 2543, el: (d) => <WallRank dur={d} title="OPEN WATER" rows={["1.  THE MACHINE", "2.  THE FISH", "...", "200. YOU"]} hi={3} /> },
  { from: 2543, to: 2611, el: (d) => <WallRank dur={d} title="UNDERWATER" rows={["1.  YOU", "2.  RYDER", "3.  THE MACHINE", "4.  THE FISH"]} hi={0} gold /> },
  { from: 2611, to: 2766, el: (d) => <DarkPeace dur={d} /> },
  { from: 2766, to: VO_END, el: (d) => <Anywhere dur={d} /> },
  { from: VO_END, to: PART9_FRAMES, el: () => <EndCard /> },
];

export const Part9: React.FC = () => (
  <AbsoluteFill style={{ background: "#0a1628" }}>
    {shots.map((s, i) => (
      <Sequence key={i} from={s.from} durationInFrames={s.to - s.from}>
        {s.el(s.to - s.from)}
      </Sequence>
    ))}
    <Vignette strength={0.35} />
    <Audio src={staticFile("audio/part9.mp3")} />
  </AbsoluteFill>
);
