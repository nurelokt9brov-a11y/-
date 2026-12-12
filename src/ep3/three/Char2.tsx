import React, { useMemo } from "react";
import * as THREE from "three";

export type Pose = {
  y?: number; bend?: number; side?: number; twist?: number;
  headX?: number; headY?: number; headZ?: number;
  lSh?: [number, number, number]; rSh?: [number, number, number];
  lEl?: number; rEl?: number;
  lHip?: [number, number, number]; rHip?: [number, number, number];
  lKn?: number; rKn?: number;
  strain?: number; blink?: number; mouth?: number; // mouth: 0 smile, 1 gritted teeth
  lookX?: number; lookY?: number;
};
export type Look = { skin: string; shirt: string; pants: string; hair: string; shoes: string; socks?: string; eyes?: string; hairStyle?: "spiky" | "buzz" | "bob" | "bald"; long?: boolean; shirtless?: boolean; muscle?: number };

export const DEF: Required<Pose> = { y: 0, bend: 0, side: 0, twist: 0, headX: 0, headY: 0, headZ: 0, lSh: [0, 0, 0.12], rSh: [0, 0, -0.12], lEl: 0.15, rEl: 0.15, lHip: [0, 0, 0.03], rHip: [0, 0, -0.03], lKn: 0, rKn: 0, strain: 0, blink: 0, mouth: 0, lookX: 0, lookY: 0 };
const L = (a: number, b: number, t: number) => a + (b - a) * t;
export const mixPose = (A: Pose, B: Pose, t: number): Pose => {
  const o: any = {};
  (Object.keys(DEF) as (keyof Pose)[]).forEach((k) => {
    const a: any = A[k] ?? DEF[k], b: any = B[k] ?? DEF[k];
    o[k] = Array.isArray(a) ? a.map((v: number, i: number) => L(v, b[i], t)) : L(a, b, t);
  });
  return o;
};

const std = (c: string, r = 0.65) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: 0 });

const Mesh: React.FC<{ g: THREE.BufferGeometry; m: THREE.Material; p?: [number, number, number]; r?: [number, number, number]; s?: [number, number, number] }> = ({ g, m, p, r, s }) => (
  <mesh geometry={g} material={m} position={p} rotation={r} scale={s} castShadow receiveShadow />
);

export const Char2: React.FC<{ pose: Pose; look: Look; position?: [number, number, number]; rotationY?: number; scale?: number }> = ({ pose, look, position = [0, 0, 0], rotationY = 0, scale = 1 }) => {
  const G = useMemo(() => ({
    head: new THREE.SphereGeometry(0.36, 48, 40),
    ear: new THREE.SphereGeometry(0.07, 16, 12),
    nose: new THREE.SphereGeometry(0.035, 12, 10),
    eyeW: new THREE.SphereGeometry(0.085, 24, 20),
    iris: new THREE.SphereGeometry(0.055, 20, 16),
    pupil: new THREE.SphereGeometry(0.03, 16, 12),
    hl: new THREE.SphereGeometry(0.014, 8, 8),
    lid: new THREE.SphereGeometry(0.092, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2),
    brow: new THREE.CapsuleGeometry(0.018, 0.09, 4, 8),
    smile: new THREE.TorusGeometry(0.055, 0.013, 8, 24, Math.PI),
    mouthO: new THREE.SphereGeometry(0.06, 20, 16),
    teeth: new THREE.BoxGeometry(0.1, 0.035, 0.02),
    neck: new THREE.CylinderGeometry(0.07, 0.08, 0.14, 16),
    torso: new THREE.CapsuleGeometry(0.2, 0.32, 10, 24),
    sleeve: new THREE.CylinderGeometry(0.095, 0.105, 0.2, 18),
    upper: new THREE.CapsuleGeometry(0.065, 0.26, 6, 14),
    fore: new THREE.CapsuleGeometry(0.06, 0.26, 6, 14),
    palm: new THREE.SphereGeometry(0.075, 18, 14),
    thumb: new THREE.CapsuleGeometry(0.025, 0.05, 4, 8),
    shorts: new THREE.CylinderGeometry(0.115, 0.12, 0.26, 18),
    hips: new THREE.CapsuleGeometry(0.19, 0.08, 8, 20),
    thigh: new THREE.CapsuleGeometry(0.075, 0.3, 6, 14),
    shin: new THREE.CapsuleGeometry(0.068, 0.32, 6, 14),
    sock: new THREE.CylinderGeometry(0.07, 0.07, 0.1, 14),
    shoe: new THREE.CapsuleGeometry(0.075, 0.16, 6, 14),
    sole: new THREE.BoxGeometry(0.16, 0.035, 0.3),
    hairCap: new THREE.SphereGeometry(0.39, 40, 30, 0, Math.PI * 2, 0, Math.PI * 0.6),
    spike: new THREE.ConeGeometry(0.13, 0.38, 10),
    tuft: new THREE.SphereGeometry(0.12, 16, 12),
    pec: new THREE.SphereGeometry(0.13, 24, 18),
    ab: new THREE.SphereGeometry(0.055, 18, 14),
    delt: new THREE.SphereGeometry(0.1, 20, 16),
    bicep: new THREE.SphereGeometry(0.075, 18, 14),
    trap: new THREE.SphereGeometry(0.1, 16, 12),
    oblique: new THREE.CapsuleGeometry(0.05, 0.16, 6, 10),
    waist: new THREE.CylinderGeometry(0.17, 0.19, 0.12, 24),
  }), []);
  const M = useMemo(() => ({
    skin: std(look.skin, 0.55), shirt: std(look.shirt, 0.85), pants: std(look.pants, 0.85), hair: std(look.hair, 0.5), shoes: std(look.shoes, 0.5),
    sole: std("#f4f4f4", 0.6), socks: std(look.socks ?? "#ffffff", 0.9),
    eyeW: new THREE.MeshStandardMaterial({ color: "#ffffff", roughness: 0.2 }), iris: std(look.eyes ?? "#5a3a22", 0.3), dark: std("#140d10", 0.4),
    hl: new THREE.MeshBasicMaterial({ color: "#ffffff" }), mouth: std("#5a1a22", 0.6), teeth: std("#fbfbf6", 0.4), brow: std(look.hair, 0.6),
  }), [look]);
  const P = { ...DEF, ...pose } as Required<Pose>;
  const mu = look.muscle ?? 1;
  const s = P.strain;
  const lidDown = Math.min(1, P.blink + s * 0.5);
  const Arm = ({ side }: { side: 1 | -1 }) => {
    const sh = side === 1 ? P.lSh : P.rSh, el = side === 1 ? P.lEl : P.rEl;
    return (
      <group position={[0.25 * side, 0.4, 0]} rotation={sh}>
        {!look.shirtless && <Mesh g={G.sleeve} m={M.shirt} p={[0, -0.07, 0]} />}
        {look.shirtless && <Mesh g={G.delt} m={M.skin} p={[0.02 * side, -0.04, 0]} s={[1.05 * mu, 1, 1.05 * mu]} />}
        <Mesh g={G.upper} m={M.skin} p={[0, -0.2, 0]} s={[mu, 1, mu]} />
        {look.shirtless && <Mesh g={G.bicep} m={M.skin} p={[0, -0.2 - (side === 1 ? P.lEl : P.rEl) * 0.02, 0.045]} s={[1.0 * mu, 1.3, 0.9 * mu + (side === 1 ? P.lEl : P.rEl) * 0.25]} />}
        <group position={[0, -0.36, 0]} rotation={[-el, 0, 0]}>
          <Mesh g={G.fore} m={M.skin} p={[0, -0.16, 0]} />
          <group position={[0, -0.36, 0]}>
            <Mesh g={G.palm} m={M.skin} s={[0.85, 1.1, 0.7]} />
            <Mesh g={G.thumb} m={M.skin} p={[-0.06 * side, 0.01, 0.03]} r={[0, 0, 0.6 * side]} />
          </group>
        </group>
      </group>
    );
  };
  const Leg = ({ side }: { side: 1 | -1 }) => {
    const hip = side === 1 ? P.lHip : P.rHip, kn = side === 1 ? P.lKn : P.rKn;
    return (
      <group position={[0.1 * side, 0, 0]} rotation={hip}>
        <Mesh g={G.shorts} m={M.pants} p={[0, -0.1, 0]} />
        <Mesh g={G.thigh} m={M.skin} p={[0, -0.24, 0]} />
        <group position={[0, -0.44, 0]} rotation={[kn, 0, 0]}>
          <Mesh g={G.shin} m={M.skin} p={[0, -0.2, 0]} />
          <Mesh g={G.sock} m={M.socks} p={[0, -0.36, 0]} />
          <group position={[0, -0.45, 0.06]}>
            <Mesh g={G.shoe} m={M.shoes} r={[Math.PI / 2, 0, 0]} s={[1.05, 1, 0.9]} />
            <Mesh g={G.sole} m={M.sole} p={[0, -0.055, 0.0]} />
          </group>
        </group>
      </group>
    );
  };
  const hs = look.hairStyle ?? "spiky";
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <group position={[0, 0.93 + P.y, 0]}>
        <Mesh g={G.hips} m={M.pants} p={[0, 0, 0]} r={[0, 0, Math.PI / 2]} s={[0.7, 1, 0.75]} />
        <Leg side={1} /><Leg side={-1} />
        <group rotation={[P.bend, P.twist, P.side]}>
          {!look.shirtless ? <Mesh g={G.torso} m={M.shirt} p={[0, 0.27, 0]} s={[1.05, 1, 0.78]} /> : (
            <group>
              <Mesh g={G.torso} m={M.skin} p={[0, 0.3, 0]} s={[1.18 * mu, 1, 0.8]} />
              <Mesh g={G.waist} m={M.skin} p={[0, 0.02, 0]} s={[1, 1, 0.82]} />
              {[1, -1].map((sd) => <Mesh key={"p" + sd} g={G.pec} m={M.skin} p={[0.1 * sd, 0.42, 0.105]} s={[1.05 * mu, 0.72, 0.45]} r={[0, 0, sd * 0.1]} />)}
              {[0, 1, 2].map((row) => [1, -1].map((sd) => <Mesh key={"a" + row + sd} g={G.ab} m={M.skin} p={[0.05 * sd, 0.24 - row * 0.095, 0.14 - row * 0.005]} s={[1.05, 0.82, 0.42]} />))}
              {[1, -1].map((sd) => <Mesh key={"o" + sd} g={G.oblique} m={M.skin} p={[0.15 * sd, 0.15, 0.08]} r={[0, 0, sd * 0.25]} s={[1, 1, 0.6]} />)}
              {[1, -1].map((sd) => <Mesh key={"t" + sd} g={G.trap} m={M.skin} p={[0.12 * sd, 0.56, -0.03]} s={[1.2 * mu, 0.6, 0.8]} />)}
              <Mesh g={G.ab} m={M.dark} p={[0, -0.02, 0.15]} s={[0.15, 0.2, 0.1]} />
            </group>
          )}
          <Arm side={1} /><Arm side={-1} />
          <Mesh g={G.neck} m={M.skin} p={[0, 0.62, 0]} />
          <group position={[0, 0.98, 0]} rotation={[P.headX, P.headY, P.headZ]}>
            <Mesh g={G.head} m={M.skin} s={[1, 1.02, 0.94]} />
            <Mesh g={G.ear} m={M.skin} p={[0.35, -0.02, 0]} s={[0.6, 1, 1]} />
            <Mesh g={G.ear} m={M.skin} p={[-0.35, -0.02, 0]} s={[0.6, 1, 1]} />
            <Mesh g={G.nose} m={M.skin} p={[0, -0.05, 0.34]} />
            {[1, -1].map((sd) => (
              <group key={sd} position={[0.125 * sd, 0.03, 0.29]} rotation={[0, 0.22 * sd, 0]}>
                <Mesh g={G.eyeW} m={M.eyeW} s={[0.9, 1.15, 0.55]} />
                <group position={[P.lookX * 0.025, -0.005 + P.lookY * 0.02, 0.035]}>
                  <Mesh g={G.iris} m={M.iris} s={[1, 1.15, 0.5]} />
                  <Mesh g={G.pupil} m={M.dark} p={[0, 0, 0.022]} s={[1, 1.1, 0.5]} />
                  <mesh geometry={G.hl} material={M.hl} position={[0.02, 0.03, 0.035]} />
                </group>
                {/* upper eyelid: rotates down over the eye */}
                <group rotation={[-Math.PI / 2 + lidDown * 1.45, 0, 0]}>
                  <Mesh g={G.lid} m={M.skin} s={[0.95, 1, 1.2]} r={[0, 0, 0]} />
                </group>
                <Mesh g={G.brow} m={M.brow} p={[0, 0.135 - s * 0.03, 0.03]} r={[0, 0, Math.PI / 2 + sd * (0.12 + s * 0.42)]} />
              </group>
            ))}
            {P.mouth < 0.5 ? (
              <Mesh g={G.smile} m={M.mouth} p={[0, -0.15, 0.3]} r={[0.25, 0, Math.PI]} s={[1, 0.8, 1]} />
            ) : (
              <group position={[0, -0.16, 0.3]} rotation={[0.2, 0, 0]}>
                <Mesh g={G.mouthO} m={M.mouth} s={[1.5, 0.55, 0.4]} />
                <Mesh g={G.teeth} m={M.teeth} p={[0, 0, 0.022]} s={[1, 0.9, 1]} />
              </group>
            )}
            {hs !== "bald" && <Mesh g={G.hairCap} m={M.hair} r={[-0.45, 0, 0]} />}
            {hs === "spiky" && [
              [0, 0.4, 0.05, -0.1, 0], [-0.08, 0.4, -0.08, -0.4, 0.25], [0.08, 0.4, -0.08, -0.4, -0.25], [0, 0.36, -0.05, -0.2, 0], [-0.17, 0.32, 0.02, -0.1, 0.55], [0.17, 0.32, 0.02, -0.1, -0.55], [-0.27, 0.2, -0.05, 0, 0.95], [0.27, 0.2, -0.05, 0, -0.95],
              [-0.1, 0.3, -0.2, -0.7, 0.3], [0.1, 0.3, -0.2, -0.7, -0.3], [0, 0.2, -0.32, -1.3, 0],
              [-0.12, 0.22, 0.27, 1.15, 0.35], [0.03, 0.24, 0.29, 1.2, -0.1], [0.16, 0.2, 0.26, 1.1, -0.45],
            ].map(([x, y, z, rx, rz], i) => <Mesh key={i} g={G.spike} m={M.hair} p={[x, y, z]} r={[rx, 0, rz]} />)}
          </group>
        </group>
      </group>
    </group>
  );
};

export const HERO2: Look = { skin: "#f1c9a5", shirt: "#8e96a3", pants: "#23252e", hair: "#3b2416", shoes: "#d8dde6", socks: "#ffffff", eyes: "#4a2d1a", hairStyle: "spiky" };
