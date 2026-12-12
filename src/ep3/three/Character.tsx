import React, { useMemo } from "react";
import * as THREE from "three";

export type Pose = {
  y?: number; // hip height offset
  bend?: number; // torso forward bend (rad)
  twist?: number;
  headX?: number; // head nod (rad, + = down)
  headY?: number;
  lSh?: [number, number, number]; // shoulder x,y,z rotation
  rSh?: [number, number, number];
  lEl?: number; rEl?: number; // elbow bend
  lHip?: [number, number, number];
  rHip?: [number, number, number];
  lKn?: number; rKn?: number; // knee bend
  strain?: number; // 0..1 face expression
  blink?: number;
};

export type Look = { skin: string; shirt: string; pants: string; hair: string; shoes: string; hairStyle?: "spiky" | "buzz" | "bob" | "bald" };

const toon = (c: string) => new THREE.MeshToonMaterial({ color: c });
const OUT = new THREE.MeshBasicMaterial({ color: "#0b0910", side: THREE.BackSide });

// mesh + inverted-hull outline
const M: React.FC<{ geo: THREE.BufferGeometry; mat: THREE.Material; o?: number; position?: [number, number, number]; rotation?: [number, number, number]; scale?: [number, number, number] }> = ({ geo, mat, o = 1.06, ...p }) => (
  <group {...p}>
    <mesh geometry={geo} material={mat} castShadow receiveShadow />
    <mesh geometry={geo} material={OUT} scale={[o, o, o]} />
  </group>
);

export const Character: React.FC<{ pose: Pose; look: Look; position?: [number, number, number]; rotationY?: number; scale?: number }> = ({ pose, look, position = [0, 0, 0], rotationY = 0, scale = 1 }) => {
  const g = useMemo(() => ({
    head: new THREE.SphereGeometry(0.34, 40, 32),
    torso: new THREE.CapsuleGeometry(0.2, 0.38, 8, 20),
    limb: new THREE.CapsuleGeometry(0.075, 0.3, 6, 12),
    leg: new THREE.CapsuleGeometry(0.09, 0.34, 6, 12),
    hand: new THREE.SphereGeometry(0.085, 16, 12),
    shoe: new THREE.BoxGeometry(0.17, 0.1, 0.3),
    eye: new THREE.SphereGeometry(0.075, 20, 16),
    pupil: new THREE.SphereGeometry(0.04, 16, 12),
    brow: new THREE.BoxGeometry(0.13, 0.025, 0.02),
    spike: new THREE.ConeGeometry(0.09, 0.28, 8),
    cap: new THREE.SphereGeometry(0.355, 32, 24, 0, Math.PI * 2, 0, Math.PI * 0.42),
    mouth: new THREE.TorusGeometry(0.06, 0.012, 8, 20, Math.PI),
  }), []);
  const m = useMemo(() => ({
    skin: toon(look.skin), shirt: toon(look.shirt), pants: toon(look.pants), hair: toon(look.hair), shoes: toon(look.shoes),
    white: new THREE.MeshBasicMaterial({ color: "#ffffff" }), black: new THREE.MeshBasicMaterial({ color: "#111018" }),
  }), [look]);
  const P = { y: 0, bend: 0, twist: 0, headX: 0, headY: 0, lSh: [0, 0, 0.15], rSh: [0, 0, -0.15], lEl: 0.1, rEl: 0.1, lHip: [0, 0, 0.04], rHip: [0, 0, -0.04], lKn: 0, rKn: 0, strain: 0, blink: 0, ...pose } as Required<Pose>;
  const s = P.strain;
  const eyeSquash = Math.max(0.12, 1 - s * 0.55 - P.blink);
  const Arm: React.FC<{ side: 1 | -1 }> = ({ side }) => {
    const sh = side === 1 ? P.lSh : P.rSh; const el = side === 1 ? P.lEl : P.rEl;
    return (
      <group position={[0.27 * side, 0.3, 0]} rotation={sh}>
        <M geo={g.limb} mat={m.shirt} position={[0, -0.2, 0]} />
        <group position={[0, -0.4, 0]} rotation={[-el, 0, 0]}>
          <M geo={g.limb} mat={m.skin} position={[0, -0.19, 0]} />
          <M geo={g.hand} mat={m.skin} position={[0, -0.4, 0]} />
        </group>
      </group>
    );
  };
  const Leg: React.FC<{ side: 1 | -1 }> = ({ side }) => {
    const hip = side === 1 ? P.lHip : P.rHip; const kn = side === 1 ? P.lKn : P.rKn;
    return (
      <group position={[0.11 * side, 0, 0]} rotation={hip}>
        <M geo={g.leg} mat={m.pants} position={[0, -0.22, 0]} />
        <group position={[0, -0.45, 0]} rotation={[kn, 0, 0]}>
          <M geo={g.leg} mat={m.skin} position={[0, -0.21, 0]} />
          <M geo={g.shoe} mat={m.shoes} position={[0, -0.45, 0.06]} />
        </group>
      </group>
    );
  };
  const hs = look.hairStyle ?? "spiky";
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <group position={[0, 0.95 + P.y, 0]}>
        <Leg side={1} /><Leg side={-1} />
        <group rotation={[P.bend, P.twist, 0]}>
          <M geo={g.torso} mat={m.shirt} position={[0, 0.3, 0]} />
          <Arm side={1} /><Arm side={-1} />
          <group position={[0, 0.88, 0]} rotation={[P.headX, P.headY, 0]}>
            <M geo={g.head} mat={m.skin} o={1.04} />
            {/* eyes */}
            {[1, -1].map((sd) => (
              <group key={sd} position={[0.12 * sd, 0.04, 0.3]} scale={[1, eyeSquash * 1.25, 0.5]}>
                <mesh geometry={g.eye} material={m.white} />
                <mesh geometry={g.pupil} material={m.black} position={[0, -0.005, 0.06]} />
              </group>
            ))}
            {/* brows: angry when strain */}
            {[1, -1].map((sd) => (
              <mesh key={sd} geometry={g.brow} material={m.black} position={[0.12 * sd, 0.15 - s * 0.03, 0.31]} rotation={[0, 0, sd * (0.1 + s * 0.45)]} />
            ))}
            {/* mouth: smile -> gritted line */}
            <mesh geometry={g.mouth} material={m.black} position={[0, -0.13, 0.31]} rotation={[0, 0, s > 0.4 ? 0 : Math.PI]} scale={[1 + s * 0.6, s > 0.4 ? 0.25 : 0.8, 1]} />
            {/* hair */}
            {hs !== "bald" && <M geo={g.cap} mat={m.hair} o={1.03} rotation={[-0.35, 0, 0]} />}
            {hs === "spiky" && [[-0.2, 0.25, 0.1, 0.5], [0, 0.32, 0.08, 0.1], [0.2, 0.26, 0.08, -0.4], [-0.1, 0.3, -0.12, 0.3], [0.12, 0.3, -0.12, -0.3], [0, 0.18, 0.28, 0]].map(([x, y, z, r], i) => (
              <M key={i} geo={g.spike} mat={m.hair} position={[x, y, z]} rotation={[i === 5 ? 1.1 : -0.2 + z, 0, r]} />
            ))}
          </group>
        </group>
      </group>
    </group>
  );
};

export const HERO_LOOK: Look = { skin: "#f2d2b6", shirt: "#8d939c", pants: "#2b2d36", hair: "#3a2418", shoes: "#e9e9ef", hairStyle: "spiky" };
