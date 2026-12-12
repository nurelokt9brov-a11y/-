import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3 } from "./Char3";
import { Pose } from "./Char2";

const mk = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
export const textTex = (txt: string, bg: string, fg: string, w = 1024, h = 256, size = 140) => mk(w, h, (x) => { x.fillStyle = bg; x.fillRect(0, 0, w, h); x.fillStyle = fg; x.font = `bold ${size}px Anton, Impact, sans-serif`; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText(txt, w / 2, h / 2 + 6); });

export const BABY3: Look3 = { skin: "#eceaf4", pants: "#f6f6f8", shirt: "#f6f6f8", shoes: "#eceaf4" };
export const MOM3: Look3 = { skin: "#f1d3bd", pants: "#4a4a6a", shirt: "#c76b8a", sleeves: true, hair: "bob", hairColor: "#4a2e1c", fem: true, shoes: "#3a2a2a" };
export const DAD3: Look3 = { skin: "#f0d6c0", pants: "#2f3442", shirt: "#5f7fa8", sleeves: true, hair: "spiky", hairColor: "#3b2416", shoes: "#222" };

// A character lying on its back; feet at `feet`, head toward -x.
export const Lying: React.FC<{ look: Look3; pose: Pose; scale: number; feet: [number, number, number]; f: number }> = ({ look, pose, scale, feet, f }) => (
  <group position={feet} rotation={[0, 0, Math.PI / 2]}>
    <Char3 pose={pose} look={look} t={f} rotationY={Math.PI / 2} scale={scale} />
  </group>
);

// ---------------- hospital ----------------
export const Hospital: React.FC<{ f: number; doctorTalk: number; showPeople: boolean }> = ({ f, doctorTalk, showPeople }) => {
  const m = useMemo(() => ({
    floor: std({ color: "#d5dde2", roughness: 0.4 }), wall: std({ color: "#bfe0dc", roughness: 0.9 }), white: std({ color: "#f4f6f8", roughness: 0.5 }),
    glass: new THREE.MeshPhysicalMaterial({ color: "#e6f6ff", transparent: true, opacity: 0.22, roughness: 0.05, clearcoat: 1, depthWrite: false, side: THREE.DoubleSide }),
    mat: std({ color: "#9fd4f0", roughness: 0.8 }), pole: std({ color: "#b8bec8", metalness: 0.7, roughness: 0.3 }),
    screen: new THREE.MeshBasicMaterial({ map: mk(256, 160, (x) => { x.fillStyle = "#061a12"; x.fillRect(0, 0, 256, 160); x.strokeStyle = "#3dff8a"; x.lineWidth = 4; x.beginPath(); for (let i = 0; i <= 256; i += 4) { const k = i % 64; const y = k > 26 && k < 30 ? 30 : k >= 30 && k < 34 ? 130 : 80; i === 0 ? x.moveTo(i, y) : x.lineTo(i, y); } x.stroke(); x.fillStyle = "#3dff8a"; x.font = "bold 30px monospace"; x.fillText("HR 162", 150, 150); }) }),
    win: new THREE.MeshBasicMaterial({ color: "#eaf6ff" }),
  }), []);
  const talk = Math.sin(f * 0.9) > 0 ? 1.6 : 0;
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[14, 12]} /></mesh>
      <B s={[14, 4, 0.1]} p={[0, 2, -3]} m={m.wall} />
      <B s={[0.1, 4, 12]} p={[-4, 2, 0]} m={m.wall} />
      <mesh position={[1.8, 2.2, -2.94]} material={m.win}><planeGeometry args={[2.2, 1.4]} /></mesh>
      <group>
        <RB s={[1.1, 0.75, 0.6]} p={[0, 0.375, 0]} m={m.white} />
        <RB s={[0.95, 0.08, 0.5]} p={[0, 0.8, 0]} m={m.mat} rad={0.03} />
        <mesh position={[0, 1.08, 0]} material={m.glass}><boxGeometry args={[1.08, 0.5, 0.62]} /></mesh>
        <Lying look={BABY3} pose={{ blink: Math.sin(f * 0.05) > 0.6 ? 0 : 0.95, lSh: [0, 0, 0.5], rSh: [0, 0, -0.5], lEl: 1.2, rEl: 1.2, lHip: [-0.5, 0, 0.2], rHip: [-0.5, 0, -0.2], lKn: 1, rKn: 1 }} scale={0.24} feet={[0.32, 0.92, 0]} f={f} />
      </group>
      <mesh position={[0.95, 0.85, -0.35]} material={m.pole}><cylinderGeometry args={[0.025, 0.025, 1.7, 10]} /></mesh>
      <mesh position={[0.95, 1.7, -0.3]} material={m.white}><boxGeometry args={[0.46, 0.32, 0.06]} /></mesh>
      <mesh position={[0.95, 1.7, -0.266]} material={m.screen}><planeGeometry args={[0.4, 0.26]} /></mesh>
      {showPeople && <>
        <Char3 pose={{ rSh: [-0.9 + Math.sin(f * 0.2) * 0.2 * doctorTalk, 0, -0.25], rEl: 0.9, mouth: doctorTalk ? talk : 0 }} look={{ skin: "#c99a74", pants: "#3a4a6a", shirt: "#f4f6fa", sleeves: true, hair: "buzz", hairColor: "#222", glasses: true, shoes: "#222" }} position={[-1.0, 0, 0.5]} rotationY={0.7} />
        <Char3 pose={{ lSh: [-1.6, 0, 0.3], rSh: [-1.6, 0, -0.3], lEl: 2.2, rEl: 2.2, strain: 0.6, headX: 0.2 }} look={MOM3} position={[1.5, 0, 0.8]} rotationY={-0.9} scale={0.92} />
        <Char3 pose={{ lSh: [0, 0, 0.1], rSh: [-0.5, 0, -0.6], rEl: 0.6, strain: 0.4, headX: 0.15 }} look={DAD3} position={[2.1, 0, 0.3]} rotationY={-1.0} />
      </>}
    </group>
  );
};

// ---------------- bone ----------------
export const boneGeo = (() => {
  const pr: [number, number][] = [[0, -1.2], [0.1, -1.18], [0.17, -1.1], [0.2, -1.0], [0.15, -0.86], [0.08, -0.7], [0.065, -0.4], [0.06, 0], [0.065, 0.4], [0.08, 0.7], [0.15, 0.86], [0.2, 1.0], [0.17, 1.1], [0.1, 1.18], [0, 1.2]];
  return new THREE.LatheGeometry(pr.map(([r, y]) => new THREE.Vector2(r, y)), 32);
})();
const INK = new THREE.MeshBasicMaterial({ color: "#15121c", side: THREE.BackSide });

export const XRay: React.FC<{ u: number }> = ({ u }) => {
  const m = useMemo(() => ({
    box: new THREE.MeshStandardMaterial({ color: "#1b3550", emissive: "#2a5a8a", emissiveIntensity: 0.6 }),
    bone: new THREE.MeshStandardMaterial({ color: "#ffffff", emissive: "#e8f4ff", emissiveIntensity: 1.1, roughness: 0.6 }),
    yel: std({ color: "#ffc61a", roughness: 0.5 }), wood: std({ color: "#e8c08a" }), lead: std({ color: "#333" }), pink: std({ color: "#f29aa6" }),
  }), []);
  return (
    <group>
      <mesh position={[0, 0, -0.05]} material={m.box}><planeGeometry args={[3.2, 1.8]} /></mesh>
      <mesh geometry={boneGeo} material={m.bone} rotation={[0, 0, Math.PI / 2]} position={[0, 0.02, 0.05]} scale={[0.55, 0.55, 0.55]} />
      <group position={[-0.05 + (1 - u) * 0.8, -0.32, 0.06]} rotation={[0, 0, Math.PI / 2]}>
        <mesh material={m.yel}><cylinderGeometry args={[0.035, 0.035, 1.2, 6]} /></mesh>
        <mesh position={[0, -0.65, 0]} rotation={[Math.PI, 0, 0]} material={m.wood}><coneGeometry args={[0.035, 0.1, 6]} /></mesh>
        <mesh position={[0, -0.69, 0]} rotation={[Math.PI, 0, 0]} material={m.lead}><coneGeometry args={[0.012, 0.03, 6]} /></mesh>
        <mesh position={[0, 0.63, 0]} material={m.pink}><cylinderGeometry args={[0.035, 0.035, 0.07, 12]} /></mesh>
      </group>
    </group>
  );
};

export const BoneLab: React.FC<{ thick: number; weightY: number; glow: number }> = ({ thick, weightY, glow }) => {
  const m = useMemo(() => ({
    bone: new THREE.MeshToonMaterial({ color: "#f3ead8" }), glowM: new THREE.MeshStandardMaterial({ color: "#f3ead8", emissive: "#ffcf7a", emissiveIntensity: 0 }),
    plinth: std({ color: "#2a2f3c", roughness: 0.6 }), weight: std({ color: "#3a3e48", metalness: 0.7, roughness: 0.35 }),
    label: new THREE.MeshBasicMaterial({ map: textTex("WEIGHT", "#3a3e48", "#ffd23f", 512, 256, 120) }),
  }), []);
  m.glowM.emissiveIntensity = glow * 0.8;
  return (
    <group>
      <RB s={[1.4, 0.5, 1.4]} p={[0, 0.25, 0]} m={m.plinth} />
      <group position={[0, 1.7, 0]} scale={[thick, 1, thick]}>
        <mesh geometry={boneGeo} material={glow > 0.01 ? m.glowM : m.bone} castShadow />
        <mesh geometry={boneGeo} material={INK} scale={[1.06, 1.01, 1.06]} />
      </group>
      <group position={[0, weightY, 0]}>
        <RB s={[1.1, 0.55, 1.1]} p={[0, 0.275, 0]} m={m.weight} />
        <mesh position={[0, 0.275, 0.556]} material={m.label}><planeGeometry args={[0.9, 0.45]} /></mesh>
      </group>
    </group>
  );
};

// ---------------- gravity machine ----------------
export const Machine: React.FC<{ spin: number; red: number; arm?: boolean; off?: number }> = ({ spin, red, arm = true, off = 0 }) => {
  const m = useMemo(() => ({
    metal: std({ color: "#5d6474", metalness: 0.8, roughness: 0.3 }), dark: std({ color: "#272b35", metalness: 0.6, roughness: 0.4 }),
    coil: new THREE.MeshStandardMaterial({ color: "#7fe3ff", emissive: "#34c6ff", emissiveIntensity: 2 }), pod: std({ color: "#e9edf2", metalness: 0.3, roughness: 0.3 }),
  }), []);
  m.coil.emissive.set(red > 0.5 ? "#ff2a3a" : "#34c6ff"); m.coil.color.set(red > 0.5 ? "#ff8080" : "#7fe3ff"); m.coil.emissiveIntensity = (red > 0.5 ? 1.4 : 2) * (1 - off);
  return (
    <group>
      <mesh position={[0, 0.18, 0]} material={m.dark} castShadow receiveShadow><cylinderGeometry args={[1.15, 1.25, 0.36, 40]} /></mesh>
      <mesh position={[0, 1.4, 0]} material={m.metal} castShadow><cylinderGeometry args={[0.32, 0.38, 2.4, 28]} /></mesh>
      {[0.7, 1.05, 1.75, 2.1].map((y) => <mesh key={y} position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} material={m.coil}><torusGeometry args={[0.42, 0.06, 12, 40]} /></mesh>)}
      <mesh position={[0, 2.7, 0]} material={m.dark}><sphereGeometry args={[0.36, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2]} /></mesh>
      {arm && <group position={[0, 1.4, 0]} rotation={[0, spin, 0]}>
        <mesh material={m.metal} castShadow><boxGeometry args={[3.6, 0.16, 0.26]} /></mesh>
        {[-1, 1].map((sd) => <mesh key={sd} position={[1.85 * sd, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={m.pod} castShadow><capsuleGeometry args={[0.28, 0.5, 8, 16]} /></mesh>)}
      </group>}
      <pointLight position={[0, 1.4, 0.9]} color={red > 0.5 ? "#ff2a3a" : "#34c6ff"} intensity={6 * (1 - off)} distance={7} />
    </group>
  );
};

export const Lab: React.FC<{ spin: number; red: number; f: number }> = ({ spin, red, f }) => {
  const m = useMemo(() => ({ floor: std({ color: "#1c2029", roughness: 0.5, metalness: 0.2 }), wall: std({ color: "#232838", roughness: 0.9 }), sign: new THREE.MeshBasicMaterial({ map: textTex("ORBITAL GRAVITY LAB", "#10141f", "#7fe3ff", 2048, 256, 150) }) }), []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[24, 24]} /></mesh>
      <gridHelper args={[24, 24, "#2f3a55", "#283048"]} position={[0, 0.005, 0]} />
      <B s={[24, 8, 0.2]} p={[0, 4, -6]} m={m.wall} />
      <mesh position={[0, 5.2, -5.88]} material={m.sign}><planeGeometry args={[8, 1]} /></mesh>
      <Machine spin={spin} red={red} />
      <Char3 pose={{ headX: -0.2, lookY: 0.4, rSh: [-0.6, 0, -0.2], rEl: 1.2 }} look={{ skin: "#f0dccb", pants: "#6f7480", shirt: "#f4f6fa", sleeves: true, hair: "grandpa", hairColor: "#d8d8d8", glasses: true, mustache: "#d8d8d8", browColor: "#d8d8d8", shoes: "#5a3a2a" }} position={[-2.4, 0, 1.2]} rotationY={0.9} scale={0.94} t={f} />
    </group>
  );
};

// ---------------- night exterior ----------------
export const HouseNight: React.FC<{ cartX: number; f: number; sink?: number; squash?: number; purple?: number }> = ({ cartX, f, sink = 0, squash = 0, purple = 0 }) => {
  const m = useMemo(() => {
    const roof = new THREE.Shape(); roof.moveTo(-2.3, 0); roof.lineTo(2.3, 0); roof.lineTo(0, 1.5); roof.lineTo(-2.3, 0);
    return {
      ground: std({ color: "#1f2e26", roughness: 1 }), road: std({ color: "#2a2a30", roughness: 0.9 }), wall: std({ color: "#b9a582", roughness: 0.9 }), roofM: std({ color: "#6b2a2a", roughness: 0.8 }),
      roofG: new THREE.ExtrudeGeometry(roof, { depth: 3.4, bevelEnabled: false }), lit: new THREE.MeshBasicMaterial({ color: "#ffd98a" }), door: new THREE.MeshBasicMaterial({ color: "#ffcf70" }),
      moon: new THREE.MeshBasicMaterial({ color: "#fff6d8" }), cart: std({ color: "#4a3a2a" }),
      stars: (() => { const r = rng(9); const g = new THREE.BufferGeometry(); const a: number[] = []; for (let i = 0; i < 700; i++) { const th = r() * 6.28, ph = r() * 1.3; a.push(Math.cos(th) * Math.sin(ph) * 60, Math.cos(ph) * 60 * 0.8 + 5, Math.sin(th) * Math.sin(ph) * 60 - 20); } g.setAttribute("position", new THREE.Float32BufferAttribute(a, 3)); return g; })(),
    };
  }, []);
  return (
    <group>
      <color attach="background" args={["#0a1024"]} />
      <points geometry={m.stars}><pointsMaterial color="#ffffff" size={0.18} /></points>
      <mesh position={[9, 9, -25]} material={m.moon}><sphereGeometry args={[1.6, 24, 16]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.ground}><planeGeometry args={[60, 60]} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 3.2]} receiveShadow material={m.road}><planeGeometry args={[60, 2.4]} /></mesh>
      <group position={[-1.2, -sink, -1.2]} scale={[1 + squash * 0.06, 1 - squash * 0.12, 1 + squash * 0.06]} rotation={[0, 0, squash * 0.04]}>
        {purple > 0 && <pointLight position={[0, 0.3, 2.2]} color="#a03cff" intensity={purple * 8} distance={8} />}
        <B s={[4.4, 2.6, 3.4]} p={[0, 1.3, 0]} m={m.wall} />
        <mesh geometry={m.roofG} material={m.roofM} position={[0, 2.6, -1.7]} castShadow />
        <mesh position={[1.2, 1.0, 1.71]} material={m.door}><planeGeometry args={[0.9, 2.0]} /></mesh>
        <mesh position={[-1.0, 1.6, 1.71]} material={m.lit}><planeGeometry args={[0.9, 0.8]} /></mesh>
        <pointLight position={[1.2, 1.2, 2.4]} color="#ffbf6e" intensity={6} distance={6} />
      </group>
      <group position={[cartX, 0, 1.1]}>
        <B s={[1.4, 0.12, 1.0]} p={[0, 0.25, 0]} m={m.cart} />
        {[[-0.55, -0.4], [0.55, -0.4], [-0.55, 0.4], [0.55, 0.4]].map(([x, z], i) => <mesh key={i} position={[x, 0.12, z]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[0.12, 0.12, 0.06, 14]} /><meshStandardMaterial color="#111" /></mesh>)}
        <group position={[0, 0.31, 0]} scale={0.42}><Machine spin={0} red={0} arm={false} /></group>
        <Char3 pose={{ bend: 0.45, lSh: [-1.2, 0, 0.15], rSh: [-1.2, 0, -0.15], lEl: 0.3, rEl: 0.3, strain: 0.8, mouth: 1, lHip: [-0.4 * Math.sin(f * 0.25), 0, 0.03], rHip: [0.4 * Math.sin(f * 0.25), 0, -0.03], lKn: 0.3, rKn: 0.3 }} look={{ skin: "#f0dccb", pants: "#6f7480", shirt: "#8a5a3a", sleeves: true, hair: "grandpa", hairColor: "#f4f4f4", glasses: true, mustache: "#f4f4f4", browColor: "#f4f4f4", shoes: "#5a3a2a" }} position={[1.4, 0, 0]} rotationY={-Math.PI / 2} scale={0.8} t={f} />
      </group>
    </group>
  );
};

// ---------------- cutaway: bedroom over basement ----------------
export const Cutaway: React.FC<{ bolts: number; f: number; kid: Look3 }> = ({ bolts, f, kid }) => {
  const m = useMemo(() => ({
    wood: std({ color: "#8a5a3a", roughness: 0.6 }), wall: std({ color: "#3d3a66", roughness: 0.9 }), conc: std({ color: "#5b5e66", roughness: 1 }), conc2: std({ color: "#4a4d55", roughness: 1 }),
    bed: std({ color: "#7a4f33" }), sheet: std({ color: "#eef0ff", roughness: 0.95 }), blanket: std({ color: "#4f5bd5", roughness: 0.95 }), bolt: std({ color: "#c9ced8", metalness: 0.9, roughness: 0.2 }),
  }), []);
  return (
    <group>
      <color attach="background" args={["#0d0b16"]} />
      <B s={[7, 0.28, 3]} p={[0, -0.14, 0]} m={m.wood} />
      <B s={[7, 3.2, 0.1]} p={[0, 1.6, -1.5]} m={m.wall} />
      <B s={[7, 3.0, 0.1]} p={[0, -1.8, -1.5]} m={m.conc} />
      <B s={[7, 0.2, 3]} p={[0, -3.3, 0]} m={m.conc2} />
      {[-3.4, 3.4].map((x) => <B key={x} s={[0.2, 3.3, 3]} p={[x, -1.65, 0]} m={m.conc2} />)}
      <group position={[-0.6, 0, -0.4]}>
        <RB s={[2.3, 0.32, 1.3]} p={[0, 0.25, 0]} m={m.bed} />
        <RB s={[2.15, 0.2, 1.2]} p={[0, 0.47, 0]} m={m.sheet} rad={0.08} />
        <Lying look={kid} pose={{ blink: 0.95, strain: 0.2 }} scale={0.6} feet={[1.0, 0.72, 0]} f={f} />
        <RB s={[1.2, 0.08, 1.26]} p={[0.45, 0.62, 0]} m={m.blanket} rad={0.04} />
      </group>
      <group position={[-0.6, -3.2, -0.4]} scale={0.74}><Machine spin={f * 0.02} red={0} arm={false} /></group>
      {[[-1.3, -0.9], [0.1, -0.9], [-1.3, 0.1], [0.1, 0.1]].map(([x, z], i) => bolts > i ? (
        <mesh key={i} position={[x, -0.75, z]} material={m.bolt}><cylinderGeometry args={[0.05, 0.05, 1.0, 10]} /></mesh>) : null)}
      <B s={[1.8, 0.12, 1.4]} p={[-0.6, -1.15, -0.4]} m={m.bolt} />
      <pointLight position={[-0.6, -1.6, 1.2]} color="#a03cff" intensity={5} distance={6} />
    </group>
  );
};

// ---------------- space ----------------
export const Space: React.FC<{ f: number }> = ({ f }) => {
  const m = useMemo(() => {
    const r = rng(4);
    const earth = mk(1024, 512, (x) => { x.fillStyle = "#1d5fae"; x.fillRect(0, 0, 1024, 512); for (let i = 0; i < 26; i++) { x.fillStyle = i % 3 ? "#3f8f4a" : "#6b9a3f"; x.beginPath(); x.ellipse(r() * 1024, 80 + r() * 350, 40 + r() * 110, 25 + r() * 70, r() * 3, 0, 7); x.fill(); } x.fillStyle = "rgba(255,255,255,0.75)"; for (let i = 0; i < 60; i++) { x.beginPath(); x.ellipse(r() * 1024, r() * 512, 20 + r() * 80, 6 + r() * 14, r() * 0.4, 0, 7); x.fill(); } });
    const g = new THREE.BufferGeometry(); const a: number[] = []; for (let i = 0; i < 1500; i++) { const v = new THREE.Vector3(r() - 0.5, r() - 0.5, r() - 0.5).normalize().multiplyScalar(50); a.push(v.x, v.y, v.z); } g.setAttribute("position", new THREE.Float32BufferAttribute(a, 3));
    return { earth: new THREE.MeshStandardMaterial({ map: earth, roughness: 0.8 }), atmo: new THREE.MeshBasicMaterial({ color: "#6fb6ff", transparent: true, opacity: 0.18, side: THREE.BackSide }), stars: g, white: std({ color: "#eef0f4", metalness: 0.3, roughness: 0.4 }), panel: std({ color: "#1f3f9a", metalness: 0.6, roughness: 0.3 }) };
  }, []);
  const tt = f / 30;
  return (
    <group>
      <color attach="background" args={["#02030a"]} />
      <points geometry={m.stars}><pointsMaterial color="#ffffff" size={0.12} /></points>
      <mesh position={[2, -9.5, -12]} rotation={[0.3, tt * 0.05, 0]} material={m.earth}><sphereGeometry args={[6, 64, 48]} /></mesh>
      <mesh position={[2, -9.5, -12]} material={m.atmo}><sphereGeometry args={[6.35, 48, 32]} /></mesh>
      <group position={[-3.4, 1.8, -5]} rotation={[0.2, 0.5 + tt * 0.02, 0.1]}>
        <mesh rotation={[0, 0, Math.PI / 2]} material={m.white}><cylinderGeometry args={[0.6, 0.6, 3.2, 24]} /></mesh>
        {[-1, 1].map((sd) => <mesh key={sd} position={[0, 0, sd * 1.8]} material={m.panel}><boxGeometry args={[2.4, 0.04, 2.2]} /></mesh>)}
      </group>
      <group position={[0, 1.0 + Math.sin(tt * 0.8) * 0.1, 0]} rotation={[Math.sin(tt * 0.4) * 0.3, tt * 0.25, 0.4 + Math.sin(tt * 0.5) * 0.2]}>
        <Char3 pose={{ lSh: [0.3, 0, 0.7], rSh: [-0.4, 0, -0.9], lEl: 0.5, rEl: 0.7, lHip: [-0.3, 0, 0.2], rHip: [0.2, 0, -0.15], lKn: 0.5, rKn: 0.3, headX: 0.1 }} look={{ skin: "#eceaf4", pants: "#f2f2f4", shirt: "#f2f2f4", sleeves: true, shoes: "#d0d0d8", helmet: "space" }} position={[0, -1.3, 0]} t={f} />
      </group>
    </group>
  );
};

// ---------------- bathroom ----------------
export const Bathroom: React.FC = () => {
  const m = useMemo(() => {
    const tile = mk(512, 512, (x) => { x.fillStyle = "#e9f2f6"; x.fillRect(0, 0, 512, 512); x.strokeStyle = "#b9cfd8"; x.lineWidth = 4; for (let i = 0; i <= 512; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 512); x.stroke(); x.beginPath(); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); } });
    tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(4, 3);
    return { wall: std({ map: tile, roughness: 0.4 }), floor: std({ color: "#c9d3da", roughness: 0.4 }), white: std({ color: "#f6f8fa", roughness: 0.25 }), mirror: new THREE.MeshStandardMaterial({ color: "#dfe8ef", metalness: 1, roughness: 0.08 }), chrome: std({ color: "#d8dde6", metalness: 0.9, roughness: 0.15 }) };
  }, []);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.floor}><planeGeometry args={[8, 8]} /></mesh>
      <B s={[8, 4, 0.1]} p={[0, 2, -1.3]} m={m.wall} />
      <B s={[0.1, 4, 8]} p={[-2.5, 2, 0]} m={m.wall} />
      <mesh position={[0, 0.42, -0.95]} material={m.white}><cylinderGeometry args={[0.13, 0.18, 0.84, 20]} /></mesh>
      <RB s={[0.9, 0.16, 0.6]} p={[0, 0.9, -0.95]} m={m.white} rad={0.06} />
      <mesh position={[0, 1.05, -1.18]} material={m.chrome}><cylinderGeometry args={[0.025, 0.025, 0.22, 10]} /></mesh>
      <mesh position={[0, 1.95, -1.24]} material={m.mirror}><planeGeometry args={[1.0, 1.1]} /></mesh>
    </group>
  );
};

// ---------------- jet cockpit ----------------
export const Cockpit: React.FC<{ f: number; pose: Pose }> = ({ f, pose }) => {
  const m = useMemo(() => {
    const r = rng(12);
    return {
      seat: std({ color: "#2b2f36", roughness: 0.7 }), frame: std({ color: "#5a6270", metalness: 0.6, roughness: 0.4 }), cloud: new THREE.MeshLambertMaterial({ color: "#ffffff", transparent: true, opacity: 0.92 }),
      hud: new THREE.MeshBasicMaterial({ map: textTex("9.0 G", "#04140a", "#3dff8a", 512, 256, 150) }),
      clouds: Array.from({ length: 26 }, () => ({ x: (r() - 0.5) * 30, y: -3 + r() * 6, z: -10 - r() * 50, s: 1 + r() * 2.5 })),
    };
  }, []);
  const tt = f / 30;
  return (
    <group>
      <color attach="background" args={["#7fb2ea"]} />
      <mesh><sphereGeometry args={[80, 32, 16]} /><meshBasicMaterial color="#8fbcef" side={THREE.BackSide} fog={false} /></mesh>
      <fog attach="fog" args={["#a8cbf0", 15, 60]} />
      {m.clouds.map((c, i) => { const z = ((c.z + tt * 40) % 60) - 60 + 5; return (
        <group key={i} position={[c.x, c.y, z - 6]}>{[0, 1, 2].map((k) => <mesh key={k} position={[k * c.s * 0.8 - c.s * 0.8, Math.sin(k) * 0.3, 0]} material={m.cloud}><sphereGeometry args={[c.s * (k === 1 ? 1.1 : 0.8), 12, 10]} /></mesh>)}</group>); })}
      <RB s={[1.3, 2.2, 0.3]} p={[0, 1.4, -0.55]} m={m.seat} />
      <RB s={[1.3, 0.3, 1.0]} p={[0, 0.45, -0.05]} m={m.seat} />
      <mesh position={[0, 1.0, -0.2]} rotation={[0, 0, 0]} material={m.frame}><torusGeometry args={[1.6, 0.05, 8, 40, Math.PI]} /></mesh>
      <RB s={[2.0, 0.35, 0.6]} p={[0, 0.9, 1.25]} m={m.seat} />
      <mesh position={[0.45, 1.09, 1.0]} rotation={[-0.8, 0, 0]} material={m.hud}><planeGeometry args={[0.5, 0.25]} /></mesh>
      <Char3 pose={pose} look={{ skin: "#e8bf9a", pants: "#5b6b3a", shirt: "#5b6b3a", sleeves: true, shoes: "#2a2a2a", helmet: "pilot" }} position={[0, 0.2, -0.1]} t={f} />
    </group>
  );
};
