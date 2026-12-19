// Stick character matched to the reference shorts (remark 33): white slightly-tall oval head (~18% of height),
// no neck, tall narrow capsule torso = clothing (~42%), long thin dark line legs (~40%), thin line arms, tiny hands,
// small half-lidded eyes, short thick brows, small mouth, no blush. Same pose API as Toon.
import React from "react";
import * as THREE from "three";
import { I, matte, flat, INK_C } from "./Ink";
import type { TPose } from "./Toon";

export type SLook = {
  coat: string; trim: string; skin?: string; glove?: string; legs?: string;
  hair?: "powder" | "short" | "long" | "none"; hairColor?: string;
  hat?: "tricorn" | "crown" | "cap" | "none"; hatColor?: string;
  stache?: string; tails?: boolean; buttons?: boolean; height?: number; width?: number;
};
export const S_SERVANT: SLook = { coat: "#2f56c4", trim: "#f2b630", hair: "none", hairColor: "#cfd4e2", glove: "#232036", legs: "#2a2540", tails: false, buttons: true, height: 1.12 };

const HEAD = { rx: 0.25, ry: 0.19, rz: 0.21, y: 1.36 };
const TORSO = { r: 0.175, y0: 0.7, y1: 1.24 };
const LEG = 0.31; // upper/lower each
const ARM = 0.24;
let _G: any = null;
const _M = new WeakMap<object, any>();

export const Stick: React.FC<{ pose?: TPose; look: SLook; position?: [number, number, number]; rotationY?: number; scale?: number; rHand?: React.ReactNode; lHand?: React.ReactNode; hip?: React.ReactNode }> = ({ pose = {}, look, position, rotationY = 0, scale = 1, rHand, lHand, hip }) => {
  const G = (_G ??= {
    head: new THREE.SphereGeometry(1, 48, 36),
    torso: new THREE.CapsuleGeometry(TORSO.r, TORSO.y1 - TORSO.y0 - TORSO.r * 2, 12, 40),
    tails: new THREE.CylinderGeometry(TORSO.r * 1.02, TORSO.r * 1.25, 0.26, 40, 2, true, 0.35, Math.PI * 2 - 0.7),
    hem: new THREE.CylinderGeometry(TORSO.r * 1.26, TORSO.r * 1.27, 0.03, 40, 1, true, 0.35, Math.PI * 2 - 0.7),
    stick: new THREE.CylinderGeometry(0.014, 0.014, 1, 8),
    joint: new THREE.SphereGeometry(0.014, 8, 6),
    hand: new THREE.SphereGeometry(0.03, 14, 10),
    shoe: new THREE.CapsuleGeometry(0.017, 0.06, 4, 8),
    button: new THREE.SphereGeometry(0.016, 10, 8),
    band: new THREE.CylinderGeometry(TORSO.r * 1.01, TORSO.r * 1.01, 0.035, 40, 1, true),
    collar: new THREE.TorusGeometry(0.12, 0.022, 8, 28),
    eyeW: new THREE.CircleGeometry(0.03, 24), eyeK: new THREE.CircleGeometry(0.035, 24), pupil: (() => { const sh = new THREE.Shape(); sh.absarc(0, 0, 0.024, Math.PI * 0.1, Math.PI * 0.9, true); sh.closePath(); return new THREE.ShapeGeometry(sh, 24); })(),
    lid: new THREE.PlaneGeometry(0.06, 0.04), lidLine: new THREE.PlaneGeometry(0.06, 0.012),
    brow: new THREE.PlaneGeometry(0.075, 0.024),
    mouthLine: new THREE.CapsuleGeometry(0.008, 0.05, 4, 8),
    smile: new THREE.TorusGeometry(0.035, 0.008, 6, 16, Math.PI * 0.7),
    mouthO: new THREE.CircleGeometry(0.04, 24),
    stache: new THREE.CapsuleGeometry(0.018, 0.06, 4, 8),
    hairTop: new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.32),
    hairBack: new THREE.SphereGeometry(1, 40, 24, Math.PI * 1.08, Math.PI * 0.84, 0, Math.PI * 0.58),
    curl: new THREE.TorusGeometry(0.035, 0.02, 8, 16),
    queue: new THREE.CapsuleGeometry(0.026, 0.09, 4, 10),
    bow: new THREE.ConeGeometry(0.026, 0.05, 8),
  });
  const skin = look.skin ?? "#ffffff";
  const M = (() => { let m = _M.get(look); if (!m) { m = {
    coat: matte(look.coat, { side: THREE.DoubleSide }), trim: matte(look.trim, { side: THREE.DoubleSide }), skin: matte(skin, { emissive: new THREE.Color("#b0b0b0") }),
    hair: matte(look.hairColor ?? "#5a3a22", { side: THREE.DoubleSide }), glove: matte(look.glove ?? INK_C), legs: flat(look.legs ?? INK_C),
    shoe: matte("#1d1a24"), ink: flat(INK_C, { side: THREE.DoubleSide }), white: flat("#ffffff", { side: THREE.DoubleSide }),
    lid: matte(skin, { side: THREE.DoubleSide, emissive: new THREE.Color("#b0b0b0") }), mouthIn: flat("#4a1a20", { side: THREE.DoubleSide }), stache: matte(look.stache ?? "#3a2618"),
  }; _M.set(look, m); } return m; })();
  const P = { lag: 0, swing: 0, y: 0, bend: 0, headY: 0, headX: 0, headZ: 0, lSh: [0, 0, 0.12] as [number, number, number], rSh: [0, 0, -0.12] as [number, number, number], lEl: 0.15, rEl: 0.15, lHip: 0, rHip: 0, lKn: 0, rKn: 0, mouth: 0, blink: 0, lookX: 0, lookY: 0, brow: 0, smile: 0, hatY: 0, hatX: 0, pointR: false, pointL: false, ...pose };
  const hs = look.height ?? 1, wd = look.width ?? 1;
  const Line: React.FC<{ len: number; m?: THREE.Material }> = ({ len, m = M.legs }) => <mesh geometry={G.stick} material={m} position={[0, -len / 2, 0]} scale={[1, len, 1]} />;

  const Arm = ({ sd }: { sd: 1 | -1 }) => {
    const sh = sd === 1 ? P.lSh : P.rSh, el = sd === 1 ? P.lEl : P.rEl, prop = sd === 1 ? lHand : rHand;
    return (
      <group position={[(TORSO.r - 0.02) * sd * wd, 1.08, 0]} rotation={sh}>
        <Line len={ARM} m={M.ink} />
        <group position={[0, -ARM, 0]} rotation={[-el, 0, 0]}>
          <mesh geometry={G.joint} material={M.ink} />
          <Line len={ARM} m={M.ink} />
          <group position={[0, -ARM - 0.02, 0]}>
            <I g={G.hand} m={M.glove} w="s" />
            {prop}
          </group>
        </group>
      </group>
    );
  };
  const Leg = ({ sd }: { sd: 1 | -1 }) => (
    <group position={[0.06 * sd, TORSO.y0 + 0.06, 0]} rotation={[sd === 1 ? P.lHip : P.rHip, 0, 0]}>
      <Line len={LEG + 0.06} />
      <group position={[0, -LEG - 0.06, 0]} rotation={[sd === 1 ? P.lKn : P.rKn, 0, 0]}>
        <mesh geometry={G.joint} material={M.legs} />
        <Line len={LEG} />
        <I g={G.shoe} m={M.shoe} p={[0, -LEG, 0.03]} r={[Math.PI / 2, 0, 0]} w="s" />
      </group>
    </group>
  );
  // face features sit on the ellipsoid surface
  const onHead = (x: number, y: number) => { const z = HEAD.rz * Math.sqrt(Math.max(0, 1 - (x / HEAD.rx) ** 2 - (y / HEAD.ry) ** 2)); const n = new THREE.Vector3(x / HEAD.rx ** 2, y / HEAD.ry ** 2, z / HEAD.rz ** 2).normalize(); return { p: [x, y, z + 0.003] as [number, number, number], r: [-Math.asin(n.y), Math.atan2(n.x, n.z), 0] as [number, number, number] }; };
  const lid = 0.45 + Math.min(1, Math.max(0, P.blink)) * 0.55; // half-lidded by default (reference look)
  const tY = (TORSO.y0 + TORSO.y1) / 2;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale * hs}>
      <group position={[0, P.y, 0]}>
        <Leg sd={1} /><Leg sd={-1} />
        <group rotation={[P.bend, 0, 0]}>
          <group scale={[wd, 1, wd]}>
            <I g={G.torso} m={M.coat} p={[0, tY, 0]} w="m" />
            {look.buttons && [1.1, 1.0, 0.9].map((y, i) => <mesh key={i} geometry={G.button} material={M.trim} position={[0, y, TORSO.r + 0.004]} />)}
            <mesh geometry={G.band} material={M.trim} position={[0, 0.86, 0]} />
            {look.tails && (
              <group position={[0, 0.84, 0]} rotation={[0, P.lag, 0]}>
                <group scale={[1 + P.swing * 0.15, 1, 1 + P.swing * 0.15]}>
                  <I g={G.tails} m={M.coat} p={[0, -0.13, 0]} w="s" />
                  <mesh geometry={G.hem} material={M.trim} position={[0, -0.26, 0]} />
                </group>
              </group>
            )}
          </group>
          <I g={G.collar} m={M.trim} p={[0, TORSO.y1 - 0.06, 0]} r={[Math.PI / 2, 0, 0]} w="s" />
          {hip && <group position={[-TORSO.r * wd, 0.82, 0.04]}>{hip}</group>}
          <Arm sd={1} /><Arm sd={-1} />
          <group position={[0, HEAD.y, 0]} rotation={[P.headX, P.headY, P.headZ]}>
            <I g={G.head} m={M.skin} s={[HEAD.rx, HEAD.ry, HEAD.rz]} w="l" />
            {([1, -1] as const).map((sd) => { const e = onHead(0.08 * sd, 0.0); return (
              <group key={sd} position={e.p} rotation={e.r}>
                <group position={[P.lookX * 0.012, P.lookY * 0.006, 0.001]} scale={[0.85, 1.1 * (1 - Math.min(1, Math.max(0, P.blink)) * 0.85), 1]}>
                  <mesh geometry={G.pupil} material={M.ink} />
                </group>
                <mesh geometry={G.lidLine} material={M.ink} position={[P.lookX * 0.012, 0.0075 * 1.1 * (1 - Math.min(1, Math.max(0, P.blink)) * 0.85) + P.lookY * 0.006, 0.002]} />
                <mesh geometry={G.brow} material={M.ink} position={[0.004 * sd, 0.06 - P.brow * 0.01, 0.004]} rotation={[0, 0, sd * (0.15 + P.brow * 0.3)]} />
              </group>
            ); })}
            {(() => { const m = onHead(0.012, -0.085); return (
              <group position={m.p} rotation={m.r}>
                {P.mouth > 0.15 ? <group scale={[1, 0.4 + P.mouth * 0.6, 1]}><mesh geometry={G.eyeK} material={M.ink} scale={[0.75, 0.75, 1]} /><mesh geometry={G.mouthO} material={M.mouthIn} position={[0, 0, 0.001]} scale={[0.85, 0.85, 1]} /></group>
                  : P.smile > 0.5 ? <mesh geometry={G.smile} material={M.ink} rotation={[0, 0, Math.PI * 1.15]} position={[0, 0.022, 0.001]} />
                  : <mesh geometry={G.mouthLine} material={M.ink} rotation={[0, 0, Math.PI / 2 + 0.12]} />}
              </group>
            ); })()}
            {look.stache && (() => { const m = onHead(0, -0.058); return <group position={m.p} rotation={m.r}>{[1, -1].map((sd) => <I key={sd} g={G.stache} m={M.stache} p={[0.032 * sd, 0, 0]} r={[0, 0, sd * 1.25]} w="s" />)}</group>; })()}
            {look.hair === "powder" && <>
              <I g={G.hairTop} m={M.hair} s={[HEAD.rx + 0.012, HEAD.ry + 0.012, HEAD.rz + 0.012]} r={[-0.22, 0, 0]} w="s" />
              <I g={G.hairBack} m={M.hair} s={[HEAD.rx + 0.01, HEAD.ry + 0.01, HEAD.rz + 0.01]} r={[-0.1, 0, 0]} w="s" />
              {([1, -1] as const).map((sd) => <I key={sd} g={G.curl} m={M.hair} p={[(HEAD.rx - 0.005) * sd, -0.01, -0.05]} r={[0, Math.PI / 2, 0]} w="s" />)}
              <group position={[0, -0.06, -HEAD.rz - 0.005]} rotation={[0.2, -P.lag * 0.8, 0]}>
                <I g={G.queue} m={M.hair} p={[0, -0.07, -0.01]} w="s" />
                <I g={G.bow} m={M.shoe} p={[0.028, 0, 0]} r={[0, 0, -Math.PI / 2]} w="s" />
                <I g={G.bow} m={M.shoe} p={[-0.028, 0, 0]} r={[0, 0, Math.PI / 2]} w="s" />
              </group>
            </>}
            {look.hair === "short" && <I g={G.hairTop} m={M.hair} s={[HEAD.rx + 0.012, HEAD.ry + 0.012, HEAD.rz + 0.012]} r={[-0.28, 0, 0]} w="s" />}
          </group>
        </group>
      </group>
    </group>
  );
};
