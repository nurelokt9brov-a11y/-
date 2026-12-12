import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3 } from "./Char3";
import { Pose } from "./Char2";
import { mk } from "./Sets3";

// stairs run along x: top step at x=-3.6 (y=2.8), bottom at x=-1.0 (y=0). z in [-2.6,-1.6]
export const STEPS = 12;
export const stairPos = (k: number): [number, number, number] => [-1.0 - k * 0.22, (k + 1) * 0.233, -2.1];

export const Basement: React.FC<{ broken?: number; glow?: number; shake?: number; f: number }> = ({ broken = 0, glow = 1, shake = 0, f }) => {
  const m = useMemo(() => ({
    floor: std({ map: mk(512, 512, (x) => { x.fillStyle = "#4a4a50"; x.fillRect(0, 0, 512, 512); const r = rng(5); for (let i = 0; i < 900; i++) { x.fillStyle = r() > 0.5 ? "#55555c" : "#3f3f45"; x.fillRect(r() * 512, r() * 512, 3, 3); } }, [4, 4]), roughness: 0.9 }),
    wall: std({ map: mk(512, 256, (x) => { x.fillStyle = "#5a5560"; x.fillRect(0, 0, 512, 256); x.strokeStyle = "#47434d"; x.lineWidth = 4; for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) x.strokeRect(c * 64 + (r % 2) * 32, r * 32, 64, 32); }, [4, 2]), roughness: 0.95 }),
    wood: std({ color: "#6b4a30", roughness: 0.8 }), woodD: std({ color: "#4a3220" }), beam: std({ color: "#3a2a1c" }), pipe: std({ color: "#7a7f88", metalness: 0.7, roughness: 0.4 }),
    bulb: new THREE.MeshBasicMaterial({ color: "#ffe2a8" }),
  }), []);
  const r = useMemo(() => rng(21), []);
  const tilts = useMemo(() => Array.from({ length: STEPS }, () => [r() - 0.5, r() - 0.5, r()]), []);
  return (
    <group position={[Math.sin(f * 2.3) * shake, 0, Math.cos(f * 2.9) * shake]}>
      <color attach="background" args={["#0a0810"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[12, 10]} /></mesh>
      <B s={[12, 3.2, 0.2]} p={[0, 1.6, -2.75]} m={m.wall} />
      <B s={[0.2, 3.2, 8]} p={[-4.6, 1.6, 0.5]} m={m.wall} />
      <B s={[0.2, 3.2, 8]} p={[4.6, 1.6, 0.5]} m={m.wall} />
      {[-3, -1, 1, 3].map((x) => <B key={x} s={[0.25, 0.3, 8]} p={[x, 3.05, 0.5]} m={m.beam} />)}
      <mesh position={[0, 2.9, -2.55]} rotation={[0, 0, Math.PI / 2]} material={m.pipe}><cylinderGeometry args={[0.06, 0.06, 12, 10]} /></mesh>
      {/* stairs */}
      {Array.from({ length: STEPS }, (_, k) => {
        const [x, y, z] = stairPos(k);
        const gone = broken > 0 && (k === 3 || k === 6 || k === 7 || k === 10) && tilts[k][2] < broken + 0.3;
        if (gone) return null;
        const tl = broken * 0.25;
        return <B key={k} s={[0.26, 0.05, 1.0]} p={[x, y, z]} r={[tilts[k][0] * tl, 0, tilts[k][1] * tl]} m={m.wood} />;
      })}
      <mesh position={[-2.3, 1.4, -1.58]} rotation={[0, 0, -Math.atan2(2.8, 2.6) - broken * 0.1]} material={m.woodD}><boxGeometry args={[3.9, 0.18, 0.06]} /></mesh>
      <mesh position={[-2.3, 1.4, -2.62]} rotation={[0, 0, -Math.atan2(2.8, 2.6)]} material={m.woodD}><boxGeometry args={[3.9, 0.18, 0.06]} /></mesh>
      <mesh position={[0.5, 2.8, 0]} material={m.bulb}><sphereGeometry args={[0.07, 12, 8]} /></mesh>
      <pointLight position={[0.5, 2.7, 0]} color="#ffcf8a" intensity={2.5 * glow} distance={7} castShadow />
    </group>
  );
};

export const Dial: React.FC<{ turn: number; red: number }> = ({ turn, red }) => {
  const face = useMemo(() => mk(512, 512, (x) => {
    x.fillStyle = "#f2ead8"; x.beginPath(); x.arc(256, 256, 250, 0, 6.28); x.fill();
    x.lineWidth = 26; x.strokeStyle = "#c8323c"; x.beginPath(); x.arc(256, 256, 200, -Math.PI * 0.75 + Math.PI * 1.5 * 0.33, Math.PI * 0.75); x.stroke();
    x.fillStyle = "#1a1a22"; x.font = "bold 58px sans-serif"; x.textAlign = "center"; x.textBaseline = "middle";
    [0, 100, 200, 300].forEach((v, i) => { const a = -Math.PI * 1.25 + (i / 3) * Math.PI * 1.5; x.fillText(String(v), 256 + Math.cos(a) * 150, 256 + Math.sin(a) * 150); });
    for (let i = 0; i <= 30; i++) { const a = -Math.PI * 1.25 + (i / 30) * Math.PI * 1.5; x.lineWidth = i % 10 ? 4 : 9; x.strokeStyle = "#1a1a22"; x.beginPath(); x.moveTo(256 + Math.cos(a) * 225, 256 + Math.sin(a) * 225); x.lineTo(256 + Math.cos(a) * (i % 10 ? 205 : 190), 256 + Math.sin(a) * (i % 10 ? 205 : 190)); x.stroke(); }
    x.font = "bold 44px sans-serif"; x.fillText("G", 256, 360);
  }), []);
  const m = useMemo(() => ({ brass: std({ color: "#c79a4a", metalness: 0.85, roughness: 0.25 }), panel: std({ color: "#2a2d36", metalness: 0.6, roughness: 0.4 }), knob: std({ color: "#1a1a20", metalness: 0.5, roughness: 0.3 }) }), []);
  const ang = -Math.PI * 0.75 + turn * Math.PI * 1.5;
  return (
    <group>
      <B s={[1.6, 1.6, 0.1]} p={[0, 0, -0.08]} m={m.panel} />
      <mesh rotation={[Math.PI / 2, 0, 0]} material={m.brass}><cylinderGeometry args={[0.62, 0.64, 0.08, 48]} /></mesh>
      <mesh position={[0, 0, 0.042]}><circleGeometry args={[0.56, 48]} /><meshStandardMaterial map={face} emissive={red > 0 ? "#ff1030" : "#000"} emissiveIntensity={red * 0.5} /></mesh>
      <group position={[0, 0, 0.06]} rotation={[0, 0, -ang]}>
        <mesh position={[0, 0.2, 0]}><boxGeometry args={[0.035, 0.42, 0.015]} /><meshStandardMaterial color="#d9242c" emissive="#ff2030" emissiveIntensity={0.8} /></mesh>
      </group>
      <group position={[0, 0, 0.1]} rotation={[0, 0, -ang]}>
        <mesh rotation={[Math.PI / 2, 0, 0]} material={m.knob}><cylinderGeometry args={[0.16, 0.18, 0.12, 24]} /></mesh>
        <mesh position={[0, 0.1, 0.05]} material={m.brass}><boxGeometry args={[0.05, 0.16, 0.05]} /></mesh>
      </group>
      <pointLight position={[0, 0, 0.8]} color={red > 0.3 ? "#ff2a3a" : "#ffcf8a"} intensity={1 + red * 4} distance={3} />
    </group>
  );
};

export const LockDoor: React.FC<{ cut: number; f: number }> = ({ cut, f }) => {
  const m = useMemo(() => ({ door: std({ color: "#5a6a5a", metalness: 0.4, roughness: 0.6 }), wall: std({ color: "#b9a582", roughness: 0.9 }), lock: std({ color: "#c79a4a", metalness: 0.9, roughness: 0.2 }), shackle: std({ color: "#c0c4cc", metalness: 0.9, roughness: 0.2 }), cutter: std({ color: "#c8323c" }), steel: std({ color: "#888", metalness: 0.9, roughness: 0.3 }), ground: std({ color: "#1f2e26" }) }), []);
  const drop = cut > 0.5 ? Math.min(1, (cut - 0.5) * 3) : 0;
  return (
    <group>
      <color attach="background" args={["#0a1024"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={m.ground}><planeGeometry args={[20, 20]} /></mesh>
      <B s={[4, 2, 0.2]} p={[0, 1, -0.4]} m={m.wall} />
      <B s={[1.4, 0.9, 0.08]} p={[0, 0.45, -0.25]} r={[-0.6, 0, 0]} m={m.door} />
      <group position={[0.25, 0.62 - drop * 0.6, 0.05 + drop * 0.2]} rotation={[drop * 2, 0, drop]}>
        <B s={[0.16, 0.14, 0.06]} p={[0, 0, 0]} m={m.lock} />
        <mesh position={[0, 0.11, 0]} rotation={[0, 0, 0]} material={m.shackle}><torusGeometry args={[0.055, 0.012, 8, 16, Math.PI * (cut > 0.5 ? 0.7 : 1)]} /></mesh>
      </group>
      <group position={[0.25 + 0.05, 0.75, 0.15]} rotation={[0, 0, 0.3]}>
        {[-1, 1].map((sd) => <group key={sd} rotation={[0, 0, sd * (0.18 - Math.min(cut, 0.5) * 0.3)]}>
          <mesh position={[0, 0.35, 0]} material={m.cutter}><boxGeometry args={[0.05, 0.6, 0.04]} /></mesh>
          <mesh position={[0, 0.0, 0]} material={m.steel}><boxGeometry args={[0.04, 0.12, 0.03]} /></mesh>
        </group>)}
      </group>
    </group>
  );
};

export const PowerBox: React.FC<{ pulled: number; f: number }> = ({ pulled, f }) => {
  const m = useMemo(() => ({ box: std({ color: "#7a8088", metalness: 0.6, roughness: 0.4 }), inner: std({ color: "#1a1c22" }), lever: std({ color: "#c8323c" }), pole: std({ color: "#4a3a2a" }), sign: new THREE.MeshBasicMaterial({ map: mk(256, 128, (x) => { x.fillStyle = "#ffd23f"; x.fillRect(0, 0, 256, 128); x.fillStyle = "#111"; x.font = "bold 60px sans-serif"; x.textAlign = "center"; x.fillText("⚡ DANGER", 128, 85); }) }) }), []);
  return (
    <group>
      <mesh position={[0, 2.5, -0.3]} material={m.pole}><cylinderGeometry args={[0.1, 0.12, 5, 10]} /></mesh>
      <B s={[1.0, 1.2, 0.35]} p={[0, 1.3, 0]} m={m.box} />
      <B s={[0.85, 1.0, 0.02]} p={[0, 1.3, 0.18]} m={m.inner} />
      <mesh position={[0, 1.98, 0.18]} material={m.sign}><planeGeometry args={[0.6, 0.2]} /></mesh>
      {Array.from({ length: 6 }, (_, i) => { const on = pulled * 6 > i; return <group key={i} position={[-0.3 + (i % 3) * 0.3, 1.55 - Math.floor(i / 3) * 0.45, 0.2]} rotation={[on ? 0.9 : -0.9, 0, 0]}><mesh position={[0, 0.1, 0]} material={m.lever}><boxGeometry args={[0.06, 0.2, 0.06]} /></mesh></group>; })}
    </group>
  );
};
