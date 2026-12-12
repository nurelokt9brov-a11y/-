import React, { useMemo, useLayoutEffect, useRef } from "react";
import * as THREE from "three";
import { std, B, rng } from "./Scene2";

// ---------- textures ----------
const mk = (w: number, h: number, draw: (x: CanvasRenderingContext2D) => void) => {
  const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
};
const courtTex = () => mk(2048, 1024, (x) => {
  for (let i = 0; i < 64; i++) { const b = 190 + ((i * 37) % 25); x.fillStyle = `rgb(${b},${b * 0.72},${b * 0.45})`; x.fillRect(0, i * 16, 2048, 16); x.fillStyle = "rgba(90,50,20,0.25)"; x.fillRect(0, i * 16, 2048, 1.5); }
  x.strokeStyle = "#f6f1e6"; x.lineWidth = 10; x.strokeRect(60, 60, 1928, 904);
  x.beginPath(); x.moveTo(1024, 60); x.lineTo(1024, 964); x.stroke();
  x.beginPath(); x.arc(1024, 512, 150, 0, 7); x.stroke();
  x.strokeStyle = "#c8323c"; x.lineWidth = 14; x.beginPath(); x.arc(1024, 512, 60, 0, 7); x.stroke();
  [[60, 1], [1988, -1]].forEach(([x0, s]) => { x.strokeStyle = "#f6f1e6"; x.lineWidth = 10; x.strokeRect(s > 0 ? x0 : x0 - 360, 362, 360, 300); x.beginPath(); x.arc(x0, 512, 470, s > 0 ? -1.2 : Math.PI - 1.9, s > 0 ? 1.2 : Math.PI + 1.9 - 0.7); x.stroke(); });
});
const bannerTex = (txt: string, bg: string, fg: string) => mk(1024, 256, (x) => { x.fillStyle = bg; x.fillRect(0, 0, 1024, 256); x.fillStyle = fg; x.font = "bold 150px Anton, Impact, sans-serif"; x.textAlign = "center"; x.fillText(txt, 512, 190); });
const wallTex = () => mk(512, 512, (x) => { x.fillStyle = "#c9c3b5"; x.fillRect(0, 0, 512, 512); x.strokeStyle = "rgba(0,0,0,0.12)"; x.lineWidth = 2; for (let r = 0; r < 16; r++) { const y = r * 32; x.beginPath(); x.moveTo(0, y); x.lineTo(512, y); x.stroke(); for (let c = 0; c < 5; c++) { const xx = c * 128 + (r % 2) * 64; x.beginPath(); x.moveTo(xx, y); x.lineTo(xx, y + 32); x.stroke(); } } });

export const ROWS = 12;
// ---------- gym room ----------
export const GymRoom: React.FC = () => {
  const m = useMemo(() => {
    const court = courtTex(); const wall = wallTex(); wall.wrapS = wall.wrapT = THREE.RepeatWrapping; wall.repeat.set(8, 3);
    return {
      court: std({ map: court, roughness: 0.35, metalness: 0.05 }), wall: std({ map: wall, roughness: 0.95 }), wallLow: std({ color: "#1f3f78", roughness: 0.8 }),
      ceil: std({ color: "#3a3d48", roughness: 1 }), beam: std({ color: "#5b6070", metalness: 0.6, roughness: 0.4 }),
      seat: std({ color: "#2b5fb8", roughness: 0.6 }), seat2: std({ color: "#c8323c", roughness: 0.6 }), metal: std({ color: "#9aa2b0", metalness: 0.7, roughness: 0.35 }),
      ban1: std({ map: bannerTex("RIDGEVIEW", "#1f3f78", "#ffd23f") }), ban2: std({ map: bannerTex("GO HAWKS!", "#c8323c", "#ffffff") }),
      board: std({ color: "#f4f4f4", roughness: 0.3 }), rim: std({ color: "#ff6a1a", metalness: 0.4, roughness: 0.4 }),
      win: new THREE.MeshBasicMaterial({ color: "#b9d4ff" }),
    };
  }, []);
  const rows = ROWS;
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={m.court}><planeGeometry args={[40, 27]} /></mesh>
      {/* walls */}
      <B s={[40, 14, 0.2]} p={[0, 7, -15]} m={m.wall} />
      <B s={[40, 1.4, 0.25]} p={[0, 0.7, -14.8]} m={m.wallLow} />
      <B s={[0.2, 14, 27]} p={[-20, 7, -1.5]} m={m.wall} />
      <B s={[0.2, 14, 27]} p={[20, 7, -1.5]} m={m.wall} />
      <B s={[40, 14, 0.2]} p={[0, 7, 12]} m={m.wall} />
      {[-15, -9, -3, 3, 9, 15].map((x) => <mesh key={x} position={[x, 12, -14.88]} material={m.win}><planeGeometry args={[3.6, 1.5]} /></mesh>)}
      <B s={[40, 0.3, 27]} p={[0, 14, -1.5]} m={m.ceil} />
      {[-16, -8, 0, 8, 16].map((x) => <B key={x} s={[0.35, 0.7, 27]} p={[x, 13.5, -1.5]} m={m.beam} />)}
      {Array.from({ length: rows }, (_, r) => (
        <group key={r}>
          <B s={[34, 0.45 * (r + 1), 0.9]} p={[0, 0.225 * (r + 1), -2.6 - r * 0.9]} m={m.metal} />
          <B s={[34, 0.08, 0.5]} p={[0, 0.45 * (r + 1) + 0.04, -2.45 - r * 0.9]} m={r % 3 === 0 ? m.seat2 : m.seat} />
        </group>
      ))}
      <mesh position={[-8, 10, -14.88]} material={m.ban1}><planeGeometry args={[9, 2.2]} /></mesh>
      <mesh position={[8, 10, -14.88]} material={m.ban2}><planeGeometry args={[9, 2.2]} /></mesh>
      {[-18.2, 18.2].map((x, i) => (
        <group key={x} position={[x, 0, 0]} rotation={[0, i ? -Math.PI / 2 : Math.PI / 2, 0]}>
          <B s={[1.8, 1.05, 0.06]} p={[0, 3.6, 0]} m={m.board} />
          <mesh position={[0, 3.05, 0.25]} rotation={[Math.PI / 2, 0, 0]} material={m.rim}><torusGeometry args={[0.23, 0.02, 8, 24]} /></mesh>
          <B s={[0.12, 3.1, 0.12]} p={[0, 1.55, -0.9]} m={m.beam} />
        </group>
      ))}
    </group>
  );
};

// ---------- lighting truss (the 2-ton rig) ----------
export const Truss: React.FC<{ y: number; tilt?: number; dent?: number; lightsOn?: number; top?: number }> = ({ y, tilt = 0, dent = 0, lightsOn = 1, top = 11.5 }) => {
  const m = useMemo(() => ({
    steel: std({ color: "#3d4250", metalness: 0.75, roughness: 0.35 }), can: std({ color: "#15161c", metalness: 0.5, roughness: 0.4 }),
    lens: new THREE.MeshStandardMaterial({ color: "#fff6dc", emissive: "#ffe7a8", emissiveIntensity: 2.2 }),
  }), []);
  const L = 7;
  const braces = useMemo(() => Array.from({ length: 14 }, (_, i) => -L / 2 + (i + 0.5) * (L / 14)), []);
  m.lens.emissiveIntensity = 2.2 * lightsOn;
  return (
    <group position={[0, y, 0]} rotation={[0, 0, tilt]}>
      {/* 4 chords; dent bends the middle down */}
      {[[-0.25, 0.25], [0.25, 0.25], [-0.25, -0.25], [0.25, -0.25]].map(([yy, z], i) => (
        <group key={i}>
          <B s={[L / 2, 0.07, 0.07]} p={[-L / 4, yy - dent * 0.08, z]} r={[0, 0, -dent * 0.05]} m={m.steel} />
          <B s={[L / 2, 0.07, 0.07]} p={[L / 4, yy - dent * 0.08, z]} r={[0, 0, dent * 0.05]} m={m.steel} />
        </group>
      ))}
      {braces.map((x, i) => (
        <group key={i} position={[x, -Math.abs(x) < 0.6 ? dent * 0.08 : 0, 0]}>
          <B s={[0.04, 0.5, 0.04]} p={[0, 0, 0.25]} r={[0, 0, i % 2 ? 0.7 : -0.7]} m={m.steel} />
          <B s={[0.04, 0.5, 0.04]} p={[0, 0, -0.25]} r={[0, 0, i % 2 ? -0.7 : 0.7]} m={m.steel} />
          <B s={[0.04, 0.04, 0.5]} p={[0, 0.25, 0]} m={m.steel} />
        </group>
      ))}
      {/* lights hanging under */}
      {[-3, -2, -1.1, 1.1, 2, 3].map((x, i) => (
        <group key={i} position={[x, -0.12, 0.46]} rotation={[0.55, 0, 0]}>
          <mesh material={m.can} castShadow><cylinderGeometry args={[0.16, 0.2, 0.42, 16]} /></mesh>
          <mesh material={m.lens} position={[0, -0.215, 0]} rotation={[Math.PI / 2, 0, 0]}><circleGeometry args={[0.17, 20]} /></mesh>
        </group>
      ))}
      {/* cables */}
      {[-3.3, 3.3].map((x) => <B key={x} s={[0.02, Math.max(0.01, top - y), 0.02]} p={[x, (top - y) / 2 + 0.25, 0]} m={m.steel} />)}
    </group>
  );
};

// ---------- instanced crowd of simple kids ----------
type Kid = { x: number; y: number; z: number; c: THREE.Color; skin: THREE.Color; hair: THREE.Color; s: number; ph: number; sx: number; sy: number; hs: number; style: number; glasses: boolean; cap: THREE.Color };
export const Crowd: React.FC<{ lookUp: number; panic: number; phones: number; t: number; skipNear?: (x: number, z: number) => boolean }> = ({ lookUp, panic, phones, t, skipNear }) => {
  const kids = useMemo(() => {
    const r = rng(77); const out: Kid[] = [];
    const shirts = ["#e63946", "#457b9d", "#2a9d8f", "#f4a261", "#8d99ae", "#6a4c93", "#ffb703", "#1d3557", "#e9edf2", "#3a5a40"];
    const skins = ["#f6ddc8", "#e8bf9a", "#c99a74", "#9c6b48", "#6e4a33", "#eceaf4"];
    const hairs = ["#1d1820", "#3b2416", "#6b4423", "#c9a66b", "#111111"];
    const caps = ["#c8323c", "#1d3557", "#111111", "#f4a261", "#2a9d8f", "#ffffff"];
    for (let row = 0; row < ROWS; row++) for (let i = 0; i < 40; i++) {
      if (r() < 0.14) continue;
      const x = -16.2 + i * 0.82 + (r() - 0.5) * 0.25, z = -2.45 - row * 0.9, y = 0.45 * (row + 1) + 0.08;
      if (skipNear && skipNear(x, z)) continue;
      const pick = (a: string[]) => new THREE.Color(a[Math.floor(r() * a.length)]);
      const c = pick(shirts); c.offsetHSL((r() - 0.5) * 0.06, (r() - 0.5) * 0.2, (r() - 0.5) * 0.15);
      const st = r(); const hairC = r() < 0.12 ? pick(["#d84a2a", "#e8c35a", "#7a4ad8", "#2a7ad8"]) : pick(hairs);
      out.push({ x, y, z, c, skin: pick(skins), hair: hairC, s: 0.8 + r() * 0.3, ph: r() * 6.28, sx: 0.8 + r() * 0.5, sy: 0.85 + r() * 0.3, hs: 0.9 + r() * 0.22, style: st < 0.4 ? 0 : st < 0.72 ? 1 : st < 0.88 ? 2 : 3, glasses: r() < 0.18, cap: pick(caps) });
    }
    return out;
  }, [skipNear]);
  const n = kids.length;
  const refs = { body: useRef<THREE.InstancedMesh>(null), head: useRef<THREE.InstancedMesh>(null), hair: useRef<THREE.InstancedMesh>(null), eye: useRef<THREE.InstancedMesh>(null), phone: useRef<THREE.InstancedMesh>(null), arm: useRef<THREE.InstancedMesh>(null), outB: useRef<THREE.InstancedMesh>(null), outH: useRef<THREE.InstancedMesh>(null), long: useRef<THREE.InstancedMesh>(null), capm: useRef<THREE.InstancedMesh>(null), brim: useRef<THREE.InstancedMesh>(null), gl: useRef<THREE.InstancedMesh>(null) };
  const geo = useMemo(() => ({ body: new THREE.CapsuleGeometry(0.2, 0.32, 6, 12), head: new THREE.SphereGeometry(0.24, 20, 16), hair: new THREE.SphereGeometry(0.25, 20, 12, 0, Math.PI * 2, 0, Math.PI * 0.5), eye: new THREE.CircleGeometry(0.035, 12), phone: new THREE.BoxGeometry(0.08, 0.14, 0.012), arm: new THREE.CapsuleGeometry(0.045, 0.3, 4, 8), long: new THREE.CapsuleGeometry(0.2, 0.28, 6, 12), capm: new THREE.SphereGeometry(0.255, 20, 10, 0, Math.PI * 2, 0, Math.PI * 0.48), brim: new THREE.CylinderGeometry(0.2, 0.2, 0.025, 16, 1, false, -Math.PI / 2, Math.PI), gl: new THREE.BoxGeometry(0.3, 0.05, 0.02) }), []);
  const mat = useMemo(() => ({ toon: new THREE.MeshToonMaterial({ color: "#ffffff" }), ink: new THREE.MeshBasicMaterial({ color: "#15121c" }), inkB: new THREE.MeshBasicMaterial({ color: "#15121c", side: THREE.BackSide }), screen: new THREE.MeshBasicMaterial({ color: "#cfe8ff" }) }), []);
  useLayoutEffect(() => {
    const d = new THREE.Object3D();
    kids.forEach((k0, i) => {
      const k = { ...k0, y: k0.y + panic * Math.abs(Math.sin(t * 7 + k0.ph * 5)) * 0.14 };
      const jit = Math.sin(t * 0.9 + k.ph) * 0.03 * panic;
      const lean = -0.25 * panic + Math.sin(t * 1.3 + k.ph) * 0.12 * panic;
      // body
      d.position.set(k.x + jit, k.y + 0.36 * k.s * k.sy, k.z); d.rotation.set(lean, 0, 0); d.scale.set(k.s * k.sx, k.s * k.sy, k.s); d.updateMatrix();
      refs.body.current!.setMatrixAt(i, d.matrix); refs.body.current!.setColorAt(i, k.c);
      d.scale.set(k.s * k.sx * 1.07, k.s * k.sy * 1.05, k.s * 1.07); d.updateMatrix(); refs.outB.current!.setMatrixAt(i, d.matrix);
      // head (tilts up)
      const hy = k.y + (0.95 * k.sy + 0.02) * k.s, hz = k.z + Math.sin(lean) * 0.6;
      d.position.set(k.x + jit, hy, hz); d.rotation.set(-0.7 * lookUp + lean * 0.5, Math.sin(k.ph) * 0.3 * (1 - lookUp), 0); d.scale.setScalar(k.s * k.hs); d.updateMatrix();
      refs.head.current!.setMatrixAt(i, d.matrix); refs.head.current!.setColorAt(i, k.skin);
      const hidden = new THREE.Matrix4().makeScale(0, 0, 0);
      refs.hair.current!.setMatrixAt(i, k.style === 3 ? hidden : d.matrix); refs.hair.current!.setColorAt(i, k.hair);
      refs.capm.current!.setMatrixAt(i, k.style === 2 ? d.matrix : hidden); refs.capm.current!.setColorAt(i, k.cap);
      const hm = d.matrix.clone();
      const loc = (x: number, y: number, z: number, sx = 1, sy = 1, sz = 1) => hm.clone().multiply(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion(), new THREE.Vector3(sx, sy, sz)));
      refs.brim.current!.setMatrixAt(i, k.style === 2 ? loc(0, 0.05, 0.12, 1, 1, 1.3) : hidden); refs.brim.current!.setColorAt(i, k.cap);
      refs.long.current!.setMatrixAt(i, k.style === 1 ? loc(0, -0.12, -0.06, 1.15, 1, 0.8) : hidden); refs.long.current!.setColorAt(i, k.hair);
      refs.gl.current!.setMatrixAt(i, k.glasses ? loc(0, 0.03, 0.235) : hidden);
      d.scale.setScalar(k.s * 1.06); d.updateMatrix(); refs.outH.current!.setMatrixAt(i, d.matrix);
      // eyes
      const headQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.7 * lookUp + lean * 0.5, Math.sin(k.ph) * 0.3 * (1 - lookUp), 0));
      [-1, 1].forEach((sd, j) => {
        const off = new THREE.Vector3(0.08 * sd, 0.02, 0.235).multiplyScalar(k.s).applyQuaternion(headQ);
        d.position.set(k.x + jit + off.x, hy + off.y, hz + off.z); d.quaternion.copy(headQ); d.scale.set(k.s * (1 + panic * 0.3), k.s * (1.3 + panic * 0.4), 1); d.updateMatrix();
        refs.eye.current!.setMatrixAt(i * 2 + j, d.matrix);
      });
      // phone arm raised
      const up = Math.max(phones * (0.6 + 0.4 * Math.sin(k.ph * 3) ** 2), panic * (0.5 + 0.5 * Math.sin(t * 5 + k.ph * 4)) * (Math.sin(k.ph * 7) > -0.2 ? 1 : 0));
      d.position.set(k.x + 0.18 * k.s, k.y + (0.7 + up * 0.55) * k.s, k.z + 0.12 + up * 0.12); d.rotation.set(-0.3 - up * 1.2, 0, -0.2); d.scale.setScalar(k.s); d.quaternion.setFromEuler(d.rotation); d.updateMatrix();
      refs.arm.current!.setMatrixAt(i, d.matrix); refs.arm.current!.setColorAt(i, k.c);
      d.position.set(k.x + 0.2 * k.s, k.y + (0.72 + up * 0.85) * k.s, k.z + 0.2 + up * 0.15); d.rotation.set(-0.25, 0, 0); d.scale.setScalar(phones > 0.05 ? k.s : 0.0001); d.quaternion.setFromEuler(d.rotation); d.updateMatrix();
      refs.phone.current!.setMatrixAt(i, d.matrix);
    });
    Object.values(refs).forEach((r) => { if (r.current) { r.current.instanceMatrix.needsUpdate = true; if (r.current.instanceColor) r.current.instanceColor.needsUpdate = true; } });
  });
  return (
    <group>
      <instancedMesh ref={refs.body} args={[geo.body, mat.toon, n]} castShadow />
      <instancedMesh ref={refs.outB} args={[geo.body, mat.inkB, n]} />
      <instancedMesh ref={refs.head} args={[geo.head, mat.toon, n]} castShadow />
      <instancedMesh ref={refs.outH} args={[geo.head, mat.inkB, n]} />
      <instancedMesh ref={refs.hair} args={[geo.hair, mat.toon, n]} />
      <instancedMesh ref={refs.eye} args={[geo.eye, mat.ink, n * 2]} />
      <instancedMesh ref={refs.arm} args={[geo.arm, mat.toon, n]} />
      <instancedMesh ref={refs.phone} args={[geo.phone, mat.screen, n]} />
      <instancedMesh ref={refs.long} args={[geo.long, mat.toon, n]} />
      <instancedMesh ref={refs.capm} args={[geo.capm, mat.toon, n]} />
      <instancedMesh ref={refs.brim} args={[geo.brim, mat.toon, n]} />
      <instancedMesh ref={refs.gl} args={[geo.gl, mat.ink, n]} />
    </group>
  );
};

// sparks burst
export const Sparks: React.FC<{ age: number; at: [number, number, number]; n?: number }> = ({ age, at, n = 40 }) => {
  const s = useMemo(() => { const r = rng(5); return Array.from({ length: n }, () => ({ vx: (r() - 0.5) * 4, vy: r() * 3, vz: (r() - 0.5) * 4, l: 0.08 + r() * 0.12 })); }, [n]);
  if (age <= 0 || age > 1.2) return null;
  return (
    <group position={at}>
      {s.map((p, i) => { const x = p.vx * age, y = p.vy * age - 4.9 * age * age, z = p.vz * age; return (
        <mesh key={i} position={[x, y, z]} rotation={[Math.atan2(p.vy - 9.8 * age, p.vz), 0, Math.atan2(p.vx, p.vy - 9.8 * age)]}><boxGeometry args={[0.015, p.l, 0.015]} /><meshBasicMaterial color={i % 3 ? "#ffd27a" : "#ffffff"} transparent opacity={Math.max(0, 1 - age)} /></mesh>); })}
    </group>
  );
};
