// Ep5 universal cartoon character (reference look): big matte head, big eyes with whites,
// thin ink limbs, clothes that follow the body (coat tails lag via critically-damped spring),
// hand prop slots so props move with hands. Variants: king, courtiers, duchesses, guard, peasant, renter, servant.
import React from "react";
import * as THREE from "three";
import { I, matte, flat, INK_C } from "./Ink";

export type TPose = {
  lag?: number; swing?: number;
  y?: number; bend?: number;
  headY?: number; headX?: number; headZ?: number;
  lSh?: [number, number, number]; rSh?: [number, number, number]; lEl?: number; rEl?: number;
  lHip?: number; rHip?: number; lKn?: number; rKn?: number;
  mouth?: number; blink?: number; lookX?: number; lookY?: number; brow?: number; smile?: number;
  hatY?: number; hatX?: number; // hat offset (lift / slide over eyes)
  pointR?: boolean; pointL?: boolean;
};
export type TLook = {
  coat: string; trim: string; skin?: string; breeches?: string; glove?: string;
  wig?: "powder" | "long" | "tall" | "none"; wigColor?: string;
  hat?: "tricorn" | "straw" | "crown" | "cap" | "none"; hatColor?: string;
  stache?: string; dress?: string; belly?: number; ermine?: boolean; tails?: boolean; height?: number;
};
const SK = "#fbeee2";
export const L_SERVANT: TLook = { coat: "#2f56c4", trim: "#f2b630", wig: "powder", wigColor: "#e6e9f4", breeches: "#2a3f8f", glove: "#e9ebf2", tails: true };
export const L_KING: TLook = { coat: "#c8323c", trim: "#f2b630", wig: "long", wigColor: "#5a3420", hat: "crown", belly: 1.25, ermine: true, breeches: "#8e1f2a", tails: true, stache: "#5a3420" };
export const L_GUARD: TLook = { coat: "#2b3f7a", trim: "#d23a3a", hat: "tricorn", hatColor: "#1d1a24", stache: "#3a2618", wig: "none", breeches: "#e8e1d0", tails: true, height: 1.08 };
export const L_PIERRE: TLook = { coat: "#9a6a3e", trim: "#6e4526", hat: "straw", hatColor: "#e8c56a", wig: "none", breeches: "#6e5a44", tails: false };
export const L_RENTER: TLook = { coat: "#3f8a4f", trim: "#f2b630", hat: "cap", hatColor: "#2f5f3a", wig: "none", stache: "#2a2a2a", breeches: "#3a3040", tails: false, height: 0.86 };
export const COURTIERS: TLook[] = [
  { coat: "#7a3fa8", trim: "#f2b630", wig: "powder", wigColor: "#eef0f6", tails: true, breeches: "#4c2770" },
  { coat: "#2f8f6f", trim: "#f6e7b0", wig: "long", wigColor: "#2a1d16", hat: "tricorn", hatColor: "#1d1a24", tails: true, breeches: "#1f5e49" },
  { coat: "#e07a2f", trim: "#fff2c4", wig: "powder", wigColor: "#f3f0e6", tails: true, stache: "#9a8a70", breeches: "#8a4416" },
  { coat: "#f0a5c0", trim: "#ffffff", wig: "tall", wigColor: "#f1f2f8", dress: "#f0a5c0" },
  { coat: "#3a6fd0", trim: "#f2b630", wig: "long", wigColor: "#a8642c", tails: true, breeches: "#24427e" },
  { coat: "#8fd0a8", trim: "#ffffff", wig: "tall", wigColor: "#6a4024", dress: "#7cc39a" },
  { coat: "#b8323c", trim: "#1d1a24", wig: "powder", wigColor: "#e9ecf4", hat: "tricorn", hatColor: "#1d1a24", tails: true, breeches: "#5a1a20", belly: 1.12 },
  { coat: "#f2c84b", trim: "#7a4a1a", wig: "tall", wigColor: "#e8dcc0", dress: "#f2c84b" },
];
export const L_DUCHESS: TLook[] = [
  { coat: "#9b7fe0", trim: "#ffffff", wig: "tall", wigColor: "#f1f2f8", dress: "#9b7fe0" },
  { coat: "#4fb3c8", trim: "#ffffff", wig: "tall", wigColor: "#e9dcc4", dress: "#4fb3c8" },
];

const HEAD_R = 0.36;
let _G: any = null;
const getG = <T,>(mk: () => T): T => (_G ??= mk());
const _M = new WeakMap<object, any>();
const getM = <T,>(look: object, mk: () => T): T => { let m = _M.get(look); if (!m) { m = mk(); _M.set(look, m); } return m; };

export const Toon: React.FC<{ pose?: TPose; look: TLook; position?: [number, number, number]; rotationY?: number; scale?: number; rHand?: React.ReactNode; lHand?: React.ReactNode; hip?: React.ReactNode }> = ({ pose = {}, look, position, rotationY = 0, scale = 1, rHand, lHand, hip }) => {
  const G = getG(() => {
    const prof: [number, number][] = [[0.0, 0.6], [0.19, 0.62], [0.215, 0.72], [0.235, 0.86], [0.25, 0.98], [0.235, 1.08], [0.18, 1.15], [0.09, 1.19], [0.0, 1.2]];
    const gap = 0.26;
    return {
      head: new THREE.SphereGeometry(HEAD_R, 48, 36),
      coat: new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 40),
      tails: new THREE.CylinderGeometry(0.215, 0.29, 0.44, 40, 4, true, gap, Math.PI * 2 - gap * 2),
      hem: new THREE.CylinderGeometry(0.292, 0.295, 0.045, 40, 1, true, gap, Math.PI * 2 - gap * 2),
      skirt: new THREE.CylinderGeometry(0.22, 0.46, 0.66, 40, 3, false),
      skirtHem: new THREE.CylinderGeometry(0.462, 0.466, 0.05, 40, 1, true),
      stick: new THREE.CylinderGeometry(0.026, 0.026, 1, 10),
      sleeve: new THREE.CapsuleGeometry(0.068, 0.2, 6, 14),
      cuff: new THREE.CylinderGeometry(0.075, 0.075, 0.06, 18),
      hand: new THREE.SphereGeometry(0.068, 18, 14),
      finger: new THREE.CapsuleGeometry(0.022, 0.07, 4, 8),
      shoe: new THREE.CapsuleGeometry(0.05, 0.12, 6, 12),
      breech: new THREE.CapsuleGeometry(0.078, 0.12, 6, 14),
      button: new THREE.SphereGeometry(0.022, 10, 8),
      ruff: new THREE.SphereGeometry(0.068, 18, 14),
      collar: new THREE.TorusGeometry(0.1, 0.025, 8, 24),
      ermine: new THREE.TorusGeometry(0.2, 0.07, 12, 32),
      dot: new THREE.SphereGeometry(0.018, 8, 6),
      sclera: new THREE.CircleGeometry(0.088, 32), ring: new THREE.CircleGeometry(0.1, 32), pupil: new THREE.CircleGeometry(0.036, 24), glint: new THREE.CircleGeometry(0.011, 10),
      lid: new THREE.CircleGeometry(0.102, 32, 0, Math.PI), brow: new THREE.PlaneGeometry(0.11, 0.026),
      mouthO: new THREE.CircleGeometry(0.075, 32), teeth: new THREE.PlaneGeometry(0.1, 0.03),
      mouthClosed: new THREE.CapsuleGeometry(0.012, 0.075, 4, 8),
      smile: new THREE.TorusGeometry(0.055, 0.013, 6, 20, Math.PI * 0.75),
      cheek: new THREE.CircleGeometry(0.045, 18),
      wigTop: new THREE.SphereGeometry(HEAD_R + 0.02, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.3),
      wigBack: new THREE.SphereGeometry(HEAD_R + 0.018, 40, 28, Math.PI * 1.05, Math.PI * 0.9, 0, Math.PI * 0.62),
      curl: new THREE.TorusGeometry(0.06, 0.036, 10, 20),
      tail: new THREE.CapsuleGeometry(0.045, 0.14, 6, 12),
      bow: new THREE.ConeGeometry(0.045, 0.08, 10),
      lock: new THREE.CapsuleGeometry(0.11, 0.42, 8, 16),
      tall: new THREE.CapsuleGeometry(0.26, 0.28, 10, 24),
      tricorn: new THREE.CylinderGeometry(0.5, 0.5, 0.08, 3),
      crownBand: new THREE.CylinderGeometry(0.27, 0.29, 0.16, 32, 1, true),
      crownPt: new THREE.ConeGeometry(0.05, 0.14, 8),
      gem: new THREE.SphereGeometry(0.032, 10, 8),
      brim: new THREE.CylinderGeometry(0.52, 0.52, 0.03, 32),
      crownTop: new THREE.CylinderGeometry(0.25, 0.3, 0.2, 28),
      capTop: new THREE.SphereGeometry(0.385, 32, 16, 0, Math.PI * 2, 0, Math.PI * 0.42),
      peak: new THREE.CylinderGeometry(0.2, 0.2, 0.025, 24, 1, false, -Math.PI / 2, Math.PI),
      stache: new THREE.CapsuleGeometry(0.035, 0.13, 4, 10),
    };
  });
  const skin = look.skin ?? SK;
  const M = getM(look, () => ({
    coat: matte(look.coat, { side: THREE.DoubleSide }), trim: matte(look.trim, { side: THREE.DoubleSide }), skin: matte(skin),
    wig: matte(look.wigColor ?? "#e6e9f4", { side: THREE.DoubleSide }), breech: matte(look.breeches ?? "#3a3040"), glove: matte(look.glove ?? skin),
    ruff: matte("#f1efe8"), shoe: matte("#221c26"), stick: flat(INK_C), dress: matte(look.dress ?? look.coat, { side: THREE.DoubleSide }),
    hat: matte(look.hatColor ?? "#1d1a24", { side: THREE.DoubleSide }), gold: matte("#f2b630"), gemR: matte("#d62d3a"), gemB: matte("#3a6fd0"),
    ermine: matte("#f4f2ee"), stache: matte(look.stache ?? "#3a2618"),
    eyeW: flat("#ffffff", { side: THREE.DoubleSide }), eyeK: flat(INK_C, { side: THREE.DoubleSide }), lid: flat(skin, { side: THREE.DoubleSide }),
    mouthIn: flat("#5a1d24", { side: THREE.DoubleSide }), cheek: flat("#f4a7a7", { transparent: true, opacity: 0.45, depthWrite: false }),
  }));
  const P = { lag: 0, swing: 0, y: 0, bend: 0, headY: 0, headX: 0, headZ: 0, lSh: [0, 0, 0.16] as [number, number, number], rSh: [0, 0, -0.16] as [number, number, number], lEl: 0.2, rEl: 0.2, lHip: 0, rHip: 0, lKn: 0, rKn: 0, mouth: 0, blink: 0, lookX: 0, lookY: 0, brow: 0, smile: 0, hatY: 0, hatX: 0, pointR: false, pointL: false, ...pose };
  const bel = look.belly ?? 1;
  const hs = look.height ?? 1;

  const Limb: React.FC<{ len: number }> = ({ len }) => <mesh geometry={G.stick} material={M.stick} position={[0, -len / 2, 0]} scale={[1, len, 1]} />;
  const Arm = ({ sd }: { sd: 1 | -1 }) => {
    const sh = sd === 1 ? P.lSh : P.rSh, el = sd === 1 ? P.lEl : P.rEl, point = sd === 1 ? P.pointL : P.pointR;
    const prop = sd === 1 ? lHand : rHand;
    return (
      <group position={[0.235 * sd * bel, 1.07, 0]} rotation={sh}>
        <I g={G.sleeve} m={M.coat} p={[0, -0.13, 0]} w="s" />
        <I g={G.cuff} m={M.trim} p={[0, -0.27, 0]} w="s" />
        <group position={[0, -0.28, 0]} rotation={[-el, 0, 0]}>
          <Limb len={0.24} />
          <group position={[0, -0.27, 0]}>
            <I g={G.hand} m={M.glove} s={[0.9, 1.05, 0.8]} w="s" />
            {point && <I g={G.finger} m={M.glove} p={[0, -0.09, 0.02]} w="s" />}
            {prop}
          </group>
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
      </group>
    </group>
  );
  const eye = (sd: 1 | -1) => {
    const dir = new THREE.Vector3(0.15 * sd, 0.05, 0.34).normalize();
    return { pos: dir.clone().multiplyScalar(HEAD_R + 0.004).toArray() as [number, number, number], rot: [-Math.asin(dir.y), Math.atan2(dir.x, dir.z), 0] as [number, number, number] };
  };
  const lidK = Math.min(1, Math.max(0, P.blink));
  const mdir = new THREE.Vector3(0, -0.36, 0.93).normalize();
  const mpos = mdir.clone().multiplyScalar(HEAD_R + 0.004).toArray() as [number, number, number];
  const headY = 1.56;
  return (
    <group position={position} rotation={[0, rotationY, 0]} scale={scale * hs}>
      <group position={[0, P.y, 0]}>
        {look.dress ? (
          <group>
            <I g={G.skirt} m={M.dress} p={[0, 0.33, 0]} w="m" />
            <mesh geometry={G.skirtHem} material={M.trim} position={[0, 0.02, 0]} />
          </group>
        ) : (<><Leg sd={1} /><Leg sd={-1} /></>)}
        <group rotation={[P.bend, 0, 0]}>
          <group scale={[bel, 1, bel]}>
            <I g={G.coat} m={look.dress ? M.dress : M.coat} w="m" />
            {!look.dress && [0.98, 0.88, 0.78, 0.68].map((y, i) => <mesh key={i} geometry={G.button} material={M.gold} position={[0, y, 0.215 + (y > 0.9 ? 0.02 : 0)]} />)}
          </group>
          {look.ermine ? (
            <group position={[0, 1.13, 0]} rotation={[Math.PI / 2, 0, 0]}>
              <I g={G.ermine} m={M.ermine} w="s" />
              {Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2; return <mesh key={i} geometry={G.dot} material={M.eyeK} position={[Math.cos(a) * 0.2, Math.sin(a) * 0.2, -0.07]} />; })}
            </group>
          ) : (
            <>
              <I g={G.collar} m={M.trim} p={[0, 1.17, 0]} r={[Math.PI / 2, 0, 0]} w="s" />
              {[1.12, 1.06, 1.0].map((y, i) => <I key={i} g={G.ruff} m={M.ruff} p={[0, y, 0.19 * bel - i * 0.004]} s={[1.0 - i * 0.12, 0.55, 0.45]} w="s" />)}
            </>
          )}
          {look.tails && !look.dress && (
            <group position={[0, 0.72, 0]} rotation={[0, P.lag, 0]}>
              <group scale={[(1 + P.swing * 0.2) * bel, 1, (1 + P.swing * 0.2) * bel]}>
                <I g={G.tails} m={M.coat} p={[0, -0.22, 0]} w="m" />
                <mesh geometry={G.hem} material={M.trim} position={[0, -0.43, 0]} />
              </group>
            </group>
          )}
          {hip && <group position={[-0.24 * bel, 0.72, 0.05]}>{hip}</group>}
          <Arm sd={1} /><Arm sd={-1} />
          <group position={[0, headY, 0]} rotation={[P.headX, P.headY, P.headZ]}>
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
                <mesh geometry={G.brow} material={M.eyeK} position={[0, 0.135, 0.01]} rotation={[0, 0, sd * (0.12 + P.brow * 0.35)]} />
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
              ) : P.smile > 0.5 ? (
                <mesh geometry={G.smile} material={M.eyeK} rotation={[0, 0, Math.PI * 1.125]} position={[0, 0.035, 0.004]} />
              ) : (
                <mesh geometry={G.mouthClosed} material={M.eyeK} rotation={[0, 0, Math.PI / 2]} position={[0, 0, 0.004]} />
              )}
            </group>
            {look.stache && <group position={[0, -0.085, 0.345]} rotation={[0.35, 0, 0]}>{[1, -1].map((sd) => <I key={sd} g={G.stache} m={M.stache} p={[0.06 * sd, 0, 0]} r={[0, 0, sd * 1.2]} w="s" />)}</group>}
            {/* wigs */}
            {look.wig === "powder" && <>
              <I g={G.wigTop} m={M.wig} r={[-0.2, 0, 0]} w="s" />
              <I g={G.wigBack} m={M.wig} r={[-0.1, 0, 0]} w="s" />
              {([1, -1] as const).map((sd) => [0, 1].map((k) => <I key={`${sd}${k}`} g={G.curl} m={M.wig} p={[0.34 * sd, -0.02 - k * 0.11, -0.08]} r={[0, Math.PI / 2, 0]} w="s" />))}
              <group position={[0, -0.08, -0.37]} rotation={[0.25, -P.lag * 0.8, 0]}>
                <I g={G.tail} m={M.wig} p={[0, -0.12, -0.02]} w="s" />
                <I g={G.bow} m={M.shoe} p={[0.05, 0, 0]} r={[0, 0, -Math.PI / 2]} w="s" />
                <I g={G.bow} m={M.shoe} p={[-0.05, 0, 0]} r={[0, 0, Math.PI / 2]} w="s" />
              </group>
            </>}
            {look.wig === "long" && <>
              <I g={G.wigTop} m={M.wig} r={[-0.2, 0, 0]} w="s" />
              <I g={G.wigBack} m={M.wig} r={[-0.1, 0, 0]} w="s" />
              {([1, -1] as const).map((sd) => <I key={sd} g={G.lock} m={M.wig} p={[0.33 * sd, -0.25, -0.05]} r={[0, 0, sd * 0.08]} w="s" />)}
            </>}
            {look.wig === "tall" && <>
              <I g={G.wigTop} m={M.wig} r={[-0.2, 0, 0]} w="s" />
              <I g={G.tall} m={M.wig} p={[0, 0.42, -0.06]} w="s" />
              {([1, -1] as const).map((sd) => <I key={sd} g={G.curl} m={M.wig} p={[0.34 * sd, -0.04, -0.06]} r={[0, Math.PI / 2, 0]} w="s" />)}
            </>}
            {/* hats */}
            <group position={[P.hatX, P.hatY, 0]}>
              {look.hat === "tricorn" && <I g={G.tricorn} m={M.hat} p={[0, 0.3, -0.02]} r={[-0.1, Math.PI, 0]} w="s" />}
              {look.hat === "tricorn" && <I g={G.crownTop} m={M.hat} p={[0, 0.38, -0.02]} s={[0.9, 0.7, 0.9]} w="s" />}
              {look.hat === "straw" && <><I g={G.brim} m={M.hat} p={[0, 0.27, 0]} r={[-0.08, 0, 0]} w="s" /><I g={G.crownTop} m={M.hat} p={[0, 0.37, -0.01]} w="s" /></>}
              {look.hat === "cap" && <><I g={G.capTop} m={M.hat} p={[0, 0.02, 0]} r={[-0.15, 0, 0]} w="s" /><I g={G.peak} m={M.hat} p={[0, 0.16, 0.27]} r={[0.15, 0, 0]} w="s" /></>}
              {look.hat === "crown" && <>
                <I g={G.crownBand} m={M.gold} p={[0, 0.33, -0.02]} w="s" />
                {Array.from({ length: 6 }, (_, i) => { const a = (i / 6) * Math.PI * 2; return <I key={i} g={G.crownPt} m={M.gold} p={[Math.sin(a) * 0.28, 0.46, Math.cos(a) * 0.28 - 0.02]} w="s" />; })}
                <mesh geometry={G.gem} material={M.gemR} position={[0, 0.34, 0.27]} />
                <mesh geometry={G.gem} material={M.gemB} position={[0.2, 0.34, 0.18]} />
                <mesh geometry={G.gem} material={M.gemB} position={[-0.2, 0.34, 0.18]} />
              </>}
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};

// critically damped follow (no overshoot, no wobble): returns lagged value and velocity
export const follow = (target: (t: number) => number, t: number, k = 60) => {
  const c = 2 * Math.sqrt(k); let x = target(0), v = 0; const dt = 1 / 120;
  for (let s = 0; s < t; s += dt) { const a = k * (target(s) - x) - c * v; v += a * dt; x += v * dt; }
  return { x, v };
};
