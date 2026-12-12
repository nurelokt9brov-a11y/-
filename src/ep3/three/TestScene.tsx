import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Character, HERO_LOOK, Pose } from "./Character";

const toon = (c: string, e?: string) => new THREE.MeshToonMaterial({ color: c, emissive: e ?? "#000000" });
const OUT = new THREE.MeshBasicMaterial({ color: "#0b0910", side: THREE.BackSide });
const Box: React.FC<{ s: [number, number, number]; c: string; p: [number, number, number]; r?: [number, number, number]; o?: boolean; e?: string }> = ({ s, c, p, r, o = true, e }) => {
  const geo = useMemo(() => new THREE.BoxGeometry(...s), [s.join()]);
  const mat = useMemo(() => toon(c, e), [c, e]);
  return (
    <group position={p} rotation={r}>
      <mesh geometry={geo} material={mat} castShadow receiveShadow />
      {o && <mesh geometry={geo} material={OUT} scale={[1.02, 1.02, 1.02]} />}
    </group>
  );
};

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const mix = (A: Pose, B: Pose, t: number): Pose => {
  const out: any = {};
  const keys = new Set([...Object.keys(A), ...Object.keys(B)]);
  const def: any = { y: 0, bend: 0, twist: 0, headX: 0, headY: 0, lSh: [0, 0, 0.15], rSh: [0, 0, -0.15], lEl: 0.1, rEl: 0.1, lHip: [0, 0, 0.04], rHip: [0, 0, -0.04], lKn: 0, rKn: 0, strain: 0, blink: 0 };
  keys.forEach((k) => {
    const a = (A as any)[k] ?? def[k], b = (B as any)[k] ?? def[k];
    out[k] = Array.isArray(a) ? a.map((v: number, i: number) => lerp(v, b[i], t)) : lerp(a, b, t);
  });
  return out;
};

const STAND: Pose = { headY: 0.5, headX: -0.15, strain: 0 };
const KNEEL: Pose = { y: -0.42, bend: 0.55, headX: 0.5, headY: 0, lHip: [-1.5, 0, 0.05], lKn: 1.55, rHip: [0.2, 0, -0.05], rKn: 1.4, lSh: [-0.9, 0, 0.2], rSh: [-0.3, 0, -0.35], lEl: 0.6, rEl: 0.2, strain: 1 };
const KNEEL_UP: Pose = { ...KNEEL, headX: -0.25, bend: 0.3, y: -0.36, rSh: [-0.6, 0, -0.3], strain: 1 };

const Gauge: React.FC<{ v: number }> = ({ v }) => {
  const face = useMemo(() => {
    const c = document.createElement("canvas"); c.width = c.height = 512;
    const x = c.getContext("2d")!;
    x.fillStyle = "#f3ead3"; x.beginPath(); x.arc(256, 256, 250, 0, 7); x.fill();
    x.strokeStyle = "#d9242c"; x.lineWidth = 34; x.beginPath(); x.arc(256, 256, 200, -Math.PI / 2 + 0.87, -Math.PI / 2 + 2.27); x.stroke();
    x.strokeStyle = "#2a2116";
    for (let i = 0; i <= 40; i++) { const a = (-130 + i * 6.5) * Math.PI / 180; const big = i % 5 === 0; x.lineWidth = big ? 8 : 4; x.beginPath(); x.moveTo(256 + 230 * Math.sin(a), 256 - 230 * Math.cos(a)); x.lineTo(256 + (big ? 185 : 205) * Math.sin(a), 256 - (big ? 185 : 205) * Math.cos(a)); x.stroke(); }
    x.fillStyle = "#2a2116"; x.font = "bold 44px sans-serif"; x.textAlign = "center";
    [0, 25, 50, 75, 100].forEach((n, i) => { const a = (-130 + i * 65) * Math.PI / 180; x.fillText(String(n), 256 + 150 * Math.sin(a), 256 - 150 * Math.cos(a) + 15); });
    x.font = "bold 64px sans-serif"; x.fillText("G", 256, 380);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }, []);
  const ang = ((-130 + 260 * v) * Math.PI) / 180;
  return (
    <group position={[-1.3, 2.55, -2.38]}>
      <mesh rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.52, 0.52, 0.08, 48]} /><meshToonMaterial color="#b8893a" /></mesh>
      <mesh position={[0, 0, 0.045]}><circleGeometry args={[0.46, 48]} /><meshBasicMaterial map={face} /></mesh>
      <group position={[0, 0, 0.06]} rotation={[0, 0, -ang]}>
        <mesh position={[0, 0.17, 0]}><boxGeometry args={[0.03, 0.38, 0.01]} /><meshBasicMaterial color="#d9242c" /></mesh>
      </group>
      <mesh position={[0, 0, 0.07]}><circleGeometry args={[0.05, 20]} /><meshBasicMaterial color="#b8893a" /></mesh>
      <pointLight position={[0, 0, 0.5]} color={v > 0.6 ? "#ff3355" : "#ffcc77"} intensity={2 + v * 4} distance={3} />
    </group>
  );
};

const Cracks: React.FC<{ p: number }> = ({ p }) => {
  const segs = useMemo(() => {
    const out: [number, number, number, number][] = []; // x,z,len,angle
    let seed = 3; const r = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
    for (let k = 0; k < 7; k++) { let x = 0, z = 0, a = (k / 7) * Math.PI * 2 + r() * 0.5; for (let j = 0; j < 4; j++) { const l = 0.25 + r() * 0.3; out.push([x + Math.cos(a) * l / 2, z + Math.sin(a) * l / 2, l, a]); x += Math.cos(a) * l; z += Math.sin(a) * l; a += (r() - 0.5) * 1.2; } }
    return out;
  }, []);
  return (
    <group position={[0.2, 0.012, 0.3]}>
      {segs.map(([x, z, l, a], i) => (i / segs.length <= p ? <mesh key={i} position={[x, 0, z]} rotation={[-Math.PI / 2, 0, -a]}><planeGeometry args={[l, 0.035]} /><meshBasicMaterial color="#120a1c" /></mesh> : null))}
    </group>
  );
};

const Room: React.FC = () => (
  <group>
    <Box s={[7, 0.1, 6]} c="#7a5a44" p={[0, -0.05, 0.5]} o={false} />
    <Box s={[7, 4, 0.1]} c="#45406a" p={[0, 2, -2.45]} o={false} />
    <Box s={[0.1, 4, 6]} c="#3b3760" p={[-3.2, 2, 0.5]} o={false} />
    {/* window */}
    <Box s={[1.3, 1.1, 0.05]} c="#9fb7ff" e="#3a4a90" p={[1.2, 2.3, -2.38]} />
    <Box s={[0.06, 1.1, 0.07]} c="#2b2440" p={[1.2, 2.3, -2.34]} o={false} />
    <Box s={[1.3, 0.06, 0.07]} c="#2b2440" p={[1.2, 2.3, -2.34]} o={false} />
    {/* bed (sagging) */}
    <Box s={[2.2, 0.3, 1.2]} c="#5a3b2a" p={[-1.5, 0.25, -1.6]} />
    <Box s={[2.1, 0.18, 1.1]} c="#e8e4f4" p={[-1.5, 0.42, -1.6]} r={[0, 0, 0.03]} />
    <Box s={[0.5, 0.1, 0.8]} c="#ffffff" p={[-2.25, 0.5, -1.6]} />
    <Box s={[1.3, 0.06, 1.12]} c="#6a5acd" p={[-1.2, 0.53, -1.6]} />
    <Box s={[0.12, 0.9, 1.2]} c="#5a3b2a" p={[-2.6, 0.55, -1.6]} />
    {/* nightstand + lamp */}
    <Box s={[0.5, 0.55, 0.45]} c="#6b4a35" p={[0.2, 0.28, -2.05]} />
    <Box s={[0.05, 0.4, 0.05]} c="#b8893a" p={[0.2, 0.75, -2.05]} />
    <Box s={[0.32, 0.22, 0.32]} c="#ffe3a3" e="#7a5a20" p={[0.2, 1.02, -2.05]} />
    {/* posters */}
    <Box s={[0.7, 0.95, 0.02]} c="#d9242c" p={[2.4, 2.2, -2.39]} />
    <Box s={[0.6, 0.6, 0.02]} c="#2e8b57" p={[-0.2, 2.6, -2.39]} />
  </group>
);

export const Ep3Test3D: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const HIT = 46;
  const v = interpolate(f, [6, HIT], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  const drop = interpolate(f, [HIT, HIT + 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const rise = interpolate(f, [70, 118], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  const breathe = Math.sin(f * 0.25) * 0.02;
  let pose = mix({ ...STAND, bend: breathe + v * 0.12, y: -v * 0.06, strain: v * 0.7, headX: -0.15 + v * 0.2 }, KNEEL, drop);
  pose = mix(pose, KNEEL_UP, rise);
  pose.blink = f > 20 && f < 24 ? 0.9 : 0;
  // shake
  const shk = f >= HIT ? interpolate(f, [HIT, HIT + 20, 120], [0.12, 0.03, 0.015]) : v * 0.02;
  const sx = Math.sin(f * 2.9) * shk, sy = Math.cos(f * 3.7) * shk;
  // camera: wide dolly -> low close orbit
  const close = interpolate(f, [HIT + 8, HIT + 9], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tw = interpolate(f, [0, HIT + 8], [0, 1], { extrapolateRight: "clamp" });
  const orb = interpolate(f, [HIT + 9, 120], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const camA = new THREE.Vector3(lerp(3.2, 2.4, tw), lerp(2.4, 2.0, tw), lerp(5.0, 3.8, tw));
  const tgtA = new THREE.Vector3(-0.5, 1.4, -0.8);
  const ang = lerp(0.5, 0.05, orb);
  const camB = new THREE.Vector3(0.2 + Math.sin(ang) * 3.0, 0.75, 0.3 + Math.cos(ang) * 3.0);
  const tgtB = new THREE.Vector3(0.2, 1.05, 0.3);
  const cam = close ? camB : camA; const tgt = close ? tgtB : tgtA;
  const flash = interpolate(f, [HIT - 1, HIT, HIT + 2, HIT + 10], [0, 0.9, 0.6, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const purple = 0.3 + v * 1.4;
  return (
    <AbsoluteFill style={{ background: "#0d0a18" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true }} camera={{ fov: close ? 40 : 45, position: [cam.x + sx, cam.y + sy, cam.z] }}
        onCreated={({ camera }) => camera.lookAt(tgt)}>
        <CamLook tgt={tgt} pos={[cam.x + sx, cam.y + sy, cam.z]} fov={close ? 40 : 45} />
        <color attach="background" args={["#0d0a18"]} />
        <ambientLight intensity={0.7} color="#b4aaff" />
        <directionalLight position={[3, 5, 3]} intensity={1.1} color="#c9c2ff" castShadow shadow-mapSize={[1024, 1024]} />
        <pointLight position={[0.2, 1.1, -1.8]} intensity={2.2} color="#ffd38a" distance={4} />
        <pointLight position={[1.5, 0.4, 2]} intensity={purple} color="#9b3dff" distance={6} />
        <Room />
        <Gauge v={v} />
        <Cracks p={interpolate(f, [HIT, HIT + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
        <Character pose={pose} look={HERO_LOOK} position={[0.2, 0, 0.3]} rotationY={0.25} />
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Audio src={staticFile("ep3/sfx/teaser.wav")} startFrom={0} />
    </AbsoluteFill>
  );
};

import { useThree } from "@react-three/fiber";
const CamLook: React.FC<{ tgt: THREE.Vector3; pos: [number, number, number]; fov: number }> = ({ tgt, pos, fov }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  (camera as THREE.PerspectiveCamera).fov = fov;
  (camera as THREE.PerspectiveCamera).updateProjectionMatrix();
  camera.lookAt(tgt);
  return null;
};
