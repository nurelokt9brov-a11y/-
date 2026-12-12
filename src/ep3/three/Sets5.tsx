import React, { useMemo } from "react";
import * as THREE from "three";
import { std, B, RB, rng } from "./Scene2";
import { Char3, Look3 } from "./Char3";
import { Pose } from "./Char2";
import { mk } from "./Sets3";

export const SUIT3: Look3 = { skin: "#d8c8b8", pants: "#121218", shirt: "#18181f", sleeves: true, hair: "buzz", hairColor: "#111", glasses: true, shoes: "#000" };

export const Van: React.FC<{ p: [number, number, number]; ry?: number }> = ({ p, ry = 0 }) => {
  const m = useMemo(() => ({ body: std({ color: "#0d0e12", metalness: 0.6, roughness: 0.35 }), glass: std({ color: "#05060a", metalness: 0.9, roughness: 0.1 }), tire: std({ color: "#111" }), lamp: new THREE.MeshBasicMaterial({ color: "#ff2030" }) }), []);
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <RB s={[4.6, 1.9, 2.0]} p={[0, 1.35, 0]} m={m.body} rad={0.15} />
      <mesh position={[2.32, 1.65, 0]} rotation={[0, Math.PI / 2, 0]} material={m.glass}><planeGeometry args={[1.7, 0.7]} /></mesh>
      {[-1, 1].map((s) => <mesh key={s} position={[1.5, 1.7, s * 1.01]} rotation={[0, s > 0 ? 0 : Math.PI, 0]} material={m.glass}><planeGeometry args={[1.0, 0.6]} /></mesh>)}
      {[[-1.5, 1], [1.5, 1], [-1.5, -1], [1.5, -1]].map(([x, z], i) => <mesh key={i} position={[x, 0.4, z * 0.95]} rotation={[Math.PI / 2, 0, 0]} material={m.tire}><cylinderGeometry args={[0.4, 0.4, 0.3, 18]} /></mesh>)}
      {[-0.7, 0.7].map((z) => <mesh key={z} position={[-2.32, 1.0, z]} rotation={[0, -Math.PI / 2, 0]} material={m.lamp}><planeGeometry args={[0.2, 0.12]} /></mesh>)}
    </group>
  );
};

// suit with a flashlight beam
export const SuitLight: React.FC<{ p: [number, number, number]; ry: number; f: number; walk?: number; i?: number }> = ({ p, ry, f, walk = 1, i = 0 }) => {
  const beam = useMemo(() => new THREE.MeshBasicMaterial({ color: "#fff6c8", transparent: true, opacity: 0.12, depthWrite: false, side: THREE.DoubleSide }), []);
  const sw = Math.sin(f * 0.2 + i) * 0.35 * walk;
  const pose: Pose = { lHip: [sw, 0, 0.03], rHip: [-sw, 0, -0.03], lKn: Math.max(0, -sw) * 0.6, rKn: Math.max(0, sw) * 0.6, rSh: [-1.2, 0.1 + Math.sin(f * 0.05 + i) * 0.15, -0.1], rEl: 0.2, lSh: [-sw * 0.5, 0, 0.12], bend: 0.12, blink: 0.3 };
  const ay = 0.1 + Math.sin(f * 0.05 + i) * 0.15;
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <Char3 pose={pose} look={SUIT3} scale={0.95} t={f} />
      <group position={[-0.25, 1.15, 0.45]} rotation={[0.25, ay, 0]}>
        <mesh position={[0, 0, 1.6]} rotation={[-Math.PI / 2, 0, 0]} material={beam}><coneGeometry args={[0.55, 3.2, 20, 1, true]} /></mesh>
        <spotLight position={[0, 0, 0]} angle={0.3} penumbra={0.5} intensity={8} distance={8} color="#fff1c0" target-position={[0, -0.6, 3]} />
      </group>
    </group>
  );
};

// arm-wrestle close-up arms (world space), fist travels on an arc. lose: 0 upright -> 1 hero's hand down
export const ArmLock: React.FC<{ lose: number; heroSkin: string; daxSkin: string; daxSleeve: string; heroSleeve: string; shake: number }> = ({ lose, heroSkin, daxSkin, daxSleeve, heroSleeve, shake }) => {
  const m = useMemo(() => ({ h: std({ color: heroSkin, roughness: 0.6 }), d: std({ color: daxSkin, roughness: 0.6 }), hs: std({ color: heroSleeve }), ds: std({ color: daxSleeve }) }), []);
  const ang = lose * 1.25;
  const F = new THREE.Vector3(-Math.sin(ang) * 0.36 + shake, 0.8 + Math.cos(ang) * 0.36, 0);
  const eH = new THREE.Vector3(0.02, 0.81, -0.2), eD = new THREE.Vector3(-0.02, 0.81, 0.2);
  const seg = (a: THREE.Vector3, b: THREE.Vector3, r: number, mat: THREE.Material, k: string) => {
    const mid = a.clone().add(b).multiplyScalar(0.5); const d = b.clone().sub(a); const len = d.length();
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
    return <mesh key={k} position={mid} quaternion={q} material={mat} castShadow><capsuleGeometry args={[r, len, 6, 12]} /></mesh>;
  };
  const uH = new THREE.Vector3(0.1, 1.05, -0.62), uD = new THREE.Vector3(-0.1, 1.05, 0.62);
  return (
    <group>
      {seg(eH, F, 0.055, m.h, "a")}{seg(eD, F, 0.065, m.d, "b")}
      {seg(uH, eH, 0.07, m.hs, "c")}{seg(uD, eD, 0.08, m.ds, "d")}
      <mesh position={F} material={m.h}><sphereGeometry args={[0.085, 16, 12]} /></mesh>
      <mesh position={F.clone().add(new THREE.Vector3(0, 0.02, 0.04))} material={m.d}><sphereGeometry args={[0.08, 16, 12]} /></mesh>
    </group>
  );
};

const crackTex = () => mk(1024, 256, (x) => {
  x.clearRect(0, 0, 1024, 256); x.strokeStyle = "#1a1d24"; x.lineCap = "round"; const r = rng(17);
  let px = 0, py = 128; x.lineWidth = 6; x.beginPath(); x.moveTo(px, py);
  while (px < 1024) { px += 20 + r() * 25; py = 128 + (r() - 0.5) * 60; x.lineTo(px, py); } x.stroke();
  for (let k = 0; k < 14; k++) { let bx = r() * 1024, by = 128, a = (r() > 0.5 ? 1 : -1) * (0.6 + r()); x.lineWidth = 2.5; x.beginPath(); x.moveTo(bx, by); for (let s = 0; s < 4; s++) { bx += Math.cos(a) * 18; by += Math.sin(a) * 18 * 1.6; a += (r() - 0.5) * 0.8; x.lineTo(bx, by); } x.stroke(); }
});
export const TableCrack: React.FC<{ p: number; pos: [number, number, number] }> = ({ p, pos }) => {
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ map: crackTex(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), []);
  if (p <= 0) return null;
  return (
    <group position={pos}>
      <mesh rotation={[-Math.PI / 2, 0, Math.PI / 2]} position={[0, 0, 0]} scale={[Math.max(0.001, p), 1, 1]} material={mat}><planeGeometry args={[1.0, 0.25]} /></mesh>
    </group>
  );
};
