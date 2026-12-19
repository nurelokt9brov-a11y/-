// Ep5 servant — built for the reference look: big matte head, big eyes with whites,
// thin ink limbs, livery coat whose tails + wig ponytail follow the body with lag.
import React, { useMemo } from "react";
import * as THREE from "three";
import { I, matte, flat, INK_C } from "./Ink";

export type ServantPose = {
  lag?: number;      // coat-tail / ponytail yaw lag (rad), from spring sim
  swing?: number;    // coat-tail outward flare (0..1)
  headY?: number; headX?: number;
  lSh?: [number, number, number]; rSh?: [number, number, number]; lEl?: number; rEl?: number;
  lHip?: number; rHip?: number; lKn?: number; rKn?: number;
  mouth?: number;    // 0 closed, 1 open chewing
  blink?: number;    // 0..1
  lookX?: number; lookY?: number;
  brow?: number;     // -1 sad .. 1 angry
};
export type ServantLook = { coat: string; trim: string; skin: string; wig: string; breeches: string };
export const LIVERY: ServantLook = { coat: "#2f56c4", trim: "#f2b630", skin: "#fbeee2", wig: "#e6e9f4", breeches: "#f4efe4" };

const HEAD_R = 0.36;
const HEAD_Y = 1.56;

export const Servant: React.FC<{ pose?: ServantPose; look?: ServantLook; position?: [number, number, number]; rotationY?: number; scale?: number }> = ({ pose = {}, look = LIVERY, position, rotationY = 0, scale = 1 }) => {
  const G = useMemo(() => {
    const coatProfile: [number, number][] = [[0.0, 0.6], [0.19, 0.62], [0.215, 0.72], [0.235, 0.86], [0.25, 0.98], [0.235, 1.08], [0.18, 1.15], [0.09, 1.19], [0.0, 1.2]];
    const gap = 0.42;
    return {
      head: new THREE.SphereGeometry(HEAD_R, 48, 36),
      coat: new THREE.LatheGeometry(coatProfile.map(([r, y]) => new THREE.Vector2(r, y)), 40),
      tails: new THREE.CylinderGeometry(0.215, 0.3, 0.44, 40, 4, true, gap, Math.PI * 2 - gap * 2),
      hem: new THREE.CylinderGeometry(0.302, 0.305, 0.05, 40, 1, true, gap, Math.PI * 2 - gap * 2),
      stick: new THREE.CylinderGeometry(0.026, 0.026, 1, 10),
      sleeve: new THREE.CapsuleGeometry(0.068, 0.2, 6, 14),
      cuff: new THREE.CylinderGeometry(0.075, 0.075, 0.06, 18),
      hand: new THREE.SphereGeometry(0.068, 18, 14),
      shoe: new THREE.CapsuleGeometry(0.05, 0.12, 6, 12),
      buckle: new THREE.BoxGeometry(0.06, 0.035, 0.02),
      breech: new THREE.CapsuleGeometry(0.075, 0.12, 6, 14),
      button: new THREE.SphereGeometry(0.022, 10, 8),
      jabot: new THREE.ConeGeometry(0.075, 0.16, 14),
      collar: new THREE.TorusGeometry(0.1, 0.025, 8, 24),
      sclera: new THREE.CircleGeometry(0.088, 32),
      ring: new THREE.CircleGeometry(0.1, 32),
      pupil: new THREE.CircleGeometry(0.036, 24),
      glint: new THREE.CircleGeometry(0.011, 10),
      lid: new THREE.CircleGeometry(0.102, 32, 0, Math.PI),
      brow: new THREE.PlaneGeometry(0.11, 0.026),
      mouthO: new THREE.CircleGeometry(0.075, 32),
      teeth: new THREE.PlaneGeometry(0.1, 0.03),
      mouthLine: new THREE.TorusGeometry(0.05, 0.012, 6, 20, Math.PI * 0.8),
      wigCap: new THREE.SphereGeometry(HEAD_R + 0.018, 40, 28, Math.PI * 0.95, Math.PI * 1.1, 0, Math.PI * 0.6),
      wigTop: new THREE.SphereGeometry(HEAD_R + 0.02, 40, 16, 0, Math.PI * 2, 0, Math.PI * 0.2),
      mouthClosed: new THREE.CapsuleGeometry(0.012, 0.07, 4, 8),
      curl: new THREE.TorusGeometry(0.06, 0.036, 10, 20),
      tail: new THREE.CapsuleGeometry(0.045, 0.14, 6, 12),
      bow: new THREE.ConeGeometry(0.045, 0.08, 10),
      cheek: new THREE.CircleGeometry(0.045, 18),
    };
  }, []);
  const M = useMemo(() => ({
    coat: matte(look.coat, { side: THREE.DoubleSide }), trim: matte(look.trim, { side: THREE.DoubleSide }), skin: matte(look.skin), wig: matte(look.wig, { side: THREE.DoubleSide }),
    breech: matte(look.breeches), white: matte("#ffffff"), shoe: matte("#221c26"), stick: flat(INK_C),
    eyeW: flat("#ffffff", { side: THREE.DoubleSide }), eyeK: flat(INK_C, { side: THREE.DoubleSide }), lid: flat(look.skin, { side: THREE.DoubleSide }),
    mouthIn: flat("#5a1d24", { side: THREE.DoubleSide }), cheek: flat("#f4a7a7", { transparent: true, opacity: 0.45, depthWrite: false }),
  }), [look]);
  const P = { lag: 0, swing: 0, headY: 0, headX: 0, lSh: [0, 0, 0.18] as [number, number, number], rSh: [0, 0, -0.18] as [number, number, number], lEl: 0.2, rEl: 0.2, lHip: 0, rHip: 0, lKn: 0, rKn: 0, mouth: 0, blink: 0, lookX: 0, lookY: 0, brow: 0, ...pose };

  const Limb: React.FC<{ len: number }> = ({ len }) => <mesh geometry={G.stick} material={M.stick} position={[0, -len / 2, 0]} scale={[1, len, 1]} />;
  const Arm = ({ sd }: { sd: 1 | -1 }) => {
    const sh = sd === 1 ? P.lSh : P.rSh, el = sd === 1 ? P.lEl : P.rEl;
    return (
      <group position={[0.235 * sd, 1.07, 0]} rotation={sh}>
        <I g={G.sleeve} m={M.coat} p={[0, -0.13, 0]} w="s" />
        <I g={G.cuff} m={M.trim} p={[0, -0.27, 0]} w="s" />
        <group position={[0, -0.28, 0]} rotation={[-el, 0, 0]}>
          <Limb len={0.24} />
          <I g={G.hand} m={M.white} p={[0, -0.27, 0]} s={[0.9, 1.05, 0.8]} w="s" />
        </group>
      </group>
    );
  };
  const Leg = ({ sd }: { sd: 1 | -1 }) => (
    <group position={[0.1 * sd, 0.66, 0]} rotation={[sd === 1 ? P.lHip : P.rHip, 0, 0]}>
      <I g={G.breech} m={M.breech} p={[0, -0.1, 0]} w="s" />
      <group position={[0, -0.24, 0]} rotation={[sd === 1 ? P.lKn : P.rKn, 0, 0]}>
        <Limb len={0.36} />
        <I g={G.shoe} m={M.shoe} p={[0, -0.38, 0.05]} r={[Math.PI / 2, 0, 0]} w="s" />
        <mesh geometry={G.buckle} material={M.trim} position={[0, -0.36, 0.14]} />
      </group>
    </group>
  );
  // eye placement on sphere surface
  const eye = (sd: 1 | -1) => {
    const dir = new THREE.Vector3(0.15 * sd, 0.05, 0.34).normalize();
    const pos = dir.clone().multiplyScalar(HEAD_R + 0.004);
    return { pos: pos.toArray() as [number, number, number], rot: [-Math.asin(dir.y), Math.atan2(dir.x, dir.z), 0] as [number, number, number] };
  };
  const lidK = Math.min(1, Math.max(0, P.blink));
  const mdir = new THREE.Vector3(0, -0.36, 0.93).normalize();
  const mpos = mdir.clone().multiplyScalar(HEAD_R + 0.004).toArray() as [number, number, number];
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale}>
      <Leg sd={1} /><Leg sd={-1} />
      {/* coat body */}
      <I g={G.coat} m={M.coat} w="m" />
      {/* front details */}
      {[1.12, 1.06, 1.0].map((y, i) => <I key={i} g={G.hand} m={M.white} p={[0, y, 0.19 - i * 0.004]} s={[1.0 - i * 0.12, 0.55, 0.45]} w="s" />)}
      <I g={G.collar} m={M.trim} p={[0, 1.17, 0.0]} r={[Math.PI / 2, 0, 0]} w="s" />
      {[0.98, 0.88, 0.78, 0.68].map((y, i) => <mesh key={i} geometry={G.button} material={M.trim} position={[0, y, 0.215 + (y > 0.9 ? 0.02 : 0)]} />)}
      {/* coat tails follow body with lag */}
      <group position={[0, 0.72, 0]} rotation={[0, P.lag, 0]}>
        <group scale={[1 + P.swing * 0.25, 1, 1 + P.swing * 0.25]}>
          <I g={G.tails} m={M.coat} p={[0, -0.22, 0]} w="m" shadow />
          <mesh geometry={G.hem} material={M.trim} position={[0, -0.43, 0]} />
        </group>
      </group>
      <Arm sd={1} /><Arm sd={-1} />
      {/* head */}
      <group position={[0, HEAD_Y, 0]} rotation={[P.headX, P.headY, 0]}>
        <I g={G.head} m={M.skin} w="l" />
        {([1, -1] as const).map((sd) => { const e = eye(sd); return (
          <group key={sd} position={e.pos} rotation={e.rot}>
            <mesh geometry={G.ring} material={M.eyeK} />
            <mesh geometry={G.sclera} material={M.eyeW} position={[0, 0, 0.002]} />
            <group position={[P.lookX * 0.03, P.lookY * 0.03, 0.004]}>
              <mesh geometry={G.pupil} material={M.eyeK} />
              <mesh geometry={G.glint} material={M.eyeW} position={[0.012, 0.014, 0.001]} />
            </group>
            {lidK > 0.02 && <mesh geometry={G.lid} material={M.lid} position={[0, 0.1 - lidK * 0.1, 0.006]} scale={[1, -1 * (0.2 + lidK), 1]} />}
            <mesh geometry={G.brow} material={M.eyeK} position={[0, 0.135 + Math.abs(P.brow) * -0.01, 0.01]} rotation={[0, 0, sd * (0.12 + P.brow * 0.35)]} />
            <mesh geometry={G.cheek} material={M.cheek} position={[sd * 0.03, -0.14, 0.004]} scale={[1.2, 0.7, 1]} />
          </group>
        ); })}
        <group position={mpos} rotation={[Math.asin(0.36 / Math.hypot(0.36, 0.93)), 0, 0]}>
          {P.mouth > 0.15 ? (
            <group scale={[1, 0.35 + P.mouth * 0.65, 1]}>
              <mesh geometry={G.ring} material={M.eyeK} scale={[0.9, 0.8, 1]} />
              <mesh geometry={G.mouthO} material={M.mouthIn} position={[0, 0, 0.002]} scale={[1, 0.9, 1]} />
              <mesh geometry={G.teeth} material={M.eyeW} position={[0, 0.045, 0.004]} />
            </group>
          ) : (
            <mesh geometry={G.mouthClosed} material={M.eyeK} rotation={[0, 0, Math.PI / 2]} position={[0, 0, 0.004]} />
          )}
        </group>
        {/* powdered wig: cap + side curls + ponytail (lags with body) */}
        <I g={G.wigCap} m={M.wig} r={[-0.15, 0, 0]} w="s" shadow={false} />
        <I g={G.wigTop} m={M.wig} r={[-0.12, 0, 0]} w="s" shadow={false} />
        {([1, -1] as const).map((sd) => [0, 1].map((k) => <I key={`${sd}${k}`} g={G.curl} m={M.wig} p={[0.335 * sd, -0.02 - k * 0.11, -0.06]} r={[0, Math.PI / 2, 0]} w="s" />))}
        <group position={[0, -0.05, -0.37]} rotation={[0.25, -P.lag * 0.8, 0]}>
          <I g={G.tail} m={M.wig} p={[0, -0.12, -0.02]} w="s" />
          <I g={G.bow} m={M.shoe} p={[0.05, 0, 0]} r={[0, 0, -Math.PI / 2]} w="s" />
          <I g={G.bow} m={M.shoe} p={[-0.05, 0, 0]} r={[0, 0, Math.PI / 2]} w="s" />
        </group>
      </group>
    </group>
  );
};

// damped spring for secondary motion (deterministic: integrate from 0 to t)
export const springLag = (target: (t: number) => number, t: number, k = 90, c = 9) => {
  let x = target(0), v = 0; const dt = 1 / 120;
  for (let s = 0; s < t; s += dt) { const a = k * (target(s) - x) - c * v; v += a * dt; x += v * dt; }
  return { x, v };
};
