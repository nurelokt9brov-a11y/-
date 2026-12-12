import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3, GRANDPA3 } from "./Char3";
import { Pose } from "./Char2";
import { mk, tiles } from "./Sets3";

// ---------- beating heart in the dark ----------
export const Heart: React.FC<{ beat: number; thick: number }> = ({ beat, thick }) => {
  const m = useMemo(() => new THREE.MeshPhysicalMaterial({ color: "#c2182e", roughness: 0.35, clearcoat: 0.8, emissive: "#400008", emissiveIntensity: 0.6 }), []);
  const v = useMemo(() => new THREE.MeshStandardMaterial({ color: "#8a1020", roughness: 0.5 }), []);
  const s = (1 + beat * 0.12) * thick;
  return (
    <group scale={[s, s, s * (0.9 + thick * 0.1)]} rotation={[0, 0, Math.PI]}>
      <mesh position={[-0.28, -0.25, 0]} material={m}><sphereGeometry args={[0.42, 32, 24]} /></mesh>
      <mesh position={[0.28, -0.25, 0]} material={m}><sphereGeometry args={[0.42, 32, 24]} /></mesh>
      <mesh position={[0, 0.22, 0]} rotation={[0, 0, 0]} material={m}><coneGeometry args={[0.66, 0.95, 32]} /></mesh>
      <mesh position={[0.15, -0.72, 0.05]} rotation={[0, 0, 0.3]} material={v}><cylinderGeometry args={[0.12, 0.14, 0.5, 16]} /></mesh>
      <mesh position={[-0.2, -0.7, -0.08]} rotation={[0, 0, -0.4]} material={v}><cylinderGeometry args={[0.09, 0.11, 0.45, 16]} /></mesh>
    </group>
  );
};

// ---------- 1954 rocket sled ----------
export const SledTrack: React.FC<{ x: number; f: number; dust: number }> = ({ x, f, dust }) => {
  const m = useMemo(() => ({
    sand: std({ color: "#d9b27a", roughness: 1 }), rail: std({ color: "#5a5a60", metalness: 0.8, roughness: 0.3 }), tie: std({ color: "#6b4a30" }),
    sled: std({ color: "#c9ccd2", metalness: 0.6, roughness: 0.3 }), red: std({ color: "#c8323c" }), flame: new THREE.MeshBasicMaterial({ color: "#ffb347" }),
    mtn: std({ color: "#b07a52", roughness: 1 }), dust: new THREE.MeshStandardMaterial({ color: "#e8cfa4", transparent: true, opacity: 0.5, roughness: 1, depthWrite: false }),
  }), []);
  const r = useMemo(() => rng(4), []);
  const puffs = useMemo(() => Array.from({ length: 40 }, () => [r(), r(), r()]), []);
  return (
    <group>
      <color attach="background" args={["#f2d8a8"]} />
      <fog attach="fog" args={["#f2d8a8", 30, 120]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.sand}><planeGeometry args={[400, 200]} /></mesh>
      {[-0.5, 0.5].map((z) => <mesh key={z} position={[0, 0.08, z]} material={m.rail}><boxGeometry args={[400, 0.1, 0.08]} /></mesh>)}
      {Array.from({ length: 160 }, (_, i) => <mesh key={i} position={[-200 + i * 2.5, 0.02, 0]} material={m.tie}><boxGeometry args={[0.25, 0.05, 1.4]} /></mesh>)}
      {[[-40, -60, 14], [10, -70, 18], [60, -65, 12], [110, -80, 22]].map(([a, b, h], i) => <mesh key={i} position={[a, h / 2 - 1, b]} material={m.mtn}><coneGeometry args={[h * 1.8, h, 6]} /></mesh>)}
      <group position={[x, 0.15, 0]}>
        <mesh position={[0, 0.35, 0]} material={m.sled} castShadow><boxGeometry args={[2.6, 0.3, 1.2]} /></mesh>
        <mesh position={[-1.0, 0.75, 0]} material={m.red} castShadow><boxGeometry args={[0.7, 0.6, 1.0]} /></mesh>
        {[-0.3, 0.3].map((z) => <mesh key={z} position={[-1.55, 0.6, z]} rotation={[0, 0, Math.PI / 2]} material={m.sled}><cylinderGeometry args={[0.18, 0.22, 0.6, 16]} /></mesh>)}
        {[-0.3, 0.3].map((z) => <mesh key={z} position={[-2.2 - Math.sin(f * 2.1 + z) * 0.15, 0.6, z]} rotation={[0, 0, Math.PI / 2]} material={m.flame}><coneGeometry args={[0.2, 1.1, 12]} /></mesh>)}
        <mesh position={[0.4, 0.95, 0]} material={m.sled}><boxGeometry args={[0.6, 0.9, 0.7]} /></mesh>
        <group position={[0.45, 0.5, 0]}>
          <Char3 pose={{ y: -0.5, lHip: [-1.4, 0, 0.1], rHip: [-1.4, 0, -0.1], lKn: 1.4, rKn: 1.4, lSh: [-0.6, 0, 0.2], rSh: [-0.6, 0, -0.2], lEl: 0.8, rEl: 0.8, strain: 1, mouth: 1, blink: 0.3, headX: -0.25 }} look={{ skin: "#e8bf9a", pants: "#5b6b3a", shirt: "#5b6b3a", sleeves: true, shoes: "#2a2a2a", helmet: "pilot" }} rotationY={Math.PI / 2} scale={0.8} t={f} />
        </group>
      </group>
      {puffs.map(([a, b, c], i) => { const age = (dust * 6 + a * 3) % 3; const px = x - 2.5 - age * 7 - b * 2; return <mesh key={i} position={[px, 0.5 + age * 0.9, (c - 0.5) * 3]} material={m.dust} scale={0.6 + age * 1.6}><sphereGeometry args={[0.6, 10, 8]} /></mesh>; })}
    </group>
  );
};

// ---------- kitchen with army pot ----------
export const Kitchen: React.FC<{ f: number; stir: number; eat: number; hero: Look3 }> = ({ f, stir, eat, hero }) => {
  const m = useMemo(() => ({
    floor: std({ map: mk(512, 512, tiles("#e8e0cc", "#b9ad94"), [6, 6]), roughness: 0.5 }), wall: std({ color: "#f1e4c4", roughness: 0.9 }), tilesW: std({ map: mk(256, 256, tiles("#ffffff", "#dfe8ec", 4), [8, 3]) }),
    counter: std({ color: "#6a8e7f" }), top: std({ color: "#e9e4da", roughness: 0.4 }), stove: std({ color: "#2a2a30", metalness: 0.5 }),
    pot: std({ color: "#9aa0a8", metalness: 0.85, roughness: 0.25 }), soup: new THREE.MeshStandardMaterial({ color: "#d9822b", emissive: "#5a2a00", emissiveIntensity: 0.3 }),
    table: std({ color: "#8a5a3a" }), plate: std({ color: "#ffffff" }), food: [std({ color: "#e8b04a" }), std({ color: "#d94a3a" }), std({ color: "#7cb342" }), std({ color: "#f4e1b0" }), std({ color: "#8a4a2a" })],
    spoon: std({ color: "#7a5236" }), steam: new THREE.MeshStandardMaterial({ color: "#ffffff", transparent: true, opacity: 0.35, depthWrite: false }),
  }), []);
  const r = useMemo(() => rng(11), []);
  const pile = useMemo(() => Array.from({ length: 60 }, (_, i) => { const a = r() * 6.28, rr = Math.sqrt(r()) * 0.45, h = (1 - rr / 0.45) * 0.55 * r(); return [Math.cos(a) * rr, h, Math.sin(a) * rr, Math.floor(r() * 5), 0.06 + r() * 0.06]; }), []);
  const left = Math.floor(pile.length * (1 - eat * 0.6));
  return (
    <group>
      <color attach="background" args={["#f1e4c4"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[12, 12]} /></mesh>
      <B s={[12, 3.4, 0.1]} p={[0, 1.7, -2.2]} m={m.wall} />
      <mesh position={[0, 1.4, -2.14]} material={m.tilesW}><planeGeometry args={[6, 1.0]} /></mesh>
      <B s={[4, 0.9, 0.7]} p={[1.6, 0.45, -1.8]} m={m.counter} />
      <B s={[4.05, 0.05, 0.75]} p={[1.6, 0.92, -1.8]} m={m.top} />
      <B s={[1.2, 0.04, 0.7]} p={[1.2, 0.96, -1.8]} m={m.stove} />
      {/* army pot */}
      <group position={[1.2, 0.98, -1.75]}>
        <mesh position={[0, 0.55, 0]} material={m.pot} castShadow><cylinderGeometry args={[0.62, 0.58, 1.1, 40, 1, true]} /></mesh>
        <mesh position={[0, 0.02, 0]} material={m.pot}><cylinderGeometry args={[0.58, 0.58, 0.04, 40]} /></mesh>
        <mesh position={[0, 0.95, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.soup}><circleGeometry args={[0.6, 40]} /></mesh>
        {[-1, 1].map((s) => <mesh key={s} position={[0.66 * s, 0.9, 0]} rotation={[0, 0, Math.PI / 2]} material={m.pot}><torusGeometry args={[0.1, 0.025, 8, 16]} /></mesh>)}
        <group rotation={[0, stir, 0]}><mesh position={[0.3, 1.2, 0]} rotation={[0, 0, -0.35]} material={m.spoon}><cylinderGeometry args={[0.025, 0.025, 1.3, 8]} /></mesh></group>
        {[0, 1, 2, 3].map((i) => { const ph = ((f * 0.02 + i * 0.25) % 1); return <mesh key={i} position={[Math.sin(i * 2 + f * 0.03) * 0.25, 1.1 + ph * 1.2, 0]} scale={0.2 + ph * 0.4} material={m.steam}><sphereGeometry args={[0.5, 10, 8]} /></mesh>; })}
      </group>
      <Char3 pose={{ bend: 0.15, rSh: [-1.3 + Math.sin(stir) * 0.15, Math.cos(stir) * 0.2, -0.2], rEl: 0.6, lSh: [-0.4, 0, 0.2], lEl: 0.8, headX: 0.2, blink: 0.3, mouth: 0 }} look={GRANDPA3} position={[1.95, 0, -1.0]} rotationY={-0.9} scale={0.94} t={f} />
      {/* table and food mountain */}
      <B s={[1.8, 0.06, 1.0]} p={[-1.3, 0.76, 0.2]} m={m.table} />
      {[[-2.1, -0.2], [-0.5, -0.2], [-2.1, 0.6], [-0.5, 0.6]].map(([x, z], i) => <B key={i} s={[0.06, 0.74, 0.06]} p={[x, 0.37, z]} m={m.table} />)}
      <mesh position={[-1.3, 0.8, 0.2]} material={m.plate}><cylinderGeometry args={[0.55, 0.5, 0.03, 32]} /></mesh>
      <group position={[-1.3, 0.82, 0.2]}>{pile.slice(0, left).map(([x, y, z, k, s], i) => <mesh key={i} position={[x, y, z]} material={m.food[k]} castShadow><sphereGeometry args={[s, 10, 8]} /></mesh>)}</group>
      <Char3 pose={{ y: -0.62 * 0.78 / 0.78, lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, rSh: [-1.4 + Math.abs(Math.sin(f * 0.35)) * 0.6, 0, -0.1], rEl: 1.2 + Math.abs(Math.sin(f * 0.35)) * 0.6, lSh: [-0.9, 0, 0.15], lEl: 1.0, mouth: Math.sin(f * 0.7) > 0 ? 1.6 : 0.3, blink: 0.2 }} look={hero} position={[-1.3, 0.0, 1.05]} rotationY={Math.PI} scale={0.78} t={f} />
      <B s={[0.5, 0.05, 0.45]} p={[-1.3, 0.47, 1.1]} m={m.table} />
    </group>
  );
};

// ---------- polar bear vs your head (balance) ----------
export const BearScale: React.FC<{ tilt: number; band: string }> = ({ tilt, band }) => {
  const m = useMemo(() => ({ bear: std({ color: "#f4f4f0", roughness: 0.9 }), ink: std({ color: "#111" }), metal: std({ color: "#c79a4a", metalness: 0.8, roughness: 0.3 }), head: std({ color: "#eceaf4", roughness: 0.6 }), band: std({ color: band }), floor: std({ color: "#2a2440" }) }), []);
  return (
    <group>
      <color attach="background" args={["#1a1530"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[30, 30]} /></mesh>
      <mesh position={[0, 0.9, 0]} material={m.metal} castShadow><cylinderGeometry args={[0.08, 0.2, 1.8, 16]} /></mesh>
      <mesh position={[0, 1.85, 0]} material={m.metal}><coneGeometry args={[0.15, 0.2, 3]} /></mesh>
      <group position={[0, 1.95, 0]} rotation={[0, 0, tilt]}>
        <mesh material={m.metal} castShadow><boxGeometry args={[4.6, 0.1, 0.18]} /></mesh>
        {[-1, 1].map((s) => (
          <group key={s} position={[2.2 * s, 0, 0]} rotation={[0, 0, -tilt]}>
            <mesh position={[0, -0.5, 0]} material={m.metal}><cylinderGeometry args={[0.01, 0.01, 1.0, 4]} /></mesh>
            <mesh position={[0, -1.0, 0]} material={m.metal} castShadow><cylinderGeometry args={[0.85, 0.75, 0.06, 32]} /></mesh>
            {s < 0 ? (
              <group position={[0, -0.97, 0]}>
                <mesh position={[0, 0.55, 0]} scale={[1.1, 0.75, 0.7]} material={m.bear} castShadow><sphereGeometry args={[0.6, 24, 18]} /></mesh>
                <mesh position={[0.55, 0.85, 0]} material={m.bear}><sphereGeometry args={[0.3, 20, 16]} /></mesh>
                <mesh position={[0.82, 0.8, 0]} material={m.bear}><sphereGeometry args={[0.13, 14, 10]} /></mesh>
                <mesh position={[0.94, 0.82, 0]} material={m.ink}><sphereGeometry args={[0.04, 10, 8]} /></mesh>
                {[0.12, -0.12].map((z) => <mesh key={z} position={[0.72, 0.95, z]} material={m.ink}><sphereGeometry args={[0.028, 8, 6]} /></mesh>)}
                {[0.12, -0.12].map((z) => <mesh key={z} position={[0.45, 1.12, z]} material={m.bear}><sphereGeometry args={[0.08, 10, 8]} /></mesh>)}
                {[[-0.4, 0.25], [-0.4, -0.25], [0.35, 0.25], [0.35, -0.25]].map(([x, z], i) => <mesh key={i} position={[x, 0.18, z]} material={m.bear}><cylinderGeometry args={[0.13, 0.13, 0.36, 12]} /></mesh>)}
              </group>
            ) : (
              <group position={[0, -0.6, 0]}>
                <mesh material={m.head} castShadow><sphereGeometry args={[0.36, 32, 24]} /></mesh>
                <mesh position={[0, 0.1, 0]} material={m.band}><cylinderGeometry args={[0.365, 0.365, 0.09, 32, 1, true]} /></mesh>
                {[0.1, -0.1].map((x) => <mesh key={x} position={[x, 0.0, 0.33]} scale={[0.6, 1, 0.4]} material={m.ink}><sphereGeometry args={[0.05, 10, 8]} /></mesh>)}
              </group>
            )}
          </group>
        ))}
      </group>
    </group>
  );
};

// ---------- water drop cracks a tile ----------
const crackTex = () => mk(512, 512, (x) => {
  x.clearRect(0, 0, 512, 512); x.strokeStyle = "#0a0a12"; x.lineCap = "round"; const r = rng(3);
  for (let k = 0; k < 9; k++) { let px = 256, py = 256, a = (k / 9) * 6.28 + r() * 0.4; x.lineWidth = 7; x.beginPath(); x.moveTo(px, py); for (let s = 0; s < 9; s++) { a += (r() - 0.5) * 0.9; px += Math.cos(a) * 30; py += Math.sin(a) * 30; x.lineTo(px, py); x.lineWidth = Math.max(1.5, 7 - s * 0.7); } x.stroke(); }
  x.fillStyle = "#0a0a12"; x.beginPath(); x.arc(256, 256, 14, 0, 6.28); x.fill();
});
export const DropTile: React.FC<{ dropY: number; crack: number; splash: number }> = ({ dropY, crack, splash }) => {
  const m = useMemo(() => ({ tile: std({ map: mk(512, 512, tiles("#c9c4dc", "#aaa4c4", 4)), roughness: 0.2 }), water: new THREE.MeshPhysicalMaterial({ color: "#bfe4ff", roughness: 0, transmission: 0.6, thickness: 0.2, emissive: "#3a6aa0", emissiveIntensity: 0.4 }), crack: new THREE.MeshBasicMaterial({ map: crackTex(), transparent: true, depthWrite: false }) }), []);
  const r = useMemo(() => rng(8), []);
  const drops = useMemo(() => Array.from({ length: 14 }, () => [r() * 6.28, 0.5 + r()]), []);
  return (
    <group>
      <color attach="background" args={["#100c1e"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.tile}><planeGeometry args={[6, 6]} /></mesh>
      {crack > 0 && <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.003, 0]} scale={0.2 + crack * 1.6} material={m.crack}><planeGeometry args={[1, 1]} /></mesh>}
      {dropY > 0 && <mesh position={[0, dropY, 0]} scale={[1, 1.4, 1]} material={m.water} castShadow><sphereGeometry args={[0.035, 20, 14]} /></mesh>}
      {splash > 0 && splash < 1 && drops.map(([a, sp], i) => <mesh key={i} position={[Math.cos(a) * splash * 0.25 * sp, Math.sin(splash * Math.PI) * 0.12 * sp, Math.sin(a) * splash * 0.25 * sp]} material={m.water}><sphereGeometry args={[0.01, 8, 6]} /></mesh>)}
    </group>
  );
};

// ---------- dark hallway outside the bedroom door ----------
export const DoorHall: React.FC<{ f: number; glow: number; nightLight: number; gp: Pose; plug?: number }> = ({ f, glow, nightLight, gp, plug = 0 }) => {
  const m = useMemo(() => ({
    floor: std({ color: "#4a3426", roughness: 0.7 }), wall: std({ map: mk(256, 256, (x) => { x.fillStyle = "#3b3550"; x.fillRect(0, 0, 256, 256); x.fillStyle = "#433c5c"; for (let i = 0; i < 8; i++) x.fillRect(i * 32, 0, 14, 256); }, [6, 2]), roughness: 0.9 }),
    door: std({ color: "#7a5236" }), frame: std({ color: "#e9e4f5" }), gap: new THREE.MeshBasicMaterial({ color: "#b04cff" }), chair: std({ color: "#5a3824" }),
    thermos: std({ color: "#3a7a5a", metalness: 0.5, roughness: 0.3 }), watch: std({ color: "#d0d0d8", metalness: 0.8, roughness: 0.2 }), plugM: std({ color: "#222" }), sock: std({ color: "#eee" }), cable: std({ color: "#111" }),
  }), []);
  m.gap.color.setRGB(0.69 * glow, 0.3 * glow, 1 * glow);
  return (
    <group>
      <color attach="background" args={["#0a0814"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[12, 12]} /></mesh>
      <B s={[12, 3.2, 0.1]} p={[0, 1.6, -1.0]} m={m.wall} />
      <B s={[1.0, 2.1, 0.06]} p={[0, 1.05, -0.92]} m={m.door} />
      <B s={[1.16, 0.08, 0.12]} p={[0, 2.14, -0.92]} m={m.frame} />
      {[-0.54, 0.54].map((x) => <B key={x} s={[0.08, 2.18, 0.12]} p={[x, 1.09, -0.92]} m={m.frame} />)}
      <mesh position={[0, 0.012, -0.85]} rotation={[-Math.PI / 2, 0, 0]} material={m.gap}><planeGeometry args={[0.95, 0.12]} /></mesh>
      <pointLight position={[0, 0.1, -0.6]} color="#a03cff" intensity={1.5 * glow} distance={3} />
      <pointLight position={[-1.6, 2.6, 0.8]} color="#ffcf8a" intensity={nightLight} distance={6} />
      {/* wall socket + plug */}
      <mesh position={[0.9, 0.35, -0.94]} material={m.sock}><boxGeometry args={[0.12, 0.16, 0.02]} /></mesh>
      <mesh position={[0.9, 0.35, -0.9 + plug * 0.25]} material={m.plugM}><boxGeometry args={[0.07, 0.09, 0.07]} /></mesh>
      <mesh position={[0.7, 0.012, -0.8]} rotation={[-Math.PI / 2, 0, 0.6]} material={m.cable}><planeGeometry args={[0.5, 0.015]} /></mesh>
      {/* chair */}
      <group position={[-1.1, 0, -0.35]} rotation={[0, 0.5, 0]}>
        <B s={[0.5, 0.05, 0.5]} p={[0, 0.47, 0]} m={m.chair} />
        <B s={[0.5, 0.55, 0.05]} p={[0, 0.75, -0.23]} m={m.chair} />
        {[[-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22], [0.22, 0.22]].map(([x, z], i) => <B key={i} s={[0.04, 0.46, 0.04]} p={[x, 0.23, z]} m={m.chair} />)}
        <Char3 pose={{ y: -0.6, lHip: [-1.45, 0, 0.12], rHip: [-1.45, 0, -0.12], lKn: 1.5, rKn: 1.5, ...gp }} look={GRANDPA3} position={[0, 0.48 - 0.93 * 0.94 + 0.6 * 0.94, 0]} scale={0.94} t={f} />
        <mesh position={[0.36, 0.13, 0.2]} material={m.thermos} castShadow><cylinderGeometry args={[0.06, 0.06, 0.26, 16]} /></mesh>
      </group>
    </group>
  );
};

// ---------- birthday cake ----------
export const Cake: React.FC<{ f: number }> = ({ f }) => {
  const m = useMemo(() => ({ cake: std({ color: "#f6d6e0" }), cream: std({ color: "#ffffff" }), candle: std({ color: "#7fc8ff" }), flame: new THREE.MeshBasicMaterial({ color: "#ffcf5a" }), plate: std({ color: "#e8e8ee" }) }), []);
  const fl = 1 + Math.sin(f * 0.9) * 0.15;
  return (
    <group>
      <mesh material={m.plate}><cylinderGeometry args={[0.16, 0.15, 0.015, 24]} /></mesh>
      <mesh position={[0, 0.05, 0]} material={m.cake}><cylinderGeometry args={[0.11, 0.11, 0.09, 24]} /></mesh>
      <mesh position={[0, 0.098, 0]} material={m.cream}><cylinderGeometry args={[0.112, 0.112, 0.012, 24]} /></mesh>
      <mesh position={[0, 0.14, 0]} material={m.candle}><cylinderGeometry args={[0.007, 0.007, 0.07, 8]} /></mesh>
      <mesh position={[0, 0.19, 0]} scale={[1, fl * 1.6, 1]} material={m.flame}><sphereGeometry args={[0.012, 10, 8]} /></mesh>
      <pointLight position={[0, 0.22, 0.05]} color="#ffb347" intensity={0.8 * fl} distance={1.6} />
    </group>
  );
};
