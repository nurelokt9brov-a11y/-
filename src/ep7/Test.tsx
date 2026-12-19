// Ep7 test (no voice yet): shots 1–3 of "He Sold the Eiffel Tower…", captions at an estimated ~2.5 words/s.
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, Easing, useCurrentFrame, staticFile, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Cam, Env } from "../ep3/three/Scene2";
import { EffectComposer, N8AO, DepthOfField, Vignette, Noise, HueSaturation, BrightnessContrast } from "@react-three/postprocessing";
import { Tower, Paris, Cafe, Hotel, tex } from "./Sets7";
import { Drawn, DLook, HULL_THIN, INK } from "./Drawn";

export const EP7_TEST_FRAMES = 690;
const cl = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.sin), eo = Easing.out(Easing.cubic);
const ip = (t: number, a: number[], b: number[], e = io) => interpolate(t, a, b, { ...cl, easing: e });
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const L3 = (a: number[], b: number[], k: number) => V(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k);

const LUSTIG: DLook = { coat: "#6f7480", trim: "#d9d4c4", hat: "top", hatColor: "#1d1a24", stache: true, tie: "#8e1f2a", height: 1.04 };
const POISSON: DLook = { coat: "#9a6a3e", hat: "bowler", hatColor: "#4a3222", buttons: true, trim: "#e8c56a", width: 1.12, height: 0.95 };
const DEALERS: DLook[] = [
  { coat: "#3f8a4f", hat: "bowler", hatColor: "#2a2a2a", buttons: true, trim: "#e8e1d0" },
  { coat: "#b8323c", hat: "none", tie: "#1d1a24" },
  { coat: "#3a6fd0", hat: "bowler", hatColor: "#5a3420", tie: "#f2b630" },
  { coat: "#7a3fa8", hat: "none", buttons: true, trim: "#f2b630", width: 1.1 },
  { coat: "#e07a2f", hat: "bowler", hatColor: "#3a2618", tie: "#2f56c4" },
];

const plane = new THREE.PlaneGeometry(1, 1);
// ---------- props ----------
const Paper: React.FC<{ text?: string }> = ({ text = "SALE" }) => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(256, 340, (x) => { x.fillStyle = "#fbf4e2"; x.fillRect(0, 0, 256, 340); x.fillStyle = INK; x.font = "bold 40px serif"; x.textAlign = "center"; x.fillText(text, 128, 70); for (let i = 0; i < 7; i++) x.fillRect(30, 110 + i * 26, 196 - (i % 3) * 30, 6); x.fillStyle = "#b8323c"; x.beginPath(); x.arc(190, 300, 22, 0, 7); x.fill(); }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), [text]);
  return <mesh geometry={plane} material={m} scale={[0.21, 0.28, 1]} position={[0, -0.12, 0.03]} />;
};
const Newspaper: React.FC = () => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(512, 360, (x) => { x.fillStyle = "#f1ead6"; x.fillRect(0, 0, 512, 360); x.fillStyle = INK; x.font = "bold 46px serif"; x.textAlign = "center"; x.fillText("LE JOURNAL", 256, 56); x.font = "bold 34px serif"; x.fillText("TOWER RUSTING!", 256, 110); x.strokeStyle = "#8a4520"; x.lineWidth = 10; x.beginPath(); x.moveTo(200, 330); x.lineTo(256, 140); x.lineTo(312, 330); x.stroke(); x.fillStyle = "#b8642c"; for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(220 + (i * 37) % 80, 180 + (i * 53) % 140, 7, 0, 7); x.fill(); } for (let i = 0; i < 8; i++) { x.fillStyle = INK; x.fillRect(20, 140 + i * 24, 150, 6); x.fillRect(342, 140 + i * 24, 150, 6); } }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), []);
  return <group><mesh geometry={plane} material={m} scale={[0.62, 0.44, 1]} /><mesh geometry={plane} material={HULL_THIN} scale={[0.64, 0.46, 1]} position={[0, 0, -0.003]} /></group>;
};

// ---------- captions ----------
const CAPS: [number, number, string][] = (() => {
  const lines = ["In 1925, a man sold the Eiffel Tower. And the buyer said thank you.", "Victor Lustig read in the paper that the tower was rusting, and Paris could barely afford to paint it.", "So he printed fake government letters, called himself an official, and invited six scrap dealers to a fancy hotel. Top secret, he said."];
  const out: [number, number, string][] = []; let t = 0.15; for (const l of lines) for (const w of l.split(" ")) { out.push([t, t + 0.4, w]); t += 0.4; } return out;
})();
const useFont = () => { const [h] = React.useState(() => delayRender("font")); React.useEffect(() => { const f = new FontFace("CapFont", `url(${staticFile("fonts/Inter-ExtraBold.otf")})`); f.load().then((ff) => { (document as any).fonts.add(ff); continueRender(h); }).catch(() => continueRender(h)); }, [h]); };
const Caption: React.FC<{ t: number }> = ({ t }) => { const c = CAPS.find(([a, b]) => t >= a && t < b); if (!c) return null; return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 1180 }}><div style={{ fontFamily: "CapFont", fontSize: 104, color: "#fff", WebkitTextStroke: "13px #17131c", paintOrder: "stroke fill", textShadow: "0 6px 0 rgba(0,0,0,0.35)" }}>{c[2].toLowerCase()}</div></AbsoluteFill>; };

export const Ep7Test: React.FC = () => {
  useFont();
  const f = useCurrentFrame(); const t = f / 30;
  let world: React.ReactNode, pos: THREE.Vector3, tgt: THREE.Vector3, fov = 40, sky = "#a8dcff", out = false;
  const blink = (k: number) => (((f + k * 41) % 97) < 4 ? 1 : 0);
  if (t < 5.35) {
    // shot 1: camera falls from the tower top down to the handshake that sells it
    const k = ip(t, [0, 3.2], [0, 1], Easing.out(Easing.quad));
    const shake = Math.sin(t * 2 * Math.PI * 1.6) * 0.25 * ip(t, [3.6, 3.9, 4.6, 4.8], [0, 1, 1, 0]);
    const bow = ip(t, [4.55, 4.85, 5.3], [0, 1, 0.6]);
    world = (<><Paris t={t} /><Tower />{[[DEALERS[1], -2.6, -7, 0.55], [DEALERS[2], 2.4, -11, -0.5], [DEALERS[4], -1.2, -15, 0.45]].map(([lk, x0, z, v]: any, i) => { const ph = t * 6 + i; return <Drawn key={`w${i}`} look={lk} position={[x0 + v * t, 0, z]} rotationY={Math.sign(v) * Math.PI / 2} pose={{ face: "smirk", blink: blink(9 + i), lHip: Math.sin(ph) * 0.35, rHip: -Math.sin(ph) * 0.35, lKn: Math.max(0, -Math.sin(ph)) * 0.5, rKn: Math.max(0, Math.sin(ph)) * 0.5, lSh: [-Math.sin(ph) * 0.3, 0.12], rSh: [Math.sin(ph) * 0.3, -0.12], y: -Math.abs(Math.cos(ph)) * 0.015 }} />; })}
      <Drawn look={LUSTIG} position={[-0.42, 0, 0.4]} rotationY={0.55} pose={{ face: "sly", blink: blink(1), rSh: [1.2, -0.05], rEl: 0.25, lSh: [0.1, 0.3], headY: 0.2 }} rHand={<group rotation={[1.2, 0, 0]}><Paper text="SOLD" /></group>} />
      <Drawn look={POISSON} position={[0.45, 0, 0.35]} rotationY={-0.55} pose={{ face: "happy", blink: blink(2), lean: bow * 0.35, headX: bow * 0.2, lSh: [1.15, 0.05], lEl: 0.3, rSh: [0.2, -0.3], y: shake * 0.03, mouth: t > 4.5 && t < 5.1 ? 0.7 : 0 }} />
    </>);
    pos = L3([10, 60, -22], [0.4, 1.55, 3.4], k); tgt = L3([0, 56, -35], [0, 1.15, 0.3], k); fov = 42; out = true;
  } else if (t < 12.95) {
    // shot 2: Lustig reads that the tower is rusting; on "paint" he lowers the paper and gets the idea
    const k = ip(t, [5.35, 12.95], [0, 1]);
    const lower = ip(t, [12.0, 12.4], [0, 1], eo); const sh0 = 1.4 - lower * 0.6;
    world = (<><Cafe />
      <Drawn look={LUSTIG} rHand={<group rotation={[0.5, 0, 0]}><group rotation={[0, 0, 0.12]}><group rotation={[sh0, 0, 0]}><group position={[0.33, 0.06, 0.06]} rotation={[0.1 - lower * 0.4, 0, 0]}><Newspaper /></group></group></group></group>} position={[-0.3, 0, 0.35]} rotationY={0.25} pose={{ face: lower > 0.5 ? "sly" : "smirk", blink: blink(3), lHip: 1.5, rHip: 1.5, lKn: 1.5, rKn: 1.5, y: -0.43, rSh: [sh0, -0.12], lSh: [sh0, 0.12], rEl: 0.5, lEl: 0.5, look: lower * 0.8, headY: lower * 0.25 }} />
    </>);
    pos = L3([1.05, 1.35, 3.5], [0.75, 1.25, 2.85], k); tgt = V(-0.22, 0.95, 0.35); fov = 40; out = true;
  } else {
    // shot 3: hotel, six dealers; Lustig whispers and all of them lean in at once
    const lean = ip(t, [21.1, 21.45], [0, 1], eo);
    const k = ip(t, [12.95, 23], [0, 1]);
    world = (<><Hotel />
      <Drawn look={LUSTIG} position={[0, 0, -2.15]} pose={{ face: "sly", blink: blink(4), rSh: [1.3 * lean, -0.2], rEl: 1.5 * lean, lSh: [0.9, 0.3], lEl: 0.6, mouth: t > 20.9 && t < 21.6 ? 0.4 : 0 }} lHand={<group rotation={[1.3, 0, 0]}><Paper text="TOP SECRET" /></group>} />
      {[POISSON, ...DEALERS].map((lk, i) => { const side = i % 2 ? 1 : -1, n = Math.floor(i / 2); const x = side * 1.0, z = -1.2 + n * 1.0; return <Drawn key={i} look={lk} position={[x, 0, z]} rotationY={-side * Math.PI / 2} pose={{ face: i === 0 ? "greedy" : "smirk", blink: blink(5 + i), lean: lean * 0.38, headX: lean * 0.1, lSh: [0.5, 0.3], rSh: [0.5, -0.3], lEl: 0.8, rEl: 0.8 }} />; })}
    </>);
    pos = L3([0.2, 2.5, 5.2], [0.1, 2.0, 4.0], k); tgt = V(0, 1.0, -0.9); fov = 46; sky = "#2a1410";
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 0.92 }} camera={{ fov: 40, near: 0.05, far: 900 }}>
        <color attach="background" args={[sky]} />
        {out && <fog attach="fog" args={["#a9d4fb", 70, 520]} />}
        <Env />
        <Cam pos={pos} tgt={tgt} fov={fov} />
        <hemisphereLight args={out ? ["#cfe8ff", "#9a8a5a", 1.35] : ["#ffe6c0", "#7a4428", 1.15]} />
        <directionalLight position={out ? [-12, 22, 14] : [-3, 6, 5]} intensity={out ? 2.2 : 1.7} color={out ? "#fff0d0" : "#ffd9a8"} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-10} shadow-camera-right={10} shadow-camera-top={10} shadow-camera-bottom={-10} shadow-camera-far={80} shadow-bias={-0.0004} shadow-normalBias={0.02} />
        {world}
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.6} intensity={1.1} distanceFalloff={0.8} />
          <HueSaturation saturation={0.28} />
          <BrightnessContrast brightness={-0.03} contrast={0.12} />
          <DepthOfField target={tgt} worldFocusRange={2.2} bokehScale={3.5} />
          <Noise opacity={0.025} />
          <Vignette eskil={false} offset={0.3} darkness={0.3} />
        </EffectComposer>
      </ThreeCanvas>
      <Caption t={t} />
    </AbsoluteFill>
  );
};
