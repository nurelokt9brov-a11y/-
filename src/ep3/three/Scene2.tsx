import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, Easing, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer, Bloom, Vignette, N8AO, DepthOfField, ChromaticAberration, Noise } from "@react-three/postprocessing";
import { BlendFunction } from "postprocessing";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import { Pose, mixPose } from "./Char2";
import { Char3, HERO3 } from "./Char3";
import * as T from "./tex";

const std = (o: THREE.MeshStandardMaterialParameters) => new THREE.MeshStandardMaterial({ roughness: 0.7, ...o });
const B: React.FC<{ s: [number, number, number]; p: [number, number, number]; r?: [number, number, number]; m: THREE.Material }> = ({ s, p, r, m }) => {
  const g = useMemo(() => new THREE.BoxGeometry(...s), [s.join()]);
  return <mesh geometry={g} material={m} position={p} rotation={r} castShadow receiveShadow />;
};
const RB: React.FC<{ s: [number, number, number]; p: [number, number, number]; r?: [number, number, number]; m: THREE.Material; rad?: number }> = ({ s, p, r, m, rad = 0.05 }) => {
  // rounded box via capsule-ish extrude
  const g = useMemo(() => {
    const [w, h, d] = s; const sh = new THREE.Shape(); const x = -w / 2, y = -h / 2, rr = Math.min(rad, w / 2, h / 2);
    sh.moveTo(x + rr, y); sh.lineTo(x + w - rr, y); sh.quadraticCurveTo(x + w, y, x + w, y + rr); sh.lineTo(x + w, y + h - rr); sh.quadraticCurveTo(x + w, y + h, x + w - rr, y + h); sh.lineTo(x + rr, y + h); sh.quadraticCurveTo(x, y + h, x, y + h - rr); sh.lineTo(x, y + rr); sh.quadraticCurveTo(x, y, x + rr, y);
    const eg = new THREE.ExtrudeGeometry(sh, { depth: d - rr * 2, bevelEnabled: true, bevelSize: rr * 0.9, bevelThickness: rr, bevelSegments: 4, curveSegments: 6 });
    eg.translate(0, 0, -(d - rr * 2) / 2); return eg;
  }, [s.join(), rad]);
  return <mesh geometry={g} material={m} position={p} rotation={r} castShadow receiveShadow />;
};

const Env: React.FC = () => {
  const { gl, scene } = useThree();
  useMemo(() => {
    const pm = new THREE.PMREMGenerator(gl);
    scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    (scene as any).environmentIntensity = 0.35;
  }, [gl, scene]);
  return null;
};
const Cam: React.FC<{ pos: THREE.Vector3; tgt: THREE.Vector3; fov: number; roll?: number }> = ({ pos, tgt, fov, roll = 0 }) => {
  const { camera } = useThree();
  const c = camera as THREE.PerspectiveCamera;
  c.position.copy(pos); c.fov = fov; c.updateProjectionMatrix(); c.up.set(Math.sin(roll), Math.cos(roll), 0); c.lookAt(tgt);
  return null;
};

const Room: React.FC<{ v: number; hit: number }> = ({ v, hit }) => {
  const mats = useMemo(() => ({
    floor: std({ map: T.woodFloor(), roughness: 0.55 }),
    wall: std({ map: T.wallpaper("#3d3a66", "#45427a"), roughness: 0.9 }),
    wall2: std({ map: T.wallpaper("#36335c", "#3e3b70"), roughness: 0.9 }),
    trim: std({ color: "#e9e4f5", roughness: 0.6 }),
    wood: std({ color: "#7a4f33", roughness: 0.6 }), woodD: std({ color: "#5a3824", roughness: 0.6 }),
    sheet: std({ color: "#eef0ff", roughness: 0.95 }), blanket: std({ color: "#4f5bd5", roughness: 0.95 }), pillow: std({ color: "#ffffff", roughness: 0.95 }),
    rug: std({ map: T.rug(), roughness: 1 }),
    city: new THREE.MeshBasicMaterial({ map: T.city() }),
    frame: std({ color: "#f2f0f8", roughness: 0.5 }),
    p1: std({ map: T.poster("#e63946", "#f1faee", 0) }), p2: std({ map: T.poster("#1d3557", "#a8dadc", 1) }), p3: std({ map: T.poster("#2a9d8f", "#e9c46a", 2) }),
    books: std({ map: T.books() }), shelf: std({ color: "#6b4a35" }),
    lampShade: std({ color: "#ffe2a8", emissive: "#ffb347", emissiveIntensity: 1.4, roughness: 0.8 }), brass: std({ color: "#c79a4a", metalness: 0.8, roughness: 0.3 }),
    curtain: std({ color: "#7b2d42", roughness: 1 }), laptop: std({ color: "#b9bec8", metalness: 0.6, roughness: 0.3 }), screen: std({ color: "#111", emissive: "#3b6cff", emissiveIntensity: 0.6 }),
    cup: std({ color: "#f4f1de" }), chair: std({ color: "#2f3e46" }),
  }), []);
  const after = Math.max(0, hit);
  const sag = Math.min(1, after * 3) * 0.12; // bed sags
  const posterFall = interpolate(after, [0.05, 0.35], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const cupFall = interpolate(after, [0, 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const lampBend = Math.min(1, after * 5) * 0.5;
  return (
    <group>
      <B s={[8, 0.1, 7]} p={[0, -0.05, 0.6]} m={mats.floor} />
      <B s={[8, 4.2, 0.1]} p={[0, 2.1, -2.45]} m={mats.wall} />
      <B s={[0.1, 4.2, 7]} p={[-3.3, 2.1, 0.6]} m={mats.wall2} />
      <B s={[8, 0.16, 0.06]} p={[0, 0.08, -2.39]} m={mats.trim} />
      <B s={[0.06, 0.16, 7]} p={[-3.24, 0.08, 0.6]} m={mats.trim} />
      {/* rug */}
      <B s={[1.6, 0.02, 1.1]} p={[-1.5, 0.01, -0.3]} m={mats.rug} />
      {/* window w/ city + curtains */}
      <mesh position={[1.3, 2.25, -2.395]}><planeGeometry args={[1.6, 1.25]} /><primitive object={mats.city} attach="material" /></mesh>
      <B s={[1.72, 0.08, 0.1]} p={[1.3, 2.9, -2.38]} m={mats.frame} />
      <B s={[1.72, 0.08, 0.14]} p={[1.3, 1.6, -2.36]} m={mats.frame} />
      <B s={[0.08, 1.35, 0.1]} p={[0.46, 2.25, -2.38]} m={mats.frame} />
      <B s={[0.08, 1.35, 0.1]} p={[2.14, 2.25, -2.38]} m={mats.frame} />
      <B s={[0.05, 1.3, 0.06]} p={[1.3, 2.25, -2.39]} m={mats.frame} />
      <RB s={[0.45, 2.0, 0.12]} p={[0.18, 2.05, -2.3]} m={mats.curtain} rad={0.05} />
      <RB s={[0.45, 2.0, 0.12]} p={[2.42, 2.05, -2.3]} m={mats.curtain} rad={0.05} />
      {/* bed */}
      <group position={[-1.7, 0, -1.45]}>
        <RB s={[2.3, 0.32, 1.3]} p={[0, 0.25 - sag * 0.5, 0]} m={mats.wood} />
        <RB s={[0.14, 1.0, 1.3]} p={[-1.15, 0.55, 0]} m={mats.woodD} />
        <RB s={[2.15, 0.2, 1.2]} p={[0, 0.47 - sag, 0]} m={mats.sheet} rad={0.08} />
        <RB s={[0.55, 0.14 - sag * 0.6, 0.8]} p={[-0.75, 0.62 - sag * 1.3, 0]} m={mats.pillow} rad={0.06} />
        <RB s={[1.4, 0.08, 1.26]} p={[0.35, 0.6 - sag, 0]} m={mats.blanket} rad={0.04} />
      </group>
      {/* nightstand + lamp */}
      <group position={[-0.1, 0, -2.0]}>
        <RB s={[0.6, 0.6, 0.5]} p={[0, 0.3, 0]} m={mats.wood} />
        <B s={[0.5, 0.02, 0.02]} p={[0, 0.42, 0.26]} m={mats.brass} />
        <mesh position={[0, 0.63, 0]} castShadow material={mats.brass}><cylinderGeometry args={[0.1, 0.12, 0.04, 20]} /></mesh>
        <group position={[0, 0.64, 0]} rotation={[0, 0, lampBend]}>
          <mesh position={[0, 0.2, 0]} material={mats.brass}><cylinderGeometry args={[0.018, 0.018, 0.4, 10]} /></mesh>
          <mesh position={[0, 0.45, 0]} material={mats.lampShade}><cylinderGeometry args={[0.1, 0.18, 0.22, 24, 1, true]} /></mesh>
          <pointLight position={[0, 0.4, 0.05]} color="#ffbf6e" intensity={1.8} distance={4} decay={1.5} castShadow />
        </group>
        {/* cup */}
        <mesh position={[0.18, 0.66 - cupFall * 0.62, 0.1 + cupFall * 0.25]} rotation={[cupFall * 1.4, 0, 0]} material={mats.cup} castShadow><cylinderGeometry args={[0.05, 0.04, 0.1, 16]} /></mesh>
      </group>
      {/* desk + laptop + chair on right */}
      <group position={[2.7, 0, -1.6]}>
        <RB s={[1.4, 0.06, 0.7]} p={[0, 0.78, 0]} m={mats.wood} rad={0.02} />
        {[[-0.62, -0.28], [0.62, -0.28], [-0.62, 0.28], [0.62, 0.28]].map(([x, z], i) => <B key={i} s={[0.06, 0.76, 0.06]} p={[x, 0.38, z]} m={mats.woodD} />)}
        <B s={[0.5, 0.02, 0.34]} p={[-0.1, 0.82, 0.05]} m={mats.laptop} />
        <B s={[0.5, 0.32, 0.02]} p={[-0.1, 0.98, -0.12]} r={[-0.25, 0, 0]} m={mats.screen} />
        <RB s={[0.5, 0.06, 0.5]} p={[0, 0.48, 0.65]} m={mats.chair} />
        <RB s={[0.5, 0.6, 0.06]} p={[0, 0.8, 0.9]} m={mats.chair} />
      </group>
      {/* shelf with books */}
      <group position={[-3.2, 2.0, 0.6]} rotation={[0, Math.PI / 2, 0]}>
        <B s={[1.4, 0.05, 0.3]} p={[0, 0, 0.15]} m={mats.shelf} />
        <mesh position={[0, 0.2, 0.15]}><boxGeometry args={[1.35, 0.36 * (1 - Math.min(1, after * 4) * 0.5), 0.22]} /><meshStandardMaterial map={mats.books.map} /></mesh>
      </group>
      {/* posters */}
      <mesh position={[-0.9, 2.95 - posterFall * 2.8, -2.39 + posterFall * 0.3]} rotation={[posterFall * -1.4, 0, posterFall * 0.6]} material={mats.p1} castShadow><planeGeometry args={[0.55, 0.77]} /></mesh>
      <mesh position={[2.95, 2.4, -2.39]} material={mats.p2}><planeGeometry args={[0.55, 0.77]} /></mesh>
      <mesh position={[-3.24, 2.6, -0.8]} rotation={[0, Math.PI / 2, 0]} material={mats.p3}><planeGeometry args={[0.55, 0.77]} /></mesh>
      <Gauge v={v} />
    </group>
  );
};

const Gauge: React.FC<{ v: number }> = ({ v }) => {
  const face = useMemo(() => T.gaugeFace(), []);
  const ang = ((-130 + 260 * v) * Math.PI) / 180;
  const brass = useMemo(() => std({ color: "#c79a4a", metalness: 0.85, roughness: 0.25 }), []);
  return (
    <group position={[-1.6, 2.7, -2.36]}>
      <mesh rotation={[Math.PI / 2, 0, 0]} material={brass} castShadow><cylinderGeometry args={[0.5, 0.52, 0.1, 56]} /></mesh>
      <mesh position={[0, 0, 0.052]}><circleGeometry args={[0.44, 56]} /><meshStandardMaterial map={face} roughness={0.4} emissive={v > 0.6 ? "#ff2244" : "#000"} emissiveIntensity={(v - 0.6) * 0.6} /></mesh>
      <group position={[0, 0, 0.07]} rotation={[0, 0, -ang]}>
        <mesh position={[0, 0.17, 0]}><boxGeometry args={[0.03, 0.38, 0.012]} /><meshStandardMaterial color="#d9242c" emissive="#ff2030" emissiveIntensity={0.6} /></mesh>
      </group>
      <mesh position={[0, 0, 0.08]} material={brass}><sphereGeometry args={[0.05, 20, 14]} /></mesh>
      <mesh position={[0, 0, 0.06]}><torusGeometry args={[0.45, 0.02, 8, 56]} /><meshStandardMaterial color="#fff" transparent opacity={0.3} roughness={0} /></mesh>
      <pointLight position={[0, 0, 0.6]} color={v > 0.6 ? "#ff2a55" : "#ffcf8a"} intensity={0.5 + v * 3} distance={3.5} />
    </group>
  );
};

const Cracks: React.FC<{ p: number; age: number }> = ({ p, age }) => {
  const segs = useMemo(() => {
    const out: [number, number, number, number, number][] = [];
    let seed = 5; const r = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
    for (let k = 0; k < 12; k++) { let x = 0, z = 0, a = (k / 12) * Math.PI * 2 + r() * 0.4; for (let j = 0; j < 6; j++) { const l = 0.16 + r() * 0.26; out.push([x + Math.cos(a) * l / 2, z + Math.sin(a) * l / 2, l, a, j]); x += Math.cos(a) * l; z += Math.sin(a) * l; a += (r() - 0.5) * 1.0; } }
    return out;
  }, []);
  const chunks = useMemo(() => { let seed = 9; const r = () => (seed = (seed * 9301 + 49297) % 233280) / 233280;
    return Array.from({ length: 26 }, () => { const a = r() * Math.PI * 2, sp = 1.2 + r() * 2.2; return { vx: Math.cos(a) * sp, vz: Math.sin(a) * sp, vy: 2 + r() * 3, s: 0.03 + r() * 0.06, rot: r() * 10, c: r() > 0.5 ? "#6b4a35" : "#7d2f3a" }; }); }, []);
  const mats = useMemo(() => ({ crack: new THREE.MeshBasicMaterial({ color: "#0a0610" }), glow: new THREE.MeshBasicMaterial({ color: "#b35cff", transparent: true, opacity: 0.6 }),
    crater: new THREE.MeshBasicMaterial({ color: "#000000", transparent: true, opacity: 0.45 }), dust: new THREE.MeshBasicMaterial({ color: "#d8cbe8", transparent: true, opacity: 0.5, depthWrite: false }) }), []);
  const g = 9.8 * 0.6;
  const dustR = 0.2 + age * 3.2, dustO = Math.max(0, 0.55 - age * 0.6);
  return (
    <group position={[0.3, 0.028, 0.35]}>
      {segs.map(([x, z, l, a, j], i) => (j / 6 <= p ? (
        <group key={i} position={[x, 0, z]} rotation={[-Math.PI / 2, 0, -a]}>
          <mesh material={mats.glow} position={[0, 0, -0.001]}><planeGeometry args={[l + 0.02, 0.085 * (1 - j * 0.13)]} /></mesh>
          <mesh material={mats.crack}><planeGeometry args={[l + 0.01, 0.055 * (1 - j * 0.13)]} /></mesh>
        </group>) : null))}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.002, 0]} material={mats.crater}><circleGeometry args={[0.75 * p, 40]} /></mesh>
      {/* broken floor plates tilted up around the crater */}
      {p > 0 && [0, 1, 2, 3, 4, 5, 6].map((i) => { const a = i * 0.9 + 0.3; return (
        <mesh key={i} position={[Math.cos(a) * 0.55, 0.03 * p, Math.sin(a) * 0.55]} rotation={[0.25 * p * Math.sin(a), a, 0.25 * p * Math.cos(a)]} castShadow>
          <boxGeometry args={[0.32, 0.04, 0.14]} /><meshStandardMaterial color={i % 2 ? "#7d2f3a" : "#6b4a35"} roughness={0.8} /></mesh>); })}
      {/* flying debris */}
      {age > 0 && chunks.map((c, i) => { const tt = Math.min(age, 1.6); const y = c.vy * tt - g * tt * tt * 0.5; const land = y < 0; return (
        <mesh key={"c" + i} position={[c.vx * tt * 0.5, land ? 0.02 : y, c.vz * tt * 0.5]} rotation={[c.rot * tt, c.rot * tt * 0.7, 0]} castShadow>
          <boxGeometry args={[c.s, c.s * 0.7, c.s * 1.2]} /><meshStandardMaterial color={c.c} roughness={0.9} /></mesh>); })}
      {/* dust shock ring */}
      {age > 0 && dustO > 0 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.05, 0]} material={mats.dust} scale={[dustR, dustR, 1]}><ringGeometry args={[0.7, 1, 48]} /><primitive object={mats.dust} attach="material" /></mesh>}
    </group>
  );
};

const Dust: React.FC<{ f: number; on: number }> = ({ f, on }) => {
  const pts = useMemo(() => Array.from({ length: 90 }, (_, i) => [((i * 37) % 60) / 10 - 3, ((i * 53) % 35) / 10, ((i * 29) % 40) / 10 - 1.6, 0.5 + (i % 5) * 0.2]), []);
  return (
    <group>
      {pts.map(([x, y, z, sp], i) => (
        <mesh key={i} position={[x + Math.sin(f * 0.05 + i) * 0.05, (((y - f * 0.012 * sp * (1 + on * 4)) % 3.5) + 3.5) % 3.5, z]}><sphereGeometry args={[0.008, 6, 4]} /><meshBasicMaterial color="#e8dcff" transparent opacity={0.6} /></mesh>
      ))}
    </group>
  );
};

// poses
const IDLE: Pose = { headY: -0.35, headX: -0.25, lookX: -0.6, lookY: 0.6 };
const WORRY: Pose = { headY: -0.4, headX: -0.3, lookX: -0.7, lookY: 0.7, strain: 0.35, bend: 0.06, lSh: [0, 0, 0.25], rSh: [0, 0, -0.25] };
const SLAM: Pose = { y: -0.46, bend: 0.7, headX: 0.15, lookY: 0.4, lHip: [-1.55, 0, 0.08], lKn: 1.65, rHip: [0.25, 0, -0.08], rKn: 1.55, lSh: [-1.15, 0, 0.18], rSh: [-1.05, 0, -0.18], lEl: 0.25, rEl: 0.25, strain: 1, mouth: 1 };
const PUSH: Pose = { ...SLAM, y: -0.42, bend: 0.45, headX: -0.15, lSh: [-0.75, 0, 0.3], rSh: [-1.35, 0, -0.15], lEl: 0.9, rEl: 0.15, strain: 1, mouth: 1, lookY: 0.3 };

export const Ep3Scene2: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const HIT = 52;
  const v = interpolate(f, [8, HIT], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.cubic) });
  const hitT = (f - HIT) / fps;
  // pose timeline with anticipation + overshoot
  let pose = mixPose(IDLE, WORRY, interpolate(f, [18, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) }));
  pose = mixPose(pose, { ...WORRY, y: 0.05, headX: -0.4 }, interpolate(f, [44, HIT], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const slam = interpolate(f, [HIT, HIT + 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.in(Easing.quad) });
  const bounce = f > HIT + 5 ? Math.exp(-(f - HIT - 5) * 0.35) * Math.sin((f - HIT - 5) * 0.9) * 0.04 : 0;
  pose = mixPose(pose, SLAM, slam);
  pose.y = (pose.y ?? 0) + bounce;
  pose = mixPose(pose, PUSH, interpolate(f, [78, 140], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) }));
  const trem = f > HIT ? Math.sin(f * 4.1) * 0.012 : 0;
  pose.bend = (pose.bend ?? 0) + trem; pose.headZ = trem * 2;
  pose.blink = (f > 26 && f < 30) ? 0.9 : 0;
  pose.bend = (pose.bend ?? 0) + Math.sin(f * 0.22) * 0.015 * (f < HIT ? 1 : 0);
  // camera
  const shk = f >= HIT ? interpolate(f, [HIT, HIT + 18, 150], [0.09, 0.02, 0.01], { extrapolateRight: "clamp" }) : v * v * 0.025;
  const sx = Math.sin(f * 2.9) * shk, sy = Math.cos(f * 3.7) * shk;
  let pos: THREE.Vector3, tgt: THREE.Vector3, fov = 42, roll = 0;
  if (f < 30) { const t = f / 30; pos = new THREE.Vector3(3.4 - t * 0.4, 2.2, 4.6 - t * 0.5); tgt = new THREE.Vector3(-0.3, 1.5, -0.8); }
  else if (f < HIT) { // close on gauge then whip to hero
    const t = (f - 30) / (HIT - 30); pos = new THREE.Vector3(-0.9 + t * 0.2, 2.45, -0.6 + t * 0.3); tgt = new THREE.Vector3(-1.6, 2.7, -2.36); fov = 38 - t * 8;
  } else if (f < 78) { const t = (f - HIT) / 26; pos = new THREE.Vector3(1.6 - t * 0.2, 0.7, 2.6 - t * 0.2); tgt = new THREE.Vector3(0.3, 0.85, 0.3); fov = 44; roll = 0.04; }
  else { const t = (f - 78) / 72; const a = 0.55 - t * 0.45; pos = new THREE.Vector3(0.3 + Math.sin(a) * 2.6, 0.7 + t * 0.15, 0.35 + Math.cos(a) * 2.6); tgt = new THREE.Vector3(0.3, 1.3 + t * 0.1, 0.35); fov = 38; roll = -0.03; }
  pos = pos.clone().add(new THREE.Vector3(sx, sy, 0));
  const flash = interpolate(f, [HIT - 1, HIT, HIT + 2, HIT + 12], [0, 0.85, 0.5, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ca = f >= HIT ? interpolate(f, [HIT, HIT + 14], [0.005, 0.001], { extrapolateRight: "clamp" }) : 0.0008 + v * 0.002;
  const closeUp = f >= 78;
  return (
    <AbsoluteFill style={{ background: "#0d0a18" }}>
      <ThreeCanvas width={width} height={height} shadows gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping }} camera={{ fov: 42, near: 0.05, far: 60 }}>
        <Env />
        <Cam pos={pos} tgt={tgt} fov={fov} roll={roll} />
        <color attach="background" args={["#0d0a18"]} />
        <fog attach="fog" args={["#140f26", 6, 14]} />
        <ambientLight intensity={0.25} color="#a9a0ff" />
        <hemisphereLight args={["#8a7dff", "#2a1a10", 0.45]} />
        <directionalLight position={[2.5, 3.5, -3]} intensity={1.1} color="#9fb4ff" castShadow shadow-mapSize={[2048, 2048]} shadow-bias={-0.002} shadow-normalBias={0.03} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={5} shadow-camera-bottom={-5} />
        <spotLight position={[3, 4, 4]} angle={0.5} penumbra={0.8} intensity={14} color="#ffffff" distance={14} castShadow target-position={[0.3, 0.8, 0.3]} />
        <pointLight position={[0.3, 0.25, 1.2]} intensity={0.15 + v * 1.4} color="#a03cff" distance={5} />
        <Room v={v} hit={hitT} />
        <Cracks p={interpolate(f, [HIT, HIT + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.quad) })} age={Math.max(0, (f - HIT) / 30)} />
        <Dust f={f} on={f > HIT ? 1 : v} />
        <Char3 pose={pose} look={HERO3} t={f} position={[0.3, 0, 0.35]} rotationY={0.35} />
        <EffectComposer multisampling={4}>
          <N8AO aoRadius={0.5} intensity={2.2} distanceFalloff={0.6} />
          <DepthOfField focusDistance={closeUp ? 0.012 : 0.02} focalLength={closeUp ? 0.05 : 0.03} bokehScale={closeUp ? 4 : 2} />
          <Bloom intensity={0.9} luminanceThreshold={0.88} luminanceSmoothing={0.2} mipmapBlur />
          <ChromaticAberration offset={new THREE.Vector2(ca, ca * 0.6)} blendFunction={BlendFunction.NORMAL} />
          <Noise opacity={0.035} />
          <Vignette eskil={false} offset={0.25} darkness={0.75} />
        </EffectComposer>
      </ThreeCanvas>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Audio src={staticFile("ep3/sfx/scene2.wav")} />
    </AbsoluteFill>
  );
};
