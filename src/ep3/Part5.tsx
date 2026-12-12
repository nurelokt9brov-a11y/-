import React from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { EffectComposer, Bloom, Vignette, N8AO, Noise } from "@react-three/postprocessing";
import * as THREE from "three";
import { Pose } from "./three/Char2";
import { Char3, HERO3_SCHOOL, MIRA3, DAX3, KID3 } from "./three/Char3";
import { Env, Cam, Room } from "./three/Scene2";
import { HouseNight, Cutaway, Lying } from "./three/Sets2";
import { Hallway, Cafeteria, EXTRAS } from "./three/Sets3";
import { Van, SuitLight, ArmLock, TableCrack } from "./three/Sets5";
import { BigText, Word } from "../ep2/Engine";
import { makeTL, TLAudio } from "./Timeline";
import words from "./words5.json";

const LEAD = 0.3;
const TL = makeTL(44.72, [
  { at: 6.95, line: "dax/wires" },
  { at: 17.35, line: "dax/arm" },
  { at: 32.85, line: "mira/letwin" },
  { at: 41.35, line: "mira/garden" },
]);
const A = TL.A;
export const P5_FRAMES = Math.round((TL.total + LEAD + 1.2) * 30);
const L = (k: string) => TL.lines.find((l) => l.key === k)!;
const LW = L("dax/wires"), LA = L("dax/arm"), LL = L("mira/letwin"), LG = L("mira/garden");

const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const sit = (s: number, p: Pose = {}): [Pose, number] => [{ lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, lSh: [-0.6, 0, 0.12], rSh: [-0.6, 0, -0.12], lEl: 1.0, rEl: 1.0, ...p }, 0.5 - 0.93 * s];

type Scene = "phone" | "hero" | "fake" | "wires" | "locker" | "crowd" | "slam" | "arm" | "quiet" | "hands" | "lose" | "crack" | "mira" | "letwin" | "van" | "text" | "garden" | "floor";
type Shot = { a: number; b: number; s: Scene; cam: (u: number, t: number) => { pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number } };
const SHOTS: Shot[] = [
  { a: -1, b: A(3.4), s: "phone", cam: (u) => ({ pos: V(0.5, 1.5, 3.5), tgt: V(0, 1.3, -1), fov: 44 }) },
  { a: A(3.4), b: A(5.4), s: "hero", cam: (u) => ({ pos: V(1.6 - u * 0.3, 1.5, 2.2), tgt: V(-0.2, 1.3, -0.6), fov: 44 }) },
  { a: A(5.4), b: LW.t0 - 0.15, s: "fake", cam: (u) => ({ pos: V(-1.4 + u * 0.3, 1.5, 2.2), tgt: V(0.3, 1.3, -0.6), fov: 44 }) },
  { a: LW.t0 - 0.15, b: A(6.96), s: "wires", cam: (u) => ({ pos: V(1.1 - u * 0.2, 1.65, 2.3 - u * 0.2), tgt: V(-0.2, 1.7, -0.3), fov: 40 }) },
  { a: A(6.96), b: A(10.0), s: "locker", cam: (u) => ({ pos: V(1.5 - u * 0.2, 1.5, 0.3), tgt: V(-0.2, 1.4, -1.1), fov: 44 }) },
  { a: A(10.0), b: A(13.8), s: "crowd", cam: (u) => ({ pos: V(2.6 - u * 0.4, 2.9, 3.4), tgt: V(0.6, 0.8, -0.9), fov: 48 }) },
  { a: A(13.8), b: LA.t0 - 0.15, s: "slam", cam: (u) => ({ pos: V(2.4 - u * 0.3, 1.4, 0.1), tgt: V(0, 1.05, 0), fov: 42 }) },
  { a: LA.t0 - 0.15, b: A(17.36), s: "arm", cam: (u) => ({ pos: V(-0.3, 1.75, -1.3 + u * 0.15), tgt: V(-0.1, 1.75, 0.75), fov: 36 }) },
  { a: A(17.36), b: A(19.9), s: "quiet", cam: (u) => ({ pos: V(0, 3.0, 6.5 - u * 0.8), tgt: V(0, 0.9, 0), fov: 48 }) },
  { a: A(19.9), b: A(23.2), s: "hands", cam: (u) => ({ pos: V(1.0 - u * 0.15, 1.0, 0.0), tgt: V(0, 1.0, 0), fov: 34 }) },
  { a: A(23.2), b: A(26.1), s: "lose", cam: (u) => ({ pos: V(1.9, 1.35, 0.4), tgt: V(0, 1.1, 0), fov: 44 }) },
  { a: A(26.1), b: A(31.3), s: "crack", cam: (u) => ({ pos: V(0.55, 1.15, -0.55), tgt: V(0.0, 0.81, 0.0), fov: 40 }) },
  { a: A(31.3), b: LL.t0 - 0.1, s: "mira", cam: (u) => ({ pos: V(-1.6, 1.45, -0.6 + u * 0.1), tgt: V(-1.0, 1.35, -1.9), fov: 38 }) },
  { a: LL.t0 - 0.1, b: A(32.86), s: "letwin", cam: (u) => ({ pos: V(-1.4, 1.35, 0.7), tgt: V(-0.2, 1.1, -0.75), fov: 40 }) },
  { a: A(32.86), b: A(37.4), s: "van", cam: (u) => ({ pos: V(7.5 - u * 1.0, 1.9, 9.5), tgt: V(-0.5, 1.2, -0.5), fov: 46 }) },
  { a: A(37.4), b: LG.t0 - 0.2, s: "text", cam: (u) => ({ pos: V(-1.0 - u * 0.15, 1.45, -0.55), tgt: V(-2.2, 0.85, -1.45), fov: 36 }) },
  { a: LG.t0 - 0.2, b: A(41.75), s: "garden", cam: (u) => ({ pos: V(8.6, 1.4, 0.0), tgt: V(2.0, 1.0, 1.4), fov: 44 }) },
  { a: A(41.75), b: 999, s: "floor", cam: (u) => ({ pos: V(1.2 - u * 0.6, 1.4, 8.6 - u * 0.8), tgt: V(-0.6, -0.9, 0), fov: 46 }) },
];

const Day: React.FC<{ bg?: string }> = ({ bg = "#e8efe4" }) => (
  <>
    <color attach="background" args={[bg]} />
    <ambientLight intensity={0.65} /><hemisphereLight args={["#ffffff", "#5a4030", 0.6]} />
    <directionalLight position={[4, 8, 5]} intensity={2.2} color="#fff3e0" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-8} shadow-camera-right={8} shadow-camera-top={8} shadow-camera-bottom={-8} />
  </>
);
const Night: React.FC = () => (<><ambientLight intensity={0.25} color="#8090ff" /><hemisphereLight args={["#5060c0", "#101018", 0.4]} /><directionalLight position={[9, 9, -10]} intensity={0.8} color="#b8c8ff" castShadow /></>);

const World: React.FC<{ s: Scene; t: number; f: number }> = ({ s, t, f }) => {
  if (s === "phone" || s === "hero" || s === "fake" || s === "wires") {
    return (<><Day bg="#efe6d2" /><Hallway />
      {EXTRAS.slice(0, 5).map((lk, i) => <Char3 key={i} pose={{ rSh: [-1.3, 0.2, -0.1], rEl: 1.5, headX: 0.35, blink: 0.3, mouth: s === "hero" && Math.sin(f * 0.5 + i) > 0.3 ? 1.6 : s === "fake" && i % 2 ? 1.2 : 0, bend: 0.05 }} look={lk} position={[-1.8 + i * 0.9, 0, -0.6 + (i % 2) * 0.7]} rotationY={0.2 - i * 0.12} scale={0.74} t={f} prop="phone" />)}
      {s === "wires" && <Char3 pose={{ rSh: [-1.6, 0.3, -0.3], rEl: 0.1, lSh: [-0.5, 0, 0.6], lEl: 1.2, mouth: TL.mouth("dax/wires", t), headX: -0.05, bend: -0.05 }} look={DAX3} position={[-0.2, 0, 0.4]} rotationY={0.5} scale={0.82} t={f} />}
    </>);
  }
  if (s === "locker") {
    const punch = Math.max(0, Math.sin((t - A(6.96)) * 5));
    return (<><Day bg="#efe6d2" /><Hallway />
      <Char3 pose={{ rSh: [-1.5 + punch * 0.1, 0, -0.1], rEl: 1.4 - punch * 1.3, lSh: [-0.3, 0, 0.3], lEl: 1.0, strain: 0.8, mouth: 1, headX: 0.05, bend: 0.05 + punch * 0.1 }} look={DAX3} position={[0.1, 0, -0.75]} rotationY={Math.PI - 0.4} scale={0.82} t={f} />
      <mesh position={[-0.05, 1.3, -1.49]}><sphereGeometry args={[0.12, 12, 8]} /><meshStandardMaterial color="#1d3f80" /></mesh>
    </>);
  }
  // cafeteria scenes
  const heroSit = sit(0.78, { blink: 0.4, lSh: [-0.9, 0, 0.1], lEl: 1.3, rSh: [-0.9, 0, -0.1], rEl: 1.3 });
  if (s === "crowd") {
    return (<><Day /><Cafeteria f={f} extras={false} />
      <Char3 pose={heroSit[0]} look={HERO3_SCHOOL} position={[0, heroSit[1], -0.75]} scale={0.78} t={f} />
      {EXTRAS.map((lk, i) => { const a = -0.9 + i * 0.36; return <Char3 key={i} pose={{ rSh: [-1.3, 0.2, -0.1], rEl: 1.5, blink: 0.2, mouth: Math.sin(f * 0.5 + i) > 0.4 ? 1.6 : 0 }} look={lk} position={[Math.sin(a) * 1.6, 0, -0.75 + Math.cos(a) * 1.2 + 0.6]} rotationY={Math.PI + a} scale={0.74} t={f} prop="phone" />; })}
      <Char3 pose={{ lSh: [-1.2, 0.6, 0.2], rSh: [-1.2, -0.6, -0.2], lEl: 1.8, rEl: 1.8, strain: 0.5, blink: 0.5, headX: 0.1 }} look={DAX3} position={[3.0, 0, -2.0]} rotationY={-1.2} scale={0.82} t={f} />
    </>);
  }
  if (s === "slam" || s === "arm" || s === "quiet" || s === "hands" || s === "lose" || s === "crack" || s === "mira" || s === "letwin") {
    const slam = s === "slam" ? ip(t, [A(15.6), A(16.0)], [0, 1], Easing.in(Easing.quad)) : 1;
    const lose = s === "lose" ? ip(t, [A(23.4), A(25.9)], [0, 1], Easing.inOut(Easing.sin)) : s === "crack" || s === "mira" || s === "letwin" ? 1 : 0;
    const wrestle = s === "hands" || s === "lose" || s === "crack" || s === "mira" || s === "letwin" || s === "quiet";
    const shake = wrestle && lose < 1 ? Math.sin(f * 1.9) * 0.008 : 0;
    const [hp, hy] = sit(0.78, wrestle ? { rSh: [-1.15, 0.2, -0.1], rEl: 1.6, lSh: [-0.7, 0, 0.1], lEl: 1.3, blink: 0.4, headY: s === "letwin" ? 0.6 : 0 } : { blink: 0.4, headX: -0.1, lookY: 0.4 });
    const daxP: Pose = wrestle ? { y: 0, rSh: [-1.15, 0.2, -0.1], rEl: 1.6, lSh: [-0.6, 0, 0.3], lEl: 1.0, strain: lose < 1 ? 1 : 0, mouth: lose >= 1 ? 1.8 : 1, bend: 0.2, blink: lose >= 1 ? -0.3 : 0.2 }
      : { rSh: [-1.2 - (1 - slam) * 0.9, 0.2, -0.15], rEl: 1.6, bend: 0.35 * slam, lSh: [-0.4, 0, 0.4], lEl: 1.2, mouth: TL.mouth("dax/arm", t), headX: -0.15 };
    const [, dy] = sit(0.82);
    const crack = s === "crack" ? ip(t, [A(26.6), A(28.6)], [0, 1]) : s === "mira" || s === "letwin" ? 1 : 0;
    const miraUp = s === "letwin";
    const [mp, my] = sit(0.7, { blink: s === "mira" ? -0.4 : 0.3, mouth: TL.mouth("mira/letwin", t), headX: s === "mira" ? 0.35 : 0, lookY: s === "mira" ? -0.6 : 0, lSh: [-0.6, 0, 0.12], rSh: [-0.6, 0, -0.12] });
    return (<><Day /><Cafeteria f={f} extras={s === "quiet"} />
      <Char3 pose={hp} look={HERO3_SCHOOL} position={[0.22, hy, -0.75]} scale={0.78} t={f} />
      {wrestle || s === "arm" ? <Char3 pose={wrestle ? { ...daxP, lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5 } : daxP} look={DAX3} position={wrestle ? [-0.22, dy, 0.75] : [-0.1, 0, 0.95]} rotationY={Math.PI} scale={0.82} t={f} />
        : <Char3 pose={daxP} look={DAX3} position={[-0.1, 0, 0.95 - slam * 0.1]} rotationY={Math.PI} scale={0.82} t={f} />}
      {(s === "hands" || s === "lose" || s === "crack") && <ArmLock lose={lose} heroSkin="#eceaf4" daxSkin="#c99a74" heroSleeve="#8e96a8" daxSleeve="#d62d3a" shake={shake} />}
      <TableCrack p={crack} pos={[0.0, 0.812, 0]} />
      {(s === "quiet" || s === "lose" || s === "crack" || s === "mira") && EXTRAS.map((lk, i) => { const a = -1.2 + i * 0.5; return <Char3 key={i} pose={{ lSh: [-0.2, 0, 0.12], rSh: [s === "crack" ? -2.6 : -0.2, 0, -0.3], rEl: 0.3, blink: s === "quiet" ? -0.3 : 0.2, mouth: s === "crack" ? (Math.sin(f * 0.6 + i) > 0 ? 1.8 : 0.4) : s === "quiet" ? 0.6 : 0 }} look={lk} position={[Math.sin(a) * 2.3, 0, Math.cos(a) * 1.9]} rotationY={Math.PI + a} scale={0.74} t={f} />; })}
      {(s === "mira" || s === "letwin") && <Char3 pose={miraUp ? { ...mp } : { blink: -0.4, headX: 0.3, lookY: -0.6, lSh: [-0.3, 0, 0.2], rSh: [-1.2, 0.3, -0.1], rEl: 1.6 }} look={MIRA3} position={miraUp ? [-0.55, my, -0.75] : [-1.0, 0, -1.9]} rotationY={miraUp ? 0.2 : 0.5} scale={0.7} t={f} />}
    </>);
  }
  if (s === "van" || s === "garden") {
    return (<><Night /><HouseNight cartX={100} f={f} /><Van p={[-4.2, 0, 5.4]} />
      <pointLight position={[3.5, 4, 3.6]} color="#ffcf8a" intensity={10} distance={9} />
      <mesh position={[3.5, 2, 4.2]}><cylinderGeometry args={[0.05, 0.05, 4, 8]} /><meshStandardMaterial color="#333" /></mesh>
      {s === "garden" && [0, 1, 2, 3, 4].map((i) => <SuitLight key={i} p={[2.6 + i * 0.6, 0, 2.2 - (i % 2) * 0.8]} ry={-1.9 + i * 0.1} f={f} i={i} />)}
    </>);
  }
  if (s === "text") {
    return (<><color attach="background" args={["#05040a"]} /><ambientLight intensity={0.12} color="#8090ff" /><Room v={0} hit={-1} />
      <Lying look={MIRA3} pose={{ rSh: [-2.2, 0, -0.2], rEl: 1.2, blink: -0.1, headX: 0.15 }} scale={0.7} feet={[-0.5, 0.76, -1.45]} f={f} />
      <pointLight position={[-1.75, 1.15, -1.6]} color="#9fd0ff" intensity={0.35} distance={1.6} />
      <mesh position={[-1.75, 1.08, -1.78]} rotation={[0.9, 0, 0]}><boxGeometry args={[0.16, 0.012, 0.3]} /><meshBasicMaterial color="#cfe8ff" /></mesh>
      <mesh position={[-1.05, 0.73, -1.45]}><boxGeometry args={[1.0, 0.07, 1.25]} /><meshStandardMaterial color="#3a8a6a" roughness={0.95} /></mesh>
    </>);
  }
  if (s === "floor") return (<><ambientLight intensity={0.35} color="#a9a0ff" /><directionalLight position={[2, 5, 6]} intensity={1.2} castShadow /><Cutaway bolts={5} f={f} kid={{ ...KID3 }} /></>);
  return null;
};

// ---------- 2D overlays ----------
const Phone: React.FC<{ t: number }> = ({ t }) => {
  const views = Math.round(ip(t, [0, 2.6], [1200, 4000000], Easing.in(Easing.cubic)));
  const sc = ip(t, [-0.3, 0.2], [0.6, 1], Easing.out(Easing.back(1.6)));
  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div style={{ width: 520, height: 920, borderRadius: 60, background: "#0b0d14", border: "14px solid #222", transform: `scale(${sc}) rotate(-4deg)`, overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,0.6)", position: "relative" }}>
        <div style={{ position: "absolute", top: 120, left: 0, right: 0, height: 300, background: "linear-gradient(#3a3550,#1a1820)" }}>
          <div style={{ position: "absolute", left: 60, right: 60, top: 70, height: 26, background: "#888", transform: "rotate(-3deg)" }} />
          <div style={{ position: "absolute", left: 230, top: 96, width: 60, height: 60, borderRadius: 30, background: "#eceaf4", border: "5px solid #111" }} />
          <div style={{ position: "absolute", left: 250, top: 156, width: 20, height: 100, background: "#8e96a8" }} />
          <div style={{ position: "absolute", left: 18, top: 16, padding: "4px 14px", background: "#e0242f", color: "#fff", fontFamily: "Anton, Impact, sans-serif", fontSize: 30, borderRadius: 8 }}>● LIVE</div>
        </div>
        <div style={{ position: "absolute", top: 450, left: 30, right: 30, color: "#fff", fontFamily: "Anton, Impact, sans-serif", fontSize: 46, lineHeight: 1.1 }}>KID CATCHES 2-TON TRUSS WITH ONE HAND?!</div>
        <div style={{ position: "absolute", top: 620, left: 30, color: "#ffe02e", fontFamily: "Anton, Impact, sans-serif", fontSize: 72 }}>{views.toLocaleString("en-US")}</div>
        <div style={{ position: "absolute", top: 710, left: 30, color: "#aaa", fontFamily: "Anton, Impact, sans-serif", fontSize: 40 }}>VIEWS</div>
      </div>
    </AbsoluteFill>
  );
};
const Comments: React.FC<{ t: number; list: string[]; color: string; t0: number }> = ({ t, list, color, t0 }) => (
  <AbsoluteFill>
    {list.map((c, i) => { const a = t - t0 - i * 0.22; if (a < 0) return null; const x = [120, 1250, 300, 1100, 650, 1400][i % 6], y = [140, 220, 600, 520, 300, 700][i % 6];
      return <div key={i} style={{ position: "absolute", left: x, top: y - a * 30, transform: `scale(${Math.min(1, a * 5)})`, padding: "14px 28px", background: "#fff", borderRadius: 30, border: `6px solid ${color}`, fontFamily: "Anton, Impact, sans-serif", fontSize: 54, color }}>{c}</div>; })}
  </AbsoluteFill>
);
const TextMsg: React.FC<{ t: number; t0: number }> = ({ t, t0 }) => {
  const a = t - t0; if (a < 0) return null;
  const typing = a < 0.7;
  return (
    <div style={{ position: "absolute", right: 120, top: 140, width: 640, transform: `translateY(${(1 - Math.min(1, a * 4)) * 60}px)`, opacity: Math.min(1, a * 4) }}>
      <div style={{ fontFamily: "Anton, Impact, sans-serif", color: "#5fe0a0", fontSize: 40, marginBottom: 10 }}>MIRA · 2:07 AM</div>
      <div style={{ background: "#2c2f3a", color: "#fff", borderRadius: 34, padding: "26px 34px", fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 46, lineHeight: 1.2 }}>{typing ? "• • •" : "there are men in your garden 😳"}</div>
      {a > 1.6 && <div style={{ marginTop: 16, background: "#2c2f3a", color: "#fff", borderRadius: 34, padding: "26px 34px", fontFamily: "Arial, sans-serif", fontWeight: 700, fontSize: 46 }}>like... five of them</div>}
    </div>
  );
};

export const Ep3Part5: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = f / 30 - LEAD;
  const shot = SHOTS.find((x) => t >= x.a && t < x.b) ?? SHOTS[SHOTS.length - 1];
  const st = Math.max(shot.a, -LEAD);
  const u = Math.min(1, (t - st) / (Math.min(shot.b, TL.total + 1) - st));
  let { pos, tgt, fov, roll = 0 } = shot.cam(u, t);
  fov *= 1 - 0.1 * Math.exp(-(t - st) * 7);
  const slamHit = ip(t, [A(16.0), A(16.05), A(16.5)], [0, 1, 0]);
  const sh = 0.004 + slamHit * 0.05 + (shot.s === "crack" ? 0.006 : 0);
  pos = pos.clone().add(V(Math.sin(f * 2.9) * sh + Math.sin(f * 0.13) * 0.02, Math.cos(f * 3.7) * sh + Math.sin(f * 0.17) * 0.015, 0));
  const T0 = LEAD;
  const blur = shot.s === "phone" ? "blur(6px) brightness(0.7)" : undefined;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ filter: blur }}>
        <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 45, near: 0.02, far: 200 }}>
          <Env />
          <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
          <World s={shot.s} t={t} f={f} />
          <EffectComposer multisampling={4}>
            <N8AO aoRadius={0.5} intensity={1.6} distanceFalloff={0.6} />
            <Bloom intensity={0.7} luminanceThreshold={0.86} luminanceSmoothing={0.2} mipmapBlur />
            <Noise opacity={0.035} />
            <Vignette eskil={false} offset={0.25} darkness={0.65} />
          </EffectComposer>
        </ThreeCanvas>
      </AbsoluteFill>
      {shot.s === "phone" && <Phone t={t} />}
      {shot.s === "hero" && <Comments t={t} t0={A(3.5)} list={["HERO!!", "HOW?!", "LEGEND", "GOAT"]} color="#2a9d8f" />}
      {shot.s === "fake" && <Comments t={t} t0={A(5.5)} list={["FAKE", "CGI", "WIRES", "STAGED", "AI VIDEO"]} color="#e0242f" />}
      {(shot.s === "garden" || shot.s === "text") && <TextMsg t={t} t0={LG.t0 - 0.9} />}
      <BigText text="4,000,000 VIEWS" at={T0 + A(2.4)} size={130} dur={1.4} y={-380} />
      <BigText text="NEVER LOST. ANYTHING." at={T0 + A(7.4)} size={110} dur={2.4} y={-330} color="#ff3b5c" />
      <BigText text="400 PEOPLE" at={T0 + A(17.8)} size={160} dur={2.0} y={-330} color="#ffffff" />
      <BigText text="1% = HAND GONE" at={T0 + A(20.6)} size={130} dur={2.2} y={-330} color="#ff3b5c" />
      <BigText text="LOSE. SLOWLY." at={T0 + A(23.4)} size={140} dur={2.4} y={-330} />
      <BigText text="NOBODY NOTICES" at={T0 + A(30.1)} size={120} dur={1.2} y={-330} color="#ffffff" />
      <BigText text="2:00 AM" at={T0 + A(37.5)} size={150} dur={1.8} y={-330} color="#ffffff" />
      <TLAudio tl={TL} file="ep3/part5.mp3" words={(words as any).words as Word[]} lead={T0} />
      <Audio src={staticFile("ep3/sfx/part5.wav")} />
      <Audio src={staticFile("ep3/sfx/part5_music.wav")} volume={0.5} />
    </AbsoluteFill>
  );
};
