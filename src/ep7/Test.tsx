// Ep7 test (no voice yet): shots 1–3 of "He Sold the Eiffel Tower…", captions at an estimated ~2.5 words/s.
import React, { useMemo } from "react";
import { AbsoluteFill, interpolate, Easing, useCurrentFrame, staticFile, delayRender, continueRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Cam } from "../ep3/three/Scene2";
import { Drawn, DLook, toon, HULL, HULL_THIN, INK } from "./Drawn";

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

const box = new THREE.BoxGeometry(1, 1, 1), cyl = new THREE.CylinderGeometry(1, 1, 1, 24), sph = new THREE.SphereGeometry(1, 24, 16), plane = new THREE.PlaneGeometry(1, 1);
const B: React.FC<{ p: number[]; s: number[]; m: THREE.Material; r?: number[]; ink?: boolean }> = ({ p, s, m, r = [0, 0, 0], ink = true }) => (
  <group position={p as any} rotation={r as any} scale={s as any}><mesh geometry={box} material={m} castShadow receiveShadow />{ink && <mesh geometry={box} material={HULL_THIN} scale={[1 + 0.02 / s[0], 1 + 0.02 / s[1], 1 + 0.02 / s[2]]} />}</group>
);

const tex = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); t.anisotropy = 8; return t; };

// ---------- Eiffel tower (lattice texture on tapered legs) ----------
const lattice = tex(128, 256, (x) => { x.fillStyle = "rgba(0,0,0,0)"; x.clearRect(0, 0, 128, 256); x.strokeStyle = "#6b4a34"; x.lineWidth = 10; x.strokeRect(5, 5, 118, 246); x.lineWidth = 6; x.beginPath(); x.moveTo(0, 0); x.lineTo(128, 128); x.lineTo(0, 256); x.moveTo(128, 0); x.lineTo(0, 128); x.lineTo(128, 256); x.stroke(); }, [1, 6]);
const Tower: React.FC = () => {
  const M = useMemo(() => ({ iron: new THREE.MeshToonMaterial({ map: lattice, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide, color: "#ffffff", emissive: new THREE.Color("#3a2518") }), solid: toon("#7a5238", 0.3), deck: toon("#6b4a34", 0.3) }), []);
  const leg = (sx: number, sz: number) => { const base = V(sx * 9, 0, sz * 9), top = V(sx * 2.2, 20, sz * 2.2); const mid = base.clone().add(top).multiplyScalar(0.5); const len = base.distanceTo(top); const dir = top.clone().sub(base).normalize(); const q = new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), dir); return <group key={`${sx}${sz}`} position={mid} quaternion={q}><mesh geometry={box} material={M.iron} scale={[2.4, len, 2.4]} /><mesh geometry={box} material={M.solid} scale={[0.35, len, 0.35]} position={[-1.0, 0, -1.0]} /><mesh geometry={box} material={M.solid} scale={[0.35, len, 0.35]} position={[1.0, 0, 1.0]} /></group>; };
  return (
    <group position={[0, 0, -14]}>
      {[[1, 1], [1, -1], [-1, 1], [-1, -1]].map(([a, b]) => leg(a, b))}
      {[[0, 1], [0, -1], [1, 0], [-1, 0]].map(([a, b], i) => <mesh key={i} geometry={new THREE.TorusGeometry(6.2, 0.35, 8, 32, Math.PI)} material={M.solid} position={[a * 7.2, 3.2, b * 7.2]} rotation={[0, a ? Math.PI / 2 : 0, 0]} />)}
      <B p={[0, 7.2, 0]} s={[15, 1.2, 15]} m={M.deck} />
      <B p={[0, 20, 0]} s={[6.4, 0.9, 6.4]} m={M.deck} />
      <mesh geometry={new THREE.CylinderGeometry(0.6, 2.8, 22, 4, 6, true)} material={M.iron} position={[0, 31, 0]} rotation={[0, Math.PI / 4, 0]} />
      <B p={[0, 42, 0]} s={[1.8, 1.0, 1.8]} m={M.deck} />
      <mesh geometry={cyl} material={M.solid} position={[0, 45, 0]} scale={[0.15, 5, 0.15]} />
    </group>
  );
};

const Paris: React.FC<{ t: number }> = ({ t }) => {
  const M = useMemo(() => ({ grass: toon("#8cc05a", 0.3), path: toon("#e8d7a8", 0.3), wall: toon("#efe2c4", 0.3), roof: toon("#5d6d8a", 0.3), tree: toon("#5aa04a", 0.3), trunk: toon("#6a4a30", 0.3), cloud: toon("#ffffff", 0.6) }), []);
  const houses = useMemo(() => Array.from({ length: 14 }, (_, i) => ({ x: (i % 7 - 3) * 9 + (i > 6 ? 4 : 0), z: i > 6 ? -40 : 18 + (i % 2) * 3, h: 6 + (i * 37 % 5) })), []);
  return (
    <group>
      <mesh geometry={plane} material={M.grass} rotation={[-Math.PI / 2, 0, 0]} scale={[300, 300, 1]} receiveShadow />
      <mesh geometry={plane} material={M.path} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 0]} scale={[8, 60, 1]} receiveShadow />
      {houses.map((h, i) => <group key={i} position={[h.x, 0, h.z]}><B p={[0, h.h / 2, 0]} s={[7, h.h, 6]} m={M.wall} /><B p={[0, h.h + 0.9, 0]} s={[7.4, 1.8, 6.4]} m={M.roof} />{[-2, 0, 2].map((wx) => <B key={wx} p={[wx, h.h * 0.6, 3.02]} s={[1, 1.6, 0.05]} m={M.roof} ink={false} />)}</group>)}
      {[[-6, -2], [6, -3], [-7, 6], [7, 7]].map(([x, z], i) => <group key={i} position={[x, 0, z]}><mesh geometry={cyl} material={M.trunk} position={[0, 1, 0]} scale={[0.18, 2, 0.18]} /><mesh geometry={sph} material={M.tree} position={[0, 2.8, 0]} scale={1.5} /><mesh geometry={sph} material={HULL_THIN} position={[0, 2.8, 0]} scale={1.53} /></group>)}
      {[[-30, 40, -80], [25, 48, -90], [0, 56, -70]].map(([x, y, z], i) => <group key={i} position={[x + t * 0.6, y, z]}>{[0, 3, -3].map((o) => <mesh key={o} geometry={sph} material={M.cloud} position={[o * 1.3, o === 0 ? 1 : 0, 0]} scale={[4, 3, 3]} />)}</group>)}
    </group>
  );
};

// ---------- props ----------
const Paper: React.FC<{ text?: string }> = ({ text = "SALE" }) => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(256, 340, (x) => { x.fillStyle = "#fbf4e2"; x.fillRect(0, 0, 256, 340); x.fillStyle = INK; x.font = "bold 40px serif"; x.textAlign = "center"; x.fillText(text, 128, 70); for (let i = 0; i < 7; i++) x.fillRect(30, 110 + i * 26, 196 - (i % 3) * 30, 6); x.fillStyle = "#b8323c"; x.beginPath(); x.arc(190, 300, 22, 0, 7); x.fill(); }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), [text]);
  return <mesh geometry={plane} material={m} scale={[0.21, 0.28, 1]} position={[0, -0.12, 0.03]} />;
};
const Newspaper: React.FC = () => {
  const m = useMemo(() => new THREE.MeshToonMaterial({ map: tex(512, 360, (x) => { x.fillStyle = "#f1ead6"; x.fillRect(0, 0, 512, 360); x.fillStyle = INK; x.font = "bold 46px serif"; x.textAlign = "center"; x.fillText("LE JOURNAL", 256, 56); x.font = "bold 34px serif"; x.fillText("TOWER RUSTING!", 256, 110); x.strokeStyle = "#8a4520"; x.lineWidth = 10; x.beginPath(); x.moveTo(200, 330); x.lineTo(256, 140); x.lineTo(312, 330); x.stroke(); x.fillStyle = "#b8642c"; for (let i = 0; i < 9; i++) { x.beginPath(); x.arc(220 + (i * 37) % 80, 180 + (i * 53) % 140, 7, 0, 7); x.fill(); } for (let i = 0; i < 8; i++) { x.fillStyle = INK; x.fillRect(20, 140 + i * 24, 150, 6); x.fillRect(342, 140 + i * 24, 150, 6); } }), side: THREE.DoubleSide, emissive: new THREE.Color("#555") }), []);
  return <group><mesh geometry={plane} material={m} scale={[0.62, 0.44, 1]} /><mesh geometry={plane} material={HULL_THIN} scale={[0.64, 0.46, 1]} position={[0, 0, -0.003]} /></group>;
};

const Cafe: React.FC = () => {
  const M = useMemo(() => ({ wall: toon("#e7c98f", 0.3), floor: new THREE.MeshToonMaterial({ map: tex(256, 256, (x) => { for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { x.fillStyle = (i + j) % 2 ? "#3a3040" : "#efe6d2"; x.fillRect(i * 32, j * 32, 32, 32); } }, [10, 10]), emissive: new THREE.Color("#333") }), table: toon("#f4f1ea", 0.3), metal: toon("#2a2630", 0.2), awning: toon("#b8323c", 0.3), cup: toon("#ffffff", 0.5), win: toon("#9fd4f0", 0.4) }), []);
  return (
    <group>
      <mesh geometry={plane} material={M.floor} rotation={[-Math.PI / 2, 0, 0]} scale={[20, 20, 1]} receiveShadow />
      <B p={[0, 3, -3]} s={[20, 6, 0.3]} m={M.wall} />
      {[-4, 0, 4].map((x) => <B key={x} p={[x, 2.4, -2.8]} s={[2.4, 2.6, 0.1]} m={M.win} />)}
      {Array.from({ length: 10 }, (_, i) => <B key={i} p={[-9 + i * 2, 5.2, -2.2]} s={[2, 0.5, 1.4]} r={[0.4, 0, 0]} m={i % 2 ? M.awning : M.cup} />)}
      <group position={[0.5, 0, 0.2]}><mesh geometry={cyl} material={M.table} position={[0, 0.74, 0]} scale={[0.45, 0.04, 0.45]} /><mesh geometry={cyl} material={HULL_THIN} position={[0, 0.74, 0]} scale={[0.47, 0.05, 0.47]} /><mesh geometry={cyl} material={M.metal} position={[0, 0.37, 0]} scale={[0.03, 0.74, 0.03]} /><mesh geometry={cyl} material={M.cup} position={[0.2, 0.8, 0.1]} scale={[0.05, 0.08, 0.05]} /></group>
      <group position={[-0.3, 0, 0.2]}><B p={[0, 0.46, 0]} s={[0.42, 0.05, 0.42]} m={M.metal} /><B p={[0, 0.23, 0]} s={[0.04, 0.46, 0.04]} m={M.metal} ink={false} /></group>
    </group>
  );
};

const Hotel: React.FC = () => {
  const M = useMemo(() => ({ wall: new THREE.MeshToonMaterial({ map: tex(128, 128, (x) => { x.fillStyle = "#7a2230"; x.fillRect(0, 0, 128, 128); x.strokeStyle = "#a8404c"; x.lineWidth = 4; x.beginPath(); x.moveTo(64, 10); x.bezierCurveTo(100, 40, 100, 88, 64, 118); x.bezierCurveTo(28, 88, 28, 40, 64, 10); x.stroke(); }, [12, 4]), emissive: new THREE.Color("#2a0a10") }), floor: toon("#6b4a34", 0.3), cloth: toon("#f6f1e4", 0.45), gold: toon("#f2b630", 0.35), chair: toon("#4a2a20", 0.25), glass: toon("#bfe6ff", 0.5) }), []);
  return (
    <group>
      <mesh geometry={plane} material={M.floor} rotation={[-Math.PI / 2, 0, 0]} scale={[30, 30, 1]} receiveShadow />
      <B p={[0, 4, -4]} s={[24, 8, 0.3]} m={M.wall} />
      <B p={[-6, 4, 0]} s={[0.3, 8, 10]} m={M.wall} /><B p={[6, 4, 0]} s={[0.3, 8, 10]} m={M.wall} />
      <B p={[0, 0.72, -0.3]} s={[1.3, 0.08, 3.6]} m={M.cloth} /><B p={[0, 0.36, -0.3]} s={[1.2, 0.72, 3.5]} m={M.cloth} ink={false} />
      {[-1.2, 0, 1.2].map((x) => <mesh key={x} geometry={cyl} material={M.glass} position={[0.35, 0.85, x - 0.3]} scale={[0.04, 0.14, 0.04]} />)}
      <group position={[0, 5.5, 0]}><mesh geometry={new THREE.TorusGeometry(0.8, 0.06, 8, 32)} material={M.gold} rotation={[Math.PI / 2, 0, 0]} />{Array.from({ length: 8 }, (_, i) => <mesh key={i} geometry={sph} material={M.glass} position={[Math.cos(i * 0.785) * 0.8, 0.12, Math.sin(i * 0.785) * 0.8]} scale={0.07} />)}</group>
      {[-4, 4].map((x) => <B key={x} p={[x, 3.2, -3.8]} s={[1.6, 2.2, 0.08]} m={M.gold} />)}
    </group>
  );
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
  let world: React.ReactNode, pos: THREE.Vector3, tgt: THREE.Vector3, fov = 40, sky = "#a8dcff";
  const blink = (k: number) => (((f + k * 41) % 97) < 4 ? 1 : 0);
  if (t < 5.35) {
    // shot 1: camera falls from the tower top down to the handshake that sells it
    const k = ip(t, [0, 3.2], [0, 1]);
    const shake = Math.sin(t * 2 * Math.PI * 1.6) * 0.25 * ip(t, [3.6, 3.9, 4.6, 4.8], [0, 1, 1, 0]);
    const bow = ip(t, [4.55, 4.85, 5.3], [0, 1, 0.6]);
    world = (<><Paris t={t} /><Tower />
      <Drawn look={LUSTIG} position={[-0.42, 0, 0.4]} rotationY={0.55} pose={{ face: "sly", blink: blink(1), rSh: [1.2, -0.05], rEl: 0.25, lSh: [0.1, 0.3], headY: 0.2 }} rHand={<group rotation={[1.2, 0, 0]}><Paper text="SOLD" /></group>} />
      <Drawn look={POISSON} position={[0.45, 0, 0.35]} rotationY={-0.55} pose={{ face: "happy", blink: blink(2), lean: bow * 0.35, headX: bow * 0.2, lSh: [1.15, 0.05], lEl: 0.3, rSh: [0.2, -0.3], y: shake * 0.03, mouth: t > 4.5 && t < 5.1 ? 0.7 : 0 }} />
    </>);
    pos = L3([7, 43, 2], [0.4, 1.55, 3.4], k); tgt = L3([0, 41, -14], [0, 1.15, 0.3], k); fov = 42;
  } else if (t < 12.95) {
    // shot 2: Lustig reads that the tower is rusting; on "paint" he lowers the paper and gets the idea
    const k = ip(t, [5.35, 12.95], [0, 1]);
    const lower = ip(t, [12.0, 12.4], [0, 1], eo);
    world = (<><Cafe />
      <Drawn look={LUSTIG} position={[-0.3, 0, 0.35]} rotationY={0.25} pose={{ face: lower > 0.5 ? "sly" : "smirk", blink: blink(3), lHip: 1.5, rHip: 1.5, lKn: 1.5, rKn: 1.5, y: -0.43, rSh: [1.1 - lower * 0.5, -0.25], lSh: [1.1 - lower * 0.5, 0.25], rEl: 0.6, lEl: 0.6, look: lower * 0.8, headY: lower * 0.25 }} />
      <group position={[-0.24, 1.0 - lower * 0.38, 0.82]} rotation={[-0.1 - lower * 0.5, 0.25, 0]}><Newspaper /></group>
    </>);
    pos = L3([1.9, 1.25, 3.0], [1.5, 1.15, 2.3], k); tgt = V(-0.25, 0.85, 0.3); fov = 40; sky = "#e7c98f";
  } else {
    // shot 3: hotel, six dealers; Lustig whispers and all of them lean in at once
    const lean = ip(t, [21.1, 21.45], [0, 1], eo);
    const k = ip(t, [12.95, 23], [0, 1]);
    world = (<><Hotel />
      <Drawn look={LUSTIG} position={[0, 0, -2.15]} pose={{ face: "sly", blink: blink(4), rSh: [1.3 * lean, -0.2], rEl: 1.5 * lean, lSh: [0.9, 0.3], lEl: 0.6, mouth: t > 20.9 && t < 21.6 ? 0.4 : 0 }} lHand={<group rotation={[1.3, 0, 0]}><Paper text="TOP SECRET" /></group>} />
      {[POISSON, ...DEALERS].map((lk, i) => { const side = i % 2 ? 1 : -1, n = Math.floor(i / 2); const x = side * 1.0, z = -1.2 + n * 1.0; return <Drawn key={i} look={lk} position={[x, 0, z]} rotationY={-side * Math.PI / 2} pose={{ face: i === 0 ? "greedy" : "smirk", blink: blink(5 + i), lean: lean * 0.38, headX: lean * 0.1, lSh: [0.5, 0.3], rSh: [0.5, -0.3], lEl: 0.8, rEl: 0.8 }} />; })}
    </>);
    pos = L3([0.2, 2.5, 5.2], [0.1, 2.0, 4.0], k); tgt = V(0, 1.0, -0.9); fov = 46; sky = "#7a2230";
  }
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: true, toneMapping: THREE.NeutralToneMapping }} camera={{ fov: 40, near: 0.05, far: 400 }}>
        <color attach="background" args={[sky]} />
        <Cam pos={pos} tgt={tgt} fov={fov} />
        <hemisphereLight args={["#ffffff", "#c8b890", 1.25]} />
        <directionalLight position={[-6, 10, 7]} intensity={1.5} castShadow shadow-mapSize={[2048, 2048]} shadow-camera-left={-12} shadow-camera-right={12} shadow-camera-top={12} shadow-camera-bottom={-12} shadow-bias={-0.0005} />
        {world}
      </ThreeCanvas>
      <Caption t={t} />
    </AbsoluteFill>
  );
};
