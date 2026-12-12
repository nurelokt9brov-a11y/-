import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3 } from "./Char3";
import { Pose } from "./Char2";

export const mk = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void, rep?: [number, number]) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); }
  return t;
};
export const tiles = (a: string, b: string, n = 8) => (x: CanvasRenderingContext2D) => { const s = 512 / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { x.fillStyle = (i + j) % 2 ? a : b; x.fillRect(i * s, j * s, s, s); } };

export const EXTRAS: Look3[] = [
  { skin: "#e8bf9a", pants: "#2f4f7a", shirt: "#e63946", sleeves: true, hair: "spiky", hairColor: "#3b2416", shoes: "#eee" },
  { skin: "#9c6b48", pants: "#222", shirt: "#ffb703", sleeves: true, hair: "buzz", hairColor: "#111", shoes: "#eee" },
  { skin: "#f6ddc8", pants: "#4a4a6a", shirt: "#8ecae6", sleeves: true, hair: "bob", hairColor: "#c9a66b", fem: true, skirt: "#264653", shoes: "#222" },
  { skin: "#c99a74", pants: "#3a3a3a", shirt: "#2a9d8f", sleeves: true, hair: "spiky", hairColor: "#111", shoes: "#eee" },
  { skin: "#6e4a33", pants: "#2f3442", shirt: "#f4a261", sleeves: true, hair: "bob", hairColor: "#111", fem: true, shoes: "#eee" },
  { skin: "#f1d3bd", pants: "#1d3557", shirt: "#e9edf2", sleeves: true, hair: "buzz", hairColor: "#6b4423", glasses: true, shoes: "#222" },
];

// ---------------- school hallway with lockers ----------------
export const Hallway: React.FC<{ door?: boolean }> = ({ door }) => {
  const m = useMemo(() => {
    const locker = mk(256, 512, (x) => { x.fillStyle = "#2f5fb3"; x.fillRect(0, 0, 256, 512); x.strokeStyle = "#1d3f80"; x.lineWidth = 8; x.strokeRect(6, 6, 244, 500); x.fillStyle = "#1d3f80"; for (let i = 0; i < 5; i++) x.fillRect(70, 40 + i * 18, 116, 7); x.fillStyle = "#c8ced8"; x.fillRect(200, 240, 18, 50); });
    return { floor: std({ map: mk(512, 512, tiles("#e8e4da", "#cfc9bd"), [10, 10]), roughness: 0.3 }), wall: std({ color: "#efe6d2", roughness: 0.9 }), locker: std({ map: locker, roughness: 0.5, metalness: 0.3 }), ceil: std({ color: "#f4f4f4" }), light: new THREE.MeshBasicMaterial({ color: "#ffffff" }), frame: std({ color: "#8a6a4a" }), doorM: std({ color: "#b98a5a", roughness: 0.6 }), sign: new THREE.MeshBasicMaterial({ map: mk(256, 128, (x) => { x.fillStyle = "#1d3557"; x.fillRect(0, 0, 256, 128); x.fillStyle = "#fff"; x.font = "bold 54px sans-serif"; x.textAlign = "center"; x.fillText("BOYS", 128, 82); }) }) };
  }, []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[30, 30]} /></mesh>
      <B s={[30, 3.6, 0.2]} p={[0, 1.8, -2]} m={m.wall} />
      <B s={[30, 3.6, 0.2]} p={[0, 1.8, 3]} m={m.wall} />
      <B s={[30, 0.2, 5]} p={[0, 3.6, 0.5]} m={m.ceil} />
      {Array.from({ length: 6 }, (_, i) => <mesh key={i} position={[-12 + i * 5, 3.48, 0.5]} rotation={[Math.PI / 2, 0, 0]} material={m.light}><planeGeometry args={[1.6, 0.3]} /></mesh>)}
      {Array.from({ length: 34 }, (_, i) => { const x = -14 + i * 0.62; if (door && x > -1.3 && x < 1.3) return null; return <mesh key={i} position={[x, 1.1, -1.75]} material={m.locker} castShadow><boxGeometry args={[0.6, 2.2, 0.5]} /></mesh>; })}
      {door && <>
        <B s={[0.12, 2.5, 0.3]} p={[-0.65, 1.25, -1.85]} m={m.frame} />
        <B s={[0.12, 2.5, 0.3]} p={[0.65, 1.25, -1.85]} m={m.frame} />
        <B s={[1.42, 0.14, 0.3]} p={[0, 2.5, -1.85]} m={m.frame} />
        <mesh position={[0, 2.8, -1.88]} material={m.sign}><planeGeometry args={[0.6, 0.3]} /></mesh>
        <mesh position={[0, 1.2, -1.98]}><planeGeometry args={[1.2, 2.4]} /><meshBasicMaterial color="#1a1f2a" /></mesh>
      </>}
    </group>
  );
};
export const DoorSlab: React.FC<{ p: [number, number, number]; r: [number, number, number] }> = ({ p, r }) => {
  const m = useMemo(() => ({ d: std({ color: "#b98a5a", roughness: 0.6 }), h: std({ color: "#c8ced8", metalness: 0.9, roughness: 0.2 }) }), []);
  return (<group position={p} rotation={r}><RB s={[1.15, 2.35, 0.06]} p={[0, 0, 0]} m={m.d} rad={0.02} />{[0.85, -0.85].map((y) => <mesh key={y} position={[-0.6, y, 0]} material={m.h}><boxGeometry args={[0.06, 0.2, 0.08]} /></mesh>)}</group>);
};

// ---------------- classroom desk with snapping pencil ----------------
export const DeskPencil: React.FC<{ snap: number }> = ({ snap }) => {
  const m = useMemo(() => ({ desk: std({ color: "#c9a06a", roughness: 0.5 }), paper: std({ color: "#fbfbf6" }), yel: std({ color: "#ffc61a", roughness: 0.5 }), wood: std({ color: "#e8c08a" }), lead: std({ color: "#333" }), pink: std({ color: "#f29aa6" }) }), []);
  const sp = Math.max(0, snap);
  const Half: React.FC<{ side: 1 | -1 }> = ({ side }) => (
    <group position={[side * (0.17 + sp * 0.25), 0.08 + sp * 0.12 * (side === 1 ? 1 : 0.6), sp * 0.05 * side]} rotation={[0, sp * 0.4 * side, side * (0.15 + sp * 1.4)]}>
      <mesh position={[side * 0.17, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={m.yel}><cylinderGeometry args={[0.022, 0.022, 0.34, 6]} /></mesh>
      {side === 1 ? <mesh position={[0.37, 0, 0]} rotation={[0, 0, -Math.PI / 2]} material={m.wood}><coneGeometry args={[0.022, 0.07, 6]} /></mesh> : <mesh position={[-0.36, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={m.pink}><cylinderGeometry args={[0.022, 0.022, 0.04, 10]} /></mesh>}
    </group>
  );
  return (
    <group>
      <RB s={[2.4, 0.08, 1.4]} p={[0, -0.04, 0]} m={m.desk} rad={0.02} />
      <mesh position={[-0.2, 0.002, 0.15]} rotation={[-Math.PI / 2, 0, 0.1]} material={m.paper}><planeGeometry args={[0.8, 1.0]} /></mesh>
      <group position={[0, 0, 0]} rotation={[0, 0, 0]}>
        {snap < 0 ? <group position={[0, 0.08, 0]}><mesh rotation={[0, 0, Math.PI / 2]} material={m.yel}><cylinderGeometry args={[0.022, 0.022, 0.68, 6]} /></mesh></group> : <><Half side={1} /><Half side={-1} /></>}
        {snap > 0 && Array.from({ length: 10 }, (_, i) => { const a = i * 0.63; return <mesh key={i} position={[Math.cos(a) * snap * 0.4, 0.08 + Math.sin(i) * 0.1 * snap + 0.2 * snap - 0.6 * snap * snap, Math.sin(a) * snap * 0.3]} material={m.wood}><boxGeometry args={[0.02, 0.008, 0.01]} /></mesh>; })}
      </group>
    </group>
  );
};

// ---------------- cafeteria ----------------
export const Cafeteria: React.FC<{ f: number; juice?: number; extras?: boolean }> = ({ f, juice = -1, extras = true }) => {
  const m = useMemo(() => ({
    floor: std({ map: mk(512, 512, tiles("#d9e3e8", "#c3ced6"), [12, 12]), roughness: 0.3 }), wall: std({ color: "#e8efe4", roughness: 0.9 }), stripe: std({ color: "#2a9d8f" }),
    table: std({ color: "#e9ecef", roughness: 0.4 }), leg: std({ color: "#8d99ae", metalness: 0.6, roughness: 0.3 }), ceil: std({ color: "#f6f6f6" }), light: new THREE.MeshBasicMaterial({ color: "#ffffff" }),
    tray: std({ color: "#e76f51", roughness: 0.4 }), juiceM: std({ color: "#ff9f1c", roughness: 0.2 }), carton: std({ color: "#ffffff" }),
    win: new THREE.MeshBasicMaterial({ color: "#d8ecff" }),
  }), []);
  const r = rng(3);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[30, 30]} /></mesh>
      <B s={[30, 3.4, 0.2]} p={[0, 1.7, -4]} m={m.wall} />
      <B s={[30, 0.25, 0.22]} p={[0, 1.1, -3.9]} m={m.stripe} />
      {[-8, -3, 2, 7].map((x) => <mesh key={x} position={[x, 2.2, -3.88]} material={m.win}><planeGeometry args={[3, 1.2]} /></mesh>)}
      <B s={[0.2, 3.4, 14]} p={[-9, 1.7, 2]} m={m.wall} />
      <B s={[30, 0.2, 14]} p={[0, 3.3, 2]} m={m.ceil} />
      {[-6, -2, 2, 6].map((x) => [ -1, 2.5].map((z) => <mesh key={x + "_" + z} position={[x, 3.18, z]} rotation={[Math.PI / 2, 0, 0]} material={m.light}><planeGeometry args={[1.6, 0.3]} /></mesh>))}
      {[[0, 0], [-4.5, 0], [4.5, 0], [0, -2.6], [-4.5, -2.6], [4.5, -2.6]].map(([x, z], i) => (
        <group key={i} position={[x, 0, z]}>
          <RB s={[3.2, 0.06, 1.0]} p={[0, 0.76, 0]} m={m.table} rad={0.02} />
          {[[-1.4, -0.4], [1.4, -0.4], [-1.4, 0.4], [1.4, 0.4]].map(([a, b], k) => <B key={k} s={[0.05, 0.74, 0.05]} p={[a, 0.37, b]} m={m.leg} />)}
          {[-0.75, 0.75].map((bz) => <RB key={bz} s={[3.0, 0.05, 0.32]} p={[0, 0.45, bz]} m={m.table} rad={0.02} />)}
        </group>
      ))}
      {extras && EXTRAS.map((lk, i) => {
        const pos: [number, number, number][] = [[-5.2, 0, -1.85], [-3.8, 0, -1.85], [4.0, 0, -3.35], [5.2, 0, -1.85], [-4.8, 0, -3.35], [3.6, 0, -1.85]];
        const p = pos[i]; const facing = p[2] < -2.6 ? 0 : Math.PI;
        return <Char3 key={i} pose={{ y: -0.62 * 0.0, lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, lSh: [-0.9, 0, 0.1], rSh: [-1.0 + Math.sin(f * 0.1 + i) * 0.1, 0, -0.1], lEl: 1.2, rEl: 1.3, headY: Math.sin(f * 0.03 + i * 2) * 0.3, mouth: Math.sin(f * 0.4 + i * 3) > 0.6 ? 1.6 : 0 }} look={lk} position={[p[0], -0.18, p[2]]} rotationY={facing} scale={0.72} t={f} />;
      })}
      {juice >= 0 && <group position={[0.4, 0.79, 0.15]}>
        <mesh position={[0, 0.12, 0]} material={m.carton} rotation={[0, 0, juice > 0 ? -0.6 : 0]}><boxGeometry args={[0.12, 0.24, 0.12]} /></mesh>
        {juice > 0 && <mesh position={[0.05, 0.12 + (2.4 * Math.min(1, juice)) / 2, 0]} material={m.juiceM}><cylinderGeometry args={[0.025, 0.035, 2.4 * Math.min(1, juice), 10]} /></mesh>}
        {juice > 1 && <mesh position={[0.05, 2.49, 0]} rotation={[Math.PI / 2, 0, 0]} material={m.juiceM} scale={Math.min(1, (juice - 1) * 3)}><circleGeometry args={[0.45, 24]} /></mesh>}
        {juice > 1.1 && Array.from({ length: 8 }, (_, i) => { const d = (juice - 1.1) * 1.5; const y = 2.45 - (d * 3) ** 2 * 0.3 - (i % 3) * 0.2; return y > 0 ? <mesh key={i} position={[0.05 + Math.cos(i) * 0.3, y, Math.sin(i * 2) * 0.3]} material={m.juiceM}><sphereGeometry args={[0.025, 8, 6]} /></mesh> : null; })}
      </group>}
    </group>
  );
};
export const Tray: React.FC<{ p: [number, number, number]; r: [number, number, number]; spill: number }> = ({ p, r, spill }) => {
  const m = useMemo(() => ({ tray: std({ color: "#e76f51", roughness: 0.4 }), peas: std({ color: "#6ab04c" }), apple: std({ color: "#d62828" }), bread: std({ color: "#e9c46a" }), milk: std({ color: "#ffffff" }) }), []);
  const items: [THREE.Material, [number, number, number], number][] = [[m.apple, [0.15, 0.06, 0.05], 0.06], [m.bread, [-0.12, 0.05, -0.04], 0.07], [m.milk, [0.0, 0.07, 0.12], 0.05]];
  return (
    <group>
      <group position={p} rotation={r}><RB s={[0.6, 0.03, 0.42]} p={[0, 0, 0]} m={m.tray} rad={0.012} /></group>
      {items.map(([mat, o, s], i) => <mesh key={i} position={[p[0] + o[0] * (1 + spill * 6) + spill * (i - 1) * 0.6, p[1] + o[1] + spill * (1.2 - i * 0.3) - spill * spill * 2.4, p[2] + o[2] + spill * 0.4]} rotation={[spill * 5 * (i + 1), spill * 3, 0]} material={mat} castShadow><sphereGeometry args={[s, 14, 10]} /></mesh>)}
      {Array.from({ length: 14 }, (_, i) => <mesh key={"p" + i} position={[p[0] - 0.15 + (i % 4) * 0.03 + spill * Math.cos(i) * 1.2, p[1] + 0.04 + spill * (0.8 + Math.sin(i * 3) * 0.4) - spill * spill * 2.2, p[2] + 0.08 + Math.floor(i / 4) * 0.03 + spill * Math.sin(i) * 0.8]} material={m.peas}><sphereGeometry args={[0.015, 8, 6]} /></mesh>)}
    </group>
  );
};

// ---------------- bus stop / track / day house ----------------
export const BusStop: React.FC<{ bus?: boolean }> = ({ bus = true }) => {
  const m = useMemo(() => ({ walk: std({ color: "#bfbab0", roughness: 0.9 }), road: std({ color: "#3a3a40", roughness: 0.9 }), line: new THREE.MeshBasicMaterial({ color: "#f4f4f4" }), grass: std({ color: "#6aa84f" }), pole: std({ color: "#8d99ae", metalness: 0.6 }), sign: new THREE.MeshBasicMaterial({ map: mk(256, 256, (x) => { x.fillStyle = "#1d3557"; x.beginPath(); x.arc(128, 128, 120, 0, 7); x.fill(); x.fillStyle = "#fff"; x.font = "bold 80px sans-serif"; x.textAlign = "center"; x.fillText("BUS", 128, 156); }) }), bench: std({ color: "#7a4f33" }), bus: std({ color: "#ffc61a", roughness: 0.4 }), glass: std({ color: "#2b3a4a", metalness: 0.5, roughness: 0.1 }), tire: std({ color: "#111" }), house: std({ color: "#c9b48f" }), tree: std({ color: "#3f7f3a" }), trunk: std({ color: "#6b4423" }) }), []);
  return (
    <group>
      <color attach="background" args={["#9fd0ff"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, -6]} receiveShadow material={m.grass}><planeGeometry args={[80, 20]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.0, 0]} receiveShadow material={m.walk}><planeGeometry args={[80, 3]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 3.5]} receiveShadow material={m.road}><planeGeometry args={[80, 4]} /></mesh>
      {Array.from({ length: 20 }, (_, i) => <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[-38 + i * 4, 0.0, 3.5]} material={m.line}><planeGeometry args={[1.8, 0.12]} /></mesh>)}
      <mesh position={[-2.5, 1.3, -0.9]} material={m.pole}><cylinderGeometry args={[0.04, 0.04, 2.6, 10]} /></mesh>
      <mesh position={[-2.5, 2.6, -0.88]} material={m.sign}><circleGeometry args={[0.3, 24]} /></mesh>
      <RB s={[1.8, 0.08, 0.45]} p={[0.5, 0.45, -1.0]} m={m.bench} rad={0.02} />
      <RB s={[1.8, 0.4, 0.06]} p={[0.5, 0.75, -1.22]} m={m.bench} rad={0.02} />
      {[-3, 4, 9, -8].map((x, i) => <group key={i} position={[x, 0, -7 - (i % 2) * 3]}><B s={[3, 2.4, 2.4]} p={[0, 1.2, 0]} m={m.house} /><mesh position={[1.8, 1.6, 2]} material={m.tree}><sphereGeometry args={[1.1, 14, 10]} /></mesh><mesh position={[1.8, 0.5, 2]} material={m.trunk}><cylinderGeometry args={[0.12, 0.15, 1, 8]} /></mesh></group>)}
      {bus && <group position={[3.5, 0, 3.4]}>
        <RB s={[7, 2.4, 2.3]} p={[0, 1.55, 0]} m={m.bus} rad={0.15} />
        {Array.from({ length: 6 }, (_, i) => <mesh key={i} position={[-2.7 + i * 1.0, 2.0, -1.16]} material={m.glass}><planeGeometry args={[0.8, 0.7]} /></mesh>)}
        <mesh position={[-3.0, 1.3, -1.16]} material={m.glass}><planeGeometry args={[0.8, 1.6]} /></mesh>
        {[-2.3, 2.3].map((x) => <mesh key={x} position={[x, 0.42, -1.1]} rotation={[Math.PI / 2, 0, 0]} material={m.tire}><cylinderGeometry args={[0.42, 0.42, 0.3, 18]} /></mesh>)}
      </group>}
    </group>
  );
};

export const Track: React.FC = () => {
  const m = useMemo(() => ({ track: std({ map: mk(512, 512, (x) => { x.fillStyle = "#b8452f"; x.fillRect(0, 0, 512, 512); x.fillStyle = "#f4f4f4"; for (let i = 0; i <= 8; i++) x.fillRect(0, i * 64 - 2, 512, 4); }, [6, 1]) }), grass: std({ color: "#5aa04a" }), stand: std({ color: "#8d99ae" }), seat: std({ color: "#1d3557" }) }), []);
  return (
    <group>
      <color attach="background" args={["#a8d4ff"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow material={m.grass}><planeGeometry args={[120, 80]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow material={m.track}><planeGeometry args={[100, 6]} /></mesh>
      {Array.from({ length: 5 }, (_, r) => <B key={r} s={[60, 0.4 * (r + 1), 0.9]} p={[0, 0.2 * (r + 1), -6 - r * 0.9]} m={r % 2 ? m.stand : m.seat} />)}
    </group>
  );
};

// ---------------- sketchbook with a sloth drawing ----------------
export const slothDrawing = () => mk(1024, 1024, (x) => {
  x.fillStyle = "#fbfaf4"; x.fillRect(0, 0, 1024, 1024);
  x.strokeStyle = "#1b1830"; x.lineCap = "round"; x.lineJoin = "round";
  // branch
  x.lineWidth = 22; x.beginPath(); x.moveTo(60, 190); x.bezierCurveTo(330, 150, 640, 220, 980, 170); x.stroke();
  x.lineWidth = 10; x.beginPath(); x.moveTo(760, 200); x.quadraticCurveTo(820, 120, 900, 110); x.stroke();
  x.fillStyle = "#6aa84f"; [[860, 100], [905, 95], [830, 125]].forEach(([a, b]) => { x.beginPath(); x.ellipse(a, b, 34, 16, -0.4, 0, 7); x.fill(); x.stroke(); });
  // cape (behind)
  x.fillStyle = "#c8323c"; x.lineWidth = 9; x.beginPath(); x.moveTo(420, 430); x.bezierCurveTo(300, 600, 280, 780, 230, 900); x.lineTo(470, 840); x.lineTo(560, 900); x.bezierCurveTo(600, 760, 640, 600, 600, 440); x.closePath(); x.fill(); x.stroke();
  // one arm up holding branch
  x.fillStyle = "#b08a6a"; x.lineWidth = 10; x.beginPath(); x.moveTo(470, 420); x.bezierCurveTo(470, 330, 490, 260, 500, 200); x.lineTo(545, 200); x.bezierCurveTo(545, 280, 540, 350, 540, 430); x.closePath(); x.fill(); x.stroke();
  x.lineWidth = 7; [0, 1, 2].forEach((i) => { x.beginPath(); x.moveTo(505 + i * 14, 205); x.quadraticCurveTo(512 + i * 14, 170, 525 + i * 14, 168); x.stroke(); });
  // body
  x.fillStyle = "#b08a6a"; x.lineWidth = 10; x.beginPath(); x.ellipse(505, 600, 120, 190, 0.05, 0, 7); x.fill(); x.stroke();
  x.fillStyle = "#d9c2a6"; x.beginPath(); x.ellipse(510, 640, 70, 120, 0.05, 0, 7); x.fill();
  // dangling arm and legs
  x.fillStyle = "#b08a6a"; x.beginPath(); x.ellipse(400, 560, 32, 95, 0.35, 0, 7); x.fill(); x.stroke();
  [[450, 800, 0.2], [565, 800, -0.2]].forEach(([a, b, r]) => { x.beginPath(); x.ellipse(a, b, 34, 80, r, 0, 7); x.fill(); x.stroke(); });
  // head
  x.fillStyle = "#b08a6a"; x.beginPath(); x.arc(500, 405, 98, 0, 7); x.fill(); x.stroke();
  x.fillStyle = "#f1e3cf"; x.beginPath(); x.ellipse(500, 420, 76, 58, 0, 0, 7); x.fill();
  x.fillStyle = "#5a4030"; [[465, 410], [535, 410]].forEach(([a, b]) => { x.beginPath(); x.ellipse(a, b, 26, 15, a < 500 ? -0.4 : 0.4, 0, 7); x.fill(); });
  x.fillStyle = "#1b1830"; [[468, 410], [532, 410]].forEach(([a, b]) => { x.beginPath(); x.arc(a, b, 7, 0, 7); x.fill(); });
  x.beginPath(); x.ellipse(500, 438, 10, 7, 0, 0, 7); x.fill();
  x.lineWidth = 6; x.beginPath(); x.arc(500, 448, 22, 0.2, Math.PI - 0.2); x.stroke();
  // little headband like the hero
  x.strokeStyle = "#c8323c"; x.lineWidth = 16; x.beginPath(); x.arc(500, 405, 92, Math.PI * 1.12, Math.PI * 1.88); x.stroke();
  // sketchy hatching + signature
  x.strokeStyle = "rgba(27,24,48,0.35)"; x.lineWidth = 3; for (let i = 0; i < 14; i++) { x.beginPath(); x.moveTo(600 + i * 8, 520 + i * 4); x.lineTo(625 + i * 8, 500 + i * 4); x.stroke(); }
  x.fillStyle = "#1b1830"; x.font = "italic 44px 'Comic Sans MS', cursive"; x.fillText("— M.", 820, 960);
});

export const Sketchbook: React.FC<{ reveal: number; pen?: boolean }> = ({ reveal, pen = true }) => {
  const m = useMemo(() => ({ desk: std({ color: "#7a5236", roughness: 0.6 }), page: std({ color: "#ece6d6", roughness: 0.9 }), draw: new THREE.MeshStandardMaterial({ map: slothDrawing(), roughness: 0.9 }), cover: std({ color: "#1b1830" }), penM: std({ color: "#15121c", roughness: 0.3 }), ink: std({ color: "#2a2a3a" }) }), []);
  const W = 1.0, x0 = 0.55 - W / 2;
  return (
    <group>
      <B s={[4, 0.08, 3]} p={[0, -0.04, 0]} m={m.desk} />
      <B s={[2.3, 0.04, 1.5]} p={[0, 0.02, 0]} m={m.cover} />
      <mesh position={[-0.56, 0.045, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.page}><planeGeometry args={[1.08, 1.4]} /></mesh>
      <mesh position={[0.56, 0.045, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.draw}><planeGeometry args={[1.08, 1.4]} /></mesh>
      {reveal < 1 && <mesh position={[x0 + W * reveal + (W * (1 - reveal)) / 2 + 0.04, 0.047, 0]} rotation={[-Math.PI / 2, 0, 0]} material={m.page}><planeGeometry args={[W * (1 - reveal) + 0.01, 1.41]} /></mesh>}
      {pen && reveal < 1 && <group position={[x0 + W * reveal + 0.04, 0.2, 0.3 - Math.sin(reveal * 40) * 0.25]} rotation={[0.4, 0, -0.5]}><mesh material={m.penM}><cylinderGeometry args={[0.018, 0.018, 0.35, 10]} /></mesh></group>}
      {[[-1.4, 0.6], [1.5, -0.8], [-1.6, -0.9]].map(([a, b], i) => <mesh key={i} position={[a, 0.002, b]} rotation={[-Math.PI / 2, 0, 0]} material={m.ink}><circleGeometry args={[0.05 + i * 0.02, 16]} /></mesh>)}
    </group>
  );
};

// Mira's night desk
export const MiraDesk: React.FC<{ f: number; mira: Look3 }> = ({ f, mira }) => {
  const m = useMemo(() => ({ wall: std({ color: "#2a2440", roughness: 0.9 }), floor: std({ color: "#3a2a22" }), desk: std({ color: "#5a3c28" }), paper: std({ color: "#fbfaf4" }), shade: new THREE.MeshStandardMaterial({ color: "#ffe2a8", emissive: "#ffb347", emissiveIntensity: 1.5 }), clock: new THREE.MeshBasicMaterial({ map: mk(256, 96, (x) => { x.fillStyle = "#0a0a10"; x.fillRect(0, 0, 256, 96); x.fillStyle = "#ff3b5c"; x.font = "bold 72px monospace"; x.textAlign = "center"; x.fillText("3:47", 128, 74); }) }) }), []);
  return (
    <group>
      <color attach="background" args={["#0a0814"]} />
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[10, 10]} /></mesh>
      <B s={[10, 4, 0.1]} p={[0, 2, -1.2]} m={m.wall} />
      <B s={[1.8, 0.06, 0.9]} p={[0, 0.8, -0.6]} m={m.desk} />
      {Array.from({ length: 7 }, (_, i) => <mesh key={i} position={[-0.6 + (i % 4) * 0.28, 0.835 + i * 0.002, -0.7 + Math.floor(i / 4) * 0.25]} rotation={[-Math.PI / 2, 0, (i - 3) * 0.2]} material={m.paper}><planeGeometry args={[0.3, 0.4]} /></mesh>)}
      <mesh position={[0.7, 1.25, -0.8]} material={m.shade}><coneGeometry args={[0.16, 0.2, 20, 1, true]} /></mesh>
      <pointLight position={[0.65, 1.1, -0.65]} color="#ffbf6e" intensity={4} distance={4} /><pointLight position={[-1.2, 1.4, -0.6]} color="#8f9bff" intensity={0.8} distance={4} />
      <mesh position={[-0.7, 0.92, -0.95]} material={m.clock}><planeGeometry args={[0.36, 0.13]} /></mesh>
      <Char3 pose={{ y: -0.62, lHip: [-1.45, 0, 0.1], rHip: [-1.45, 0, -0.1], lKn: 1.5, rKn: 1.5, bend: 0.3, headX: 0.15, rSh: [-1.0 + Math.sin(f * 0.5) * 0.08, 0, -0.1], rEl: 1.0, lSh: [-0.8, 0, 0.2], lEl: 1.4, blink: 0.35, strain: 0.1 }} look={mira} position={[0, 0.0, 0.25]} rotationY={Math.PI} scale={0.86} t={f} />
    </group>
  );
};
