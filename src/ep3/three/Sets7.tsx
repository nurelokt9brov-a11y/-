import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3, GRANDPA3 } from "./Char3";
import { Pose } from "./Char2";
import { mk } from "./Sets3";

// hospital room: bed along x, head at x=-1.1. night dims and adds a lamp.
export const HospRoom: React.FC<{ f: number; night?: boolean; gp: Pose; tray?: boolean; notebook?: boolean }> = ({ f, night, gp, tray = true, notebook }) => {
  const m = useMemo(() => ({
    floor: std({ map: mk(256, 256, (x) => { x.fillStyle = "#cfd8dc"; x.fillRect(0, 0, 256, 256); x.strokeStyle = "#b0bec5"; x.lineWidth = 3; for (let i = 0; i <= 4; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, 256); x.stroke(); x.beginPath(); x.moveTo(0, i * 64); x.lineTo(256, i * 64); x.stroke(); } }, [6, 6]), roughness: 0.3 }),
    wall: std({ color: "#dfeef0", roughness: 0.9 }), stripe: std({ color: "#7fb7be" }), frame: std({ color: "#c0c6cc", metalness: 0.7, roughness: 0.3 }), sheet: std({ color: "#ffffff", roughness: 0.95 }), blanket: std({ color: "#9cc7d8", roughness: 0.95 }),
    tray: std({ color: "#e9ecef" }), plate: std({ color: "#ffffff" }), goo: std({ color: "#b5b06a", roughness: 0.3 }), jelly: new THREE.MeshPhysicalMaterial({ color: "#3cb44b", roughness: 0.1, transmission: 0.3 }), monitor: std({ color: "#2a2d36" }), screen: new THREE.MeshBasicMaterial({ color: "#1a3a2a" }),
    win: new THREE.MeshBasicMaterial({ color: "#cfe8ff" }), book: std({ color: "#7a5236" }), page: std({ color: "#fbf6e8" }), lamp: new THREE.MeshStandardMaterial({ color: "#ffe2a8", emissive: "#ffb347", emissiveIntensity: 1.6 }),
  }), []);
  m.win.color.set(night ? "#1a2240" : "#cfe8ff");
  return (
    <group>
      <color attach="background" args={[night ? "#080a14" : "#dfeef0"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[12, 12]} /></mesh>
      <B s={[12, 3.2, 0.1]} p={[0, 1.6, -1.6]} m={m.wall} />
      <B s={[12, 0.15, 0.12]} p={[0, 1.0, -1.54]} m={m.stripe} />
      <mesh position={[1.8, 1.8, -1.54]} material={m.win}><planeGeometry args={[1.4, 1.0]} /></mesh>
      {/* bed */}
      <B s={[2.2, 0.08, 1.0]} p={[0, 0.55, -0.7]} m={m.frame} />
      {[[-1.0, -1.1], [1.0, -1.1], [-1.0, -0.3], [1.0, -0.3]].map(([x, z], i) => <B key={i} s={[0.05, 0.55, 0.05]} p={[x, 0.27, z]} m={m.frame} />)}
      <B s={[2.1, 0.16, 0.95]} p={[0, 0.67, -0.7]} m={m.sheet} />
      <B s={[0.06, 0.6, 1.0]} p={[-1.1, 0.9, -0.7]} m={m.frame} />
      <B s={[0.5, 0.4, 0.6]} p={[-0.85, 0.85, -0.7]} r={[0, 0, -0.5]} m={m.sheet} />
      <B s={[1.2, 0.08, 0.98]} p={[0.45, 0.78, -0.7]} m={m.blanket} />
      <Char3 pose={{ y: -0.6, lHip: [-1.5, 0, 0.08], rHip: [-1.5, 0, -0.08], lKn: 0, rKn: 0, bend: -0.25, ...gp }} look={GRANDPA3} position={[-0.6, 0.75 - 0.93 * 0.94 + 0.6 * 0.94 - 0.05, -0.7]} rotationY={Math.PI / 2} scale={0.94} t={f} />
      {/* monitor */}
      <B s={[0.1, 1.4, 0.1]} p={[-1.5, 0.7, -1.2]} m={m.frame} />
      <B s={[0.5, 0.36, 0.08]} p={[-1.5, 1.5, -1.15]} m={m.monitor} />
      <mesh position={[-1.5, 1.5, -1.105]} material={m.screen}><planeGeometry args={[0.42, 0.28]} /></mesh>
      {tray && <group position={[0.1, 0, -0.7]}>
        <B s={[0.05, 1.05, 0.05]} p={[0, 0.52, 0.65]} m={m.frame} />
        <B s={[0.7, 0.04, 0.45]} p={[0, 1.05, 0.3]} m={m.tray} />
        <mesh position={[-0.12, 1.08, 0.3]} material={m.plate}><cylinderGeometry args={[0.14, 0.13, 0.02, 24]} /></mesh>
        <mesh position={[-0.12, 1.1, 0.3]} scale={[1, 0.3, 1]} material={m.goo}><sphereGeometry args={[0.09, 16, 10]} /></mesh>
        <mesh position={[0.17, 1.12, 0.32]} material={m.jelly}><boxGeometry args={[0.1, 0.09, 0.1]} /></mesh>
      </group>}
      {notebook && <group position={[-0.05, 1.0, -0.62]} rotation={[-0.7, Math.PI / 2, 0]}>
        <mesh material={m.book}><boxGeometry args={[0.32, 0.02, 0.24]} /></mesh>
        <mesh position={[0, 0.012, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.page}><planeGeometry args={[0.3, 0.22]} /></mesh>
      </group>}
      {night && <>
        <mesh position={[-1.3, 1.05, -0.05]} material={m.lamp}><coneGeometry args={[0.1, 0.13, 16, 1, true]} /></mesh>
        <pointLight position={[-1.0, 1.25, -0.3]} color="#ffbf6e" intensity={1.1} distance={3} />
      </>}
    </group>
  );
};

export const MetalBall: React.FC<{ f: number }> = ({ f }) => {
  const g = useMemo(() => {
    const geo = new THREE.IcosahedronGeometry(0.12, 4); const p = geo.attributes.position; const r = rng(31); const v = new THREE.Vector3();
    const bumps = Array.from({ length: 30 }, () => [new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize(), 0.012 + r() * 0.02]);
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(); let d = 0; for (const [b, a] of bumps as any) d += Math.max(0, n.dot(b) - 0.85) * a * 8 * (r() > 0.5 ? 1 : -1); v.multiplyScalar(1 + d + (r() - 0.5) * 0.06); p.setXYZ(i, v.x, v.y, v.z); }
    geo.computeVertexNormals(); return geo;
  }, []);
  const m = useMemo(() => ({ metal: new THREE.MeshStandardMaterial({ color: "#8a8f99", metalness: 0.95, roughness: 0.32, flatShading: true }), coil: new THREE.MeshStandardMaterial({ color: "#ff8080", emissive: "#ff2a3a", emissiveIntensity: 0.6 }), skin: std({ color: "#eceaf4", roughness: 0.6 }), sleeve: std({ color: "#8e96a8" }) }), []);
  return (
    <group>
      <color attach="background" args={["#1a1525"]} />
      {/* palm */}
      <mesh position={[0, -0.06, 0]} scale={[1, 0.35, 1.15]} material={m.skin}><sphereGeometry args={[0.2, 24, 18]} /></mesh>
      {[-0.12, -0.04, 0.04, 0.12].map((x, i) => <mesh key={i} position={[x, -0.02, -0.2 - (i === 1 || i === 2 ? 0.03 : 0)]} rotation={[-1.2, 0, 0]} material={m.skin}><capsuleGeometry args={[0.035, 0.12, 6, 10]} /></mesh>)}
      <mesh position={[0.2, -0.02, 0.05]} rotation={[0, 0, -1.0]} material={m.skin}><capsuleGeometry args={[0.04, 0.1, 6, 10]} /></mesh>
      <mesh position={[0, -0.12, 0.38]} rotation={[Math.PI / 2, 0, 0]} material={m.sleeve}><cylinderGeometry args={[0.12, 0.13, 0.4, 16]} /></mesh>
      <group position={[0, 0.1, -0.02]} rotation={[f * 0.004, f * 0.01, 0]}>
        <mesh geometry={g} material={m.metal} castShadow />
        <mesh position={[0.07, 0.06, 0.07]} rotation={[0.5, 0.3, 0]} material={m.coil}><torusGeometry args={[0.03, 0.008, 6, 12, 2.5]} /></mesh>
      </group>
    </group>
  );
};

export const slothBusDrawing = () => mk(1024, 1024, (x) => {
  x.fillStyle = "#fbfaf4"; x.fillRect(0, 0, 1024, 1024);
  x.lineCap = "round"; x.lineJoin = "round";
  // bus
  x.fillStyle = "#ffd23f"; x.strokeStyle = "#2a2a3a"; x.lineWidth = 10;
  x.beginPath(); x.roundRect(120, 380, 780, 330, 50); x.fill(); x.stroke();
  x.fillStyle = "#cfe8ff"; for (let i = 0; i < 4; i++) { x.beginPath(); x.roundRect(170 + i * 170, 420, 130, 120, 16); x.fill(); x.stroke(); }
  x.fillStyle = "#2a2a3a"; [260, 760].forEach((cx) => { x.beginPath(); x.arc(cx, 720, 70, 0, 6.28); x.fill(); });
  // sloth in first window
  x.fillStyle = "#c8a27a"; x.beginPath(); x.arc(235, 480, 46, 0, 6.28); x.fill(); x.stroke();
  x.fillStyle = "#f2e2c8"; x.beginPath(); x.ellipse(235, 488, 32, 26, 0, 0, 6.28); x.fill();
  x.fillStyle = "#2a2a3a"; x.beginPath(); x.ellipse(220, 482, 9, 6, -0.3, 0, 6.28); x.ellipse(250, 482, 9, 6, 0.3, 0, 6.28); x.fill();
  x.lineWidth = 5; x.beginPath(); x.arc(235, 496, 10, 0.2, 2.9); x.stroke();
  x.fillStyle = "#c8323c"; x.fillRect(190, 448, 90, 12);
  x.beginPath(); x.moveTo(275, 500); x.quadraticCurveTo(330, 470, 300, 380); x.lineTo(285, 390); x.quadraticCurveTo(300, 460, 262, 492); x.fill();
  // other passengers zzz / speed lines
  x.strokeStyle = "#2a2a3a"; x.lineWidth = 8; for (let i = 0; i < 4; i++) { x.beginPath(); x.moveTo(30, 430 + i * 60); x.lineTo(100, 430 + i * 60); x.stroke(); }
  // flag
  x.fillStyle = "#c8323c"; x.font = "bold 120px 'Comic Sans MS', cursive"; x.textAlign = "center"; x.fillText("FIRST!", 512, 250);
  x.fillStyle = "#2a2a3a"; x.font = "italic 48px 'Comic Sans MS', cursive"; x.fillText("— M.", 850, 940);
});

export const notebookPage = () => mk(1024, 768, (x) => {
  x.fillStyle = "#fbf6e8"; x.fillRect(0, 0, 1024, 768);
  x.strokeStyle = "#b9d4e8"; x.lineWidth = 3; for (let y = 60; y < 768; y += 44) { x.beginPath(); x.moveTo(0, y); x.lineTo(1024, y); x.stroke(); }
  x.strokeStyle = "#e8a0a0"; x.beginPath(); x.moveTo(90, 0); x.lineTo(90, 768); x.stroke();
  x.strokeStyle = "#2a2a3a"; x.lineWidth = 6; x.lineCap = "round";
  // machine sketch
  x.strokeRect(360, 200, 120, 420); x.beginPath(); x.ellipse(420, 640, 200, 40, 0, 0, 6.28); x.stroke();
  for (let i = 0; i < 5; i++) { x.beginPath(); x.ellipse(420, 260 + i * 70, 90, 18, 0, 0, 6.28); x.stroke(); }
  x.beginPath(); x.moveTo(140, 330); x.lineTo(700, 330); x.stroke(); x.beginPath(); x.ellipse(130, 330, 50, 30, 0, 0, 6.28); x.ellipse(710, 330, 50, 30, 0, 0, 6.28); x.stroke();
  // big dial
  x.beginPath(); x.arc(820, 560, 130, 0, 6.28); x.stroke();
  x.font = "bold 40px 'Comic Sans MS', cursive"; x.fillStyle = "#2a2a3a"; x.textAlign = "center";
  [["0", -2.3], ["250", -1.2], ["500", 0], ["750", 1.2], ["1000", 2.3]].forEach(([t, a]) => { const an = (a as number) - Math.PI / 2; x.fillText(t as string, 820 + Math.cos(an) * 95, 572 + Math.sin(an) * 95); });
  x.lineWidth = 8; x.strokeStyle = "#c8323c"; x.beginPath(); x.moveTo(820, 560); x.lineTo(820 + Math.cos(2.3 - Math.PI / 2) * 110, 560 + Math.sin(2.3 - Math.PI / 2) * 110); x.stroke();
  x.fillStyle = "#2a2a3a"; x.font = "bold 64px 'Comic Sans MS', cursive"; x.textAlign = "left"; x.fillText("MACHINE No. 2", 130, 130);
  x.font = "36px 'Comic Sans MS', cursive"; x.fillText("(don't tell him)", 620, 740);
});

export const SubButton: React.FC<{ press: number }> = ({ press }) => {
  const label = useMemo(() => new THREE.MeshBasicMaterial({ map: mk(1024, 256, (x) => { x.fillStyle = "#e0242f"; x.fillRect(0, 0, 1024, 256); x.fillStyle = "#fff"; x.font = "bold 150px Anton, Impact, sans-serif"; x.textAlign = "center"; x.fillText("SUBSCRIBE", 512, 185); }) }), []);
  const m = useMemo(() => ({ base: std({ color: "#2a2d36", metalness: 0.6, roughness: 0.4 }), red: std({ color: "#e0242f", roughness: 0.35 }) }), []);
  return (
    <group>
      <RB s={[2.2, 0.25, 0.9]} p={[0, 0.125, 0]} m={m.base} rad={0.05} />
      <group position={[0, 0.25 + 0.14 * (1 - press * 0.7), 0]}>
        <B s={[1.9, 0.28, 0.66]} p={[0, 0, 0]} m={m.red} />
        <mesh position={[0, 0.162, 0]} rotation={[-Math.PI / 2, 0, 0]} material={label}><planeGeometry args={[1.7, 0.42]} /></mesh>
      </group>
    </group>
  );
};
